# -*- coding: utf-8 -*-
"""生成极简 PI（印度 Prashant / SWE120 刹车）— 照 ATS20251014MAX_PI模板 骨架。

价格与交期未锁：J/K 金额区一律填 PENDING 文本，不写公式不写数字（底牌未锁绝不报价）。
卖家抬头/地址 = 用户 2026-11-09 提供的官方地址；联系方式 = Cooper（对外口径）。
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "PI-ATS-20261109-IN01_极简PI_印度Prashant_SWE120刹车.xlsx")
PHOTO = os.path.join(HERE, "_assets", "alicdn_7535891_ref.png")

OFFICIAL_ADDR = ("Room 2, 9th Floor, Building 5, Plot B, Shimao Shili Xinghe "
                 "(Residential & Commercial Project), No.27 Zuoling Avenue, "
                 "East Lake High-tech Development Zone, Wuhan City, Hubei Province, P.R.China")
CONTACT = "Tel / WhatsApp: +86 152 8265 1307  |  Email: cooper.c@atstrading.cn  |  Web: www.atstrading.cn"

wb = Workbook()
ws = wb.active
ws.title = "Proforma Invoice"

thin = Side(style="thin", color="9CA3AF")
border_all = Border(left=thin, right=thin, top=thin, bottom=thin)
F_TITLE = Font(name="Calibri", size=20, bold=True, color="132442")
F_BLOCK = Font(name="Calibri", size=9)
F_LBL = Font(name="Calibri", size=9, bold=True)
F_HEAD = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_SEC = Font(name="Calibri", size=14, bold=True, color="132442")
F_BANK = Font(name="Calibri", size=9, bold=True)
WRAP = Alignment(wrap_text=True, vertical="top")
WRAP_C = Alignment(wrap_text=True, vertical="center", horizontal="center")
HEAD_FILL = PatternFill("solid", fgColor="132442")
PEND_FILL = PatternFill("solid", fgColor="FFF3CD")

# ---- 列宽（对齐模板 A-L 骨架） ----
for col, w in {"A": 12, "B": 14, "C": 14, "D": 14, "E": 14, "F": 10,
               "G": 12, "H": 12, "I": 8, "J": 12, "K": 13, "L": 16}.items():
    ws.column_dimensions[col].width = w

def put(coord, value, font=F_BLOCK, align=WRAP, merge=None, border=False, fill=None):
    c = ws[coord]
    c.value = value
    c.font = font
    c.alignment = align
    if merge:
        ws.merge_cells(merge)
    if border:
        c.border = border_all
    if fill:
        c.fill = fill
    return c

# ---- 抬头区 ----
put("A1", "ATS INTERNATIONAL\nTRADING", F_TITLE, Alignment(wrap_text=True, vertical="center", horizontal="left"), merge="A1:C2")
put("D1", "武汉艾特斯进出口贸易有限公司", F_LBL, WRAP, merge="D1:E7")
put("F1", None, merge="F1:F7")
put("G1", None, merge="G1:H7")
put("I1", "ATS INTERNATIONAL TRADING\n" + OFFICIAL_ADDR + "\n" + CONTACT,
    F_BLOCK, WRAP, merge="I1:L2")

# ---- 左：买方 ----
put("A3", "BUYER :", F_LBL, WRAP, merge="A3:A3")
put("B3", "Mr. Prashant Phadatare\n(Indus Belting And Industrial Equipments)", F_BLOCK, WRAP, merge="B3:C3")
put("A4", "Attn.:", F_LBL)
put("B4", "Mr. Prashant", F_BLOCK, WRAP, merge="B4:C4")
put("A5", "Add.:", F_LBL)
put("B5", "Raigad, Maharashtra, India\n[confirm full address & consignee before PI final]", F_BLOCK, WRAP, merge="B5:C5")
put("A6", "FROM :", F_LBL)
put("B6", "ATS INTERNATIONAL TRADING", F_BLOCK, WRAP, merge="B6:C6")
put("A7", "ISSUE DATE:", F_LBL)
put("B7", "2026-11-09", F_BLOCK, WRAP, merge="B7:C7")

# ---- 右：单据信息 ----
put("I3", "PI No. :", F_LBL, WRAP, merge="I3:J3")
put("K3", "PI-ATS-20261109-IN01", F_BLOCK, WRAP, merge="K3:L3")
put("I4", "PRICE TERM :", F_LBL, WRAP, merge="I4:J4")
put("K4", "Delivered to Buyer's Forwarder Warehouse in China\n(Incoterms 2020, DAP inland China point)", F_BLOCK, WRAP, merge="K4:L4")
put("I5", "PAYMENT TERM :", F_LBL, WRAP, merge="I5:J5")
put("K5", "100% T/T advance\n(bank details below)", F_BLOCK, WRAP, merge="K5:L5")
put("I6", "PO No. :", F_LBL, WRAP, merge="I6:J6")
put("K6", "-", F_BLOCK, WRAP, merge="K6:L6")
put("I7", "QO No. :", F_LBL, WRAP, merge="I7:J7")
put("K7", "-", F_BLOCK, WRAP, merge="K7:L7")

# ---- 标题 ----
put("A8", "PROFORMA INVOICE", F_SEC, Alignment(vertical="center", horizontal="center"), merge="A8:L8", border=True)

# ---- 表头 ----
put("A9", "S/N", F_HEAD, WRAP_C, merge="A9:A10", border=True, fill=HEAD_FILL)
put("B9", "PRODUCT DESCRIPTION & TECHNICAL SPECIFICATIONS", F_HEAD, WRAP_C, merge="B9:H10", border=True, fill=HEAD_FILL)
put("I9", "QTY", F_HEAD, WRAP_C, merge="I9:I10", border=True, fill=HEAD_FILL)
put("J9", "UNIT PRICE\n(USD)", F_HEAD, WRAP_C, merge="J9:J10", border=True, fill=HEAD_FILL)
put("K9", "AMOUNT\n(USD)", F_HEAD, WRAP_C, merge="K9:K10", border=True, fill=HEAD_FILL)
put("L9", "Reference Photo", F_HEAD, WRAP_C, merge="L9:L10", border=True, fill=HEAD_FILL)

# ---- 明细行 1（主产品；价格 PENDING） ----
desc1 = (
    "Electromagnetic fail-safe holding brake (travel brake) for electric pedestrian stacker\n"
    "Applicable model: Toyota / BT Staxio SWE120 (buyer confirmed, per OEM part number below)\n"
    "OEM part number reference: 7535891 (buyer-supplied)\n"
    "Voltage: DC 24 V; connector: 2-pin waterproof plug (buyer's photos match 2-pin wedge-lock type)\n"
    "Torque / power / coil resistance: as per OEM specification (to be confirmed against nameplate sample)\n"
    "Neutral white-box aftermarket replacement, no OEM logo (IP-safe)\n"
    "HS code: 8505.90 (electromagnetic brakes / parts) - final classification subject to destination customs"
)
put("A11", 1, F_BLOCK, WRAP_C, border=True)
put("B11", desc1, F_BLOCK, WRAP, merge="B11:H11", border=True)
put("I11", 1, F_BLOCK, WRAP_C, border=True)
put("J11", "PENDING", F_BLOCK, WRAP_C, border=True, fill=PEND_FILL)
put("K11", "PENDING", F_BLOCK, WRAP_C, border=True, fill=PEND_FILL)
put("L11", None, F_BLOCK, WRAP_C, border=True)

# ---- 明细行 2（备选：摩擦盘，参考件，可删） ----
desc2 = (
    "[Optional line - delete if not ordered] Friction disc with internal spline\n"
    "OEM part number reference: 7537910 type (to be confirmed against sample)\n"
    "Neutral white-box aftermarket replacement, no OEM logo\n"
    "HS code: 8431.20 / 8505.90 - subject to destination customs"
)
put("A12", 2, F_BLOCK, WRAP_C, border=True)
put("B12", desc2, F_BLOCK, WRAP, merge="B12:H12", border=True)
put("I12", "-", F_BLOCK, WRAP_C, border=True)
put("J12", "PENDING", F_BLOCK, WRAP_C, border=True, fill=PEND_FILL)
put("K12", "PENDING", F_BLOCK, WRAP_C, border=True, fill=PEND_FILL)
put("L12", "-", F_BLOCK, WRAP_C, border=True)

# ---- 合计 ----
put("A13", "TOTAL (USD)", F_LBL, WRAP_C, merge="A13:J13", border=True)
put("K13", "PENDING", F_LBL, WRAP_C, border=True, fill=PEND_FILL)
put("L13", "-", F_BLOCK, WRAP_C, border=True)

# ---- Remarks ----
put("A14", "Remarks:", F_LBL, WRAP)
remarks = [
    "1. Currency: USD.",
    "2. All terms and clauses stipulated in this proforma invoice will be treated as valid and accepted if ATS has not received the feedback or confirmation from the Buyer within (3) working days.",
    "3. Brand name: neutral packing, no OEM logos (aftermarket replacement parts).",
    "4. Lead time: within [PENDING] days upon receipt of advance payment.",
    "5. Packing: standard export carton, suitable for air/courier shipment to buyer's forwarder warehouse in China.",
    "6. Interest: monthly interest will be assessed in addition to the original price on any late payment, calculated at 1% of the overdue amount per month.",
    "7. Prices are valid for [PENDING] days and subject to final confirmation at the time of order.",
]
r = 15
for t in remarks:
    ws.merge_cells(f"A{r}:L{r}")
    put(f"A{r}", t, F_BLOCK, WRAP, border=True)
    r += 1

# ---- 银行块 ----
bank = (
    "BENEFICIARY: ATS INTERNATIONAL TRADING (Wuhan Aitesi Import & Export Trading Co., Ltd.)\n"
    "BANK: China Merchants Bank, Wuhan Branch\n"
    "BANK ADDRESS: Economic Development Zone Sub-branch, China Merchants Bank, Wuhan\n"
    "SWIFT Code: CMBCCNBS101  [verify before first remittance]\n"
    "ACCOUNT NO. (USD): 127923485732000\n"
    "BENEFICIARY ADDRESS: " + OFFICIAL_ADDR
)
ws.merge_cells("A22:L22")
put("A22", bank, F_BANK, WRAP, border=True)

put("A23", "8. The attached terms and conditions stipulated hereinafter (\"T&C\"), if any, are an integral part of this PI. "
           "Should any conflict arise, the related terms in the T&C shall prevail.", F_BLOCK, WRAP, merge="A23:L23")

# ---- 行高 ----
ws.row_dimensions[1].height = 30
ws.row_dimensions[2].height = 30
ws.row_dimensions[8].height = 26
for rr in (11, 12):
    ws.row_dimensions[rr].height = 118
ws.row_dimensions[22].height = 92

# ---- 参考照片 ----
if os.path.exists(PHOTO):
    img = XLImage(PHOTO)
    img.width, img.height = 110, 110
    ws.add_image(img, "L11")

# ---- 断言 ----
pend = sum(1 for row in ws.iter_rows(min_row=1, max_row=23, max_col=12) for c in row if c.value == "PENDING")
assert pend == 5, f"PENDING 计数异常: {pend} (期望 5: J11/K11/J12/K12/K13)"
assert any("7535891" in str(c.value) for row in ws.iter_rows() for c in row if c.value), "缺少件号"
assert any("CMBCCNBS101" in str(c.value) for row in ws.iter_rows() for c in row if c.value), "缺少银行信息"
assert any("+86 152 8265 1307" in str(c.value) for row in ws.iter_rows() for c in row if c.value), "缺少 Cooper 联系方式"
assert not any("15927204010" in str(c.value) or "atsj123@qq.com" in str(c.value)
               for row in ws.iter_rows() for c in row if c.value), "旧模板联系方式残留"

wb.save(OUT)
print("SAVED:", OUT)
print("PASS: PENDING=5, 件号/银行/联系方式断言通过, 无旧联系方式残留")
