# -*- coding: utf-8 -*-
"""把已锁定字段填进阿里 ICBU 官方批量发布模板（103 列）

做法：复制官方模板 → 在 Template 表第一行数据行写入已定值 → 另存
原则：**没实测/没底价/没枚举的列一律留空**，让导入报错把缺口顶出来，绝不猜数。
用法：python fill_official_template.py
"""
import json
import os
import shutil
import sys

from openpyxl import load_workbook

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "99_共用", "模板_阿里ICBU批量发布_1103export_20261103.xlsx")
SRC = os.path.abspath(SRC)
OUT = os.path.join(HERE, "批量上品_叉车轮辋10寸OTR_官方模板_20261103.xlsx")

TITLE = ("Steel Forklift Rim 5.00F-10 10 Inch 4-Piece Split Rim for 6.50-10 Tire "
         "Electric Forklift Truck Spare Parts")

SELL = ("Rim Only, Tire Not Included: This listing is for the steel rim. Tire and bearing are "
        "quoted separately unless the order line says otherwise.\n"
        "4-Piece Split Rim: the rim comes as a four-piece assembly, so the side ring and lock "
        "ring can be replaced on their own.\n"
        "Fits 6.50-10 Tire: one rim size, 5.00F-10, on a 10 inch rim, matched to 6.50-10 tire.\n"
        "Rated 1000 kg Per Rim: this figure is the load per single rim, not the load of the "
        "whole truck.\n"
        "Sold by Piece: one piece is one rim assembly. Order the quantity you need and we pack "
        "by carton.")

COMPANY = """ATS INTERNATIONAL TRADING is an industrial equipment and machinery export company based in Wuhan, Hubei, China. Our team has worked in cross-border industrial export since 2013.

We supply material handling equipment, elevator and escalator components, and replacement spare parts. Products are made by contracted plants in Hubei and Jiangsu. ATS handles the technical confirmation, the export documents and the packing.

For spare parts, cartons are packed by part code and quantity. A packing list goes with every shipment. The carton label carries the part code, so a store room can check stock without opening each box.

Before dispatch we check the rim size, bolt hole pattern and paint finish against the confirmed order, and we photograph the packed cartons. If a measurement differs from the confirmed drawing, we tell you before the goods leave.

Customisation is available after engineering review: alternative rim width, offset, bolt hole pattern, neutral marking and customer brand marking, subject to batch minimum.

Orders and payments run through Alibaba Trade Assurance. We do not ask for payment to unverified accounts. Quotations are valid for 14 days and are recalculated if material or exchange rates move by more than 2.5 percent. Lead time covers factory preparation and delivery to the Chinese departure warehouse. Stock spare parts take 7 to 8 working days. Custom items take 15 to 25 working days. Ocean transit and destination clearance are not included.

This part is sold as described. No warranty period is stated. Inspect the goods on arrival and report any shortage or damage with photos."""

FAQ = [
    ("Are you a factory or a trading company?",
     "We are an export trading company with long-term contracted manufacturing partners in China. ATS handles technical confirmation, export documentation, pre-shipment checks where agreed, and export packing. Manufacturing is carried out by the contracted plant."),
    ("How do you control quality before shipment?",
     "Quality control is agreed per order and per model. A typical check covers rim size, bolt hole spacing, weld condition and paint finish. Photos are shared before dispatch when included in the confirmed order."),
    ("What are your payment and quotation terms?",
     "Orders and payments are processed through Alibaba Trade Assurance; we never request payment to unverified accounts. Quotations are valid for 14 days and are re-validated if material or exchange rates move by more than 2.5 percent."),
    ("What is the lead time?",
     "Lead time covers factory preparation, quality control and delivery to the Chinese departure warehouse only. Stock rims take 7 to 8 working days; custom sizes take 15 to 25 working days. Ocean transit and destination clearance are not included."),
    ("Can you customize rim size or marking?",
     "Customisation is subject to engineering verification. Alternative rim width, offset, bolt hole pattern and neutral marking are available subject to batch minimum confirmation. Please confirm the required size and destination before order."),
    ("Which certificates do you provide?",
     "Certificates are model-specific and are only stated when a valid certificate exists for the exact model and destination. Where no certificate applies, we can request a factory test record from the manufacturer."),
    ("Will this rim fit my forklift?",
     "Check three points on your old rim: rim size code (5.00F-10), tire size (6.50-10) and bolt hole pattern. Send a photo of the old rim and the truck model plate; we confirm before you order."),
    ("Is a warranty included, and does the rim come with tire or bearing?",
     "No warranty period is stated for this part. Inspect the goods on arrival and report any shortage or damage with photos. The listing is for the rim only, as a four-piece assembly. Tire, tube and bearing are quoted separately unless the order line says otherwise."),
]

# 列 -> 值（只用已锁定事实；其余留空）
FILL = {
    "E": TITLE,
    "S": SELL,
    "AB": COMPANY,
    "AS": "Unavailable",          # 保修期：合法枚举里的「不提供」
    "AT": "ATS",                  # 品牌
    "AU": "China",                # 原产地
    # 多选列分隔符 = 分号（模板 toolTips 原文：多个值之间请用分号间隔）
    "AV": "Cold Storage; Logistics; Warehouse; Manufacturing Plant; Machinery Repair Shops",
    "AX": "New",                  # 状态
    "AY": "Steel",                # 轮圈材质
    "BB": "ATS-RIM10-500F10",     # 型号（单一型号）
    "BX": "1000 kg",              # 载荷能力
    "BY": "Steel",                # 材质
    "CC": 50,                     # 最小起订量
    "CD": "Piece",                # 计量单位
    "CE": 50,                     # 阶梯价1 起订量
    "CS": "普货",                  # 物流属性
}
for i, (q, a) in enumerate(FAQ):
    qcol = ["AC", "AE", "AG", "AI", "AK", "AM", "AO", "AQ"][i]
    acol = ["AD", "AF", "AH", "AJ", "AL", "AN", "AP", "AR"][i]
    FILL[qcol] = q
    FILL[acol] = a

shutil.copyfile(SRC, OUT)
wb = load_workbook(OUT)
ws = wb["Template"]
hid = wb["Template_hide"]

# 先看多选列的规则（适用行业 AV），确认分隔符
for L in ("AV", "CD", "CS", "CM", "CR"):
    raw = hid["%s5" % L].value
    if raw:
        try:
            d = json.loads(raw)
            print("[%s] 规则键: %s" % (L, list(d.keys())))
            for k in ("dataSource", "multi", "separator", "maxLength", "options"):
                if k in d:
                    print("     %s = %s" % (k, str(d[k])[:200]))
        except Exception as e:  # noqa: BLE001
            print("[%s] 解析失败 %s" % (L, e))

ROW = 3
for L, v in FILL.items():
    ws["%s%d" % (L, ROW)] = v

wb.save(OUT)
print("\nSAVED", OUT)
print("size", os.path.getsize(OUT))
print("filled columns:", len(FILL))
