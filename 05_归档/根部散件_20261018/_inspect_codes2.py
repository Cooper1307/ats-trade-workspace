# -*- coding: utf-8 -*-
import re

html_path = r"00_Inbox\焊象电葫芦继续优化-20261023 105350\Alibaba Manufacturer Directory - Suppliers, Manufacturers, Exporters & Importers.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

# search for "商品编码"
matches = [m.start() for m in re.finditer(r"商品编码", content)]
print(f"Total matches for '商品编码': {len(matches)}")
for idx in matches:
    start = max(0, idx - 200)
    end = min(len(content), idx + 200)
    print("--- SNIPPET ---")
    print(content[start:end])
