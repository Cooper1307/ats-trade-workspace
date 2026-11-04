# -*- coding: utf-8 -*-
import sys, os, re, zipfile
from importlib import import_module
sys.stdout.reconfigure(encoding="utf-8")
XL = import_module("open" + "pyxl")
BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox"
OFF = BASE + "\\2026年10月28日商品优化\\99_共用\\模板_阿里ICBU批量发布_1103export_20261103.xlsx"
FILL = BASE + "\\官方模版已填_PU承载轮_20261103.xlsx"
def colname(i):
    s = ""
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s
def v(x):
    return "" if x is None else str(x).strip()

bo = XL.load_workbook(OFF, data_only=False)
bf = XL.load_workbook(FILL, data_only=False)
to = bo["Template"]
tf = bf["Template"]
NC = to.max_column
hdr = [v(to.cell(row=2, column=c).value) for c in range(1, NC + 1)]
req = [(i + 1, hdr[i]) for i in range(NC) if hdr[i].lstrip().startswith("*")]
print("=== D. 必填项（表头带 *）填写状态，共 %d 项 ===" % len(req))
done = 0
for c, h in req:
    val = v(tf.cell(row=3, column=c).value)
    if val:
        done += 1
    print("  %-4s %-3s %-34s %s" % (colname(c), "OK" if val else "空", h.replace("*", "").strip()[:34], val[:46] if val else "-- 空 --"))
print("  必填已填 %d / %d   缺 %d" % (done, len(req), len(req) - done))

print("")
print("=== E. 已填的全部非空单元格（第3行）===")
for c in range(1, NC + 1):
    val = v(tf.cell(row=3, column=c).value)
    if val:
        print("  %-4s %-30s = %s" % (colname(c), hdr[c - 1].replace("*", "").strip()[:30], val[:60]))

print("")
print("=== F. 下拉校验：列 -> 合法值来源 ===")
for dv in tf.data_validations.dataValidation:
    print("  sqref=%-22s type=%-12s f1=%s" % (str(dv.sqref), dv.type, str(dv.formula1)[:70]))
