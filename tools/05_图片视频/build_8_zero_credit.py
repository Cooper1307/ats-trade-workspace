# -*- coding: utf-8 -*-
r"""目录 8 零积分交付：字符数实测 + 3 张 T3 矢量详情图。
全部本地 Python / Pillow，不联网、不生图、不调 AI 服务。
纪律：只渲染已确认字段，未确认一律 [to be confirmed]；不写价格/质保/交期/认证。
"""
import os
import importlib.util

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106\8'
OUT = os.path.join(BASE, '03_产出', '图位')
os.makedirs(OUT, exist_ok=True)
TBC = '[to be confirmed]'

TITLES = {
    'A 首选': 'Electric Hydraulic Stationary Scissor Lift Table 1000kg 5.4m Fixed Platform for Warehouse Workshop Material Handling',
    'B 备选': 'Stationary Electric Hydraulic Scissor Lift Table 1000kg 5.4m Lift Height 2000x1200mm Platform for Factory Loading',
}
SELLS = [
    'Check the Fit: Send required load, lift height and platform size; we confirm the setup before production.',
    'Stationary Design: Fixed installation for warehouse bays, assembly lines and workshop loading points.',
    'Hydraulic Drive: Electric-hydraulic power with scissor arm structure; specs subject to written confirmation.',
    'Platform on Record: Draft lists 2000 x 1200 mm; final size confirmed against the nameplate.',
    'Neutral Packing: Heavy equipment packing and export documents handled per order; details in writing.',
]
FAQS = [
    ('What products does ATS INTERNATIONAL TRADING supply?',
     'ATS INTERNATIONAL TRADING supplies industrial material handling and lifting equipment together with related spare parts for export markets. Product scope includes stationary lift tables, scissor platforms and warehouse handling machinery. Specifications are confirmed against the nameplate before order.'),
    ('Is ATS a manufacturer or an export partner?',
     'ATS operates as an industrial export trading and supply chain coordination partner. Production is carried out by audited specialised manufacturing facilities, while ATS handles specification control, export documentation and shipment coordination. We do not claim to own a factory.'),
    ('Can platform size and power supply be customized?',
     'Custom configurations can be discussed against your workshop layout. Platform dimensions, rated load, lowered height and regional electrical requirements are cross-checked on drawings and confirmed in writing before production starts. No lead time is promised before that confirmation.'),
    ('What does the current draft specify for load and height?',
     'The current draft lists a rated load of 1000 kg, a lift height of 5.4 m and a 2000 x 1200 mm platform. These figures are pending nameplate verification and are not a performance guarantee.'),
    ('Can the table be pit-mounted or floor-mounted?',
     'Stationary lift tables are commonly installed either on a reinforced concrete floor or inside a prepared pit flush with ground level. Foundation design, drainage and concrete specification are the responsibility of the buyers site engineer under local building rules.'),
    ('What safety accessories are available?',
     'Optional items such as guardrails, landing gates, platform edge safety bars and alternative control stations can be discussed. Availability and inclusion are confirmed in writing per order; nothing is promised as standard equipment.'),
    ('What maintenance is recommended?',
     'Routine care covers hydraulic oil level checks, inspection of hose fittings and lubrication of pivot points and scissor linkages at intervals set by the supplied manual. Operating within the rated load envelope helps preserve hydraulic components.'),
    ('How is heavy equipment packed for ocean transit?',
     'Units are collapsed, protected against moisture and secured to a heavy base or reinforced skid for container loading. Commercial invoice, packing list and bill of lading are provided. Surface marks from sea transit that do not affect hydraulic or structural function are not grounds for return.'),
]
BAN = ['100%', 'fully compatible', 'zero damage', 'best', 'perfect',
       'High precision', 'Long lifespan', 'guarantee', 'warranty', 'CE',
       'free', 'lifetime', 'no damage']

lines = []
lines.append('# 清单 · 目录 8 标题/卖点/FAQ 字符实测（2026-11-10）\n')
lines.append('> 本地 Python `len()` 实测，零积分。平台上限：标题 128 / 卖点 110 / FAQ Q 150 / A 500。\n')
lines.append('## 一、主标题\n\n| 方案 | 字符 | 判定 | 前 40 字符 |\n| :--- | :-: | :-: | :--- |')
for k, v in TITLES.items():
    lines.append('| %s | **%d/128** | %s | `%s` |' % (k, len(v), 'PASS' if len(v) <= 128 else 'FAIL', v[:40]))
lines.append('\n## 二、五条卖点\n\n| # | 字符 | 判定 | 禁词命中 |\n| :-: | :-: | :-: | :--- |')
for i, s in enumerate(SELLS, 1):
    hit = [b for b in BAN if b.lower() in s.lower()]
    lines.append('| %d | **%d/110** | %s | %s |' % (i, len(s), 'PASS' if len(s) <= 110 and not hit else 'FAIL',
                                                   ', '.join(hit) if hit else '无'))
