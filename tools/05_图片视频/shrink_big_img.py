# -*- coding: utf-8 -*-
r"""把审校包内 >1000px 长边或 >900KB 的 PNG/JPG 压到 1000px + optimize。
审校用途 1000px 足够，避免 AI Studio 上下文与上传体积过大。"""
import os
import glob
from PIL import Image

OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\_AIStudio审校包_20261110'
for pkg in glob.glob(os.path.join(OUT, '*_AIStudio审校包_20261110')):
    for p in glob.glob(os.path.join(pkg, '*.png')) + glob.glob(os.path.join(pkg, '*.jpg')):
        with Image.open(p) as im0:
            big = max(im0.size) > 1000
        if not big and os.path.getsize(p) <= 900 * 1024:
            continue
        with Image.open(p) as im:
            im = im.convert('RGB')
            im.thumbnail((1000, 1000), Image.LANCZOS)
            if p.lower().endswith('.jpg'):
                im.save(p, 'JPEG', quality=88, optimize=True)
            else:
                im.save(p, 'PNG', optimize=True)
        print('shrunk %-58s -> %dKB' % (os.path.basename(p)[:58], os.path.getsize(p) // 1024))
print('DONE')
