# -*- coding: utf-8 -*-
r"""2 号外采：Geolift SLP15 1.5T 剪叉升降搬运车白底图下载。
1 号充电器暂未找到无标白底同款，脚本不臆造、只登记。
"""
import sys
import os
import json
import requests

PKG = r'D:\MyData\installations\scrapling_pkgs'
if PKG not in sys.path:
    sys.path.insert(0, PKG)
from scrapling.fetchers import Fetcher  # noqa: E402

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'
OUT = os.path.join(BASE, '2', '02_素材', '外采_20261109')
os.makedirs(OUT, exist_ok=True)

URL = 'https://www.averteconline.com.my/wp-content/uploads/2020/05/Scissor-Lift-Pallet-Truck-SLP15.jpg'
PAGE = 'https://www.averteconline.com.my/?p=459/'

res = []
for fetcher_name, fn in [('requests', None), ('scrapling', None)]:
    try:
        if fetcher_name == 'requests':
            r = requests.get(URL, timeout=35, headers={'User-Agent': 'Mozilla/5.0', 'Referer': PAGE})
            body, st = r.content, r.status_code
        else:
            r = Fetcher.get(URL, timeout=35, headers={'Referer': PAGE})
            body, st = r.body, getattr(r, 'status', '?')
        if st == 200 and isinstance(body, (bytes, bytearray)) and len(body) > 3000:
            p = os.path.join(OUT, 'Geolift_SLP15_15T_scissor_pallet_truck.jpg')
            with open(p, 'wb') as f:
                f.write(body)
            from PIL import Image
            with Image.open(p) as im:
                sz = im.size
            res.append({'method': fetcher_name, 'status': st, 'bytes': len(body), 'size': sz, 'file': p})
            break
        else:
            res.append({'method': fetcher_name, 'status': st, 'bytes': len(body) if body else 0})
    except Exception as e:
        res.append({'method': fetcher_name, 'err': '%s %s' % (type(e).__name__, str(e)[:100])})
print(json.dumps(res, ensure_ascii=False, indent=2))
