# -*- coding: utf-8 -*-
"""标题 / 关键词 / 卖点 字符数实测（阿里后台口径：len(str)，含空格）。"""

titles = {
    '现状(后台已填)': "Stainless Steel 6204RS Deep Groove Ball Bearing High Speed Anti Rust Sealed Bearing for Motor Pump Machinery",
    'A 首选': "6204RS Stainless Steel Deep Groove Ball Bearing 20x47x14 mm Rubber Sealed for Motor Pump Gearbox Repair",
    'B 备选': "S6204RS Stainless Steel Deep Groove Ball Bearing 20 mm Bore 47 mm OD Sealed for Pump Motor Machinery",
    'C 备选': "6204RS Deep Groove Ball Bearing Stainless Steel 20x47x14 mm Sealed for Motor Pump Repair",
}

keywords = [
    "6204RS stainless steel ball bearing 20x47x14 mm sealed for motor pump repair",
    "S6204RS deep groove ball bearing stainless 20 mm bore for pump gearbox",
    "6204-2RS rubber sealed ball bearing replacement for electric motor",
    "anti rust stainless ball bearing 6204 for food machinery washdown",
    "deep groove ball bearing 6204 compact size for conveyor roller repair",
]

print('===== TITLE (limit 128) =====')
for k, v in titles.items():
    print('%-14s %3d  %s' % (k, len(v), v))

print('\n===== KEYWORDS (limit 384) =====')
tot = 0
for i, v in enumerate(keywords, 1):
    tot += len(v)
    print('K%d %3d  %s' % (i, len(v), v))
print('合计(含换行4) =', tot + 4)

print('\n===== 18 语种 (limit 128) =====')
langs = [
    ("EN 英", "6204RS Stainless Steel Deep Groove Ball Bearing 20x47x14 mm Rubber Sealed for Motor Pump Gearbox"),
    ("DE 德", "6204RS Edelstahl Rillenkugellager 20x47x14 mm Gummi abgedichtet für Motor- und Pumpenreparatur"),
    ("ES 西", "Rodamiento de bolas 6204RS acero inoxidable ranura profunda 20x47x14 mm sellado para motor y bomba"),
    ("FR 法", "Roulement à billes 6204RS inox à gorge profonde 20x47x14 mm étanche pour moteur et pompe"),
    ("IT 意", "Cuscinetto a sfere 6204RS inox scanalatura profonda 20x47x14 mm guarnito per motore e pompa"),
    ("PT 葡", "Rolamento de esferas 6204RS aço inox canal profundo 20x47x14 mm vedado para motor e bomba"),
    ("RU 俄", "Подшипник шариковый 6204RS нержавеющий 20x47x14 мм закрытый для ремонта двигателя и насоса"),
    ("JA 日", "6204RS ステンレス 深溝玉軸受 20x47x14 mm ゴムシール モーター ポンプ 補修用"),
    ("AR 阿", "محمل كروي 6204RS ستانلس ستيل أخدود عميق 20x47x14 مم محكم لمضخة ومحرك"),
    ("KO 韩", "6204RS 스테인리스 심홈 볼베어링 20x47x14 mm 고무 씰 모터 펌프 수리용"),
    ("TR 土", "6204RS paslanmaz çelik derin oluklu rulman 20x47x14 mm sızdırmaz motor pompa için"),
    ("TH 泰", "ตลับลูกปืนเม็ดกลมร่องลึก 6204RS สแตนเลส 20x47x14 มม. ซีลยาง สำหรับมอเตอร์และปั๊ม"),
    ("VI 越", "Vòng bi cầu rãnh sâu 6204RS inox 20x47x14 mm làm kín cao su cho motor và bơm"),
    ("NL 荷", "6204RS roestvrijstalen groefkogellager 20x47x14 mm rubber afgedicht voor motor en pomp"),
    ("ID 印尼", "Bearing bola alur dalam 6204RS stainless steel 20x47x14 mm bersegel karet untuk motor dan pompa"),
    ("HE 希伯来", "מיסב כדורי 6204RS נירוסטה חריץ עמוק 20x47x14 מ\"מ אטום גומי למנוע ולמשאבה"),
    ("HI 印地", "6204RS स्टेनलेस स्टील डीप ग्रूव बॉल बेयरिंग 20x47x14 मिमी रबर सील मोटर पंप हेतु"),
    ("ZH 中", "6204RS 不锈钢深沟球轴承 20x47x14mm 橡胶密封 用于电机水泵"),
]
for k, v in langs:
    flag = 'OK ' if len(v) <= 128 else 'OVER'
    print('%s %-10s %3d  %s' % (flag, k, len(v), v))
