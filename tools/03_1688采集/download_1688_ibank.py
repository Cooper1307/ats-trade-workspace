# -*- coding: utf-8 -*-
r"""下载 10 号商品页里的 ibank 产品主图（离线 HTML 解析出的直链），供实物核验。
已剔除装饰图/图标；只下 cbu01.alicdn.com/img/ibank/*.jpg 产品图。
"""
import os
import re
import json
import requests

HTML = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\10_pepsen供应商商品_1092282096319\02_素材\外采_20261109\_offer_page.html'
OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\10_pepsen供应商商品_1092282096319\02_素材\外采_20261109'
with open(HTML, 'r', encoding='utf-8') as f:
    body = f.read()

urls = re.findall(r'https?://cbu01\.alicdn\.com/img/ibank/[^\s"\'<>\\)]+?\.jpg', body, re.I)
urls = list(dict.fromkeys(urls))
print('ibank 产品图', len(urls), '张')
os.makedirs(OUT, exist_ok=True)
out = []
for i, u in enumerate(urls[:12], 1):
    try:
        r = requests.get(u, timeout=30, headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://detail.1688.com/'})
        if r.status_code == 200 and len(r.content) > 3000:
            fn = os.path.join(OUT, 'ibank_product_%02d.jpg' % i)
            with open(fn, 'wb') as f:
                f.write(r.content)
            from PIL import Image
            with Image.open(fn) as im:
                sz = im.size
            out.append({'file': os.path.basename(fn), 'url': u, 'bytes': len(r.content), 'size': sz})
        else:
            out.append({'url': u, 'status': r.status_code, 'bytes': len(r.content)})
    except Exception as e:
        out.append({'url': u, 'err': '%s %s' % (type(e).__name__, str(e)[:80])})
print(json.dumps(out, ensure_ascii=False, indent=2))
