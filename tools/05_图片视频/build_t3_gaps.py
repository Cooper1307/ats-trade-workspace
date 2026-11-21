# -*- coding: utf-8 -*-
r"""补各目录的 T3 矢量详情图（参数表 / 尺寸图），不需要实拍素材：
  02 D1 参数表（9.5-2.50 无内胎）
  03 D2 尺寸图（80×75 / 6204）
  05 D1 参数表 + D2 尺寸图（5.00F-10 分体式钢圈）
复用 build_slot_images 的 detail_panel / dim_panel / save。
"""
import os
import importlib.util

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)
BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'


def out(d, name):
    p = os.path.join(BASE, d, '03_产出', '图位')
    os.makedirs(p, exist_ok=True)
    return os.path.join(p, name)


# ---- 02 D1 参数表 ----
R02 = [
    ('Model', 'ATS-SCT95'), ('Product', 'Scooter Tubeless Tire 9.5x2.50'),
    ('Type', 'Tubeless / vacuum'), ('Material', 'Rubber'),
    ('Outer Diameter', '224 mm (to be confirmed)'), ('Inner Diameter', '155 mm (to be confirmed)'),
    ('Section Width', '71 mm (to be confirmed)'), ('Net Weight', '583 g (to be confirmed)'),
    ('Ply Rating', '4 PR (per marking)'), ('Fitment', 'Electric scooter 9.5 inch rim'),
    ('Brand', 'ATS'),
]
bsi.save(bsi.detail_panel('Scooter Tire 9.5x2.50 — Specs', R02),
         out('02_滑板车胎_9.5-250', 'ATS-SCT95_详情D1_参数表_v1_750.png'), dry=False, force=True)
bsi.save(bsi.dim_panel('Scooter Tire 9.5x2.50',
                       [('Outer Diameter D', '224'), ('Inner Diameter d', '155'), ('Section Width W', '71')]),
         out('02_滑板车胎_9.5-250', 'ATS-SCT95_详情D4_尺寸示意_v1_750.png'), dry=False, force=True)

# ---- 03 D2 尺寸图 ----
bsi.save(bsi.dim_panel('PU Bearing Wheel 80x75-6204',
                       [('Outer Diameter D', '80'), ('Bore d', '20 (6204)'), ('Width W', '75')]),
         out('03_PU承载轮_80x75-6204', 'ATS-PUW8075-6204_详情D2_尺寸图_v1_750.png'), dry=False, force=True)

# ---- 05 D1 参数表 + D2 尺寸图 ----
R05 = [
    ('Model', 'ATS-ORW10'), ('Product', 'Forklift Steel Wheel Rim 5.00F-10'),
    ('Rim Type', 'Split / two-piece'), ('Material', 'Steel'),
    ('Compatible Tyre', '6.50-10'), ('Surface', 'E-coating + powder coating'),
    ('Colour', 'Silver / White / custom'), ('Bolt Hole', 'to be confirmed'),
    ('P.C.D.', 'to be confirmed'), ('Offset', 'to be confirmed'),
    ('Load Rating', 'to be confirmed'), ('Brand', 'ATS'),
]
bsi.save(bsi.detail_panel('Forklift Rim 5.00F-10 — Specs', R05),
         out('05_叉车轮辋_10寸OTR_13247139', 'ATS-ORW10_详情D1_参数表_v1_750.png'), dry=False, force=True)
bsi.save(bsi.dim_panel('Forklift Rim 5.00F-10',
                       [('Rim Diameter', '10 in'), ('Rim Width', '5.00 in'), ('P.C.D.', 'TBC')]),
         out('05_叉车轮辋_10寸OTR_13247139', 'ATS-ORW10_详情D2_尺寸示意_v1_750.png'), dry=False, force=True)
print('DONE')
