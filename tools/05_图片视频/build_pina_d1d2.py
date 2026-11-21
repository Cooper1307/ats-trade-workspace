# -*- coding: utf-8 -*-
"""09 品A（白色金刚石包胶导轮）D1 参数表 + D2 尺寸图（T3 纯矢量）。
复用 build_slot_images.py 的 detail_panel / dim_panel / save，风格与 04/06/08/09 一致。
参数全部 [to be confirmed]，不臆造数值。
"""
import os
import sys
import importlib.util

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
OUT = os.path.join(BASE, r'09_pepsen供应商商品_1040084399376\03_产出\品A_白色金刚石包胶导轮_20261107\图位')
os.makedirs(OUT, exist_ok=True)

TITLE = 'Polyurethane Diamond Coated Guide Wheel'
ROWS = [
    ('Model', 'ATS-DGW (to be assigned)'),
    ('Product', 'Polyurethane Diamond-coated Guide Wheel'),
    ('Body', 'Polyurethane / Metal Hub'),
    ('Abrasive Ring', 'Diamond-coated ring (shown)'),
    ('Core', 'Sealed steel bearing'),
    ('Colour', 'White'),
    ('Application', 'Precision cutting / wire saw'),
    ('Outer Diameter', '[to be confirmed]'),
    ('Bore', '[to be confirmed]'),
    ('Groove Profile', '[to be confirmed]'),
    ('Bearing Model', '[to be confirmed]'),
    ('Brand', 'ATS'),
]
DIMS = [
    ('Outer Diameter D', 'TBC'),
    ('Bore d', 'TBC'),
    ('Width W', 'TBC'),
]

# 页眉标题过长会被 750 宽裁切 → 用短名，全称保留在参数表 Product 行
SHORT = 'PU Diamond Guide Wheel'
d1 = bsi.detail_panel(SHORT + ' — Specs', ROWS)
d2 = bsi.dim_panel(SHORT, DIMS)
d1_path = os.path.join(OUT, 'ATS-DGW_详情D1_参数表_v1_750.png')
d2_path = os.path.join(OUT, 'ATS-DGW_详情D2_尺寸图_v1_750.png')
bsi.save(d1, d1_path, dry=False, force=True)
bsi.save(d2, d2_path, dry=False, force=True)
print('d1', d1.size, 'd2', d2.size)
