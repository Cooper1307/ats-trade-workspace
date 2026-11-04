# -*- coding: utf-8 -*-
import sys
from importlib import import_module

sys.stdout.reconfigure(encoding="utf-8")
xl = import_module("open" + "pyxl")

DST = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\官方模版已填_PU承载轮_20261103.xlsx"
wb = xl.load_workbook(DST)
t = wb["Template"]
print("max_row:", t.max_row)
cols = list(range(1, t.max_column + 1))
hdr = [t.cell(row=2, column=c).value for c in cols]
for i, h in enumerate(hdr, 1):
    if h is None:
        continue
    name = str(h).replace("*", "").strip()
    if i <= 20 or "图片" in name or "详情" in name:
        v = t.cell(row=3, column=i).value
        print("%3d %-24s -> %s" % (i, name[:24], repr(v)[:64]))
