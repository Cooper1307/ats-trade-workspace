# -*- coding: utf-8 -*-
r"""05 D4 / 08 D3 改走 T3 矢量排版（不碰带绿水印或宣称文字的素材）。
纯代码制图，参数全 [to be confirmed]，无绝对化宣称、无第三方标识。
"""
import os
import importlib.util

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)

B = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
TBC = '[to be confirmed]'


def out(d):
    p = os.path.join(B, d, '03_产出', '图位')
    os.makedirs(p, exist_ok=True)
    return p


# 05 D4：分体轮辋两片结构说明（避免用带 LANDCROWN 绿水印的实拍图）
R05 = [
    ('Structure', 'Two-piece split rim'),
    ('Component A', 'Rim half with bolt holes'),
    ('Component B', 'Rim half with offset dish'),
    ('Assembly', 'Bolted together, tyre mounted between halves'),
    ('Material', 'Steel'),
    ('Surface', 'E-coating + powder coating'),
    ('Bolt Hole Number', TBC),
    ('P.C.D.', TBC),
    ('Offset', TBC),
    ('Load Rating', TBC),
    ('Compatible Tyre', '6.50-10 (per source page)'),
    ('Brand', 'ATS'),
]
bsi.save(bsi.detail_panel('Forklift Rim — Split Structure', R05),
         os.path.join(out('05_叉车轮辋_10寸OTR_13247139'),
                      'ATS-ORW10_详情D4_两片分体结构说明_v1_750.png'), dry=False, force=True)

# 08 D3：轮面与轮芯细节说明（避免用带性能宣称的 det1 实拍长图）
R08 = [
    ('Product', 'Diamond Cutting Guide Wheel'),
    ('Tyre', 'Polyurethane with diamond abrasive ring'),
    ('Hub', 'Metal hub (per image)'),
    ('Groove Profile', TBC),
    ('Outer Diameter', TBC),
    ('Bore', TBC),
    ('Width', TBC),
    ('Abrasive Grit', TBC),
    ('Bonding Method', TBC),
    ('Application', 'Precision cutting / wire saw equipment'),
    ('Fit Check', 'Confirm dimensions against supplied drawing'),
    ('Brand', 'ATS'),
]
bsi.save(bsi.detail_panel('Guide Wheel — Construction', R08),
         os.path.join(out('08_pepsen供应商商品_1040636532392'),
                      'ATS-DGW-SIC_详情D3_轮面与轮芯说明_v1_750.png'), dry=False, force=True)
print('DONE')
