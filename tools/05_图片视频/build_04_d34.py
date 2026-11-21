# -*- coding: utf-8 -*-
r"""04 剪叉升降台：用剩余 2 张外采白底局部图出 D3 细节 / D4 台面结构（750 宽）。
IL500X_2 = 液压缸+剪叉+脚轮局部；IL500X_4 = 台面底+剪叉结构。均白底、无 SAXLIFT 标。
"""
import os
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC = os.path.join(BASE, r'04_塞尔多瓦客户询盘\02_素材\外采_20261107')
OUT = os.path.join(BASE, r'04_塞尔多瓦客户询盘\03_产出\图位')
os.makedirs(OUT, exist_ok=True)

JOBS = [
    ('IL500X_2.jpg', 'ATS-SLT500_详情D3_细节_液压剪叉脚轮_v1_750.jpg', 'D3'),
    ('IL500X_4.jpg', 'ATS-SLT500_详情D4_台面与剪叉结构_v1_750.jpg', 'D4'),
]
for src, out, tag in JOBS:
    im = Image.open(os.path.join(SRC, src)).convert('RGB')
    w, h = im.size
    nh = int(h * 750 / w)
    im = im.resize((750, nh), Image.LANCZOS)
    p = os.path.join(OUT, out)
    im.save(p, 'JPEG', quality=92, optimize=True)
    print('OK', tag, out, im.size, os.path.getsize(p) // 1024, 'KB')
print('DONE')
