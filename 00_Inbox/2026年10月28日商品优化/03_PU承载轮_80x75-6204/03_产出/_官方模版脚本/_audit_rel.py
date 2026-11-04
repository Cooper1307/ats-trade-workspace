# -*- coding: utf-8 -*-
import sys, zipfile, re
sys.stdout.reconfigure(encoding="utf-8")
BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox"
OFF = BASE + "\\2026年10月28日商品优化\\99_共用\\模板_阿里ICBU批量发布_1103export_20261103.xlsx"
FILL = BASE + "\\官方模版已填_PU承载轮_20261103.xlsx"
def rd(p, n):
    z = zipfile.ZipFile(p)
    try:
        return z.read(n).decode("utf-8", "ignore")
    except KeyError:
        return "<<MISSING PART>>"
for tag, p in (("官方", OFF), ("已填", FILL)):
    print("=== %s ===" % tag)
    z = zipfile.ZipFile(p)
    names = set(z.namelist())
    s1 = rd(p, "xl/worksheets/sheet1.xml")
    for m in re.findall(r"<drawing [^>]*/>", s1):
        print("  sheet1 drawing elem:", m)
    for m in re.findall(r"<legacyDrawing [^>]*/>", s1):
        print("  sheet1 legacyDrawing :", m)
    rels = rd(p, "xl/worksheets/_rels/sheet1.xml.rels")
    for rid, typ, tgt in re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"[^>]*Type="([^"]+)"', rels):
        base2 = "xl/"
        norm = tgt.replace("../", "xl/")
        print("  rel %-5s -> %-38s exists=%s" % (rid, tgt, str(norm in names)))
    print("  sheet1 legacyDrawing count:", s1.count("legacyDrawing"), " drawing count:", s1.count("<drawing"))
    print("  dimension:", re.findall(r"<dimension ref=\"([^\"]+)\"", s1))
    if tag == "官方":
        d1 = rd(p, "xl/drawings/drawing1.xml")
        print("  drawing1.xml len:", len(d1))
        print("   anchors:", d1.count("<xdr:twoCellAnchor"), d1.count("<xdr:oneCellAnchor"),
              " pics:", d1.count("xdr:pic"), " shapes:", d1.count("spPr"), " texts:", d1.count("a:t>"))
        txt = re.findall(r"<a:t>([^<]{0,80})</a:t>", d1)
        print("   drawing1 texts:", " | ".join(txt[:12])[:400])
    ct = rd(p, "[Content_Types].xml")
    print("  CT overrides:", len(re.findall(r"<Override ", ct)), " defaults:", len(re.findall(r"<Default ", ct)))
    print("")
