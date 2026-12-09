import re, html
src = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\焊象电葫芦继续优化-20261023 105350\3\Alibaba Manufacturer Directory - Suppliers, Manufacturers, Exporters & Importers.html"
raw = open(src, encoding="utf-8").read()
def sect(start_kw, end_kw, maxlen=4000):
    i = raw.find(start_kw); j = raw.find(end_kw, i+1)
    seg = raw[i:j][:maxlen]
    seg = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', seg)
    seg = re.sub(r'(?s)<img[^>]*>', ' [IMG] ', seg)
    seg = re.sub(r'(?s)</p>|<br\s*/?>', '\n', seg)
    seg = html.unescape(re.sub(r'(?s)<[^>]+>', ' ', seg))
    return [re.sub(r'[ \t]+',' ',l).strip() for l in seg.split('\n') if l.strip()]
print("=== PRODUCT DESCRIPTION ===")
for l in sect('data-section-title="Product Description"','data-section-title="Specification"'): print(l)
print("=== FAQ ===")
for l in sect('data-section-title="FAQ"','您添加的导航将会如下展示', 6000): print(l)
