# -*- coding: utf-8 -*-
import sys
from importlib import import_module
sys.stdout.reconfigure(encoding="utf-8")
XL = import_module("open" + "pyxl")
BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox"
OFF = BASE + "\\2026年10月28日商品优化\\99_共用\\模板_阿里ICBU批量发布_1103export_20261103.xlsx"
def colname(i):
    s = ""
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s
bo = XL.load_workbook(OFF, data_only=False)
to = bo["Template"]
print("官方导出 Template 尺寸: %d 行 x %d 列" % (to.max_row, to.max_column))
print("")
print("=== I. 官方导出文件里所有数据行（第3行起）非空单元格 ===")
for r in range(3, to.max_row + 1):
    hits = []
    for c in range(1, to.max_column + 1):
        x = to.cell(row=r, column=c).value
        if x is not None and str(x).strip() != "":
            hits.append((c, str(x).strip()))
    if not hits:
        continue
    print("--- 第 %d 行  非空 %d 个 ---" % (r, len(hits)))
    for c, val in hits:
        hv = to.cell(row=2, column=c).value
        hv = "" if hv is None else str(hv).strip()
        print("   %-4s %-26s %s" % (colname(c), hv.replace("*", "").strip()[:26], val[:120]))
print("")
print("=== J. Valid Values 表前 6 行 ===")
vv = bo["Valid Values"]
for r in range(1, 7):
    row = []
    for c in range(1, min(vv.max_column, 12) + 1):
        x = vv.cell(row=r, column=c).value
        if x is not None:
            row.append("%s=%s" % (colname(c), str(x)[:26]))
    print("  r%-3d %s" % (r, " | ".join(row)[:260]))
