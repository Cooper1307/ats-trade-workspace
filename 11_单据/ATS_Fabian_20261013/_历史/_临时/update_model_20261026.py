# -*- coding: utf-8 -*-
"""按 10/26 实际进展更新财务模型：打包实测尺寸、品牌费证据、独立30%反推、待确认项。"""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

P = r"D:\MyData\projects\01-活跃项目\07_外贸业务\11_单据\ATS_Fabian_20261013\CO01_订单财务核算与风险模型.xlsx"
wb = openpyxl.load_workbook(P)

BOLD = Font(bold=True)
WRAP = Alignment(wrap_text=True, vertical="top")
YELLOW = PatternFill("solid", fgColor="FFF2CC")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

# ---------- 页3 运费测算：按最终合并打包实测校准 ----------
ws = wb["运费测算"]
ws["B4"] = 104          # 长
ws["B5"] = 44           # 宽
ws["B6"] = 47           # 高
ws["B7"] = 31.5         # 实重
ws["E4"] = "两块合并打包实测，深圳福永仓"
ws["E7"] = "合并打包实称 31.5kg（拆箱单块 33.3kg）"
# 计费重进位规则改为四舍五入至 0.5（校准中领实际按 43.0 计，ceil 会虚高 0.5KG）
ws["B14"] = "=ROUND(MAX(B7,B12)*2,0)/2"
ws["E14"] = "取实重与材积重较大者，四舍五入至 0.5（校准 43.0）"
ws["B11"] = 1.6208
ws["E11"] = "反推值：账单实收 442 ÷ 基数 272.7；实际燃油率待中领书面确认"
ws["A27"] = (
    "口径说明：本页按两块合并打包实测 104×44×47cm / 实重 31.5kg 校准，材积重 43.01kg、"
    "围长 286cm，三项附加费条件（围长≥260 / 实重>24 / 材积>32）全部命中。以计费重 43.0KG 计，"
    "主运费 ¥3,246.50 + 附加费基数 ¥272.70 = ¥3,519.20，账单实收 ¥3,688.50，差 ¥169.30，"
    "倒推附加费计收倍率 1.6208——即账单实际的附加费或燃油口径高于公开规则，须索取计费明细"
    "（重量来源、燃油率、附加费计收次数）后回填 B11 复核。"
)

# ---------- 页4 风险矩阵：更新 R-08 依据 + 追加二期风险 ----------
ws = wb["履约风险与置信度字典"]
ws["C10"] = "对账单结算重 43KG；合并打包实重仅 31.5KG，超重全部来自材积（43.01KG），附加费 ¥442 无明细"
ws["D10"] = "较规则测算高 ¥169.30；单件附加费实收为基数 1.62 倍，二期按此预提"
ws["E10"] = "已要求一次性报价，并索取重量、燃油率、附加费计收次数明细后复核议价"

rows = [
    ("R-09", "二期打包", "仓库为省事把 2 块梯级拆成 2 箱",
     "单箱材积 33.3KG，两箱合计 66.7KG，运费反增约 ¥1,786，直接由盈转亏",
     "书面钉死：两块扣合缠膜合并成一箱，出库前拍照上秤；拆箱视为违规操作",
     "10/26 仓库实测与试装结论", "97%"),
    ("R-10", "品牌费", "梯级被渠道按 Mitsubishi 品牌货加收 ¥3/kg（最低 ¥80）",
     "43KG × ¥3 = ¥129，吃掉本单 0.4 个百分点净利",
     "龙诺陈总 10/26 14:57 确认实物仅有模具钢印号、无 Mitsubishi 字样与 Logo，按中性普货申报；要求货代入库开箱验货后书面确认",
     "龙诺微信群 10/26 14:57 原话：就是钢印号 其它的没有", "92%"),
    ("R-11", "货代报价", "货代分次报价，附加费/超规费/品牌费在下单后才出现",
     "首单已致缺口 ¥512.72；二期若重演，运费缓冲 $684 可能被打穿",
     "发货前要求一次性书面列明全部费用项并封顶；未事先申报的费用不认",
     "中领 10/26 沟通记录", "95%"),
]
r = 11
for code, node, event, impact, plan, basis, conf in rows:
    vals = [code, node, event, impact, plan, basis, conf]
    for i, v in enumerate(vals, start=1):
        c = ws.cell(row=r, column=i, value=v)
        c.alignment = WRAP
        c.border = BOX
    r += 1

