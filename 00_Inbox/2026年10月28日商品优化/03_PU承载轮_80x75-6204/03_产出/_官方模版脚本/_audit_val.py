# -*- coding: utf-8 -*-
import sys, os, re
from importlib import import_module
sys.stdout.reconfigure(encoding="utf-8")
XL = import_module("open" + "pyxl")
BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox"
OFF = BASE + "\\2026年10月28日商品优化\\99_共用\\模板_阿里ICBU批量发布_1103export_20261103.xlsx"
FILL = BASE + "\\官方模版已填_PU承载轮_20261103.xlsx"
LINES = []
def say(s):
    LINES.append(str(s))
    print(s)
def book(p):
    return XL.load_workbook(p, data_only=False)
def colname(i):
    s = ""
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s

def rowvals(ws, r, n):
    out = []
    for c in range(1, n + 1):
        v = ws.cell(row=r, column=c).value
        out.append("" if v is None else str(v).strip())
    return out

bo = book(OFF)
bf = book(FILL)
to = bo["Template"]
tf = bf["Template"]
NC = max(to.max_column, tf.max_column)
say("=== A. 表头逐列比对（第2行，%d 列）===" % NC)
ho = rowvals(to, 2, NC)
hf = rowvals(tf, 2, NC)
bad = 0
for i in range(NC):
    if ho[i] != hf[i]:
        bad += 1
        say("  DIFF col%-4d 官方=%r 已填=%r" % (i + 1, ho[i][:40], hf[i][:40]))
say("  表头不一致列数: %d / %d" % (bad, NC))
say("  官方非空表头数: %d   已填非空表头数: %d" % (len([x for x in ho if x]), len([x for x in hf if x])))

say("")
say("=== B. 第1行平台说明全文 ===")
r1 = rowvals(to, 1, NC)
joined = " | ".join([x for x in r1 if x])
say(joined[:1800])

say("")
say("=== C. 全部表头 + 必填标记探测 ===")
REQ = ("*", "＊", "必填", "required", "Required", "REQUIRED")
reqidx = []
for i, h in enumerate(ho):
    if not h:
        continue
    mark = "REQ" if any(k in h for k in REQ) else "   "
    if mark == "REQ":
        reqidx.append(i + 1)
    say("  %-3s %-4s %s" % (colname(i + 1), mark, h[:88]))
say("  表头自带必填标记列数: %d" % len(reqidx))

io = open(os.path.join(os.path.dirname(BASE), "_audit_head.txt"), "w", encoding="utf-8")
io.write("\n".join(LINES))
io.close()