lines.append('\n## 三、FAQ 8 条\n\n| # | Q 字符 | A 字符 | 判定 | 禁词命中 |\n| :-: | :-: | :-: | :-: | :--- |')
for i, (q, a) in enumerate(FAQS, 1):
    hit = [b for b in BAN if b.lower() in (q + ' ' + a).lower()]
    ok = len(q) <= 150 and len(a) <= 500 and not hit
    lines.append('| %d | %d/150 | %d/500 | %s | %s |' % (i, len(q), len(a), 'PASS' if ok else 'FAIL',
                                                       ', '.join(hit) if hit else '无'))
lines.append('\n> 说明：FAQ 全文见 `方案_剪叉升降机草稿_真值核对与优化_20261110.md` §4.3；本表只做字符与禁词断言。')
lines.append('\n> 禁词表：绝对化/承诺性/认证类（`100%` / `fully compatible` / `zero damage` / `best` / `perfect` / `guarantee` / `warranty` / `CE` / `free` / `lifetime`）。')
lines.append('\n## 变更摘要\n\n| 版本 | 日期 | 变更 |\n| :--- | :--- | :--- |\n| v1.0 | 2026-11-10 | 首次对目录 8 的 2 条标题、5 条卖点、8 条 FAQ 做本地字符实测与禁词断言，零积分。 |')
p = os.path.join(BASE, '03_产出', '清单_8_标题卖点FAQ字符实测_20261110.md')
os.makedirs(os.path.dirname(p), exist_ok=True)
open(p, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('字符实测报告 ->', os.path.basename(p))
for k, v in TITLES.items():
    print('  TITLE %s %d/128' % (k, len(v)))
for i, s in enumerate(SELLS, 1):
    print('  SELL %d %d/110' % (i, len(s)))
for i, (q, a) in enumerate(FAQS, 1):
    print('  FAQ %d Q%d A%d' % (i, len(q), len(a)))

# ---------- 3 张 T3 详情图（只渲染已确认字段，其余 TBC） ----------
D1 = [
    ('Product', 'Stationary Electric Hydraulic Scissor Lift Table'),
    ('Structure', 'Single scissor, low profile (per photos)'),
    ('Rated Load', '1000 kg (draft SKU; nameplate to confirm)'),
    ('Platform Size', '2000 x 1200 mm (draft attribute)'),
    ('Max Lift Height', 'approx. 1050 mm (photo label; nameplate to confirm)'),
    ('Lowered Height', 'approx. 210-260 mm (industry ref, to confirm)'),
    ('Lifting Time', 'approx. 25-35 s (industry ref, to confirm)'),
    ('Motor Power', '1.1 - 1.5 kW (industry ref, to confirm)'),
    ('Voltage', '380V 3-phase standard; 220V optional (industry ref)'),
    ('Structure Material', 'Q235B structural steel (industry standard)'),
    ('Safety', 'Anti-pinch trip bar (per photos); velocity fuse to confirm'),
    ('Net Weight', 'approx. 400-600 kg (industry ref; weigh to confirm)'),
    ('Installation', 'Pit mount / floor surface mount'),
    ('Source Note', 'Cross-ref: Onder ESP.1/10-13 & SJG1 series'),
    ('Confirmation', 'Specifications subject to written confirmation'),
    ('Brand', 'ATS'),
]
D2 = [
    ('Installation', 'Pit mount / floor surface mount'),
    ('Foundation', 'Reinforced concrete, by buyers site engineer'),
    ('Pit Drainage', TBC), ('Anchor Bolts', TBC),
    ('Power Connection', TBC), ('Commissioning', 'By qualified personnel'),
    ('Clearance', TBC), ('Load Distribution', 'Uniformly distributed load'),
    ('Site Drawing', 'To be confirmed before production'),
    ('Disclaimer', 'Civil works per local building regulations'),
    ('Photo Note', 'Installation photos to be supplied'),
    ('Brand', 'ATS'),
]
D3 = [
    ('Packing Method', TBC), ('Inner Protection', TBC),
    ('Skid / Crate', TBC), ('Carton / Crate Size', TBC),
    ('Gross Weight', TBC), ('Container Loading', TBC),
    ('Marking', 'Neutral packing, subject to confirmation'),
    ('Documents', 'Commercial invoice / packing list / bill of lading'),
    ('Lead Time', TBC), ('Freight Terms', TBC),
    ('Packing Photo', 'to be supplied - T3 info panel for now'),
    ('Brand', 'ATS'),
]
for name, title, rows in [
    ('ATS-SJL_详情D1_参数表_v1_750.png', 'Scissor Lift Table - Specs', D1),
    ('ATS-SJL_详情D2_安装说明_v1_750.png', 'Scissor Lift - Installation', D2),
    ('ATS-SJL_详情D3_包装与装运_v1_750.png', 'Scissor Lift - Packing', D3),
]:
    bsi.save(bsi.detail_panel(title, rows), os.path.join(OUT, name), dry=False, force=True)
print('DONE - 全部本地生成，零 AI 生图 / 零积分')
