# -*- coding: utf-8 -*-
"""生成视觉重构版极简 PI v2（印度 Prashant / SWE120 刹车）— Swiss Style × ATS 品牌蓝。

对照《00_PI视觉重构方案_20261109.md》执行。
- 价格与交期未锁：PENDING 由条件格式驱动，填入数字自动恢复白底
- 校验条件格式：合计 != 行项合计 → 红字；金额命中 911/666/1313 → 红字
- 单页保障：行高预算 + fitToHeight=1（缩放 ≥92%）
- 对外件纯英文：A21 断言 ASCII
旧版移入 _历史/ 可回滚。
"""
import os
import shutil
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.properties import PageSetupProperties

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(HERE, "PI-ATS-20261109-IN01_极简PI_印度Prashant_SWE120刹车.xlsx")
NEW = os.path.join(HERE, "PI-ATS-20261109-IN01_极简PI_印度Prashant_SWE120刹车_v2.xlsx")
HIST = os.path.join(HERE, "_历史")
PHOTO = os.path.join(HERE, "_assets", "alicdn_7535891_ref.png")

# ---------- 色彩令牌（方案 §二） ----------
BRAND = "132442"
INK = "1F2328"
META = "6B7280"
LINE = "C9D2DE"
PANEL = "F5F7FA"
PENDING_BG = "E9EEF5"
WHITE = "FFFFFF"
WHITE_FILL = PatternFill("solid", fgColor=WHITE)
PANEL_FILL = PatternFill("solid", fgColor=PANEL)
PENDING_FILL = PatternFill("solid", fgColor=PENDING_BG)
BRAND_FILL = PatternFill("solid", fgColor=BRAND)
RED_FONT = Font(name="Calibri", size=10, bold=True, color="8B1E2D")

# ---------- 字体令牌（方案 §三，仅 400/700 两档字重） ----------
F_H1 = Font(name="Calibri", size=20, bold=True, color=BRAND)
F_CN = Font(name="Calibri", size=10, color=INK)
F_H2 = Font(name="Calibri", size=13, bold=True, color=BRAND)
F_H3 = Font(name="Calibri", size=11, bold=True, color=INK)
F_META = Font(name="Calibri", size=9, color=META)
F_META_B = Font(name="Calibri", size=9, bold=True, color=META)
F_LABEL = Font(name="Calibri", size=9, bold=True, color=META)
F_BODY = Font(name="Calibri", size=10, color=INK)
F_SMALL = Font(name="Calibri", size=9.5, color=INK)
F_TH = Font(name="Calibri", size=9.5, bold=True, color=WHITE)
F_HM = Font(name="Calibri", size=10, bold=True, color=INK)
F_AMT = Font(name="Calibri", size=10, bold=True, color=BRAND)
F_TOTAL = Font(name="Calibri", size=11, bold=True, color=INK)

A_L = Alignment(horizontal="left", vertical="center", wrap_text=True)
A_LT = Alignment(horizontal="left", vertical="top", wrap_text=True)
A_C = Alignment(horizontal="center", vertical="center", wrap_text=True)
A_R = Alignment(horizontal="right", vertical="center")

THIN_LINE = Border(bottom=Side(style="thin", color=LINE))
TOT_LINE = Border(top=Side(style="medium", color=BRAND))

wb = Workbook()
ws = wb.active
ws.title = "Proforma Invoice"
ws.sheet_properties.tabColor = BRAND
ws.sheet_view.showGridLines = False

for col in "ABCDEFGHIJKL":
    ws.column_dimensions[col].width = 8.0

def put(coord, value, font=F_BODY, align=A_L, fill=None, border=None):
    c = ws[coord]
    c.value = value
    c.font = font
    c.alignment = align
    if fill is not None:
        c.fill = fill
    if border is not None:
        c.border = border
    return c

def merge_put(rng, value, font=F_BODY, align=A_L, fill=None, border=None):
    ws.merge_cells(rng)
    return put(rng.split(":")[0], value, font, align, fill, border)

def hline(row, color=LINE, style="thin"):
    for col in "ABCDEFGHIJKL":
        ws[f"{col}{row}"].border = Border(bottom=Side(style=style, color=color))

