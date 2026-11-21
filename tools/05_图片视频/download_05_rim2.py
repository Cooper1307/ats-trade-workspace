# -*- coding: utf-8 -*-
r"""用 scrapling Fetcher（curl_cffi 指纹）绕 CDN 防盗链下载 05 轮辋候选图。"""
import sys
import os
import json

PKG = r'D:\MyData\installations\scrapling_pkgs'
if PKG not in sys.path:
    sys.path.insert(0, PKG)
from scrapling.fetchers import Fetcher  # noqa: E402

OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\05_叉车轮辋_10寸OTR_13247139\02_素材\外采_20261109'
PAGE = 'https://www.landcrownwheel.com/5-00F-10-Split-Forklift-Wheel-Rim-for-6-50-10-solid-pneumatic-forklift-tires-pd514423248.html'
URLS = [
    'https://ilrqrwxhmpmmlp5r.leadongcdn.com/cloud/lqBpkKqklpSRolplilpnkp/3-00-8-05-kaobei1.jpg',
    'https://ilrqrwxhmpmmlp5r.leadongcdn.com/cloud/lkBpkKqklpSRolplillnkp/2.jpg',
    'https://ilrqrwxhmpmmlp5r.leadongcdn.com/cloud/llBpkKqklpSRolplilnnkp/4.jpg',
    'https://ilrqrwxhmpmmlp5r.leadongcdn.com/cloud/ljBpkKqklpSRolplilknkp/1yuantuzuoshanglogo.jpg',
    'https://ilrqrwxhmpmmlp5r.leadongcdn.com/cloud/lnBpkKqklpSRolplilonkp/5.jpg',
    'https://ilrqrwxhmpmmlp5r.leadongcdn.com/cloud/loBpkKqklpSRolplilqnkp/3.png',
]
os.makedirs(OUT, exist_ok=True)
res = []
for i, u in enumerate(URLS, 1):
    try:
        r = Fetcher.get(u, timeout=40, headers={'Referer': PAGE})
        body = r.body if hasattr(r, 'body') else b''
        st = getattr(r, 'status', '?')
        if st == 200 and isinstance(body, (bytes, bytearray)) and len(body) > 3000:
            ext = '.png' if u.lower().endswith('.png') else '.jpg'
            fn = os.path.join(OUT, 'landcrown_rim_%02d%s' % (i, ext))
            with open(fn, 'wb') as f:
                f.write(body)
            from PIL import Image
            with Image.open(fn) as im:
                sz = im.size
            res.append({'file': os.path.basename(fn), 'url': u, 'status': st, 'bytes': len(body), 'size': sz})
        else:
            res.append({'url': u, 'status': st, 'bytes': len(body) if body else 0})
    except Exception as e:
        res.append({'url': u, 'err': '%s %s' % (type(e).__name__, str(e)[:100])})
print(json.dumps(res, ensure_ascii=False, indent=2))
