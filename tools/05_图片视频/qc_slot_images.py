# -*- coding: utf-8 -*-
"""图位成图机器质检（Q1-Q3/Q5 可计算项）。只读，不改文件。"""
import os, glob
from PIL import Image

base = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
targets = []
for d in ['01_控制板_ATS-EC500', '02_滑板车胎_9.5-250', '03_PU承载轮_80x75-6204',
          '04_塞尔多瓦客户询盘', '05_叉车轮辋_10寸OTR_13247139',
          '06_pepsen供应商商品_1062634423847', '07_6204RS轴承_1602005862006',
          '08_pepsen供应商商品_1040636532392', '09_pepsen供应商商品_1040084399376',
          '10_pepsen供应商商品_1092282096319']:
    # 目录根图位 + 拆品后的子目录图位（品A/品B）
    for ext in ('*.png', '*.jpg'):
        targets += glob.glob(os.path.join(base, d, '03_产出', '图位', ext))
        targets += glob.glob(os.path.join(base, d, '03_产出', '*', '图位', ext))
        targets += glob.glob(os.path.join(base, d, '03_产出', '图位', '*', ext))
# 202611061106 批次：数字子目录 1–7 下各有 03_产出/图位/
for ext in ('*.png', '*.jpg'):
    targets += glob.glob(os.path.join(base, '202611061106', '*', '03_产出', '图位', ext))
    # 批次根下按商品建的图位目录（如 搬运车_CBY25/图位/）
    targets += glob.glob(os.path.join(base, '202611061106', '03_产出', '*', '图位', ext))
# 排除：前后对比图（质检留痕）、版式模板（T-*_layout / _tpl / _dim_footer）、
# _work 调试探针、_1000派生_归档 历史副本、非图位成图
def _is_slot(name):
    b = os.path.basename(name)
    parts = name.replace('\\', '/').split('/')
    if b.startswith(('_对比', '_tpl', '_dim_footer', 'T-', 'T_', 'D1_spec_2000',
                     'SRC-', 'dbg_', 'grid_', 'qc_', 'final_', 'V1_', 'V2_', 'V3_',
                     'g1_', 'g2_', 'g3_', 'm1_')):
        return False
    if any(p.startswith('_') or p in ('版式模板', '03_成图') for p in parts):
        return False
    return True
targets = [t for t in targets if _is_slot(t)]

print('%-58s %-11s %4s %6s %6s %5s' % ('file', 'size', 'MB', 'r1:1', 'corner', 'EXIF'))
for f in sorted(targets):
    im = Image.open(f)
    w, h = im.size
    mb = os.path.getsize(f) / 1048576.0
    ratio = max(w, h) / min(w, h)
    rgb = im.convert('RGB')
    px = rgb.load()
    corners = []
    for (cx, cy) in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)):
        corners.append(min(px[cx, cy]))
    exif = 1 if len(im.getexif()) else 0
    name = os.path.basename(f)
    if '主图' in name:
        ok_ratio = abs(ratio - 1.0) <= 0.005
        tag = 'MAIN'
    else:
        # 本工作区出图规范＝750 宽；03 目录历史 2000² 成品按平台硬门槛 ≥600 判定
        ok_ratio = (w == 750) or (w >= 600 and w == h and
                                  '03_PU承载轮_80x75-6204' in f)
        tag = 'DETAIL'
    print('%-58s %-11s %4.2f %6s %6d %5d %s' % (
        name[:58], '%dx%d' % (w, h), mb,
        'OK' if ok_ratio else 'FAIL', min(corners), exif, tag))
    im.close()
