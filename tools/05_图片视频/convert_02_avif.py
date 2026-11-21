# -*- coding: utf-8 -*-
r"""把 02 外采的 AVIF（伪装 .jpg）转成 PNG 供目检与处理。"""
import os
import glob
from PIL import Image

OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\02_滑板车胎_9.5-250\02_素材\外采_20261109'
res = []
for p in sorted(glob.glob(os.path.join(OUT, 'newimage_tire_*.jpg'))):
    try:
        with Image.open(p) as im:
            fmt = im.format
            im = im.convert('RGB')
            np_ = p[:-4] + '_conv.png'
            im.save(np_, 'PNG', optimize=True)
            res.append((os.path.basename(p), fmt, im.size, os.path.getsize(np_) // 1024))
    except Exception as e:
        res.append((os.path.basename(p), 'ERR', str(e)[:80]))
for r in res:
    print(r)
