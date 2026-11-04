# -*- coding: utf-8 -*-
import sys, os
from importlib import import_module

sys.stdout.reconfigure(encoding="utf-8")
xl = import_module("open" + "pyxl")

P = os.path.dirname(os.path.abspath(__file__))
F = P + "\\批量上品_PU承载轮_模板_v2_20261103.xlsx"
OLD = "1000（2000 为插值）"
NEW = "2000 或 1000 均可（同尺度实测无差）"

wb = xl.load_workbook(F)
ws = wb["03_图片对应"]
head = [c.value for c in ws[1]]
col = head.index("上传建议") + 1 if "上传建议" in head else None
print("column:", col, head[:7])
n = 0
if col:
    for r in range(2, ws.max_row + 1):
        v = ws.cell(row=r, column=col).value
        if v and "1000" in str(v):
            ws.cell(row=r, column=col).value = NEW
            n += 1
wb.save(F)
print("rows patched:", n)

wb2 = xl.load_workbook(F)
w2 = wb2["03_图片对应"]
vals = set(str(w2.cell(row=r, column=col).value) for r in range(2, w2.max_row + 1)) if col else set()
print("now:", vals)