# ================= r1–5 抬头带（不对称双栏，全部左对齐） =================
ws.row_dimensions[1].height = 26
ws.row_dimensions[2].height = 14
ws.row_dimensions[3].height = 16
ws.row_dimensions[4].height = 24
ws.row_dimensions[5].height = 24
merge_put("A1:G1", "ATS INTERNATIONAL TRADING", F_H1)
merge_put("A2:F2", "武汉艾特斯进出口贸易有限公司", F_CN)
merge_put("A3:F3", "Technical Sales Director · Cooper Chen", F_META_B)
merge_put("A4:F4", "Tel / WhatsApp: +86 152 8265 1307", F_META)
merge_put("A5:F5", "Email: cooper.c@atstrading.cn", F_META)

merge_put("H1:L1", "PROFORMA INVOICE", F_H2, A_L)
merge_put("H2:L2", "PI-ATS-20261109-IN01", F_H2, A_L)
merge_put("H3:L3", "Currency: USD  ·  Issue date: 2026-11-09", F_META)
merge_put("G4:L5",
          "Room 2, 9th Floor, Building 5, Plot B, Shimao Shili Xinghe (Residential & Commercial Project), "
          "No.27 Zuoling Avenue, East Lake High-tech Development Zone, Wuhan City, Hubei Province, P.R.China",
          F_META, A_LT)
hline(6)

# ================= r7–10 双栏信息网格 =================
merge_put("A7:F7", "BUYER", F_LABEL)
merge_put("A8:F8", "Mr. Prashant Phadatare · Indus Belting And Industrial Equipments", F_BODY)
merge_put("A9:F9", "Raigad, Maharashtra, India", F_BODY)
merge_put("A10:F10", "Full delivery address & consignee: to be provided by buyer", F_META)
ws["A10"].comment = Comment("买家地址待其提供后回填；OSINT 推断地址不进单据（买家档案口径）", "CooperChen")

merge_put("H7:L7", "PRICE TERM", F_LABEL)
merge_put("H8:L8", "Delivered to Buyer's Forwarder Warehouse in China (Incoterms 2020)", F_BODY)
merge_put("H9:L9", "PAYMENT TERM: 100% T/T advance (bank details below)", F_BODY)
merge_put("H10:L10", "PO No. / QO No.: -", F_META)

hline(11)

# ================= r12 表头带 =================
ws.row_dimensions[12].height = 20
merge_put("A12:A12", "NO.", F_TH, A_C, BRAND_FILL)
merge_put("B12:F12", "PRODUCT DESCRIPTION & TECHNICAL SPECIFICATIONS", F_TH, A_L, BRAND_FILL)
merge_put("G12:G12", "QTY", F_TH, A_C, BRAND_FILL)
merge_put("H12:I12", "UNIT PRICE (USD)", F_TH, A_L, BRAND_FILL)
merge_put("J12:K12", "AMOUNT (USD)", F_TH, A_L, BRAND_FILL)
merge_put("L12:L12", "PHOTO", F_TH, A_C, BRAND_FILL)

# ================= r13–17 条目区（价格列纵向成块） =================
ws.row_dimensions[13].height = 48
ws.row_dimensions[14].height = 40
ws.row_dimensions[15].height = 72
ws.row_dimensions[16].height = 26
ws.row_dimensions[17].height = 52
put("A13", "01", F_HM, A_C)
merge_put("B13:F13", "Electromagnetic fail-safe holding brake (travel brake) — complete assembly", F_HM)
put("G13", 1, F_HM, A_C)
merge_put("H13:I15", "PENDING", F_AMT, A_C, PENDING_FILL)
merge_put("J13:K15", "PENDING", F_AMT, A_C, PENDING_FILL)
if os.path.exists(PHOTO):
    from openpyxl.drawing.image import Image as XLImage
    img = XLImage(PHOTO)
    img.width, img.height = 58, 58
    ws.add_image(img, "L13")

merge_put("B14:F14",
          "Applicable model: Toyota / BT Staxio SWE120 (buyer confirmed). "
          "OEM part No. reference: 7535891 (Supersedes / Compatible with 7524283).",
          F_SMALL, A_LT)
merge_put("B15:F15",
          "Voltage: DC 24 V; 2-pin waterproof connector (per buyer's photos). "
          "Torque / power / coil resistance: per OEM spec, to be confirmed against nameplate sample. "
          "Neutral white-box aftermarket, no OEM logo (IP-safe). HS 8505.90 — subject to destination customs.",
          F_SMALL, A_LT)

