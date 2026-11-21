# -*- coding: utf-8 -*-
"""下载公开产品图并生成拼板 + 来源清单（供实看筛选）。"""
import os
import sys
import requests
from PIL import Image, ImageDraw

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\06_pepsen供应商商品_1062634423847\02_素材\外采_20261107'
URLS = [
    'https://www.astraroll.com/d/file/p/da72f541c35b703709318152bdc3842b.jpg',
    'https://www.astraroll.com/d/file/p/f71adc36382b5e39c962a37f9daba1d1.jpg',
    'https://www.astraroll.com/d/file/p/6f5d40cc6c51ffbe44fd2030dbc8998f.jpg',
    'https://www.astraroll.com/d/file/p/8a3e6a05f42f2cdcb77086e97278aa46.jpg',
    'https://www.astraroll.com/d/file/p/c3a9a284d5eb9bf17ef16deb32b62569.jpg',
    'https://www.astraroll.com/d/file/p/553936b416daceff43dd30ddc757783e.jpg',
    'https://www.astraroll.com/d/file/p/cb7c79379bf01d265bf52534afda2a05.jpg',
    'https://www.astraroll.com/d/file/p/8854fa9b0315a6c08ddee9356b948874.jpg',
    'https://www.astraroll.com/d/file/p/65b64109c9b28d285000b7d2f4e4d159.jpg',
    'https://www.astraroll.com/d/file/p/1823a2db85d432be5146fb02b932e9c9.jpg',
]

os.makedirs(OUT, exist_ok=True)
good = []
for i, u in enumerate(URLS, 1):
    try:
        r = requests.get(u, timeout=20, headers=UA)
        if r.status_code == 200 and len(r.content) > 3000:
            p = os.path.join(OUT, 'AstraRoll_PU_%02d.jpg' % i)
            open(p, 'wb').write(r.content)
            im = Image.open(p)
            print('%02d OK %s %s %dKB' % (i, im.size, im.mode, len(r.content) // 1024))
            good.append((i, p, im.size))
        else:
            print('%02d FAIL %s %d' % (i, r.status_code, len(r.content)))
    except Exception as e:
        print('%02d ERR %s' % (i, str(e)[:80]))

cols = 4
rows = (len(good) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 320, rows * 300), 'white')
d = ImageDraw.Draw(sheet)
for k, (i, p, size) in enumerate(good):
    im = Image.open(p).convert('RGB')
    im.thumbnail((300, 260))
    x = (k % cols) * 320 + 10
    y = (k // cols) * 300 + 10
    sheet.paste(im, (x, y))
    d.text((x, y + 264), '%02d  %s' % (i, size), fill='black')
sp = os.path.join(OUT, '_sheet.jpg')
sheet.save(sp, quality=88)
print('sheet ->', sp)
