# -*- coding: utf-8 -*-
r"""202611061106 批次补 T3 矢量详情图（参数表 / 尺寸图），不依赖实拍。
数值只填草稿 DOM 已序列化的字段，其余一律 [to be confirmed] / TBC，不臆造。
复用 build_slot_images 的 detail_panel / dim_panel / save。
"""
import os
import importlib.util

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'
TBC = '[to be confirmed]'


def out(n):
    p = os.path.join(BASE, n, '03_产出', '图位')
    os.makedirs(p, exist_ok=True)
    return p


def emit(n, prefix, title, rows, dims, d1_name='详情D1_参数表', d2_name='详情D2_尺寸示意'):
    bsi.save(bsi.detail_panel(title + ' — Specs', rows),
             os.path.join(out(n), '%s_%s_v1_750.png' % (prefix, d1_name)), dry=False, force=True)
    bsi.save(bsi.dim_panel(title, dims),
             os.path.join(out(n), '%s_%s_v1_750.png' % (prefix, d2_name)), dry=False, force=True)
    print('dir', n, 'OK')


# 1 充电器：DOM 仅提取到 Material=Plastic；规格 12V/105Ah 来自标题（B 级）
emit('1', 'ATS-FBC12V', 'Forklift Battery Charger 12V', [
    ('Model', 'ATS-FBC12V (to be assigned)'),
    ('Product', 'Forklift Battery Charger'),
    ('Battery Type', 'Lead Acid (per title)'),
    ('Voltage', '12 V (per title)'),
    ('Battery Capacity', '105 Ah (per title)'),
    ('Material', 'Plastic'),
    ('Input Voltage', TBC),
    ('Output Current', TBC),
    ('Charging Time', TBC),
    ('Connector / Plug', TBC),
    ('MOQ / Warranty', TBC),
    ('Brand', 'ATS'),
], [('Overall Size L', 'TBC'), ('Overall Size W', 'TBC'), ('Overall Size H', 'TBC')])

# 2 剪叉搬运车：DOM 提取 Brand(NOBLELIFT，竞品不写)、500*800、130 kg
emit('2', 'ATS-SLP15', 'Scissor Lift Pallet Truck 1.5T', [
    ('Model', 'ATS-SLP15 (to be assigned)'),
    ('Product', 'Hydraulic Scissor Lift Pallet Truck'),
    ('Load Capacity', '1.5 Ton (per title)'),
    ('Max Lift Height', '800 mm (per title)'),
    ('Table Size', '500 x 800 mm (per attribute)'),
    ('Net Weight', '130 kg (per attribute)'),
    ('Drive', 'Manual'),
    ('Min Height', TBC),
    ('Fork Length / Width', TBC),
    ('Wheel Material', TBC),
    ('MOQ / Warranty', TBC),
    ('Brand', 'ATS'),
], [('Table Length', '800'), ('Table Width', '500'), ('Max Lift Height', '800')])

# 3 手动升降台车：DOM 提取 700*450mm、45kg、MOQ 1
emit('3', 'ATS-MLT200', 'Manual Scissor Lift Table 200KG', [
    ('Model', 'ATS-MLT200 (to be assigned)'),
    ('Product', 'Manual Single Scissor Hydraulic Lift Table Cart'),
    ('Load Capacity', '200 kg (per title)'),
    ('Table Size', '700 x 450 mm (per attribute)'),
    ('Net Weight', '45 kg (per attribute)'),
    ('Pad', 'Non-slip pad (per title)'),
    ('MOQ', '1 (per DOM)'),
    ('Max Lift Height', TBC),
    ('Min Height', TBC),
    ('Wheel Material', TBC),
    ('Warranty', TBC),
    ('Brand', 'ATS'),
], [('Table Length', '700'), ('Table Width', '450'), ('Max Lift Height', 'TBC')])

# 4/5 6204RS：20/47/14 为 6204 标准尺寸（A 级通用），材质/密封形式待核
ROWS_6204 = [
    ('Model', '6204RS'),
    ('Type', 'Deep Groove Ball Bearing'),
    ('Bore d', '20 mm'),
    ('Outside Diameter D', '47 mm'),
    ('Width B', '14 mm'),
    ('Structure', 'Single row deep groove'),
    ('Seal', 'RS / 2RS (to be confirmed)'),
    ('Material', TBC),
    ('Precision', TBC),
    ('Package Weight', '0.33 (per DOM, unit to be confirmed)'),
    ('MOQ', '1 (per DOM)'),
    ('Brand', 'ATS'),
]
DIMS_6204 = [('Outside Diameter D', '47'), ('Bore d', '20'), ('Width B', '14')]
emit('4', 'ATS-S6204RS', '6204RS Deep Groove Ball Bearing', ROWS_6204, DIMS_6204)
emit('5', 'ATS-S6204RS', '6204RS Deep Groove Ball Bearing', ROWS_6204, DIMS_6204)

# 6 工业操纵杆：DOM 仅 1.3（量纲不明，不写数值）、15.6（包装重，单位不明）
emit('6', 'ATS-ICJ', 'Industrial Control Lever Assembly', [
    ('Model', 'ATS-ICJ (to be assigned)'),
    ('Product', 'Heavy Duty Industrial Control Lever Assembly'),
    ('Type', 'Operating joystick / control lever'),
    ('Application', 'Container port handling machinery'),
    ('Material', 'Metal (per title)'),
    ('Number of Buttons', TBC),
    ('Electrical Rating', TBC),
    ('Connector / Pinout', TBC),
    ('Mounting', TBC),
    ('Attribute 1.3', 'value 1.3, unit to be confirmed'),
    ('MOQ / Warranty', TBC),
    ('Brand', 'ATS'),
], [('Overall Height', 'TBC'), ('Base Width', 'TBC'), ('Cable Length', 'TBC')])

# 7 无数据，不产出
print('DONE (dir 7 skipped: no data)')
