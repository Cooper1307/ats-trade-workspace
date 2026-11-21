# -*- coding: utf-8 -*-
r"""补 05 D3（分体两片结构）与 06 D3/D4（多色变体详情，复用已出的白底详情图）。
"""
import os
import glob
import shutil
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'

# --- 05 D3：landcrown_rim_06 是两片成对（展示分体结构），750 宽 ---
src05 = os.path.join(BASE, r'05_叉车轮辋_10寸OTR_13247139\02_素材\外采_20261109\landcrown_rim_06.png')
out05 = os.path.join(BASE, r'05_叉车轮辋_10寸OTR_13247139\03_产出\图位\ATS-ORW10_详情D3_两片分体结构_v1_750.jpg')
if os.path.exists(src05):
    im = Image.open(src05).convert('RGB')
    w, h = im.size
    nh = int(h * 750 / w)
    im.resize((750, nh), Image.LANCZOS).save(out05, 'JPEG', quality=92, optimize=True)
    print('OK 05 D3', os.path.getsize(out05) // 1024, 'KB')

# --- 06 D3/D4：从已出的 9 张白底详情图里挑 2 张（红/橙主色 + 绿）另存编号 ---
d06 = os.path.join(BASE, r'06_pepsen供应商商品_1062634423847\03_产出\图位')
pairs = [
    ('ASTRA-PU_RED_BOLT_详情_白底_v1_750.png', 'M-D3 红色主款'),
    ('ASTRA-PU_GREEN_FRONT_详情_白底_v1_750.png', 'M-D4 绿色变体'),
]
for i, (src, tag) in enumerate(pairs, 3):
    s = os.path.join(d06, src)
    if not os.path.exists(s):
        print('SKIP', src)
        continue
    out = os.path.join(d06, 'ASTRA-PU_详情D%d_颜色变体_%s_v1_750.jpg' % (i, tag.split()[1]))
    Image.open(s).convert('RGB').save(out, 'JPEG', quality=92, optimize=True)
    print('OK 06 D%d' % i, os.path.basename(out), os.path.getsize(out) // 1024, 'KB')
print('DONE')
