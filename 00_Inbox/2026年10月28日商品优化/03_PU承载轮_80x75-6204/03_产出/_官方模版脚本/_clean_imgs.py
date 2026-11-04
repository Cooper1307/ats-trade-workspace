# -*- coding: utf-8 -*-
import sys
from importlib import import_module

sys.stdout.reconfigure(encoding="utf-8")
xl = import_module("open" + "pyxl")

DST = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\官方模版已填_PU承载轮_20261103.xlsx"
wb = xl.load_workbook(DST)
t = wb["Template"]
hdr = [t.cell(row=2, column=c).value for c in range(1, t.max_column + 1)]

cleared = []
for i, h in enumerate(hdr, 1):
    v = t.cell(row=3, column=i).value
    if v is not None and str(v).startswith("MEDIA_NAME:"):
        t.cell(row=3, column=i).value = None
        cleared.append(str(h))
wb.save(DST)

wb2 = xl.load_workbook(DST)
t2 = wb2["Template"]
h2 = [t2.cell(row=2, column=c).value for c in range(1, t2.max_column + 1)]
req = [i for i, h in enumerate(h2) if h and str(h).strip().startswith("*")]
got = [str(h2[i]).replace("*", "").strip() for i in req
       if t2.cell(row=3, column=i + 1).value not in (None, "")]
miss = [str(h2[i]).replace("*", "").strip() for i in req
        if t2.cell(row=3, column=i + 1).value in (None, "")]

print("cleared placeholders:", len(cleared))
print("REQUIRED:", len(req), "| genuinely filled:", len(got), "| still empty:", len(miss))
print("")
print("filled:", " / ".join(got))
print("")
print("empty :", " / ".join(miss))
