import re, html
src = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\焊象电葫芦继续优化-20261023 105350\3\Alibaba Manufacturer Directory - Suppliers, Manufacturers, Exporters & Importers.html"
raw = open(src, encoding="utf-8").read()
i = raw.find('what can you buy from us')
seg = raw[i-200:i+3000]
seg = re.sub(r'(?s)<br\s*/?>', '\n', seg)
seg = html.unescape(re.sub(r'(?s)<[^>]+>', ' ', seg))
seg = re.sub(r'[ \t]+', ' ', seg)
print(seg.replace('\n\n','\n')[:2200])
