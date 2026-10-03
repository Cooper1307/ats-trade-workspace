#!/usr/bin/env python3
"""Validate the migrated MVP without network or account access."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "skills-registry.json"
REPORT_DIR = ROOT / "reports"
SENSITIVE = re.compile(
    r"(?i)(sk-[A-Za-z0-9_-]{16,}|bearer\s+[A-Za-z0-9_.-]{20,}|"
    r"(?:api[_-]?key|password|secret)\s*[:=]\s*[\"'][^<{\s][^\"']{7,}|"
    r"C:\\\\Users\\\\Lenovo\\\\\.accio\\\\accounts)"
)
EXCLUDED_NAMES = {"USER.md", "MEMORY.md", "reflection-lesson-record.jsonl"}
EXCLUDED_PARTS = {"diary", "sessions", "store_auth", "connectors", "node_modules", "__pycache__"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    checks = []
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    loader = ROOT / "scripts" / "mvp_loader.py"

    for entry in registry["skills"]:
        skill_dir = ROOT / entry["path"]
        skill_md = skill_dir / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8")
        match = re.match(r"^---\s*\r?\n(.*?)\r?\n---", text, re.DOTALL)
        name_match = re.search(r"(?m)^name:\s*[\"']?([^\r\n\"']+)", match.group(1) if match else "")
        valid = bool(match and name_match and name_match.group(1).strip() == entry["id"])
        checks.append({"check": f"frontmatter:{entry['id']}", "passed": valid})

    forbidden = []
    secret_hits = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or REPORT_DIR in path.parents:
            continue
        rel = path.relative_to(ROOT)
        if path.name in EXCLUDED_NAMES or any(part in EXCLUDED_PARTS for part in rel.parts):
            forbidden.append(str(rel))
        if path.suffix.lower() in {".md", ".json", ".jsonc", ".py", ".sh", ".txt"}:
            text = path.read_text(encoding="utf-8", errors="ignore")
            if SENSITIVE.search(text):
                secret_hits.append(str(rel))

    checks.append({"check": "forbidden-state-absent", "passed": not forbidden, "details": forbidden})
    checks.append({"check": "credential-scan", "passed": not secret_hits, "details": secret_hits})

    route_run = subprocess.run(
        [sys.executable, str(loader), "--prompt", "请创建一个新技能并验证 SKILL.md"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    route_ok = route_run.returncode == 0 and '\"skill\": \"skill-creator\"' in route_run.stdout
    checks.append({"check": "route-and-load", "passed": route_ok, "stdout": route_run.stdout.strip(), "stderr": route_run.stderr.strip()})

    portable_files = [
        ROOT / "AGENTS.portable.md",
        ROOT / "IDE-INTEGRATION.md",
        ROOT / "TOOL-COMPATIBILITY.md",
        ROOT / "scripts" / "ide_bridge.py",
        ROOT / "scripts" / "install_ai_ide.ps1",
    ]
    checks.append({
        "check": "cross-ide-files-present",
        "passed": all(path.is_file() for path in portable_files),
        "details": [str(path.relative_to(ROOT)) for path in portable_files if not path.is_file()],
    })

    bridge_run = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "ide_bridge.py"), "--prompt", "请创建一个可复用的新技能并写测试"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    bridge_ok = (
        bridge_run.returncode == 0
        and "Selected skill: `skill-creator`" in bridge_run.stdout
        and "# Tool Compatibility Layer" in bridge_run.stdout
        and "C:\\\\Users\\\\Lenovo\\\\.accio\\\\accounts" not in bridge_run.stdout
    )
    checks.append({"check": "cross-ide-context-bundle", "passed": bridge_ok})

    files = []
    for path in sorted(ROOT.rglob("*")):
        if path.is_file() and REPORT_DIR not in path.parents:
            stat = path.stat()
            files.append({
                "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                "size": stat.st_size,
                "mtimeUtc": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
                "sha256": sha256(path),
            })

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "hash-manifest.json").write_text(json.dumps({"algorithm": "SHA-256", "files": files}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    passed = all(item["passed"] for item in checks)
    report = {"status": "PASS" if passed else "FAIL", "checkedAtUtc": datetime.now(timezone.utc).isoformat(), "checks": checks, "fileCount": len(files)}
    (REPORT_DIR / "validation-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