put("A16", "02", F_HM, A_C)
merge_put("B16:F16", "Friction disc with internal spline [optional — delete if not ordered]", F_HM)
put("G16", "-", F_HM, A_C)
merge_put("H16:I17", "PENDING", F_AMT, A_C, PENDING_FILL)
merge_put("J16:K17", "PENDING", F_AMT, A_C, PENDING_FILL)
merge_put("B17:F17",
          "OEM part No. reference: 7537910 type (to be confirmed against sample). "
          "Neutral white-box aftermarket, no OEM logo. HS 8431.20 / 8505.90 — subject to destination customs.",
          F_SMALL, A_LT)

ws["H13"].comment = Comment(
    "填价规则：\n1) 底牌未锁绝不报价——先拿艾瑞宋建玲副厂回价(目标500-650元)\n2) 汇率按 6.6 口径折算\n"
    "3) 金额去装饰性 .00（420.00→420），实小数照写\n4) 回避 911/666/1313 等禁忌数字\n5) J20 = J13 + J16", "CooperChen")
ws["H16"].comment = Comment("可选行：买家未确认订购前保留 PENDING；如删除本行，请同步更新合计校验范围。", "CooperChen")
ws["B14"].comment = Comment(
    "件号口径：7535891(新款) 替代 7524283(老款)，两号通用；互换性以实物核对为准。\n"
    "买家原话 break coil，实拍为总成 → 单据一律锚定 complete brake assembly。", "CooperChen")

# ================= r19–21 合计带 =================
hline(19)
for col in "ABCDEFGHIJKL":  # 先整行刷边框再合并，杜绝断口
    ws[f"{col}20"].border = TOT_LINE
ws.row_dimensions[20].height = 22
merge_put("A20:E20", "TOTAL AMOUNT", F_TOTAL, A_L)
put("F20", "USD", F_META_B, A_L)
merge_put("H20:I20", None)
merge_put("J20:K20", "PENDING", F_AMT, A_R, PENDING_FILL)
merge_put("A21:L21",
          "TOTAL = sum of line unit price x qty; auto-check on entry (mismatch shows in red). "
          "Prices are subject to final confirmation at the time of order.",
          F_META, A_LT)
ws.row_dimensions[21].height = 24

# ================= r22–29 REMARKS =================
merge_put("A22:L22", "REMARKS", F_H3)
ws.row_dimensions[22].height = 14
remarks = [
    ("01", "Currency: USD.", 14),
    ("02", "All terms and clauses stipulated in this proforma invoice will be treated as valid and accepted if ATS has not received the feedback or confirmation from the Buyer within (3) working days.", 24),
    ("03", "Brand name: neutral packing, no OEM logos (aftermarket replacement parts).", 14),
    ("04", "Lead time: [PENDING] days upon receipt of advance payment.", 14),
    ("05", "Packing: standard export carton, suitable for air/courier shipment to buyer's forwarder warehouse in China.", 24),
    ("06", "Interest: monthly interest will be assessed in addition to the original price on any late payment, calculated at 1% of the overdue amount per month.", 24),
    ("07", "Prices are valid for [PENDING] days and subject to final confirmation at the time of order.", 14),
]
r = 23
for num, text, h in remarks:
    put(f"A{r}", num, F_META_B, Alignment(horizontal="left", vertical="top"))
    merge_put(f"B{r}:L{r}", text, F_SMALL, A_LT)
    ws.row_dimensions[r].height = h
    r += 1

# ================= r30–35 BANK DETAILS 浅底面板 =================
br = 30
merge_put(f"A{br}:L{br}", "BANK DETAILS", F_H3, fill=PANEL_FILL)
ws.row_dimensions[br].height = 14
bank_rows = [
    ("BENEFICIARY", "ATS INTERNATIONAL TRADING (Wuhan Aitesi Import & Export Trading Co., Ltd.)", 20),
    ("BANK", "China Merchants Bank, Wuhan Branch — Economic Development Zone Sub-branch", 20),
    ("SWIFT", "CMBCCNBS101", 13),
    ("ACCOUNT (USD)", "127923485732000", 13),
    ("ADDRESS", "Room 2, 9th Floor, Building 5, Plot B, Shimao Shili Xinghe (Residential & Commercial Project), No.27 Zuoling Avenue, East Lake High-tech Development Zone, Wuhan, Hubei, P.R.China", 26),
]
for i, (k, v, h) in enumerate(bank_rows, start=1):
    rr = br + i
    merge_put(f"A{rr}:B{rr}", k, F_META_B, A_LT, PANEL_FILL)
    merge_put(f"C{rr}:L{rr}", v, F_SMALL, A_LT, PANEL_FILL)
    ws.row_dimensions[rr].height = h
