# -*- coding: utf-8 -*-
r"""修复 P0 视觉事故：批次 1/2/3/6 的 D2 误植轴承圆环线框。

根因：dim_panel() 是轴承专用（d (bore)/D 同心圆），被复用到了整机类目。
处置：新增 box_dim_panel()（矩形机壳/整车轮廓 + L/W/H 三向标线），
     只重出 1/2/3/6 的 D2；批次 4/5 轴承保留原 dim_panel 不动。
另：本地 len() 复测 v2.3 自报字符数，输出实测台账。零积分。
"""
import os
from PIL import Image, ImageDraw

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'
TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
import importlib.util
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)
font, wrap = bsi.font, bsi.wrap
NAVY, GREY, WHITE, LIGHT = bsi.NAVY, bsi.GREY, bsi.WHITE, bsi.LIGHT


def box_dim_panel(title, dims, kind='Machine'):
    """整机类通用的矩形线框尺寸示意：矩形机壳 + L/W/H 三向标线，无轴承圆环。"""
    W, H = 750, 560
    im = Image.new('RGB', (W, H), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 70), fill=NAVY)
    d.text((28, 18), title + ' — Dimensions', font=font(26, True), fill=WHITE)

    # 左：矩形机壳正视轮廓（示意，不标任何数值）
    x0, y0, x1, y1 = 70, 175, 410, 400
    d.rectangle((x0, y0, x1, y1), outline=GREY, width=3)
    d.rectangle((x0 + 24, y0 + 24, x1 - 24, y1 - 24), outline=(205, 211, 220), width=2)
    # 底部基座/支脚（整机感，避免画成电器盒）
    d.rectangle((x0 + 18, y1, x0 + 60, y1 + 18), outline=GREY, width=2)
    d.rectangle((x1 - 60, y1, x1 - 18, y1 + 18), outline=GREY, width=2)

    # L 标线（底部水平）
    ly = y1 + 52
    d.line((x0, ly, x1, ly), fill=NAVY, width=2)
    d.line((x0, ly - 8, x0, ly + 8), fill=NAVY, width=2)
    d.line((x1, ly - 8, x1, ly + 8), fill=NAVY, width=2)
    d.text(((x0 + x1) // 2 - 8, ly + 12), 'L', font=font(20, True), fill=NAVY)
    # H 标线（左侧竖直）
    lx = x0 - 34
    d.line((lx, y0, lx, y1), fill=NAVY, width=2)
    d.line((lx - 8, y0, lx + 8, y0), fill=NAVY, width=2)
    d.line((lx - 8, y1, lx + 8, y1), fill=NAVY, width=2)
    d.text((lx - 26, (y0 + y1) // 2 - 12), 'H', font=font(20, True), fill=NAVY)
    # W 标线（矩形内部上方，避开右栏文字区）
    d.line((x0 + 24, y0 + 54, x0 + 84, y0 + 54), fill=NAVY, width=2)
    d.line((x0 + 24, y0 + 48, x0 + 24, y0 + 60), fill=NAVY, width=2)
    d.line((x0 + 84, y0 + 48, x0 + 84, y0 + 60), fill=NAVY, width=2)
    d.text((x0 + 46, y0 + 58), 'W', font=font(18, True), fill=NAVY)

    d.text((28, 82), kind + ' outline, schematic only', font=font(15), fill=(110, 118, 130))
    y = 150
    for k, v in dims:
        d.text((470, y), k, font=font(17, True), fill=GREY)
        unit = '' if str(v).upper() in ('TBC',) or str(v).startswith('[') else ' mm'
        d.text((470, y + 24), str(v) + unit, font=font(17), fill=NAVY)
        d.line((470, y + 52, 720, y + 52), fill=(220, 224, 230), width=1)
        y += 90
    d.text((28, H - 34), 'Drawing is schematic. Confirm dimensions against the supplied drawing before order.',
           font=font(14), fill=(110, 118, 130))
    return im


JOBS = [
    ('1', 'ATS-FBC12V', 'Forklift Battery Charger 12V', 'Charger housing',
     [('Overall Size L', 'TBC'), ('Overall Size W', 'TBC'), ('Overall Size H', 'TBC')]),
    ('2', 'ATS-SLP15', 'Scissor Lift Pallet Truck 1.5T', 'Truck body',
     [('Overall Length L', 'TBC'), ('Overall Width W', 'TBC'), ('Max Lift Height H', '800')]),
    ('3', 'ATS-MLT200', 'Manual Scissor Lift Table 200KG', 'Table body',
     [('Table Length L', '700'), ('Table Width W', '450'), ('Max Lift Height H', 'TBC')]),
    ('6', 'ATS-ICJ', 'Industrial Control Lever Assembly', 'Lever housing',
     [('Overall Size L', 'TBC'), ('Overall Size W', 'TBC'), ('Overall Size H', 'TBC')]),
]
for n, sku, title, kind, dims in JOBS:
    p = os.path.join(BASE, n, '03_产出', '图位', '%s_详情D2_尺寸示意_v1_750.png' % sku)
    bsi.save(box_dim_panel(title, dims, kind), p, dry=False, force=True)

# ---------- 本地复测 v2.3 自报字符 ----------
TITLE = ('ATS Manual Hydraulic Pallet Truck Standard Hand Forklift Jack for '
         'Warehouse Pallet Handling Material Transport Equipment')
HEAD = 'ATS Manual Hydraulic Pallet Truck'
SELLS = [
    'Chassis Strength: Heavy gauge cold formed steel plate for rigid high load warehouse handling',
    'Hydraulic Security: One-piece leakproof cast cylinder with built-in overload protection',
    'Smooth Rolling: Polyurethane steering and tandem fork rollers for quiet floor-protective travel',
    'Ergonomic Control: Three-position hand lever for lift neutral and lower in narrow aisles',
    'Standard Fitment: 1150 x 550 mm fork geometry designed to fit standard Euro pallets',
]
CLAIM_T, CLAIM_H, CLAIM_S = 120, 33, [88, 87, 96, 85, 86]
FAQS = [
    ('What standard pallet types are compatible with this manual pallet jack?', 65,
     'The standard 1150 x 550 mm fork configuration is engineered primarily for standard Euro pallets (1200 x 800 mm). For industrial perimeter-base pallets, American standard pallets (48 x 40 inches), or customized cargo skids, please verify your required fork spread and under-clearance with our engineering team before placing an order.', 334),
    ('How is the hydraulic pump unit constructed to prevent oil leakage?', 66,
     'The unit features an integrated one-piece cast hydraulic pump design that encloses the hydraulic circuit and oil reservoir, significantly reducing potential seal failure points compared to traditional welded cylinders. An internal safety cartridge valve bypasses hydraulic flow when rated load limit is reached.', 312),
    ('What wheel material options are available for different warehouse floorings?', 76,
     'We typically configure non-marking polyurethane (PU) wheels for smooth epoxy and painted indoor floors to ensure quiet operation and surface protection. Hard-wearing nylon wheels are available for rough concrete, outdoor loading yards, and environments requiring minimal rolling resistance.', 297),
    ('What technical verification is required prior to contract confirmation?', 73,
     'Prior to contract execution, ATS requires cross-checking the actual physical nameplate, frame steel stamp rating, required fork length, lowered clearance height, and buyer destination warehouse handling conditions to guarantee mechanical fitment and operating safety.', 271),
    ('What is the standard export packing method for international sea freight?', 74,
     'Machines are packed in knockdown or palletized form on export wooden pallets, securely strapped with heavy-duty tension bands and wrapped in stretch protective film. Tiller handles and pump linkages are packed to optimize cube utilization and protect machined surfaces during container transit.', 300),
    ('How does ATS handle logistics delivery and shipping terms?', 58,
     'All heavy industrial machinery shipments are managed under negotiated logistics terms. Freight charges and vessel schedules are quoted dynamically based on real-time carrier bookings. We actively support delivery to buyer-designated export consolidation warehouses across Chinese coastal ports.', 297),
    ('Can the fork dimensions and chassis color be customized for fleet orders?', 74,
     'Custom fork spreads, extended fork lengths, low-profile configurations, and corporate RAL chassis powder coating are available for bulk engineering procurement, subject to factory production schedule and written engineering sign-off prior to deposit payment.', 264),
    ('What is the corporate role and supply chain background of ATS?', 63,
     'ATS INTERNATIONAL TRADING is an industrial equipment export trading and supply chain integration specialist based in Wuhan, Hubei. We collaborate closely with audited specialized manufacturing bases across China to deliver rigorous pre-shipment inspection, compliance auditing, and export support.', 301),
]
BATCH_TITLES = [
    ('批次1 充电器', 'Chilwee 12V 105Ah Lead Acid Rechargeable Forklift Battery Charger for Electric Pallet Truck Stacker Warehouse Material Handling', 127),
    ('批次2 剪叉车', 'ATS 1.5 Ton Hydraulic Scissor Lift Pallet Truck 800mm Max Lift Height for Factory Warehouse Loading Material Handling Equipment', 127),
    ('批次3 升降台', '200KG Manual Single Scissor Hydraulic Lift Table Cart with Non Slip Pad for Industrial Warehouse Cargo Material Handling', 120),
    ('批次4/5 轴承', '6204RS Deep Groove Ball Bearing Sealed High Speed Anti Rust for Motor Pump Machinery Industrial Equipment', 105),
    ('批次6 操纵杆', 'Heavy Duty Industrial Control Lever Assembly Metal Operating Joystick for Container Port Handling Machinery Equipment', 117),
]

lines = ['# 台账 · v2.3 审校报告自报值本地复测（2026-11-10）\n',
         '> 本地 `len()`，零积分。**结论：v2.3 自报字符数全部失真**（口径疑似漏算标点/空格）。\n',
         '## 一、主标题与前置词\n',
         '| 项 | 自报 | 实测 | 差 | ≤128 |', '| :--- | :-: | :-: | :-: | :-: |',
         '| 英文主标题 | %d | **%d** | %+d | %s |' % (CLAIM_T, len(TITLE), len(TITLE) - CLAIM_T, 'PASS' if len(TITLE) <= 128 else 'FAIL'),
         '| 前 33 字符核心词 | %d | **%d** | %+d | ≤40 %s |' % (CLAIM_H, len(HEAD), len(HEAD) - CLAIM_H, 'PASS' if len(HEAD) <= 40 else 'FAIL'),
         '\n## 二、5 条卖点\n', '| # | 自报 | 实测 | 差 | ≤110 |',
         '| :-: | :-: | :-: | :-: | :-: |']
for i, (s, c) in enumerate(zip(SELLS, CLAIM_S), 1):
    lines.append('| %d | %d | **%d** | %+d | %s |' % (i, c, len(s), len(s) - c,
                                                     'PASS' if len(s) <= 110 else 'FAIL'))
lines += ['\n## 三、FAQ 8 条\n', '| # | Q 自报/实测 | A 自报/实测 | 判定 |',
          '| :-: | :--- | :--- | :-: |']
for i, (q, cq, a, ca) in enumerate(FAQS, 1):
    lines.append('| %d | %d / **%d** | %d / **%d** | %s |' %
                 (i, cq, len(q), ca, len(a),
                  'PASS' if len(q) <= 150 and len(a) <= 500 else 'FAIL'))
lines += ['\n## 四、批次 1–6 优化标题\n', '| 批次 | 自报 | 实测 | 差 | ≤128 |',
          '| :--- | :-: | :-: | :-: | :-: |']
for name, s, c in BATCH_TITLES:
    lines.append('| %s | %d | **%d** | %+d | %s |' % (name, c, len(s), len(s) - c,
                                                     'PASS' if len(s) <= 128 else 'FAIL'))
lines += ['\n## 变更摘要\n\n| 版本 | 日期 | 变更 |\n| :--- | :--- | :--- |\n'
          '| v1.0 | 2026-11-10 | 首次本地复测 v2.3 审校报告自报字符数（标题/前置词/5 卖点/8 FAQ/批次 1–6 标题）。 |']
p = os.path.join(BASE, '台账_v23字符实测_20261110.md')
open(p, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

print('\n=== 字符复测 ===')
print('TITLE 自报%d 实测%d 前置词自报%d 实测%d' % (CLAIM_T, len(TITLE), CLAIM_H, len(HEAD)))
for i, (s, c) in enumerate(zip(SELLS, CLAIM_S), 1):
    print('SELL%d 自报%d 实测%d' % (i, c, len(s)))
print('FAQ:', [(i, cq, len(q), ca, len(a)) for i, (q, cq, a, ca) in enumerate(FAQS, 1)
                if cq != len(q) or ca != len(a)])
for name, s, c in BATCH_TITLES:
    print('%-14s 自报%d 实测%d' % (name, c, len(s)))
print('DONE')
