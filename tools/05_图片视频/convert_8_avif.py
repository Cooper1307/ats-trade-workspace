# -*- coding: utf-8 -*-
"""avif -> png 本地转码（零积分），供识图。"""
import os
from PIL import Image

SRC = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106\8\02_素材\实拍_20261110'
for f in sorted(os.listdir(SRC)):
    if not f.lower().endswith('.avif'):
        continue
    p = os.path.join(SRC, f)
    out = os.path.join(SRC, os.path.splitext(f)[0] + '_conv.png')
    try:
        with Image.open(p) as im:
            im.convert('RGB').save(out, 'PNG', optimize=True)
            print('OK %-52s %s -> %dKB' % (f, im.size, os.path.getsize(out) // 1024))
    except Exception as e:
        print('FAIL', f, type(e).__name__, str(e)[:80])
print('DONE')
