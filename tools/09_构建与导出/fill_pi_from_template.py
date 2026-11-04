# -*- coding: utf-8 -*-
"""
从 ATS 历史 PI 模板复刻生成新的 Proforma Invoice。

用法：
    python tools/09_构建与导出/fill_pi_from_template.py

设计要点：
- 母版只读加载，绝不覆写；输出写到 11_单据 下新文件。
- 只改单元格"值"，不动合并区/列宽/字体/边框，最大限度保留母版版式。
- 保留抬头 LOGO（锚点在首行的图），删除母版中与本单无关的产品图。
"""
import datetime
import os

import openpyxl

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
TEMPLATE = os.path.join(
    ROOT,
    r"01_原始素材\ATS-JOY-离职文件整理\报价单\叉车报价\意大利\PDC\ATS20260511.xlsx",
)
OUTPUT = os.path.join(ROOT, "11_单据", "Ascender", "01_形式发票PI", "未加价版_切勿发送", "首版样板_251.50_无踏板", "PI-ATS-20261005-CO01_Ascender_Ingenieria.xlsx")

SELLER = (
    "ATS INTERNATIONAL TRADING\n"
    "武汉艾特斯进出口贸易有限公司\n"
    "Room 2, 9th Floor, Building 5, Block B, "
    "Residential and Commercial Project (Shimao Shili Xinghe), "
    "27 Zuoling Avenue, Donghu New Technology Development Zone, Wuhan, Hubei, China\n"
    "Tel / WhatsApp: +86 152 8265 1307 · Email: cooper.c@atstrading.cn · "
    "Website: www.atstrading.cn"
)

BUYER = "ASCENDER INGENIERIA & ELEVADORES SAS\nTax ID (NIT): 901318254-9"
ATTN = "MERCADO TERAN FABIAN ALBERTO (C.C. 1051819150)"
ADDRESS = (
    "CR 13 15 A 05, Barranquilla, Atlántico, Colombia (Postal Code: 080001)\n"
    "Tel: +57 323 2898631 / +57 302 2503578\n"
    "Email: ascenderingenieriaelevadores@gmail.com\n"
    "Customs registration: Usuario Aduanero codes 22, 23 (DIAN)"
)
FROM = "Cooper Chen (Technical Sales)"

LINE1 = (
    "Universal Freight Elevator Control Board (FSZ Series)\n"
    "- Model: FSZ Series - 5-6 Stops Universal Controller\n"
    "- Application: Cargo / Dumbwaiter / Hydraulic Lift\n"
    "- Terminals: Complete pluggable screw terminal blocks included; battery-free."
)
LINE2 = (
    "5-Stop Villa & Passenger Elevator Intelligent Controller (2026 Edition)\n"
    "- Model: ATS-EC500\n"
    "- Automatic door operator (Y20 open / Y21 close)\n"
    "- Safety: X20 infrared light curtain interface, door interlock, "
    "decimal / BCD display support"
)
LINE3 = (
    "International Expedited Air Freight & Door-to-Door Courier Delivery\n"
    "- Carrier: DHL Express to Barranquilla (080001), delivered to client workshop\n"
    "- 1 carton, approx. 30 x 20 x 15 CM, gross weight approx. 2.0 KG"
)

REMARKS = {
    16: "1. Currency: USD.",
    17: (
        "2. All terms and clauses stipulated in this proforma invoice will be treated "
        "as valid and accepted if ATS has not received feedback or confirmation from "
        "the Buyer within (3) working days."
    ),
    18: (
        "3. Lead Time: Dispatch within 3 business days upon payment confirmation; "
        "estimated DHL transit time is 4-7 business days."
    ),
    19: (
        "4. Packing: 1 (One) carton, approx. 30 x 20 x 15 CM, G.W. approx. 2.0 KG; "
        "standard export carton packaging, dry electronic components, strictly non-battery."
    ),
    20: (
        "5. Special Declaration: Goods are strictly non-dangerous, non-magnetic, dry "
        "electronic components, strictly non-battery (no lithium / coin batteries). "
        "Customs clearance will be processed under buyer's NIT 901318254-9 / "
        "C.C. 1051819150 via DHL Express. Printed full English/Spanish wiring diagrams "
        "and technical pinout guides are included inside the parcel."
    ),
    21: (
        "6. Delivery Term: DAP CR 13 15 A 05, Barranquilla, Atlántico, Colombia "
        "(Incoterms 2020), door-to-door via DHL Express. Destination local import "
        "customs clearance, taxes (IVA / Arancel) and courier administrative handling "
        "fees shall be for the Consignee's account in accordance with DHL regulations "
        "and local customs laws."
    ),
    22: (
        "7. Interest: Monthly compound interest of 1% will be assessed in addition to "
        "the original price on any late payment, calculated from the due date until "
        "the day of payment."
    ),
    24: (
        "8. Country of Origin: China. Terms are subject to ATS International Trading "
        "Co., Ltd. standard commercial conditions."
    ),
    25: "9. This proforma invoice is valid for 7 days from the date of issue.",
}

PAYMENT = (
    "PAYMENT / BENEFICIARY:\n"
    "Beneficiary: ATS INTERNATIONAL TRADING (as per bank account name)\n"
    "Payment channel: Alibaba Trade Assurance Order - 100% advance payment.\n"
    "Payment method: Credit Card (Visa / Mastercard) / Online Transfer via the official "
    "Alibaba Trade Assurance order.\n"
    "The official Alibaba secure payment link will be provided directly by ATS sales "
    "(cooper.c@atstrading.cn). No bank remittance details apply to this order; goods "
    "will be dispatched upon confirmation of payment."
)

