#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reusable DOCX -> PDF converter for ATS outbound documents.

Engine order (auto-detected):
  1. LibreOffice headless (``soffice``) when installed.
  2. Microsoft Word COM, driven by a generated PowerShell script. No pywin32 /
     docx2pdf / comtypes dependency is required.

``--lock`` adds PDF permission control:
  * opens with no password (client can read freely)
  * owner password protects the permission set
  * printing allowed; modification, copying and annotation denied

Usage:
    python tools/docx_to_pdf.py <in.docx> <out.pdf> [--lock]
                                [--owner-pwd atstrading8888]
                                [--title "ATS Service Scope Manual"]
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_OWNER_PASSWORD = "atstrading8888"

# Word COM export is staged in an ASCII-only temp directory: Windows automation
# (Word / Edge headless) is unreliable with non-ASCII output paths.
_PS_TEMPLATE = r'''$ErrorActionPreference = 'Stop'
$src = '__SRC__'
$dst = '__DST__'
$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($src, $false, $true)
    $doc.ExportAsFixedFormat($dst, 17)
    Write-Output 'WORD_EXPORT_OK'
} finally {
    if ($doc -ne $null) { $doc.Close($false) }
    if ($word -ne $null) { $word.Quit() }
}
'''


def find_soffice() -> str | None:
    """Return a usable LibreOffice binary, or None."""
    for name in ("soffice", "soffice.exe", "libreoffice"):
        found = shutil.which(name)
        if found:
            return found
    for candidate in (
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        "/usr/bin/soffice",
        "/usr/local/bin/soffice",
    ):
        if Path(candidate).is_file():
            return candidate
    return None


def convert_via_libreoffice(src: Path, dst: Path, soffice: str) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf",
         "--outdir", str(dst.parent), str(src)],
        capture_output=True, text=True, timeout=240,
        encoding="utf-8", errors="replace",
    )
    produced = dst.parent / (src.stem + ".pdf")
    if not produced.is_file():
        raise RuntimeError(
            f"LibreOffice produced no PDF. rc={proc.returncode} "
            f"stdout={proc.stdout!r} stderr={proc.stderr!r}"
        )
    if produced.resolve() != dst.resolve():
        produced.replace(dst)
    return "libreoffice"


def convert_via_word_com(src: Path, dst: Path) -> str:
    """Convert through Word COM using a generated .ps1 (no Python COM deps)."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ats_docx2pdf_") as tmp:
        stage = Path(tmp)
        staged_src = stage / "input.docx"
        staged_dst = stage / "output.pdf"
        shutil.copy2(src, staged_src)

        script = (_PS_TEMPLATE
                  .replace("__SRC__", str(staged_src))
                  .replace("__DST__", str(staged_dst)))
        ps1 = stage / "convert.ps1"
        # ASCII-only body: paths are inside the ASCII temp dir.
        ps1.write_text(script, encoding="ascii")

        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", str(ps1)],
            capture_output=True, text=True, timeout=300,
            encoding="utf-8", errors="replace",
        )
        if not staged_dst.is_file():
            raise RuntimeError(
                "Word COM produced no PDF. "
                f"rc={proc.returncode} stdout={proc.stdout!r} "
                f"stderr={proc.stderr!r}"
            )
        shutil.copy2(staged_dst, dst)
    return "word-com"


def lock_pdf(path: Path, owner_password: str, title: str) -> dict:
    """Apply owner-password permission control and scrub PDF metadata."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.constants import UserAccessPermissions as UAP

    reader = PdfReader(str(path))
    page_count = len(reader.pages)
    writer = PdfWriter(clone_from=reader)
    writer.add_metadata({
        "/Title": title,
        "/Author": "ATS INTERNATIONAL TRADING",
        "/Subject": "Controlled outbound document",
        "/Creator": "ATS INTERNATIONAL TRADING",
        "/Keywords": "",
    })
    allowed = UAP.PRINT | UAP.PRINT_TO_REPRESENTATION
    writer.encrypt(
        user_password="",
        owner_password=owner_password,
        use_128bit=True,
        permissions_flag=allowed,
        algorithm="AES-128",
    )
    with open(path, "wb") as fh:
        writer.write(fh)
    return {"pages": page_count, "allowed": int(allowed)}


def verify_lock(path: Path, owner_password: str) -> dict:
    """Re-open the PDF and assert the permission flags actually stuck."""
    from pypdf import PdfReader
    from pypdf.constants import UserAccessPermissions as UAP

    reader = PdfReader(str(path))
    if not reader.is_encrypted:
        raise AssertionError("PDF is not encrypted: permission lock missing")
    # Empty user password must open without prompting.
    if reader.decrypt("") == 0:
        raise AssertionError("PDF cannot be opened with an empty user password")
    perms = reader.user_access_permissions
    checks = {
        "print": bool(perms & UAP.PRINT),
        "modify": bool(perms & UAP.MODIFY),
        "extract": bool(perms & UAP.EXTRACT),
        "annotate": bool(perms & UAP.ADD_OR_MODIFY),
    }
    if not checks["print"]:
        raise AssertionError("printing should be allowed")
    if checks["modify"] or checks["extract"] or checks["annotate"]:
        raise AssertionError(f"editing/copying/annotation not locked: {checks}")
    # The owner password must be the one we set.
    owner_reader = PdfReader(str(path))
    if owner_reader.decrypt(owner_password) == 0:
        raise AssertionError("owner password did not unlock the PDF")
    return {"encrypted": True, "opens_without_password": True, **checks}


def convert(src: Path, dst: Path) -> str:
    soffice = find_soffice()
    if soffice:
        return convert_via_libreoffice(src, dst, soffice)
    return convert_via_word_com(src, dst)


def main() -> int:
    ap = argparse.ArgumentParser(description="ATS reusable DOCX -> PDF converter")
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--lock", action="store_true",
                    help="apply owner-password permission control")
    ap.add_argument("--owner-pwd", default=DEFAULT_OWNER_PASSWORD)
    ap.add_argument("--title", default="ATS Service Scope Manual")
    args = ap.parse_args()

    src, dst = args.input.resolve(), args.output.resolve()
    if not src.is_file():
        print(f"[FAIL] input not found: {src}", file=sys.stderr)
        return 2

    engine = convert(src, dst)
    print(f"[OK] converted via {engine}: {dst} ({dst.stat().st_size} bytes)")

    if args.lock:
        info = lock_pdf(dst, args.owner_pwd, args.title)
        print(f"[OK] locked: pages={info['pages']} allowed_bits={info['allowed']}")
        result = verify_lock(dst, args.owner_pwd)
        print(f"[OK] verified: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
