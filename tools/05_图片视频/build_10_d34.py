# -*- coding: utf-8 -*-
r"""10 洗涤龙 PU 轮：用供方成组实拍出 D3 细节 / D4 应用场景（750 宽，T4 外采）。
ibank_03（6 只青绿轮成组）→ D3 细节；ibank_04（黄绿轮特写）→ D4 多规格/颜色。
均为真实产品实拍，含车间背景，属详情位可接受；不动产品结构。
"""
import os
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC = os.path.join(BASE, r'10_pepsen供应商商品_1092282096319\02_素材\外采_20261109')
OUT = os.path.join(BASE, r'10_pepsen供应商商品_1092282096319\03_产出\图位')
os.makedirs(OUT, exist_ok=True)

JOBS = [
    ('ibank_product_03.jpg', 'ATS-TWW-PU_详情D3_细节_成组轮_v1_750.jpg', 'D3'),
    ('ibank_product_04.jpg', 'ATS-TWW-PU_详情D4_多规格与颜色_v1_750.jpg', 'D4'),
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
