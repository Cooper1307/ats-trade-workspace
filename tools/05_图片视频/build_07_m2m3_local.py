# -*- coding: utf-8 -*-
r"""07 补 M2/M3 变体主图：全部本地 Pillow，零 AI 生图 / 零云端图像服务。
图② S6204Z 金属防尘盖、图④ 6204RS 红封，均为白底单主体 800²。
作「同系列可选密封形式」变体位，型号差异在商品页与台账明确标注，不冒充主推 S6204RS。
"""
import os
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC = os.path.join(BASE, r'07_6204RS轴承_1602005862006\02_素材\主图_现有5张_参考')
OUT = os.path.join(BASE, r'07_6204RS轴承_1602005862006\03_产出\图位')
os.makedirs(OUT, exist_ok=True)
WHITE = (255, 255, 255)


def square_1000(im):
    bw = im.convert('L').point(lambda v: 255 if v < 245 else 0)
    bbox = bw.getbbox()
    w, h = im.size
    if bbox:
        side = int(max(bbox[2] - bbox[0], bbox[3] - bbox[1]) * 1.14)
        cx, cy = (bbox[0] + bbox[2]) // 2, (bbox[1] + bbox[3]) // 2
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, (-(cx - side // 2), -(cy - side // 2)))
    else:
        side = max(w, h)
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, ((side - w) // 2, (side - h) // 2))
    return canvas.resize((1000, 1000), Image.LANCZOS)


JOBS = [
    ('主图_6204RS轴承_现有02_S6204Z金属防尘盖_20261105.jpg',
     'ATS-S6204RS_主图02_白底45度_S6204Z金属盖变体_v1_1000.png'),
    ('主图_6204RS轴承_现有04_红封6204RS_20261105.jpg',
     'ATS-S6204RS_主图03_白底45度_6204RS红封变体_v1_1000.png'),
]
for src, out in JOBS:
    p = os.path.join(SRC, src)
    if not os.path.exists(p):
        print('MISS', src)
        continue
    im = Image.open(p).convert('RGB')
    final = square_1000(im)
    fp = os.path.join(OUT, out)
    final.save(fp, 'PNG', optimize=True)
    print('OK', out, final.size, os.path.getsize(fp) // 1024, 'KB')
print('DONE — 本地生成，零 AI 生图')
