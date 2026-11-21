# -*- coding: utf-8 -*-
r"""下载 02 滑板车胎（9.5x2.50）候选产品图（New Image Parts / sc04.alicdn）。"""
import sys
import os
import json

PKG = r'D:\MyData\installations\scrapling_pkgs'
if PKG not in sys.path:
    sys.path.insert(0, PKG)
from scrapling.fetchers import Fetcher  # noqa: E402

OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\02_滑板车胎_9.5-250\02_素材\外采_20261109'
PAGE = 'http://www.newimageparts.com/product-new-image-escooter-95-inch-95x250-tubeless-tire-vacuum-tyre-with-valve-for-niu-kqi3-electric-scooter-tires'
URLS = [
    'https://sc04.alicdn.com/kf/Hd27767be2108422cbadf8ffb9923d607b.jpg',
    'https://sc04.alicdn.com/kf/Hcab13ec529f54a3cbe561ddf3ab152a11.jpg',
    'https://sc04.alicdn.com/kf/H2140a73a7c0247628000e5de19d1d317t.jpg',
    'https://sc04.alicdn.com/kf/H9fd07394ae564fe187e1129e636f5310D.jpg',
    'https://sc04.alicdn.com/kf/H1f66dd892ed34db4aacb32f540c4222cz.jpg',
    'https://sc04.alicdn.com/kf/H3fa6610071424a52a9ffc09f4b315b7af.jpg',
]
os.makedirs(OUT, exist_ok=True)
res = []
for i, u in enumerate(URLS, 1):
    try:
        r = Fetcher.get(u, timeout=40, headers={'Referer': PAGE})
        body = r.body if hasattr(r, 'body') else b''
        st = getattr(r, 'status', '?')
        if st == 200 and isinstance(body, (bytes, bytearray)) and len(body) > 3000:
            fn = os.path.join(OUT, 'newimage_tire_%02d.jpg' % i)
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
