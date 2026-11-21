# -*- coding: utf-8 -*-
"""只读：本地实测 Gemini v2.0 自报的字符数是否属实。零积分。"""
import os

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106\8'

T18 = [
    ('EN', 'Electric Hydraulic Scissor Lift Table 1000kg 1050mm Low Profile Stationary Single Scissor Lifting Platform ATS-SJL10-10', 119),
    ('DE', 'Elektrohydraulischer Scherenhubtisch 1000kg 1050mm Flachform Stationäre Einzelscheren Hebebühne Werkstatt ATS-SJL10-10', 118),
    ('ES', 'Mesa Elevadora de Tijera Hidráulica Eléctrica 1000kg 1050mm Plataforma Fija Perfil Bajo Taller Industria ATS-SJL10-10', 117),
    ('FR', 'Table Élévatrice à Ciseaux Électrohydraulique 1000kg 1050mm Plateforme Fixe Extra Plate pour Atelier ATS-SJL10-10', 113),
    ('IT', 'Tavolo Elevatore a Pantografo Elettroidraulico 1000kg 1050mm Piattaforma Fissa Basso Profilo Officina ATS-SJL10-10', 114),
    ('PT', 'Mesa Elevatória Tesoura Eletro-hidráulica 1000kg 1050mm Plataforma Fixa Perfil Baixo para Oficina Armazém ATS-SJL10-10', 118),
    ('RU', 'Электрогидравлический ножничный подъемный стол 1000kg 1050mm низкопрофильная стационарная платформа цех ATS-SJL10-10', 116),
    ('JA', '電動油圧式シザーリフトテーブル 1000kg 1050mm 薄型固定式単眼シザー昇降作業台 倉庫工場物流荷役設備リフター 高所作業台油圧荷揚げリフト ATS-SJL10-10', 87),
    ('AR', 'طاولة رفع مقصية هيدروليكية كهربائية 1000kg 1050mm منصة رفع ثابتة منخفضة الارتفاع لورش العمل والمصانع ATS-SJL10-10', 113),
    ('KO', '전동 유압식 시저스 리프트 테이블 1000kg 1050mm 저상형 고정식 싱글 시저 리프팅 플랫폼 공장 하역 작업대 화물 운반 승강기 설비 ATS-SJL10-10', 90),
    ('TR', 'Elektro Hidrolik Makaslı Yük Kaldırma Tablası 1000kg 1050mm Düşük Profilli Sabit Platform Atölye Fabrika ATS-SJL10-10', 117),
    ('TH', 'โต๊ะยกขากรรไกรไฮดรอลิกไฟฟ้า 1000kg 1050mm แท่นยกไฮดรอลิกแบบติดตั้งอยู่กับที่ความสูงต่ำสำหรับโรงงาน ATS-SJL10-10', 111),
    ('VI', 'Bàn Nâng Cắt Kéo Thủy Lực Điện 1000kg 1050mm Bàn Nâng Hàng Cố Định Dạng Thấp Cho Nhà Xưởng Công Nghiệp ATS-SJL10-10', 115),
    ('NL', 'Elektrische Hydraulische Schaarheftafel 1000kg 1050mm Laag Profiel Stationair Hefplatform Werkplaats ATS-SJL10-10', 113),
    ('ID', 'Meja Angkat Gunting Hidrolik Listrik 1000kg 1050mm Platform Stasioner Profil Rendah Bengkel Industri ATS-SJL10-10', 113),
    ('HE', 'שולחן הרמה מספריים הידראולי חשמלי 1000kg 1050mm במת הרמה קבועה פרופיל נמוך למחסן וסדנה תעשייתית ATS-SJL10-10', 108),
    ('HI', 'इलेक्ट्रिक हाइड्रोलिक कैंची लिफ्ट टेबल 1000kg 1050mm स्थिर लो प्रोफाइल वर्कशॉप और गोदाम लिफ्टिंग प्लेटफॉर्म ATS-SJL10-10', 120),
    ('ZH', '电动液压剪叉式升降作业台 1000kg 1050mm 超薄固定式单剪叉升降平台 仓库车间厂房流水线货物重型升降机 物流工位装卸设备 ATS-SJL10-10', 78),
]
SELLS = [
    ('Heavy Duty Lifting Power: Built with reinforced single scissor arms to ensure stable vertical cargo elevation.', 109),
    ('Smooth Hydraulic Operation: Equipped with precision cylinders and anti-drop valves for smooth travel control.', 109),
    ('High Strength Steel Frame: Fabricated from heavy gauge structural steel for demanding workshop durability.', 106),
    ('Versatile Workstation Fit: Suitable for warehouse loading bays and assembly lines with compact floor space.', 107),
    ('Reliable Push Button Control: Supplied with an industrial pendant box for straightforward operation.', 100),
]
BAN = ['100%', 'fully compatible', 'zero damage', 'best', 'perfect', 'guarantee',
       'warranty', 'lifetime', 'ce compliant', 'zero accident']

lines = ['# 台账 · v2.0 自报字符数本地实测（2026-11-10）\n',
         '> 本地 `len()` 实测，零积分。目的：核验 Gemini v2.0「自报实测值」是否属实。\n',
         '## 一、18 语种标题\n',
         '| # | 语种 | v2.0 自报 | 本地实测 | 差 | ≤128 |',
         '| :-: | :-: | :-: | :-: | :-: | :-: |']
bad = 0
for i, (lg, s, claimed) in enumerate(T18, 1):
    real = len(s)
    ok = real <= 128
    bad += 0 if ok else 1
    lines.append('| %d | %s | %d | **%d** | %+d | %s |' %
                 (i, lg, claimed, real, real - claimed, 'PASS' if ok else 'FAIL'))
lines.append('\n## 二、5 条卖点\n')
lines.append('| # | v2.0 自报 | 本地实测 | 差 | ≤110 | 禁词 |')
lines.append('| :-: | :-: | :-: | :-: | :-: | :--- |')
for i, (s, claimed) in enumerate(SELLS, 1):
    real = len(s)
    hit = [b for b in BAN if b in s.lower()]
    ok = real <= 110 and not hit
    lines.append('| %d | %d | **%d** | %+d | %s | %s |' %
                 (i, claimed, real, real - claimed, 'PASS' if ok else 'FAIL',
                  ', '.join(hit) if hit else '无'))
lines.append('\n> 结论：18 语种自报值与实测值如不一致，以**本地实测**为准；卖点超 110 字符须压缩后重填。')
lines.append('\n## 变更摘要\n\n| 版本 | 日期 | 变更 |\n| :--- | :--- | :--- |\n'
             '| v1.0 | 2026-11-10 | 首次对 v2.0 的 18 语种标题与 5 卖点做本地字符实测。 |')

p = os.path.join(BASE, '03_产出', '台账_8_v2字符实测_20261110.md')
os.makedirs(os.path.dirname(p), exist_ok=True)
open(p, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

print('=== 18 语种 ===')
for lg, s, c in T18:
    r = len(s)
    print('  %-3s 自报%3d 实测%3d 差%+3d %s' % (lg, c, r, r - c, 'OK' if r <= 128 else 'OVER'))
print('=== 卖点 ===')
for i, (s, c) in enumerate(SELLS, 1):
    r = len(s)
    print('  #%d 自报%3d 实测%3d 差%+3d %s' % (i, c, r, r - c, 'OK' if r <= 110 else 'OVER'))
print('报告 ->', os.path.basename(p))
