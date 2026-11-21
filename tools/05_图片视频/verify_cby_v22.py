# -*- coding: utf-8 -*-
"""只读：本地实测 v2.2 自报字符数 + 禁词断言。零积分。"""
import os
import re
import glob

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'

TITLE = ('Manual Pallet Jack 2.5 Ton Heavy Duty Hydraulic Hand Forklift Truck '
         '1150 x 550 mm PU Wheels for Warehouse Floor Handling')
SELLS = [
    'Chassis Strength: Engineered with heavy gauge cold formed steel plate for rigid high load warehouse handling',
    'Hydraulic Security: Equipped with one-piece integrated leakproof cast cylinder and built-in overload protection',
    'Smooth Rolling: Fitted with durable polyurethane steering and tandem fork rollers for quiet floor-protective travel',
    'Ergonomic Control: Features three-position hand lever for precise lift neutral and lower operations in narrow aisles',
    'Standard Fitment: Built to international 1150 x 550 mm fork geometry compatible with standard Euro pallets',
]
T18 = [
    ('EN', TITLE, 120),
    ('DE', 'Manuelle hydraulische Palettenhubwagen 2.5 Tonnen Gabelhubwagen 1150 x 550 mm PU-Räder für Lagerlogistik Materialtransport', 122),
    ('ES', 'Transpaleta Manual Hidráulica 2.5 Ton Carretilla Manual de Palets 1150 x 550 mm Ruedas PU para Transporte de Carga en Almacén', 126),
    ('FR', 'Transpalette Manuel Hydraulique 2.5 Ton Chariot Élévateur Manuel 1150 x 550 mm Roues PU pour Manutention et Logistique Entrepôt', 127),
    ('IT', 'Transpallet Manuale Idraulico 2.5 Ton Carrello Elevatore a Mano 1150 x 550 mm Ruote PU per Movimentazione Merci Magazzino', 121),
    ('PT', 'Transpaleteira Manual Hidráulica 2.5 Ton Carrinho Paleteiro 1150 x 550 mm Rodas PU para Movimentação de Carga em Armazém', 121),
    ('RU', 'Гидравлическая тележка рокла 2.5 тонны ручной паллетоперевозчик 1150 x 550 мм полиуретановые колеса для склада и логистики', 124),
    ('JA', 'ハンドパレットトラック 2.5トン 手動油圧式ハンドリフト 1150 x 550 mm PU車輪 倉庫荷役運搬物流業務用フォークリフト台車', 116),
    ('AR', 'عربة نقل طبالي يدوية هيدروليكية حمولة 2.5 طن رافعة شوكية يدوية 1150 x 550 مم عجلات بولي يوريثين لمناولة البضائع في المستودعات', 125),
    ('KO', '수동 유압 핸드 팔레트 트럭 2.5톤 물류 운반 핸드리프트 1150 x 550 mm PU 휠 창고 하역 화물용 지게차 대차 운반장비', 112),
    ('TR', 'Manuel Hidrolik Transpalet 2.5 Ton Ağır Hizmet El Forklifti 1150 x 550 mm PU Tekerlek Depo İçi Yük Taşıma Aracı', 112),
    ('TH', 'รถลากพาเลทไฮดรอลิกมือโยก 2.5 ตัน รถแฮนด์ลิฟท์ยกพาเลท 1150 x 550 มม. ล้อ PU สำหรับงานขนย้ายสินค้าในโกดังและคลังสินค้า', 119),
    ('VI', 'Xe Nâng Tay Thủy Lực 2.5 Tấn Xe Kéo Pallet Bằng Tay 1150 x 550 mm Bánh Xe PU Dùng Cho Vận Chuyển Bốc Xếp Hàng Hóa Nhà Kho', 121),
    ('NL', 'Handmatige Hydraulische Palletwagen 2.5 Ton Handpallettruck 1150 x 550 mm PU Wielen voor Intern Magazijntransport en Logistiek', 127),
    ('ID', 'Hand Pallet Truck Manual Hidrolik 2.5 Ton Hand Forklift 1150 x 550 mm Roda PU untuk Penanganan Muatan Logistik Gudang', 118),
    ('HE', 'עגלת משטחים ידנית הידראולית 2.5 טון מלגזת יד 1150 x 550 מ"מ גלגלי פוליאוריתן לשינוע מטענים במחסנים ולוגיסטיקה', 110),
    ('HI', 'मैन्युअल हाइड्रोलिक पैलेट ट्रक 2.5 टन हैंड पैलेट जैक 1150 x 550 mm PU व्हील्स गोदाम और लॉजिस्टिक्स में सामान ढोने के लिए', 119),
    ('ZH', '2.5吨手动液压搬运车地牛叉车 1150 x 550 mm PU聚氨酯轮 仓库车间重载物流装卸托盘搬运设备 适用欧标托盘装运', 106),
]
FAQS = [
    ('Where is ATS International Trading located, and what equipment do you provide?',
     'ATS International Trading is based in Wuhan, Hubei, China. We specialize in warehouse material handling equipment, supplying heavy-duty manual pallet jacks, electric stackers, and hydraulic lifting machinery to European, Middle Eastern, and American industrial clients.', 82, 267),
    ('Are you an industrial trading company or an equipment manufacturer?',
     'We operate as a dedicated international trade partner closely integrated with qualified Chinese manufacturing facilities. We manage engineering validation, international sea freight packing, pre-dispatch testing, and export documentation to safeguard global delivery.', 67, 268),
    ('Can fork dimensions or wheel configurations be tailored for regional pallets?',
     'Yes. Standard configurations include 1150x550 mm for Euro pallets and 1220x685 mm for American pallets. We support custom fork lengths from 800 mm to 2000 mm, hot-dip galvanized finishes, and nylon wheels for chemical handling or cold storage environments.', 78, 256),
    ('What is the mechanical difference between an AC casting pump and a DF pump?',
     'The AC integrated casting pump incorporates the hydraulic circuit within an enclosed casting body, eliminating external joint leakage risks and extending operational life under continuous heavy loads. The DF split pump provides an economical alternative for light daily use.', 77, 272),
    ('How should warehouse operators select between PU and Nylon roller wheels?',
     'Polyurethane (PU) wheels run quietly, absorb minor surface impacts, and protect coated indoor warehouse floors such as epoxy and tile. Nylon wheels feature lower rolling friction on rough asphalt and concrete surfaces and exhibit high resistance to chemical contamination.', 72, 271),
    ('How are multiple pallet jacks packaged for secure full-container ocean shipping?',
     'The units are palletized with steering handles detached and laid flat along the fork chassis. Fork frames are strapped securely onto solid wooden pallets with stretch film protection. A standard 20-foot sea container typically holds approximately 144 to 180 nested units.', 77, 270),
    ('What routine servicing is recommended to extend the pallet jack lifespan?',
     'Maintenance involves regularly lubricating axle pivot points via grease fittings, checking hydraulic oil purity, and clearing debris from wheel bearings. Periodic air purging through the handle release rod ensures consistent full-stroke lifting performance.', 74, 254),
    ('What customs and shipping documents are supplied for sea freight clearance?',
     'We deliver a complete set of clean export documents including Commercial Invoice, Packing List, Bill of Lading, and Certificate of Origin under HS Code 8427.90. Packing declarations and verified gross weight certificates are coordinated prior to port loading.', 76, 267),
]
BAN = ['100%', 'fully compatible', 'zero damage', 'best', 'perfect', 'guarantee',
       'warranty', 'lifetime', 'CE compliant', 'zero accident', 'food grade', '304', '316']

