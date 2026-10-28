# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import re

html_path = r"00_Inbox\焊象电葫芦继续优化-20261023 105350\Alibaba Manufacturer Directory - Suppliers, Manufacturers, Exporters & Importers.html"

with open(html_path, "r", encoding="utf-8") as f:
    soup = BeautifulSoup(f, "html.parser")

for label in soup.find_all(["label", "span", "div"]):
    text = label.get_text(strip=True)
    if any(k in text for k in ["商品编码", "产品编码", "型号", "编码", "货号", "SKU"]):
        if len(text) < 40:
            print("Found label:", text, "class:", label.get("class"))
            parent = label.find_parent("div", class_=re.compile("form-group|next-form-item|field|row"))
            if parent:
                inputs = parent.find_all(["input", "textarea", "select"])
                for inp in inputs:
                    print("   -> Input:", inp.get("name"), inp.get("id"), inp.get("value"), inp.get("placeholder"))