TOTAL_LABEL = (
    "TOTAL AMOUNT (USD) 251.50 - SAY UNITED STATES DOLLARS TWO HUNDRED FIFTY-ONE "
    "AND 50/100 ONLY."
)

SPEC_ROWS = [
    ("Model name", "FSZ Series (Freight Elevator Control Board)"),
    ("Application", "Cargo / Dumbwaiter / Hydraulic Lift"),
    ("Stops", "5-6 stops universal controller"),
    ("Terminals", "Complete pluggable screw terminal blocks included"),
    ("Battery", "None (CR2032 coin battery removed before shipment)"),
    ("", ""),
    ("Model name", "ATS-EC500 (Villa & Passenger Elevator Controller, 2026 Edition)"),
    ("Stops", "5 stops with automatic door operator (Y20 open / Y21 close)"),
    ("Safety interface", "X20 infrared light curtain interface, door interlock"),
    ("Display", "Decimal / BCD display support"),
    ("Documents in parcel", "Printed English/Spanish wiring diagram and pinout guide"),
    ("", ""),
    ("Packing", "1 carton, approx. 30 x 20 x 15 CM, gross weight approx. 2.0 KG"),
    ("Shipment", "DHL Express, door-to-door, DAP CR 13 15 A 05, Barranquilla, "
                 "Atlántico, Colombia (Incoterms 2020)"),
    ("Country of origin", "China"),
]


def main():
    wb = openpyxl.load_workbook(TEMPLATE)
    ws = wb["Proforma Invoice"]

    # ---- 抬头与买卖双方 ----
    ws["I1"] = SELLER
    ws["B3"] = BUYER
    ws["B4"] = ATTN
    ws["B5"] = ADDRESS
    ws["B6"] = FROM
    ws["B7"] = datetime.datetime(2026, 10, 6)
    ws["B7"].number_format = "DD MMM YYYY"

    # ---- 右栏单据参数 ----
    ws["K3"] = "PI-ATS-20261005-CO01"
    ws["K4"] = "DAP CR 13 15 A 05, Barranquilla, Atlántico, Colombia"
    ws["K5"] = "100% Advance via Alibaba Trade Assurance"
    ws["K6"] = "N/A"
    ws["K7"] = "N/A"

    # ---- 商品表头：补币种锚定（防单页截取后计价币种争议）----
    ws["J9"] = "Unit Price (USD)"
    ws["K9"] = "Amount (USD)"

    # ---- 商品行（母版商品行为 11 / 12 / 13）----
    items = [
        (11, "8537.10 (for reference)", LINE1, "1 SET", 55.25, 55.25),
        (12, "8537.10 (for reference)", LINE2, "1 SET", 98.25, 98.25),
        (13, "-", LINE3, "1 LOT", 98.00, 98.00),
    ]
    for row, hs, desc, qty, price, amount in items:
        ws.cell(row, 1).value = hs
        ws.cell(row, 2).value = desc
        ws.cell(row, 9).value = qty
        ws.cell(row, 10).value = price
        ws.cell(row, 11).value = amount
        ws.cell(row, 12).value = "-"
        ws.cell(row, 10).number_format = "#,##0.00"
        ws.cell(row, 11).number_format = "#,##0.00"
        # 多行描述需要换行显示
        ws.cell(row, 2).alignment = openpyxl.styles.Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[row].height = 92

    # ---- 合计行 ----
    ws["A14"] = TOTAL_LABEL
    ws["K14"] = 251.50
    ws["K14"].number_format = "#,##0.00"

    # ---- Remarks 与支付声明 ----
    for row, text in REMARKS.items():
        ws.cell(row, 1).value = text
    ws["A23"] = PAYMENT
    ws["A23"].alignment = openpyxl.styles.Alignment(wrap_text=True, vertical="top")

    # ---- 抬头区与落款区补上法定地址/联系人 ----
    ws["A3"].value = "BUYER :"
    ws["A6"].value = "FROM："

    # ---- 图片：保留抬头 LOGO（首行）与落款签名（BENEFICIARY 区），删除产品图 ----
    keep = []
    for img in ws._images:
        try:
            top_row = img.anchor._from.row
        except AttributeError:
            top_row = 0
        if top_row not in (10, 11):  # 行 10/11 为母版叉车产品图
            keep.append(img)
    ws._images = keep

    # ---- 第二 sheet：改写为控制板规格表 ----
    spec = wb["CDD -1.5T"]
    for row in range(1, spec.max_row + 1):
        for col in range(1, spec.max_column + 1):
            spec.cell(row, col).value = None
    spec._images = []
    spec["A1"] = "Item"
    spec["B1"] = "Specification"
    spec["A1"].font = openpyxl.styles.Font(bold=True)
    spec["B1"].font = openpyxl.styles.Font(bold=True)
    for idx, (k, v) in enumerate(SPEC_ROWS, start=2):
        spec.cell(idx, 1).value = k
        spec.cell(idx, 2).value = v
    spec.column_dimensions["A"].width = 22
    spec.column_dimensions["B"].width = 72
    spec.title = "Control Boards Spec"

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    wb.save(OUTPUT)
    print("SAVED:", OUTPUT)


if __name__ == "__main__":
    main()