ws["A33"].comment = Comment("SWIFT 沿用旧模板值（CMBCCNBS101），首次收款前务必与银行回单复核。", "CooperChen")

# ================= r36 页脚 =================
ws.row_dimensions[36].height = 13
merge_put("A36:L36",
          "ATS INTERNATIONAL TRADING · www.atstrading.cn · This proforma invoice is subject to our final confirmation. · 2026-11-09",
          F_META)

# ================= 冻结与打印适配（单页保障） =================
ws.freeze_panes = "A13"
ws.page_setup.orientation = "portrait"
ws.page_setup.paperSize = 9  # A4
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 1
ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
ws.page_margins.left = ws.page_margins.right = 0.5
ws.page_margins.top = ws.page_margins.bottom = 0.6
ws.print_area = "A1:L36"
ws.print_title_rows = "12:12"

# ================= 条件格式（交互反馈；红字规则先注册=高优先级，防被 ISNUMBER 规则压住） =================
pend_cells = ["H13", "J13", "H16", "J16", "J20"]
ws.conditional_formatting.add(
    "J20",
    FormulaRule(
        formula=["AND(ISNUMBER($J$20), ROUND($J$20 - ($H$13*$G$13 + IF(ISNUMBER($G$16),$H$16*$G$16,0)), 2) <> 0)"],
        font=RED_FONT, stopIfTrue=False))
for cell in pend_cells:
    ws.conditional_formatting.add(
        cell,
        FormulaRule(
            formula=[f"AND(ISNUMBER({cell}), OR({cell}=911, {cell}=666, {cell}=1313, ROUND({cell},0)=911))"],
            font=RED_FONT, stopIfTrue=False))
for cell in pend_cells:
    ws.conditional_formatting.add(
        cell,
        FormulaRule(formula=[f"ISNUMBER({cell})"],
                    font=Font(name="Calibri", size=10, bold=True, color=INK),
                    fill=WHITE_FILL, stopIfTrue=False))

# ================= 断言 =================
pend = sum(1 for row in ws.iter_rows(min_row=1, max_row=36, max_col=12) for c in row if c.value == "PENDING")
assert pend == 5, f"PENDING 计数 {pend} != 5"
assert all((ws.column_dimensions[c].width or 0) == 8.0 for c in "ABCDEFGHIJKL"), "列宽未统一 8.0"
assert ws.sheet_view.showGridLines is False
assert ws.freeze_panes == "A13"
assert ws.page_setup.fitToWidth == 1 and ws.page_setup.fitToHeight == 1, "fitTo 未设为 1x1"
assert str(ws.print_title_rows).endswith("12"), "打印标题行未设"
n_comments = sum(1 for row in ws.iter_rows() for c in row if c.comment)
assert n_comments >= 5, f"批注数 {n_comments} < 5"
n_cf = len(list(ws.conditional_formatting))
assert n_cf >= 2
assert "7535891" in str(ws["B14"].value)
assert "CMBCCNBS101" in str(ws["C33"].value)
assert "+86 152 8265 1307" in str(ws["A4"].value)
assert "ATS INTERNATIONAL TRADING" in str(ws["A1"].value)
a21 = str(ws["A21"].value)
assert "sum of line unit price" in a21 and all(ord(ch) < 128 for ch in a21), "A21 必须为纯英文说明"
assert not any("15927204010" in str(c.value) or "atsj123@qq.com" in str(c.value)
               for row in ws.iter_rows() for c in row if c.value), "旧模板联系方式残留"
total_h = sum((ws.row_dimensions[rr].height or 15) for rr in range(1, 37))
assert total_h <= 820, f"页面总高 {total_h}pt 超限（fitToHeight 缩放将低于 92%）"

os.makedirs(HIST, exist_ok=True)
if os.path.exists(OLD):
    dst = os.path.join(HIST, "PI-ATS-20261109-IN01_极简PI_印度Prashant_SWE120刹车（重构前基线）.xlsx")
    if not os.path.exists(dst):
        shutil.move(OLD, dst)
        print("ARCHIVED old ->", dst)

wb.save(NEW)
print("SAVED:", NEW)
print(f"PASS: PENDING=5 | 列宽统一8.0 | 网格线关 | 冻结A13 | fit 1x1 | 行高预算 {total_h}pt | 批注={n_comments} | 条件格式区域={n_cf}")
