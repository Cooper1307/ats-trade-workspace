# -*- coding: utf-8 -*-
import io, sys, fitz
from pathlib import Path

ROOT = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
DOCS = ROOT / "11_单据"
OUT = ROOT / "11_单据" / "_qc" / "ds_text_dump.txt"

buf = io.StringIO()
for name in ["ATS_Formal_Quote_Drive_Wheel_DS.pdf", "ATS_PI_20261019_DS01.pdf"]:
    sub = "01_报价单" if name.startswith("ATS_Formal_Quote") else "02_形式发票PI"
    d = fitz.open(str(DOCS / "DS_CarWash" / sub / name))
    buf.write("=" * 90 + "\n")
    buf.write("FILE: %s   pages=%d  size=%dpt x %dpt\n" % (name, d.page_count, d[0].rect.width, d[0].rect.height))
    for pno in range(d.page_count):
        p = d[pno]
        blocks = p.get_text("blocks")
        bottom = max((b[3] for b in blocks), default=0)
        buf.write("-- page %d  content bottom %.1fpt / %.1fpt (%.0f%% fill)\n" % (
            pno, bottom, p.rect.height, bottom / p.rect.height * 100))
        buf.write(p.get_text())
        buf.write("\n")
    d.close()

OUT.write_text(buf.getvalue(), encoding="utf-8")
print("dumped", OUT, len(buf.getvalue()))