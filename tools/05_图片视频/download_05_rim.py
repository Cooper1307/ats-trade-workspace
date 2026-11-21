# -*- coding: utf-8 -*-
r"""下载 05 叉车轮辋候选产品图（LandCrown 5.00F-10），供目检与去标。"""
import os
import json
import requests

OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\05_叉车轮辋_10寸OTR_13247139\02_素材\外采_20261109'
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
        r = requests.get(u, timeout=30, headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.landcrownwheel.com/'})
        if r.status_code == 200 and len(r.content) > 3000:
            ext = '.png' if u.lower().endswith('.png') else '.jpg'
            fn = os.path.join(OUT, 'landcrown_rim_%02d%s' % (i, ext))
            with open(fn, 'wb') as f:
                f.write(r.content)
            from PIL import Image
            with Image.open(fn) as im:
                sz = im.size
            res.append({'file': os.path.basename(fn), 'url': u, 'bytes': len(r.content), 'size': sz})
        else:
            res.append({'url': u, 'status': r.status_code, 'bytes': len(r.content)})
    except Exception as e:
        res.append({'url': u, 'err': '%s %s' % (type(e).__name__, str(e)[:80])})
print(json.dumps(res, ensure_ascii=False, indent=2))
