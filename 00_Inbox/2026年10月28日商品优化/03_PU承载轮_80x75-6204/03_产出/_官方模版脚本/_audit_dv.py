# -*- coding: utf-8 -*-
import sys, os, re, zipfile
from importlib import import_module
sys.stdout.reconfigure(encoding="utf-8") if False else sys.stdout.reconfigure(encoding="utf-8")
XL = import_module("open" + "pyxl")
BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox"
OFF = BASE + "\\2026年10月28日商品优化\\99_共用\\模板_阿里ICBU批量发布_1103export_20261103.xlsx"
FILL = BASE + "\\官方模版已填_PU承载轮_20261103.xlsx"

print("=== G. 官方批注全文（图片列怎么填的权威说明）===")
z = zipfile.ZipFile(OFF)
raw = z.read("xl/comments1.xml").decode("utf-8", "ignore")
blocks = re.findall(r"<comment [^>]*ref=\"([A-Z]+\d+)\"[^>]*>(.*?)</comment>", raw, re.S)
print("批注单元格数:", len(blocks))
for ref, body in blocks:
    txt = re.sub(r"<[^>]+>", "", body)
    txt = txt.replace("&#10;", " / ").replace("\n", " / ")
    txt = re.sub(r"\s+", " ", txt).strip()
    if txt:
        print("  [%-6s] %s" % (ref, txt[:520]))

print("")
print("=== H. 下拉列合法值 + 我填的值是否合法 ===")
bo = XL.load_workbook(OFF, data_only=False)
bf = XL.load_workbook(FILL, data_only=False)
hid = bo["Template_hide"]
tf = bf["Template"]
to = bo["Template"]
hdr = {}
for c in range(1, to.max_column + 1):
    x = to.cell(row=2, column=c).value
    hdr[c] = "" if x is None else str(x).strip()
COLS = [45, 47, 50, 76, 77, 82, 96, 97]
for c in COLS:
    L = XL.utils.get_column_letter(c) if hasattr(XL, "utils") else chr(64 + c)
    pool = []
    for r in range(6, hid.max_row + 1):
        x = hid.cell(row=r, column=c).value
        if x is not None and str(x).strip() != "":
            pool.append(str(x).strip())
    mine = tf.cell(row=3, column=c).value
    mine = "" if mine is None else str(mine).strip()
    ok = "空" if mine == "" else ("合法" if mine in pool else "不合法")
    print("  %-3s %-14s 我填=%-22s %-6s 合法值共%d个: %s" % (L, hdr[c].replace("*", "").strip()[:14], mine[:22] if mine else "--", ok, len(pool), " / ".join(pool[:9])[:150]))
