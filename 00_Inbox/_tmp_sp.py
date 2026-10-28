import re, html
src = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\焊象电葫芦继续优化-20261023 105350\3\Alibaba Manufacturer Directory - Suppliers, Manufacturers, Exporters & Importers.html"
raw = open(src, encoding="utf-8").read()
i = raw.find('data-section-title="Selling Point"')
j = raw.find('data-section-title="Company Introduction"')
seg = raw[i:j]
seg = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', seg)
seg = re.sub(r'(?s)<img[^>]*>', ' [IMG] ', seg)
seg = re.sub(r'(?s)</p>|</div>|<br\s*/?>', '\n', seg)
seg = html.unescape(re.sub(r'(?s)<[^>]+>', ' ', seg))
lines = [re.sub(r'[ \t]+',' ',l).strip() for l in seg.split('\n')]
for l in lines:
    if l: print(l)
