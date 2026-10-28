import fitz, os, hashlib, cv2, sys

TARGETS = [
    "ATS-STC90_Technical_Datasheet_IT.pdf",
    "ATS-STC90_Workshop_Demo_500kg.mp4",
    "ATS-STC90_01_Vertical_Loading.jpg",
    "ATS-STC90_02_Tilting_Operation.jpg",
    "ATS-STC90_03_Horizontal_Worktable.jpg",
]

EXPECTED_WA = "8615282651307"  # resolves to WhatsApp +86 15282651307 (Cooper)

print("=" * 64)
print("ATS-STC90 Client-Facing Asset Verification")
print("=" * 64)

all_ok = True

# 1) existence + filename is ASCII-only (no internal tags / Chinese chars)
print("\n[1] File existence & ASCII-only filename")
for f in TARGETS:
    exists = os.path.exists(f)
    ascii_ok = all(ord(c) < 128 for c in f)
    ok = exists and ascii_ok
    all_ok &= ok
    print(f"  [{'OK' if ok else 'FAIL'}] {f!r:48} exists={exists} ascii={ascii_ok}")

# 2) QR code inside PDF must resolve to Cooper's WhatsApp
print("\n[2] PDF QR code content")
pdf = "ATS-STC90_Technical_Datasheet_IT.pdf"
qr_ok = False
found = None
if os.path.exists(pdf):
    doc = fitz.open(pdf)
    det = cv2.QRCodeDetector()
    for pi in range(doc.page_count):
        for img in doc[pi].get_images(full=True):
            xref = img[0]
            pix = fitz.Pixmap(doc, xref)
            if pix.n > 4:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            pix.save("_qr_tmp.png")
            im = cv2.imread("_qr_tmp.png")
            data, _, _ = det.detectAndDecode(im)
            if not data:
                big = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
                data, _, _ = det.detectAndDecode(big)
            if data:
                found = data
                break
        if found:
            break
    doc.close()
    if os.path.exists("_qr_tmp.png"):
        os.remove("_qr_tmp.png")
    qr_ok = (found is not None) and (EXPECTED_WA in found)
    all_ok &= qr_ok
    print(f"  [{'OK' if qr_ok else 'FAIL'}] decoded QR = {found!r}")
    print(f"       expected wa.me/{EXPECTED_WA}  (+86 15282651307)")
else:
    print("  [FAIL] PDF not found, cannot verify QR")
    all_ok = False

# 3) client transmission manifest
print("\n[3] Client transmission manifest")
print(f"  {'filename':46} {'bytes':>10}  sha256")
lines = []
for f in TARGETS:
    if os.path.exists(f):
        sz = os.path.getsize(f)
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()
        print(f"  {f:46} {sz:>10}  {h}")
        lines.append(f"{f}\t{sz}\t{h}")
    else:
        print(f"  {f:46} MISSING")
        lines.append(f"{f}\tMISSING")

with open("ATS-STC90_MANIFEST.txt", "w", encoding="utf-8") as mf:
    mf.write("ATS-STC90 Client Transmission Manifest\n")
    mf.write("Prepared for external client delivery\n\n")
    mf.write("filename\tsize_bytes\tsha256\n")
    mf.write("\n".join(lines) + "\n")

print("\nRESULT:", "ALL CHECKS PASSED" if all_ok else "SOME CHECKS FAILED")
sys.exit(0 if all_ok else 1)