lines = ['# 台账 · 搬运车 v2.2 自报值本地实测（2026-11-10）\n',
         '> 本地 `len()`，零积分。平台上限：标题 128 / 卖点 110 / FAQ Q 150、A 500。\n',
         '## 一、主标题\n',
         '| 项 | v2.2 自报 | 本地实测 | ≤128 |',
         '| :--- | :-: | :-: | :-: |',
         '| 英文主标题 | 120 | **%d** | %s |\n' % (len(TITLE), 'PASS' if len(TITLE) <= 128 else 'FAIL'),
         '## 二、5 条卖点\n',
         '| # | v2.2 自报 | 本地实测 | 差 | ≤110 | 禁词 |',
         '| :-: | :-: | :-: | :-: | :-: | :--- |']
claims = [98, 99, 108, 106, 107]
for i, (s, c) in enumerate(zip(SELLS, claims), 1):
    r = len(s)
    hit = [b for b in BAN if b in s.lower()]
    lines.append('| %d | %d | **%d** | %+d | %s | %s |' %
                 (i, c, r, r - c, 'PASS' if r <= 110 and not hit else 'FAIL',
                  ', '.join(hit) if hit else '无'))
lines.append('\n## 三、18 语种标题\n')
lines.append('| # | 语种 | 自报 | 实测 | 差 | ≤128 |')
lines.append('| :-: | :-: | :-: | :-: | :-: | :-: |')
for i, (lg, s, c) in enumerate(T18, 1):
    r = len(s)
    lines.append('| %d | %s | %d | **%d** | %+d | %s |' %
                 (i, lg, c, r, r - c, 'PASS' if r <= 128 else 'FAIL'))
lines.append('\n## 四、FAQ 8 条\n')
lines.append('| # | Q 自报/实测 | A 自报/实测 | 判定 | 禁词 |')
lines.append('| :-: | :--- | :--- | :-: | :--- |')
for i, (q, a, cq, ca) in enumerate(FAQS, 1):
    rq, ra = len(q), len(a)
    hit = [b for b in BAN if b in (q + ' ' + a).lower()]
    lines.append('| %d | %d / **%d** | %d / **%d** | %s | %s |' %
                 (i, cq, rq, ca, ra,
                  'PASS' if rq <= 150 and ra <= 500 and not hit else 'FAIL',
                  ', '.join(hit) if hit else '无'))
lines.append('\n## 变更摘要\n\n| 版本 | 日期 | 变更 |\n| :--- | :--- | :--- |\n'
             '| v1.0 | 2026-11-10 | 首次对搬运车 v2.2 的主标题/5 卖点/18 语种/8 FAQ 做本地字符实测与禁词断言。 |')
p = os.path.join(BASE, '台账_搬运车v22字符实测_20261110.md')
open(p, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

print('TITLE 自报120 实测%d' % len(TITLE))
for i, (s, c) in enumerate(zip(SELLS, claims), 1):
    print('SELL%d 自报%d 实测%d' % (i, c, len(s)))
diff = [(lg, c, len(s)) for lg, s, c in T18 if c != len(s)]
print('18语种 差异:', diff if diff else '全部一致')
fd = [(i, cq, len(q), ca, len(a)) for i, (q, a, cq, ca) in enumerate(FAQS, 1)
      if cq != len(q) or ca != len(a)]
print('FAQ 差异:', fd if fd else '全部一致')
print('->', os.path.basename(p))
