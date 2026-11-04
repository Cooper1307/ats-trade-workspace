# -*- coding: utf-8 -*-
"""文案门禁 · 叉车钢制轮辋 10 寸 / 13247139

用途：把方案里的英文文案钉成断言，改动后复跑一次即可确认没破平台限制。
运行：python gate_copy.py        （全通过退出码 0）

检查项
  T1 标题 ≤128 且 ≥100
  T2 标题/关键词/卖点/FAQ/公司介绍 禁用词 0 命中（词边界）
  T3 关键词 ≤384
  T4 卖点 ≤2000
  T5 公司介绍 ≤2000
  T6 FAQ ≤8 条，问题 ≤150、回答 ≤500
  T7 英文单句 ≤25 词（关键词行不计）
  T8 上游厂名 / 定招主题词 / 套装歧义词 不得出现
"""
import re
import sys

TITLE = ("Steel Forklift Rim 5.00F-10 10 Inch 4-Piece Split Rim for 6.50-10 Tire "
         "Electric Forklift Truck Spare Parts")

KW = """forklift rim 5.00F-10 steel wheel
10 inch split rim 4 piece forklift
6.50-10 tire rim electric forklift
forklift wheel rim replacement part
steel rim for pneumatic tire forklift
material handling wheel rim 10 inch
forklift spare wheel rim steel hub
5.00F-10 rim for HELI pallet truck"""

SELL = [
    "Rim Only, Tire Not Included: This listing is for the steel rim. Tire and bearing are quoted separately unless the order line says otherwise.",
    "4-Piece Split Rim: the rim comes as a four-piece assembly, so the side ring and lock ring can be replaced on their own.",
    "All Steel Body: welded and painted steel, made for warehouse floors and loading yards.",
    "Rated 1000 kg Per Rim: this figure is the load per single rim, not the load of the whole truck.",
    "Sold by Piece: one piece is one rim. Order the quantity you need and we pack by carton.",
]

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
     "Check three points on your old rim: rim size code (5.00F-10), tire size (6.50-10) and bolt hole pattern. Send a photo of the old rim and the truck model plate; we confirm before you order. Tire type and fork clearance also affect fitment."),
    ("Is a warranty included, and does the rim come with tire or bearing?",
     "No warranty period is stated for this part. Inspect the goods on arrival and report any shortage or damage with photos. The listing is for the rim only. Tire, tube and bearing are quoted separately unless the order line says otherwise, so confirm when you request the quotation."),
]

COMPANY = """ATS INTERNATIONAL TRADING is an industrial equipment and machinery export company based in Wuhan, Hubei, China. Our team has worked in cross-border industrial export since 2013.

We supply material handling equipment, elevator and escalator components, and replacement spare parts. Products are made by contracted plants in Hubei and Jiangsu. ATS handles the technical confirmation, the export documents and the packing.

For spare parts, cartons are packed by part code and quantity. A packing list goes with every shipment. The carton label carries the part code, so a store room can check stock without opening each box.

Before dispatch we check the rim size, bolt hole pattern and paint finish against the confirmed order, and we photograph the packed cartons. If a measurement differs from the confirmed drawing, we tell you before the goods leave.

Customisation is available after engineering review: alternative rim width, offset, bolt hole pattern, neutral marking and customer brand marking, subject to batch minimum.

Orders and payments run through Alibaba Trade Assurance. We do not ask for payment to unverified accounts. Quotations are valid for 14 days and are recalculated if material or exchange rates move by more than 2.5 percent. Lead time covers factory preparation and delivery to the Chinese departure warehouse. Stock spare parts take 7 to 8 working days. Custom items take 15 to 25 working days. Ocean transit and destination clearance are not included.

This part is sold as described. No warranty period is stated. Inspect the goods on arrival and report any shortage or damage with photos."""

BAN_CODE = [r"\bISO\b", r"\bCE\b", r"\bOEM\b", r"\boriginal\b", r"100%",
            r"fully compatible", r"high quality", r"professional", r"reliable",
            r"win-win", r"one-stop", r"factory price", r"best price",
            r"guarantee\w*", r"waterproof", r"durable"]
BAN_WORD = ["HUA MEI", "4 Piece Set", "OTR"]

fails = []


def check(no, name, ok, detail=""):
    fails.append((no, name, detail)) if not ok else None
    print("%-4s %-46s %s %s" % (no, name, "PASS" if ok else "FAIL", detail))


def scan_ban(text):
    hits = []
    for p in BAN_CODE:
        m = re.search(p, text, re.I)
        if m:
            hits.append(m.group(0))
    for w in BAN_WORD:
        if w.lower() in text.lower():
            hits.append(w)
    return hits


blob = "\n".join([TITLE, KW, "\n".join(SELL), "\n".join(q + " " + a for q, a in FAQ), COMPANY])

check("T1", "标题 100-128 字符", 100 <= len(TITLE) <= 128, "%d" % len(TITLE))
check("T2", "禁用词 0 命中", not scan_ban(blob), ",".join(sorted(set(scan_ban(blob)))))
check("T3", "关键词 ≤384 字符", len(KW) <= 384, "%d" % len(KW))
check("T4", "卖点 ≤2000 字符", len("\n".join(SELL)) <= 2000, "%d" % len("\n".join(SELL)))
check("T5", "公司介绍 ≤2000 字符", len(COMPANY) <= 2000, "%d" % len(COMPANY))
check("T6", "FAQ ≤8 / Q≤150 / A≤500",
      len(FAQ) <= 8 and all(len(q) <= 150 and len(a) <= 500 for q, a in FAQ),
      "%d 条" % len(FAQ))

longs = []
for name, block in [("TITLE", TITLE), ("SELL", "\n".join(SELL)),
                    ("FAQ", "\n".join(a for _, a in FAQ)), ("COMPANY", COMPANY)]:
    for sent in re.split(r"(?<=[.!?])\s+", block):
        if len(sent.split()) > 25:
            longs.append("%s:%d词" % (name, len(sent.split())))
check("T7", "英文单句 ≤25 词", not longs, ",".join(longs))
check("T8", "厂名/套装/OTR 零出现", not any(w in blob for w in ["HUA MEI", "4 Piece Set", "OTR"]), "")

print("\n结果：%s（%d 项失败）" % ("全部通过" if not fails else "未通过", len(fails)))
sys.exit(0 if not fails else 1)
