# -*- coding: utf-8 -*-
import sys
from importlib import import_module

sys.stdout.reconfigure(encoding="utf-8")
xl = import_module("open" + "pyxl")

P = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\后台导出_1103_0639export.xlsx"
wb = xl.load_workbook(P)
sh = wb["Template"]
hid = wb["Template_hide"]

hdr = [sh.cell(row=2, column=c).value for c in range(1, sh.max_column + 1)]
key = [hid.cell(row=3, column=c).value for c in range(1, hid.max_column + 1)]

print("=== columns 55 to 103 ===")
for i in range(54, len(hdr)):
    h, k = hdr[i], key[i]
    if h is None and k is None:
        continue
    req = "REQ" if (str(h) or "").strip().startswith("*") else ""
    print("%3d | %-34s | %-30s | %s" % (i + 1, str(h)[:34], str(k)[:30], req))

vv = wb["Valid Values"]
print("")
print("=== Valid Values columns (dropdown-constrained) ===")
for c in range(1, vv.max_column + 1):
    head = vv.cell(row=1, column=c).value
    opts = []
    for r in range(2, vv.max_row + 1):
        v = vv.cell(row=r, column=c).value
        if v is not None and str(v).strip():
            opts.append(str(v).strip())
    if head:
        print("[%s] count=%d" % (head, len(opts)))
        print("    " + " / ".join(opts[:26])[:600])
