# -*- coding: utf-8 -*-
"""v1.1 型号词从 6204RS 改为 S6204RS 后，重测 18 语种标题字符数（后台同口径 len(str)，含空格）。"""

titles = {
    "EN 英": "S6204RS Stainless Steel Deep Groove Ball Bearing 20x47x14 mm Rubber Sealed for Motor Pump Gearbox",
    "DE 德": "S6204RS Edelstahl Rillenkugellager 20x47x14 mm Gummi abgedichtet für Motor- und Pumpenreparatur",
    "ES 西": "Rodamiento de bolas S6204RS acero inoxidable ranura profunda 20x47x14 mm sellado para motor y bomba",
    "FR 法": "Roulement à billes S6204RS inox à gorge profonde 20x47x14 mm étanche pour moteur et pompe",
    "IT 意": "Cuscinetto a sfere S6204RS inox scanalatura profonda 20x47x14 mm guarnito per motore e pompa",
    "PT 葡": "Rolamento de esferas S6204RS aço inox canal profundo 20x47x14 mm vedado para motor e bomba",
    "RU 俄": "Подшипник шариковый S6204RS нержавеющий 20x47x14 мм закрытый для ремонта двигателя и насоса",
    "JA 日": "S6204RS ステンレス 深溝玉軸受 20x47x14 mm ゴムシール モーター ポンプ 補修用",
    "AR 阿": "محمل كروي S6204RS ستانلس ستيل أخدود عميق 20x47x14 مم محكم لمضخة ومحرك",
    "KO 韩": "S6204RS 스테인리스 심홈 볼베어링 20x47x14 mm 고무 씰 모터 펌프 수리용",
    "TR 土": "S6204RS paslanmaz çelik derin oluklu rulman 20x47x14 mm sızdırmaz motor pompa için",
    "TH 泰": "ตลับลูกปืนเม็ดกลมร่องลึก S6204RS สแตนเลส 20x47x14 มม. ซีลยาง สำหรับมอเตอร์และปั๊ม",
    "VI 越": "Vòng bi cầu rãnh sâu S6204RS inox 20x47x14 mm làm kín cao su cho motor và bơm",
    "NL 荷": "S6204RS roestvrijstalen groefkogellager 20x47x14 mm rubber afgedicht voor motor en pomp",
    "ID 印尼": "Bearing bola alur dalam S6204RS stainless steel 20x47x14 mm bersegel karet untuk motor dan pompa",
    "HE 希伯来": "מיסב כדורי S6204RS נירוסטה חריץ עמוק 20x47x14 מ\"מ אטום גומי למנוע ולמשאבה",
    "HI 印地": "S6204RS स्टेनलेस स्टील डीप ग्रूव बॉल बेयरिंग 20x47x14 मिमी रबर सील मोटर पंप हेतु",
    "ZH 中": "S6204RS 不锈钢深沟球轴承 20x47x14mm 橡胶密封 用于电机水泵",
}

bad = 0
for k, v in titles.items():
    flag = "OK " if len(v) <= 128 else "OVER"
    if len(v) > 128:
        bad += 1
    print("%s %-10s %3d  %s" % (flag, k, len(v), v))

print("\n超限条数:", bad)
print("最长:", max((len(v), k) for k, v in titles.items()))
