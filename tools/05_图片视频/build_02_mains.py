# -*- coding: utf-8 -*-
r"""02 滑板车胎：外采白底图（New Image Parts）→ 1000² 主图 + D3 刻字特写。
选无文字单主体：01(45°)、04(正面)、06(45°另一侧)；05 刻字特写 → D3。
均为白底，无需去标/抠图，仅居中缩放。
"""
import os
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC = os.path.join(BASE, r'02_滑板车胎_9.5-250\02_素材\外采_20261109')
OUT = os.path.join(BASE, r'02_滑板车胎_9.5-250\03_产出\图位')
os.makedirs(OUT, exist_ok=True)
WHITE = (255, 255, 255)

JOBS = [
    ('newimage_tire_01_conv.png', 'ATS-SCT95_主图01_白底45度_v1_1000.png', 'M1 45°'),
    ('newimage_tire_04_conv.png', 'ATS-SCT95_主图02_白底正面_v1_1000.png', 'M2 正面'),
    ('newimage_tire_06_conv.png', 'ATS-SCT95_主图03_白底45度反侧_v1_1000.png', 'M3 45°反侧'),
    ('newimage_tire_05_conv.png', 'ATS-SCT95_详情D3_刻字特写_v1_750.jpg', 'D3 刻字'),
]


def square_1000(im):
    bw = im.convert('L').point(lambda v: 255 if v < 245 else 0)
    bbox = bw.getbbox()
    w, h = im.size
    if bbox:
        bwid, bhei = bbox[2] - bbox[0], bbox[3] - bbox[1]
        side = int(max(bwid, bhei) * 1.10)
        cx, cy = (bbox[0] + bbox[2]) // 2, (bbox[1] + bbox[3]) // 2
        left, top = cx - side // 2, cy - side // 2
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, (-left, -top))
    else:
        side = max(w, h)
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, ((side - w) // 2, (side - h) // 2))
    return canvas.resize((1000, 1000), Image.LANCZOS)


for src, out, tag in JOBS:
    im = Image.open(os.path.join(SRC, src)).convert('RGB')
    if out.endswith('.jpg'):
        # D3 详情 750 宽
        w, h = im.size
        nh = int(h * 750 / w)
        im = im.resize((750, nh), Image.LANCZOS)
        p = os.path.join(OUT, out)
        im.save(p, 'JPEG', quality=92, optimize=True)
    else:
        final = square_1000(im)
        p = os.path.join(OUT, out)
        final.save(p, 'PNG', optimize=True)
    print('OK', tag, out, os.path.getsize(p) // 1024, 'KB')
print('DONE')
