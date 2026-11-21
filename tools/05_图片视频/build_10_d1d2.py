# -*- coding: utf-8 -*-
r"""10 号（洗涤龙 PU 轮）D1 参数表 + D2 尺寸图（T3 矢量，参数 TBC）。
复用 build_slot_images.py 的 detail_panel/dim_panel/save，与 04/06/08/09 风格一致。
短标题防 750 宽裁切；品名全称写进 Product 行；数值全 [to be confirmed]。
"""
import os
import importlib.util

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
OUT = os.path.join(BASE, r'10_pepsen供应商商品_1092282096319\03_产出\图位')
os.makedirs(OUT, exist_ok=True)

SHORT = 'Tunnel Washer PU Wheel'
ROWS = [
    ('Model', 'ATS-TWW-PU (to be assigned)'),
    ('Product', 'Polyurethane Coated Wheel for Tunnel Washer'),
    ('Application', 'Continuous batch / tunnel washer laundry equipment'),
    ('Tyre', 'Polyurethane (green / yellow tones, varies by batch)'),
    ('Hub', 'Stainless steel / Aluminum'),
    ('Hub Type', 'Light-bore / Flanged / Shaft (by drawing)'),
    ('Outer Diameter', '[to be confirmed]'),
    ('Bore', '[to be confirmed]'),
    ('Width', '[to be confirmed]'),
    ('Load / Hardness', '[to be confirmed]'),
    ('MOQ / Warranty', '[to be confirmed]'),
    ('Brand', 'ATS'),
]
DIMS = [('Outer Diameter D', 'TBC'), ('Bore d', 'TBC'), ('Width W', 'TBC')]

d1 = bsi.detail_panel(SHORT + ' — Specs', ROWS)
d2 = bsi.dim_panel(SHORT, DIMS)
bsi.save(d1, os.path.join(OUT, 'ATS-TWW-PU_详情D1_参数表_v1_750.png'), dry=False, force=True)
bsi.save(d2, os.path.join(OUT, 'ATS-TWW-PU_详情D2_尺寸图_v1_750.png'), dry=False, force=True)
print('d1', d1.size, 'd2', d2.size)
