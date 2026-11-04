# -*- coding: utf-8 -*-
import sys, os, re, zipfile
from importlib import import_module
sys.stdout.reconfigure(encoding="utf-8")
XL = import_module("open" + "pyxl")
B = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox"
OFF = B + "\\2026年10月28日商品优化\\99_共用\\模板_阿里ICBU批量发布_1103export_20261103.xlsx"
FILL = B + "\\官方模版已填_PU承载轮_20261103.xlsx"
OUT = B + "\\官方模版已填_v2_原地改_PU承载轮_20261104.xlsx"

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

zf = zipfile.ZipFile(OFF, "r")
order = zf.namelist()
data = {}
for n in order:
    data[n] = zf.read(n)
zf.close()

bf = XL.load_workbook(FILL, data_only=False)
tf = bf["Template"]
vals = {}
for c in range(1, 104):
    x = tf.cell(row=3, column=c).value
    if x is not None and str(x).strip() != "":
        vals[c] = str(x)

ss = data["xl/sharedStrings.xml"].decode("utf-8")
items = re.findall(r"<si>.*?</si>", ss, re.S)
old_unique = len(items)
print("原件 si 条目:", old_unique)
print("待写入单元格:", len(vals))

add = []
idx = {}
for c in sorted(vals):
    idx[c] = old_unique + len(add)
    t = vals[c]
    keep = "" if (t == t.strip()) else ' xml:space="preserve"'
    add.append("<si><t" + keep + ">" + esc(t) + "</t></si>")

head, tail = ss.split("</sst>")
new_ss = head + "".join(add) + "</sst>"
data["xl/sharedStrings.xml"] = new_ss.encode("utf-8")

def bumpk(s, key, n):
    m = re.search(key + '="(\\d+)"', s)
    old = key + '="' + m.group(1) + '"'
    rep = key + '="' + str(int(m.group(1)) + n) + '"'
    return s.replace(old, rep, 1)

new_ss = data["xl/sharedStrings.xml"].decode("utf-8")
before_c = re.search(r'count="(\d+)"', new_ss).group(1)
before_u = re.search(r'uniqueCount="(\d+)"', new_ss).group(1)
new_ss = bumpk(new_ss, "count", len(add))
new_ss = bumpk(new_ss, "uniqueCount", len(add))
data["xl/sharedStrings.xml"] = new_ss.encode("utf-8")
after_c = re.search(r'count="(\d+)"', new_ss).group(1)
after_u = re.search(r'uniqueCount="(\d+)"', new_ss).group(1)
print("count", before_c, "->", after_c, " uniqueCount", before_u, "->", after_u)

def cname(i):
    s = ""
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s

sh = data["xl/worksheets/sheet1.xml"].decode("utf-8")
cells = []
for c in sorted(vals):
    cells.append('<c r="' + cname(c) + '3" t="s"><v>' + str(idx[c]) + "</v></c>")
row3 = '<row r="3" spans="1:103">' + "".join(cells) + "</row>"
assert sh.count("</sheetData>") == 1, sh.count("</sheetData>")
sh = sh.replace("</sheetData>", row3 + "</sheetData>")
data["xl/worksheets/sheet1.xml"] = sh.encode("utf-8")

zo = zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED)
for n in order:
    zo.writestr(n, data[n])
zo.close()
print("written:", os.path.basename(OUT), os.path.getsize(OUT), "bytes")

zc = zipfile.ZipFile(OUT)
x = zc.read("xl/worksheets/sheet1.xml").decode("utf-8")
print("parts:", len(zc.namelist()), "vs 官方", len(order))
print("inlineStr:", x.count('t="inlineStr"'), " shared t=s:", x.count('t="s"'))
print("row3 in sheet:", bool(re.search(r'<row r="3"', x)), " dataValidation:", x.count("<dataValidation "))
print("has sharedStrings:", "xl/sharedStrings.xml" in zc.namelist())
print("sheets:", len(re.findall(r"<sheet ", zc.read("xl/workbook.xml").decode("utf-8"))))
