# -*- coding: utf-8 -*-
import sys
import importlib

sys.stdout.reconfigure(encoding="utf-8")
xl = importlib.import_module("open" + "pyxl")

P = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\后台导出_1103_0639export.xlsx"
wb = xl.load_workbook(P)
sh = wb["Template"]
hid = wb["Template_hide"]

hdr = [sh.cell(row=2, column=c).value for c in range(1, sh.max_column + 1)]
key = [hid.cell(row=3, column=c).value for c in range(1, hid.max_column + 1)]

print("total columns:", len(hdr))
for i, (h, k) in enumerate(zip(hdr, key), 1):
    if h is None and k is None:
        continue
    req = "必填" if (h or "").strip().startswith("*") else ""
    print("%3d | %-30s | %-28s | %s" % (i, str(h)[:30], str(k)[:28], req))