# ---------- 页5 第二单：备注修正 + 品牌费证据 + 独立30%反推 ----------
ws = wb["第二单成本利润核算"]
ws["E8"] = "龙诺陈总 10/26 12:11 确认 2 块 ¥1,300"
ws["E11"] = "预提缓冲：实物无 Mitsubishi Logo（仅钢印号），争取按中性普货免收"
ws["C11"] = "CNY"

ws["A51"] = "独立口径 · 本单独自达到 30% 净利的反推定价"
ws["A51"].font = BOLD
heads = ["项目", "数值", "单位", "口径 / 公式", "说明"]
for i, h in enumerate(heads, start=1):
    c = ws.cell(row=52, column=i, value=h)
    c.font = BOLD
    c.border = BOX

lines = [
    ("本单人民币成本合计", "=B22", "CNY", "采购+短驳+运费+品牌费", 0),
    ("折算美元成本", "=B53/B7", "USD", "÷ 安全汇率", 0),
    ("独立 30% 所需营收", "=B54/0.67", "USD", "成本 ÷ (0.97 − 0.30)", 0),
    ("对应 PI 总额（含补款）", "=B55+B6", "USD", "本单营收 + 上单补款 76", 0),
    ("与现报价差额", "=B56-B17", "USD", "正数=现报价低于独立 30% 所需", 0),
]
r = 53
for name, formula, unit, note, _ in lines:
    ws.cell(row=r, column=1, value=name)
    ws.cell(row=r, column=2, value=formula)
    ws.cell(row=r, column=3, value=unit)
    ws.cell(row=r, column=4, value=note)
    for i in range(1, 6):
        ws.cell(row=r, column=i).border = BOX
    r += 1
ws["C58"] = ""
ws["A58"] = "结论"
ws["A58"].font = BOLD
ws["B58"] = "现报价 $1,180 的 30.26% 含上单补款 $76；剔除补款后本单自身仅 25.67%。若要求本单独立即达 30%，PI 需开至 $1,251.37。"
ws["B58"].alignment = WRAP

ws["A60"] = "发货前必须锁死的三件事（未确认前不得安排出库）"
ws["A60"].font = BOLD
todo = [
    ("1", "中领第二单正式报价", "Lulu 已答应当日核价，目前 ¥3,688.50 仍沿用上单数据",
     "拿到书面总价（含超规、品牌、燃油）后回填 B10"),
    ("2", "品牌费是否免收", "龙诺确认无 Logo，可主张按中性普货申报", "免收则 B11 归零，净利 +¥129"),
    ("3", "合并打包确认", "必须两块一箱，严禁拆箱", "出库前拍照上秤，尺寸超 104×44×47 即预警"),
]
r = 61
for no, item, status, action in todo:
    ws.cell(row=r, column=1, value=no)
    ws.cell(row=r, column=2, value=item)
    ws.cell(row=r, column=3, value=status)
    ws.cell(row=r, column=4, value=action)
    for i in range(1, 6):
        c = ws.cell(row=r, column=i)
        c.border = BOX
        c.alignment = WRAP
    r += 1

# ---------- 页2 说明行更新 ----------
ws2 = wb["汇率敏感性压力测试"]
ws2["A11"] = (
    "说明：净结汇 = (813.50 − 24.41 平台费) × 汇率；总成本直接引用工作表1 F24，避免两处口径漂移。"
    "包裹A 已按合并打包实测 104×44×47cm / 实重 31.5kg（材积 43.01kg）校准，计费重 43.0KG 与账单一致；"
    "若中领复核后下调结算重，总成本相应改善。"
)

try:
    wb.save(P)
    print("saved", P)
except PermissionError:
    alt = P.replace(".xlsx", "_new.xlsx")
    wb.save(alt)
    print("locked, saved to", alt)
