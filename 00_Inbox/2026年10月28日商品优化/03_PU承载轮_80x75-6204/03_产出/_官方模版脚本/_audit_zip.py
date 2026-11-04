# -*- coding: utf-8 -*-
import sys, os, zipfile, re, hashlib
from importlib import import_module

sys.stdout.reconfigure(encoding="utf-8")

BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox"
OFF = BASE + "\\2026年10月28日商品优化\\99_共用\\模板_阿里ICBU批量发布_1103export_20261103.xlsx"
FILL = BASE + "\\官方模版已填_PU承载轮_20261103.xlsx"
DL = BASE + "\\后台导出_1103_0639export.xlsx"


def md5(p):
    h = hashlib.md5()
    f = open(p, "rb")
    h.update(f.read())
    f.close()
    return h.hexdigest()[:12]


def parts(p):
    z = zipfile.ZipFile(p)
    return z.namelist()


def rd(p, n):
    z = zipfile.ZipFile(p)
    try:
        return z.read(n).decode("utf-8", "ignore")
    except KeyError:
        return ""


print("=== 1. 文件身份 ===")
for tag, p in (("官方基线(99_共用)", OFF), ("后台下载原件", DL), ("我填的版本", FILL)):
    print("%-20s %8d bytes  md5 %s" % (tag, os.path.getsize(p) if False else os.path.getsize(p), md5(p)))

print("")
print("=== 2. ZIP 部件清单差异 ===")
a = set(parts(OFF))
b = set(parts(FILL))
miss = sorted(a - b)
add = sorted(b - a)
print("官方有 / 已填无  ->", len(miss))
for m in miss:
    print("   -", m)
print("已填有 / 官方无  ->", len(add))
for m in add:
    print("   +", m)

print("")
print("=== 3. workbook.xml 工作表与隐藏状态 ===")
for tag, p in (("官方", OFF), ("已填", FILL)):
    wb = rd(p, "xl/workbook.xml")
    sh = re.findall(r"<sheet [^>]*/>", wb)
    print("[%s] sheets=%d" % (tag, len(sh)))
    for s in sh:
        print("   ", s)
    dn = re.findall(r"<definedName[^>]*>[^<]*</definedName>", wb)
    print("[%s] definedNames=%d" % (tag, len(dn)))
    for d in dn[:8]:
        print("    ", d[:150])
    prot = re.search(r"<workbookProtection[^>]*>", wb)
    print("[%s] workbookProtection: %s" % (tag, bool(prot)))

print("")
print("=== 4. 每个 worksheet 的校验/表/格式控件 ===")
KEY = ["<dataValidation ", "<dataValidation>", "x14:dataValidation", "<tableParts", "<table ",
       "conditionalFormatting", "<hyperlink ", "<legacyDrawing", "<oleObject", "<picture ",
       "controls/", "drawing", "calcChain"]
for tag, p in (("官方", OFF), ("已填", FILL)):
    print("--- %s ---" % tag)
    for n in parts(p):
        if re.match(r"xl/worksheets/sheet\d+\.xml$", n):
            x = rd(p, n)
            hits = []
            for k in KEY:
                c = x.count(k)
                if c:
                    hits.append("%s=%d" % (k.strip("<> ").split("/")[-1], c))
            print("  %-28s %7d chars  %s" % (n, len(x), " ".join(hits)))

print("")
print("=== 5. 富数据/图片单元相关部件（决定图片列能否被识别）===")
RICH = ["xl/metadata.xml", "xl/richData/richValueData.xml", "xl/richData/rdrichvalue.xml",
        "xl/richData/rdRichValueTypes.xml", "xl/richData/richValuesRel.xml", "xl/sharedStrings.xml",
        "xl/calcChain.xml", "xl/tables/table1.xml", "xl/persons.xml", "xl/threadedComments/threadedComments1.xml"]
for n in RICH:
    print("  %-46s 官方:%-5s 已填:%s" % (n, str(n in parts(OFF)), str(n in parts(FILL))))

print("")
print("=== 6. sharedStrings 条目数 ===")
for tag, p in (("官方", OFF), ("已填", FILL)):
    s = rd(p, "xl/sharedStrings.xml")
    m = re.search(r'count="(\d+)"[^>]*uniqueCount="(\d+)"', s)
    print("  %-6s len=%d  count/unique=%s" % (tag, len(s), m.groups() if m else "n/a"))
