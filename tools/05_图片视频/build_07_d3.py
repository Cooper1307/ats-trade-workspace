# -*- coding: utf-8 -*-
r"""07 6204RS：用现有图③「三只混装」白底图出 D3 密封/变体对比图（750 宽）。
图③方案已定为「降到详情细节图」，白底可直接用，不需抠图。
"""
import os
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC = os.path.join(BASE, r'07_6204RS轴承_1602005862006\02_素材\主图_现有5张_参考\主图_6204RS轴承_现有03_三只混装_20261105.jpg')
OUT = os.path.join(BASE, r'07_6204RS轴承_1602005862006\03_产出\图位')
os.makedirs(OUT, exist_ok=True)

im = Image.open(SRC).convert('RGB')
w, h = im.size
nh = int(h * 750 / w)
im = im.resize((750, nh), Image.LANCZOS)
p = os.path.join(OUT, 'ATS-S6204RS_详情D3_密封与变体对比_v1_750.jpg')
im.save(p, 'JPEG', quality=92, optimize=True)
print('OK', os.path.basename(p), im.size, os.path.getsize(p) // 1024, 'KB')
