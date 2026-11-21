# -*- coding: utf-8 -*-
"""只读+落盘：解压 drive-download zip 到实拍素材目录，逐张登记尺寸。"""
import os
import zipfile
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'
ZIP = os.path.join(BASE, 'drive-download-20261110T085213Z-1-001.zip')
OUT = os.path.join(BASE, '8', '02_素材', '实拍_20261110')

print('zip exists:', os.path.isfile(ZIP), '| out exists:', os.path.isdir(OUT))
if not os.path.isdir(OUT):
    os.makedirs(OUT, exist_ok=True)

if not os.listdir(OUT):
    with zipfile.ZipFile(ZIP) as z:
        z.extractall(OUT)
    print('extracted.')

for root, dirs, files in os.walk(OUT):
    for f in sorted(files):
        fp = os.path.join(root, f)
        rel = os.path.relpath(fp, OUT)
        try:
            with Image.open(fp) as im:
                dim = '%sx%s' % im.size
        except Exception:
            dim = 'non-image'
        print('  %-50s %-12s %7dKB' % (rel[:50], dim, os.path.getsize(fp) // 1024))
print('DONE')
