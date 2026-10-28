# -*- coding: utf-8 -*-
"""ATS-CO-20261013-CO01 订单财务模型生成器 (openpyxl) — v3.2

改动要点：
1. 汇率基准换为 CFETS 官方 2026-10-23 中间价 1 USD = 6.7180（原 6.7208 实为 10/19 价）；
2. 包裹 B 按 4PX 实扣 ¥116.04（计费重 0.767KG）入账；
3. 版式重做：固定列宽、分块斑马纹、冻结窗格、打印适配、风险置信度配色。
"""
import os

import openpyxl
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------- 配色 ----------------
C_NAVY = "1F3864"
C_BLUE = "2E5496"
C_BAND = "F4F7FB"
C_ACCENT = "DCE6F1"
C_LINE = "BFC9D9"
C_LOSS_BG, C_LOSS_FG = "FCE4E4", "9C0006"
C_GAIN_BG, C_GAIN_FG = "E2F0D9", "1E6B34"
C_WARN_BG, C_WARN_FG = "FFF2CC", "8A6100"
C_MUTED = "6E7B8B"

FONT_NAME = "微软雅黑"


def build_full_financial_model():
    wb = openpyxl.Workbook()

    f_title = Font(name=FONT_NAME, size=14, bold=True, color="FFFFFF")
    f_header = Font(name=FONT_NAME, size=10, bold=True, color="FFFFFF")
    f_body = Font(name=FONT_NAME, size=10, color="262626")
    f_body_b = Font(name=FONT_NAME, size=10, bold=True, color="1F3864")
    f_small = Font(name=FONT_NAME, size=8, color=C_MUTED)
    f_loss = Font(name=FONT_NAME, size=11, bold=True, color=C_LOSS_FG)
    f_gain = Font(name=FONT_NAME, size=10, bold=True, color=C_GAIN_FG)

    fill_title = PatternFill("solid", start_color=C_NAVY)
    fill_head = PatternFill("solid", start_color=C_BLUE)
    fill_band = PatternFill("solid", start_color=C_BAND)
    fill_accent = PatternFill("solid", start_color=C_ACCENT)
    fill_loss = PatternFill("solid", start_color=C_LOSS_BG)
    fill_gain = PatternFill("solid", start_color=C_GAIN_BG)

    thin = Side(style="thin", color="DCE2EC")
    med = Side(style="medium", color=C_LINE)
    box = Border(left=thin, right=thin, top=thin, bottom=thin)

    al_c = Alignment(horizontal="center", vertical="center", wrap_text=True)
    al_l = Alignment(horizontal="left", vertical="center", wrap_text=True)
    al_r = Alignment(horizontal="right", vertical="center", wrap_text=False)

    # =====================================================================
    # 工作表 1：财务核算全盘模型
    # =====================================================================
    ws = wb.active
    ws.title = "财务核算全盘模型"
    ws.sheet_properties.tabColor = C_NAVY
    ws.sheet_view.showGridLines = False

    widths = {"A": 13, "B": 44, "C": 9, "D": 15, "E": 30, "F": 16, "G": 25}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v

    ws.merge_cells("A1:G1")
    ws["A1"] = "ATS 哥伦比亚首单 · 全息财务收支精算表    PI-ATS-20261013-CO01    DAP Barranquilla"
    ws["A1"].font = f_title
    ws["A1"].fill = fill_title
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 42

    heads = ["类别", "明细科目 / 规格", "币种", "原始数值", "核算口径与公式", "折合人民币", "数据来源与置信度"]
    for i, h in enumerate(heads, 1):
        c = ws.cell(row=2, column=i, value=h)
        c.font, c.fill, c.alignment = f_header, fill_head, al_c
        c.border = Border(left=thin, right=thin, top=thin, bottom=med)
    ws.row_dimensions[2].height = 30

    # (类别, 科目, 币种, 原始值, 口径, RMB, 来源, 行样式)
    # 行样式: r=收入 n=普通 s=小计 k=关键（净结汇/总成本） p=净利 m=利润率
    rows = [
        ("外币收入", "货梯通用控制板 FSZ 系列", "USD", 55.25, "合同单价 × 汇率", "=D3*D$18", "PI 合同约定", "r"),
        ("外币收入", "别墅梯微机板 ATS-EC500 2026版", "USD", 78.25, "合同单价 × 汇率", "=D4*D$18", "PI 合同约定", "r"),
        ("外币收入", "三菱铝合金梯级 J619001A201B × 2", "USD", 190.00, "合同单价 $95 × 2", "=D5*D$18", "PI 合同约定", "r"),
        ("外币收入", "国际综合特快航空运费（代收）", "USD", 490.00, "包干运费，非我方利润", "=D6*D$18", "买家已付，100%", "r"),
        ("收入合计", "订单总营收 Gross Revenue", "USD", "=SUM(D3:D6)", "买家实际支付总额", "=D7*D$18", "阿里信保锁定", "s"),
        ("平台费用", "信保交易服务费 3.0%", "USD", "=ROUND(D7*0.03,2)", "总营收 × 3% = $24.41", "=-D8*D$18", "平台规则扣缴", "n"),
        ("净结汇", "净结汇到账外汇现金", "USD", "=D7-D8", "总营收 − 平台费", "=D9*D$18", "可用外汇中枢", "k"),
        None,
        ("国内成本", "FSZ 货梯控制板采购款", "RMB", 260.00, "智翔工控 杨总", 260.00, "采购协议锁定", "n"),
        ("国内成本", "ATS-EC500 别墅梯板采购款", "RMB", 480.00, "山东临沂 吴进山", 480.00, "现货已验毕", "n"),
        ("国内成本", "三菱梯级 2 块采购货款", "RMB", 1300.00, "湖州龙诺 陈总（含木架）", 1300.00, "Max 已代付", "n"),
        ("国内成本", "安能跨省短驳运费差额", "RMB", 80.00, "湖州 → 深圳福永仓", 80.00, "Cooper 微信垫付", "n"),
        ("成本小计", "国内硬件及前程物流合计", "RMB", "", "四项加总", "=SUM(F11:F14)", "刚性支出", "s"),
        None,
        ("国际物流", "包裹A 梯级 · 结算重量", "KG", 43.00, "对账单结算重（现场 40.5）", "=D17", "中领对账单 ZLQQ900049521", "n"),
        ("基准汇率", "CFETS 中间价 USD/CNY", "FX", 6.7180, "2026-10-23 官方公布", "", "外汇局 671.80/100USD", "n"),
        ("国际物流", "包裹A 梯级 · FedEx 主运费", "RMB", 75.50, "43kg × ¥75.5/kg", "=D17*D19", "中领 Lulu 协议价", "n"),
        ("国际物流", "包裹A 梯级 · 超长超重附加费", "RMB", 442.00, "账单倒挤，含燃油（规则见运费测算页）", 442.00, "对账单实收，待索取明细", "n"),
        ("国际物流", "包裹B 板子 · 4PX 专线小包", "RMB", 116.04, "0.767kg：运费 92.04 + 挂号 24.00", 116.04, "10/22 22:39 已扣费", "n"),
        ("运费小计", "国际干线及末端配送合计", "RMB", "", "三项加总", "=F19+F20+F21", "实际运费成本", "s"),
        None,
        ("经营汇总", "总运营成本支出", "RMB", "", "国内成本 + 国际运费", "=F15+F22", "全口径成本", "k"),
        ("财务指标", "账面毛利（未扣国际运费）", "RMB", "", "净结汇 − 国内硬件成本", "=F9-F15", "含代收运费，非真实毛利", "n"),
        ("财务指标", "本单净现金流 Net Profit", "RMB", "", "净结汇 − 全部支出", "=F9-F24", "本单最终损益", "p"),
        ("利润率", "销售净利润率", "%", "", "净现金流 ÷ 净结汇", "=F26/F9", "首单获客模型", "m"),
        ("校验参考", "纯硬件货值进销毛利", "RMB", "=(813.5-490)*D18", "(货值 $323.50 × 汇率) − 硬件成本", "=D28-F15", "剔除代收运费口径", "v"),
        ("校验参考", "纯硬件货值毛利率", "%", "", "硬件毛利 ÷ 货值收入", "=F28/D28", "真实进销差价率", "v"),
        ("净利瀑布", "运费代收与实际支出差额", "RMB", "=D6*D18", "$490 折算 − 运费小计", "=D30-F22", "4PX 实扣后口径", "v"),
    ]

    r = 3
    for row in rows:
        if row is None:
            ws.row_dimensions[r].height = 7
            for c in range(1, 8):
                cell = ws.cell(row=r, column=c)
                cell.fill = PatternFill("solid", start_color="FFFFFF")
                cell.border = Border()
            r += 1
            continue

        cat, name, cur, raw, basis, rmb, src, style = row
        ws.row_dimensions[r].height = 24
        band = fill_band if (r % 2 == 0) else PatternFill("solid", start_color="FFFFFF")
        if style in ("s", "k"):
            band = fill_accent

        vals = [cat, name, cur, raw, basis, rmb, src]
        for i, v in enumerate(vals, 1):
            c = ws.cell(row=r, column=i, value=v)
            c.border = box
            c.fill = band
            if i == 1:
                c.font, c.alignment = (f_body_b if style in ("s", "k", "p") else f_body), al_c
            elif i == 2:
                c.font, c.alignment = (f_body_b if style in ("s", "k", "p") else f_body), al_l
            elif i == 3:
                c.font, c.alignment = f_body, al_c
            elif i in (4, 6):
                c.font, c.alignment = f_body, al_r
            elif i == 5:
                c.font, c.alignment = (Font(name=FONT_NAME, size=9, color="595959")), al_l
            else:
                c.font, c.alignment = Font(name=FONT_NAME, size=9, color=C_MUTED), al_c

        ws.cell(row=r, column=4).number_format = "0.0000" if cur == "FX" else "#,##0.00"
        ws.cell(row=r, column=6).number_format = "#,##0.00"
        if style == "m":
            ws.cell(row=r, column=6).number_format = "0.00%"
        if style in ("s", "k"):
            for c in range(1, 8):
                ws.cell(row=r, column=c).border = Border(left=thin, right=thin, top=thin,
                                                         bottom=Side(style="medium", color=C_LINE))
        if style == "p":
            ws.cell(row=r, column=6).fill = fill_loss
            ws.cell(row=r, column=6).font = f_loss
        if style == "v":
            ws.cell(row=r, column=6).font = f_gain if r in (28, 30) else Font(name=FONT_NAME, size=9, color=C_MUTED)
        r += 1

    ws["F28"].font = f_gain
    ws["F29"].number_format = "0.00%"
    ws["F29"].font = Font(name=FONT_NAME, size=9, color=C_MUTED)
    ws["F30"].font = f_loss

    note_r = r + 1
    ws.merge_cells(start_row=note_r, start_column=1, end_row=note_r, end_column=7)
    nc = ws.cell(row=note_r, column=1)
    nc.value = ("口径说明 ①汇率：中国外汇交易中心 2026-10-23 中间价 1 USD = 6.7180（外汇局 100 USD = 671.80），"
                "原用 6.7208 为 10/19 中间价。②包裹A 按中领 10/26 对账单入账：结算重 43KG × ¥75.5 + 附加费 442.00 "
                "= ¥3,688.50（原按 40.5KG + AHS ¥180 测算为 ¥3,237.75，低估 ¥450.75）；包裹B 4PX 计费重 0.767KG，"
                "运费 92.04 + 挂号 24.00 = 116.04。③第 25 行“账面毛利”含代收运费 $490，不代表真实毛利；"
                "真实损益看第 26 行，硬件真实进销毛利见第 28–29 行。")
    nc.font = f_small
    nc.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws.row_dimensions[note_r].height = 58

    ws.freeze_panes = "A3"
    ws.print_area = f"A1:G{note_r}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "1:2"

    # =====================================================================
    # 工作表 2：汇率敏感性压力测试
    # =====================================================================
    ws2 = wb.create_sheet(title="汇率敏感性压力测试")
    ws2.sheet_properties.tabColor = C_BLUE
    ws2.sheet_view.showGridLines = False

    for k, v in {"A": 22, "B": 16, "C": 17, "D": 18, "E": 18, "F": 17, "G": 13, "H": 16}.items():
        ws2.column_dimensions[k].width = v

    ws2.merge_cells("A1:H1")
    ws2["A1"] = "汇率波动走廊 · 压力测试（净结汇 789.09 USD，总成本 ¥5,924.54）"
    ws2["A1"].font = f_title
    ws2["A1"].fill = fill_title
    ws2["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[1].height = 42

    heads2 = ["汇率情景", "USD/CNY", "营收折人民币", "扣3%后净结汇", "总成本", "净现金流", "净利润率", "偏离官方中间价"]
    for i, h in enumerate(heads2, 1):
        c = ws2.cell(row=2, column=i, value=h)
        c.font, c.fill, c.alignment = f_header, fill_head, al_c
        c.border = Border(left=thin, right=thin, top=thin, bottom=med)
    ws2.row_dimensions[2].height = 30

    scen = [
        ("极端升值 −1.0%", 6.6500),
        ("官方中间价 10/23", 6.7180),
        ("ATS 核算底线", 6.7300),
        ("温和贬值 +1.2%", 6.8000),
        ("较大贬值 +2.7%", 6.9000),
    ]
    for i, (label, fx) in enumerate(scen):
        r = 3 + i
        ws2.row_dimensions[r].height = 26
        ws2.cell(row=r, column=1, value=label).font = f_body_b if "官方" in label else f_body
        ws2.cell(row=r, column=2, value=fx).number_format = "0.0000"
        ws2.cell(row=r, column=3, value=f"=813.5*B{r}").number_format = "#,##0.00"
        ws2.cell(row=r, column=4, value=f"=789.09*B{r}").number_format = "#,##0.00"
        ws2.cell(row=r, column=5, value="='财务核算全盘模型'!F24").number_format = "#,##0.00"
        ws2.cell(row=r, column=6, value=f"=D{r}-E{r}").number_format = "#,##0.00"
        ws2.cell(row=r, column=7, value=f"=F{r}/D{r}").number_format = "0.00%"
        ws2.cell(row=r, column=8, value=f"=B{r}/6.718-1").number_format = "+0.00%;-0.00%;0.00%"
        for c in range(1, 9):
            cell = ws2.cell(row=r, column=c)
            cell.border = box
            cell.alignment = al_l if c == 1 else al_c
            if cell.font.name != FONT_NAME:
                cell.font = f_body
        for c in (3, 4, 5, 6):
            ws2.cell(row=r, column=c).alignment = al_r
        if "官方" in label:
            for c in range(1, 9):
                ws2.cell(row=r, column=c).fill = fill_accent
            ws2.cell(row=r, column=1).font = f_body_b

    ws2.conditional_formatting.add(
        "F3:F7",
        ColorScaleRule(start_type="num", start_value=-700, start_color="F8B4B4",
                       mid_type="num", mid_value=-350, mid_color="FDE9E9",
                       end_type="num", end_value=0, end_color="FFFFFF"),
    )

    # 盈亏平衡
    ws2.row_dimensions[9].height = 30
    ws2.merge_cells("A9:A9")
    ws2["A9"] = "盈亏平衡汇率"
    ws2["B9"] = "='财务核算全盘模型'!F24/789.09"
    ws2["B9"].number_format = "0.0000"
    ws2["C9"] = "=B9/$B$4-1"
    ws2["C9"].number_format = "+0.00%"
    ws2.merge_cells("D9:H9")
    ws2["D9"] = "净利 = 0 的临界汇率；官方中间价需再贬值 11.76%（升至 7.5081）才能打平，当前距平衡点 0.79 元"
    for c in range(1, 9):
        cell = ws2.cell(row=9, column=c)
        cell.fill = fill_loss
        cell.border = Border(left=thin, right=thin, top=med, bottom=med)
        cell.alignment = al_l if c in (1, 4) else al_c
        cell.font = Font(name=FONT_NAME, size=10, bold=(c <= 3), color=C_LOSS_FG)
    ws2["D9"].font = Font(name=FONT_NAME, size=9, color=C_LOSS_FG)

    ws2.merge_cells("A11:H11")
    ws2["A11"] = ("说明：净结汇 = (813.50 − 24.41 平台费) × 汇率；总成本直接引用工作表1 F24，避免两处口径漂移。"
                  "若中领复核后将结算重回调至现场实测 40.5KG（主运费 ¥3,057.75），总成本降至 ¥5,735.79，"
                  "各档净现金流相应改善 ¥188.75。")
    ws2["A11"].font = f_small
    ws2["A11"].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws2.row_dimensions[11].height = 34

    ws2.freeze_panes = "A3"

    # =====================================================================
    # 工作表 3：运费测算（FedEx 超长超重附加费规则）
    # =====================================================================
    wf = wb.create_sheet(title="运费测算")
    wf.sheet_properties.tabColor = "2E6E6B"
    wf.sheet_view.showGridLines = False
    for k, v in {"A": 24, "B": 16, "C": 12, "D": 34, "E": 26}.items():
        wf.column_dimensions[k].width = v

    wf.merge_cells("A1:E1")
    wf["A1"] = "FedEx 运费测算 · 计费重与附加费规则（改黄色格即可复算下一票）"
    wf["A1"].font = f_title
    wf["A1"].fill = fill_title
    wf["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    wf.row_dimensions[1].height = 42

    heads_f = ["参数 / 计算项", "数值", "单位", "规则与说明", "本单取值来源"]
    for i, h in enumerate(heads_f, 1):
        c = wf.cell(row=2, column=i, value=h)
        c.font, c.fill, c.alignment = f_header, fill_head, al_c
        c.border = Border(left=thin, right=thin, top=thin, bottom=med)
    wf.row_dimensions[2].height = 30

    # (行号, 项目, 值/公式, 单位, 说明, 来源, 样式)  样式: i=输入 c=计算 t=触发 s=小计
    frows = [
        (3, "件数", 1, "件", "同一票货物件数，附加费按件计收", "对账单 1 件", "i"),
        (4, "长", 102, "cm", "现场打包实测", "深圳福永仓 16:17", "i"),
        (5, "宽", 47, "cm", "", "", "i"),
        (6, "高", 42, "cm", "", "", "i"),
        (7, "实重 Gross Weight", 33.0, "kg", "拆木方后称重", "仓库实称", "i"),
        (8, "协议单价", 75.50, "元/kg", "中领 Lulu 协议价", "协议报价", "i"),
        (9, "材积除数", 5000, "", "长×宽×高 ÷ 5000", "渠道标准", "i"),
        (10, "附加费单价", 272.70, "元/件", "超长 / 超重 / 超材积，每件每次", "渠道规则", "i"),
        (11, "燃油系数", 1.00, "倍", "1.00 = 不含燃油；按中领月度公布值填写", "待中领确认", "i"),
        (12, "材积重", "=ROUND(B4*B5*B6/B9,2)", "kg", "长×宽×高 ÷ 5000", "计算值", "c"),
        (13, "围长", "=B4+B5*2+B6*2", "cm", "长 + 宽×2 + 高×2", "计算值", "c"),
        (14, "计费重", "=ROUNDUP(MAX(B7,B12)*2,0)/2", "kg", "取实重与材积重较大者，进位至 0.5", "计算值", "c"),
        (15, "触发 ① 围长 ≥ 260", '=IF(B13>=260,"是","否")', "", "围长达标即收附加费", "判定", "t"),
        (16, "触发 ② 实重 > 24", '=IF(B7>24,"是","否")', "", "单件实重超 24kg 即收", "判定", "t"),
        (17, "触发 ③ 材积重 > 32", '=IF(B12>32,"是","否")', "", "长×宽×高÷5000 超 32kg 即收", "判定", "t"),
        (18, "附加费计费件数", '=B3*IF(OR(B15="是",B16="是",B17="是"),1,0)', "件", "任一条件命中即按件计 1 次", "计算值", "c"),
        (19, "主运费", "=B14*B8", "元", "计费重 × 协议单价", "计算值", "c"),
        (20, "附加费", "=B10*B11*B18", "元", "单价 × 燃油 × 件数", "计算值", "c"),
        (21, "测算运费合计", "=B19+B20", "元", "主运费 + 附加费", "计算值", "s"),
    ]
    for r, name, val, unit, desc, src, style in frows:
        wf.row_dimensions[r].height = 24
        band = fill_band if style in ("c", "t") else PatternFill("solid", start_color="FFFFFF")
        if style == "s":
            band = fill_accent
        for c, v in enumerate([name, val, unit, desc, src], 1):
            cell = wf.cell(row=r, column=c, value=v)
            cell.border = box
            cell.fill = band
            cell.font = f_body_b if (c == 1 and style in ("i", "s")) else (
                Font(name=FONT_NAME, size=9, color=C_MUTED) if c in (4, 5)
                else Font(name=FONT_NAME, size=10, color="262626"))
            cell.alignment = al_r if c == 2 else (al_c if c == 3 else al_l)
        if style == "i":
            wf.cell(row=r, column=2).fill = PatternFill("solid", start_color="FFF2CC")
        wf.cell(row=r, column=2).number_format = "#,##0.00"
        if name == "件数":
            wf.cell(row=r, column=2).number_format = "0"
        if name == "围长":
            wf.cell(row=r, column=2).number_format = "#,##0.0"
        if style == "t":
            wf.cell(row=r, column=2).alignment = al_c
        if style == "s":
            for c in range(1, 6):
                wf.cell(row=r, column=c).border = Border(left=thin, right=thin, top=thin,
                                                         bottom=Side(style="medium", color=C_LINE))
            wf.cell(row=r, column=2).font = f_body_b

    # 对账单核对
    wf.merge_cells("A23:E23")
    wf["A23"] = "对账单核对"
    wf["A23"].font = f_body_b
    wf["A23"].fill = fill_accent
    wf["A23"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    wf.row_dimensions[23].height = 26

    chk = [
        (24, "对账单金额", 3688.50, "元", "原单号 ZLQQ900049521，1 件 43KG", "10/26 对账单"),
        (25, "测算 − 账单", "=B21-B24", "元", "负值表示账单高于测算", "计算值"),
        (26, "账单反推燃油系数", "=IF(B18=0,0,(B24-B19)/(B10*B18))", "倍", "按本页 40.5KG 口径倒推", "计算值"),
    ]
    for r, name, val, unit, desc, src in chk:
        wf.row_dimensions[r].height = 24
        for c, v in enumerate([name, val, unit, desc, src], 1):
            cell = wf.cell(row=r, column=c, value=v)
            cell.border = box
            cell.font = f_body_b if c == 1 else Font(name=FONT_NAME, size=10, color="262626")
            cell.alignment = al_r if c == 2 else (al_c if c == 3 else al_l)
        wf.cell(row=r, column=2).number_format = "#,##0.00##"

    wf.merge_cells("A27:E27")
    wf["A27"] = ("口径冲突提示：按本页 40.5KG 测算，账单高出 ¥630.75，倒推燃油系数 2.3132；若以账单结算重 43KG 计，"
                 "主运费 ¥3,246.50，倒推系数 1.6208。两者不一致，说明账单至少有一项未按上述规则出具，"
                 "需索取计费明细（重量来源、燃油率、附加费计收次数）后回填 B11 复核。")
    wf["A27"].font = Font(name=FONT_NAME, size=9, color="9C3B3B")
    wf["A27"].fill = fill_loss
    wf["A27"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    wf.row_dimensions[27].height = 52
    wf.freeze_panes = "A3"

    # =====================================================================
    # 工作表 4：履约风险与置信度字典
    # =====================================================================
    ws3 = wb.create_sheet(title="履约风险与置信度字典")
    ws3.sheet_properties.tabColor = "9C3B3B"
    ws3.sheet_view.showGridLines = False

    for k, v in {"A": 10, "B": 15, "C": 36, "D": 30, "E": 36, "F": 26, "G": 13}.items():
        ws3.column_dimensions[k].width = v

    ws3.merge_cells("A1:G1")
    ws3["A1"] = "全生命周期风险矩阵 · 哥伦比亚电梯配件订单"
    ws3["A1"].font = f_title
    ws3["A1"].fill = fill_title
    ws3["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws3.row_dimensions[1].height = 42

    heads3 = ["代号", "流程节点", "风险事件与诱因", "财务 / 时效冲击", "防御与兜底预案", "事实依据", "置信度"]
    for i, h in enumerate(heads3, 1):
        c = ws3.cell(row=2, column=i, value=h)
        c.font, c.fill, c.alignment = f_header, fill_head, al_c
        c.border = Border(left=thin, right=thin, top=thin, bottom=med)
    ws3.row_dimensions[2].height = 30

    risks = [
        ("R-01", "国内仓重组", "木框未按 102×47×42cm 打紧，材积突破 45KG", "每超 1KG 多付 ¥75.50，直接吃穿毛利", "两块扣合嵌套 + 缠膜，打完拍照上秤再打单", "深圳仓 16:17 实测", 96),
        ("R-02", "深港干线", "香港枢纽周末换单报关停摆", "轨迹停滞 48h，买家误判虚假发货", "提前发“周一早班货机锁定”话术", "FedEx 港站排班惯例", 99),
        ("R-03", "目的港清关", "计费重被误读为接近 50KG", "DIAN 转一般贸易，产生 $200–300 杂费", "面单标注实重 33.0KG（Gross < 50KG）", "Decreto 1165 简易快件条款", 95),
        ("R-04", "现场接线", "未短接 XCM / X21 致 STOP 假死", "误判主板故障，触发平台质量纠纷", "箱内西语指南红字标注 MUST JUMPER XCM & X21", "ATS-EC500 电气原理图", 97),
        ("R-05", "末端缴税", "买家未及时缴 19% IVA 致派送滞留", "拖慢签收，延长 $813.50 解冻周期", "落地 BAQ 当天 WhatsApp 推送缴税指引", "DIAN 代征规则 / PI 条款 6", 91),
        ("R-06", "二期沉淀", "拿到图纸后跳单找本地二道贩子", "丢失 2 块踏板与奥的斯抱闸的高毛利", "图纸按采购进度分批释放，绑定长期采购", "Fabián 历史对话", 88),
        ("R-07", "内部报销", "Cooper 垫付 ¥80 安能运费未平账", "个人垫资沉淀，账目核对摩擦", "凭微信凭证 + 订单号走小微项目报销", "内部现金流 SOP", 100),
        ("R-08", "运费对账", "对账单结算重 43KG，现场实测 40.5KG，附加费 ¥442 无明细", "较测算高 ¥450.75，净亏扩至 −¥623.43", "索取计费明细与称重凭证，按协议条款复核后议价", "对账单 ZLQQ900049521", 100),
    ]

    for i, (code, node, event, impact, plan, src, conf) in enumerate(risks):
        r = 3 + i
        ws3.row_dimensions[r].height = 54
        band = fill_band if i % 2 else PatternFill("solid", start_color="FFFFFF")
        for c, v in enumerate([code, node, event, impact, plan, src, f"{conf}%"], 1):
            cell = ws3.cell(row=r, column=c, value=v)
            cell.border = box
            cell.fill = band
            cell.font = f_body_b if c == 1 else Font(name=FONT_NAME, size=9, color="262626")
            cell.alignment = al_c if c in (1, 7) else Alignment(horizontal="left", vertical="center", wrap_text=True)
        tag = ws3.cell(row=r, column=7)
        if conf >= 95:
            tag.fill, tag.font = fill_gain, Font(name=FONT_NAME, size=10, bold=True, color=C_GAIN_FG)
        elif conf >= 90:
            tag.fill, tag.font = PatternFill("solid", start_color=C_WARN_BG), Font(name=FONT_NAME, size=10, bold=True, color=C_WARN_FG)
        else:
            tag.fill, tag.font = fill_loss, Font(name=FONT_NAME, size=10, bold=True, color=C_LOSS_FG)

    ws3.freeze_panes = "A3"

    # =====================================================================
    # 工作表 5：第二单成本利润核算（2 块三菱梯级 · 空运）
    # =====================================================================
    w4 = wb.create_sheet(title="第二单成本利润核算")
    w4.sheet_properties.tabColor = "3E7096"
    w4.sheet_view.showGridLines = False
    for k, v in {"A": 27, "B": 15, "C": 12, "D": 27, "E": 15}.items():
        w4.column_dimensions[k].width = v

    fill_input = PatternFill("solid", start_color="FFF2CC")

    def bar(row, text):
        w4.merge_cells(start_row=row, start_column=1, end_row=row, end_column=5)
        c = w4.cell(row=row, column=1, value=text)
        c.font = Font(name=FONT_NAME, size=10, bold=True, color="FFFFFF")
        c.fill = fill_head
        c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        w4.row_dimensions[row].height = 24

    def spacer(row):
        w4.row_dimensions[row].height = 7

    w4.merge_cells("A1:E1")
    w4["A1"] = "第二单 · 2 块三菱梯级（空运 FedEx）成本利润核算    黄色格可改，其余自动重算"
    w4["A1"].font = f_title
    w4["A1"].fill = fill_title
    w4["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    w4.row_dimensions[1].height = 42

    for i, h in enumerate(["项目", "数值", "单位", "口径 / 公式", "备注"], 1):
        c = w4.cell(row=2, column=i, value=h)
        c.font, c.fill, c.alignment = f_header, fill_head, al_c
        c.border = Border(left=thin, right=thin, top=thin, bottom=med)
    w4.row_dimensions[2].height = 30

    inputs = [
        (3, "梯级报价单价", 210.00, "USD/块", "对客报价", "确保30%净利底线", "0.00"),
        (4, "数量", 2, "块", "买家指定 2 块", "J619001A201B，30°，卡扣", "0"),
        (5, "空运运费报价", 684.00, "USD", "对客收取", "实付+品牌+包装+5KG预备", "0.00"),
        (6, "上单运费补款", 76.00, "USD", "买家主动认领", "10/26 11:09 WhatsApp", "0.00"),
        (7, "结算汇率（安全）", 6.6000, "CNY/USD", "较中间价低 1.8%，含汇兑缓冲", "换日需更新", "0.0000"),
        (8, "梯级采购成本", 1300.00, "CNY", "湖州龙诺，2 块", "待复confirmation", "0.00"),
        (9, "国内短驳", 80.00, "CNY", "湖州→深圳福永，按上单口径", "安能快运差额", "0.00"),
        (10, "FedEx 实际运费", 3688.50, "CNY", "上单账单 ZLQQ900049521", "43KG，含附加费", "0.00"),
        (11, "品牌附加费（中领 ¥3/kg）", 129.00, "CNY", "43KG × ¥3，最低 ¥80", "上次免收，本次预提", "0.00"),
    ]
    for r, name, val, unit, basis, memo, fmt in inputs:
        w4.row_dimensions[r].height = 24
        for c, v in enumerate([name, val, unit, basis, memo], 1):
            cell = w4.cell(row=r, column=c, value=v)
            cell.border = box
            cell.font = f_body_b if c == 1 else (
                Font(name=FONT_NAME, size=9, color=C_MUTED) if c in (4, 5)
                else Font(name=FONT_NAME, size=10, color="262626"))
            cell.alignment = al_r if c == 2 else (al_c if c == 3 else al_l)
        w4.cell(row=r, column=2).number_format = fmt
        w4.cell(row=r, column=2).fill = fill_input

    spacer(12)
    bar(13, "收入端")
    rev_rows = [
        (14, "货值收入", "=B3*B4", "USD", "单价 × 数量", "f"),
        (15, "运费收入", "=B5", "USD", "对客收取空运费", "f"),
        (16, "上单运费补款", "=B6", "USD", "补第一单缺口", "f"),
        (17, "总收入", "=SUM(B14:B16)", "USD", "三项合计", "s"),
        (18, "信保服务费 3%", "=ROUND(B17*0.03,2)", "USD", "平台按订单全额扣点", "f"),
        (19, "净收入", "=B17-B18", "USD", "总收入 − 平台费", "s"),
    ]
    spacer(20)
    bar(21, "成本端")
    cost_rows = [
        (22, "成本合计", "=B8+B9+B10+B11", "CNY", "采购 + 短驳 + 运费 + 包装", "f"),
        (23, "折美元", "=B22/B7", "USD", "人民币成本 ÷ 汇率", "f"),
        (24, "总成本", "=B23+B18", "USD", "含平台费", "f"),
        (25, "净利", "=B17-B24", "USD", "总收入 − 总成本", "p"),
        (26, "净利率", "=B25/B17", "%", "净利 ÷ 总收入", "m"),
    ]

    for group in (rev_rows, cost_rows):
        for r, name, formula, unit, basis, style in group:
            w4.row_dimensions[r].height = 24
            for c, v in enumerate([name, formula, unit, basis, ""], 1):
                cell = w4.cell(row=r, column=c, value=v)
                cell.border = box
                cell.font = f_body_b if (c == 1 and style in ("s", "p")) else (
                    Font(name=FONT_NAME, size=9, color=C_MUTED) if c in (4, 5)
                    else Font(name=FONT_NAME, size=10, color="262626"))
                cell.alignment = al_r if c == 2 else (al_c if c == 3 else al_l)
            w4.cell(row=r, column=2).number_format = "0.00%" if style == "m" else "#,##0.00"
            if style in ("s", "p"):
                for c in range(1, 6):
                    w4.cell(row=r, column=c).fill = fill_accent
            if style == "p":
                w4.cell(row=r, column=2).fill = fill_loss
                w4.cell(row=r, column=2).font = f_loss

    spacer(27)
    bar(28, "三种口径（别混着看）")
    for i, h in enumerate(["口径", "收入 USD", "成本 USD", "净利 USD", "净利率"], 1):
        c = w4.cell(row=29, column=i, value=h)
        c.font = Font(name=FONT_NAME, size=9, bold=True, color="FFFFFF")
        c.fill = fill_head
        c.alignment = al_c
        c.border = box
    views = [
        (30, "单看本单（不含补款）", "=B17-B16", "=B23+ROUND((B17-B16)*0.03,2)", "本单自身盈利能力"),
        (31, "含补款（本单收款）", "=B17", "=B24", "含代收的上单缺口"),
        (32, "两单合计", "=813.5+B17", "=5924.54/B7+ROUND(813.5*0.03,2)+B24", "含第一单 −92.80"),
    ]
    for r, name, f_rev, f_cost, memo in views:
        w4.row_dimensions[r].height = 24
        w4.cell(row=r, column=1, value=name).font = f_body_b
        w4.cell(row=r, column=2, value=f_rev).number_format = "#,##0.00"
        w4.cell(row=r, column=3, value=f_cost).number_format = "#,##0.00"
        w4.cell(row=r, column=4, value=f"=B{r}-C{r}").number_format = "#,##0.00"
        w4.cell(row=r, column=5, value=f"=D{r}/B{r}").number_format = "0.00%"
        for c in range(1, 6):
            cell = w4.cell(row=r, column=c)
            cell.border = box
            if cell.font.name != FONT_NAME:
                cell.font = Font(name=FONT_NAME, size=10, color="262626")
            cell.alignment = al_l if c in (1, 5) else al_r
        w4.cell(row=r, column=4).font = f_body_b

    spacer(33)
    bar(34, "敏感性（改上方输入后自动重算）")
    for i, h in enumerate(["情景", "汇率", "成本 CNY", "净利 USD", "净利率"], 1):
        c = w4.cell(row=35, column=i, value=h)
        c.font = Font(name=FONT_NAME, size=9, bold=True, color="FFFFFF")
        c.fill = fill_head
        c.alignment = al_c
        c.border = box

    scen = [
        (36, "基准", "=B7", "=B22"),
        (37, "人民币升到 6.55", 6.55, "=B22"),
        (38, "人民币升到 6.50", 6.50, "=B22"),
        (39, "人民币升到 6.45", 6.45, "=B22"),
        (40, "运费 +2KG", "=B7", "=B22+151"),
        (41, "运费 +5KG", "=B7", "=B22+377.5"),
        (42, "采购涨到 1500", "=B7", "=B22+200"),
        (43, "加木箱 / 包装 150", "=B7", "=B22+150"),
        (44, "最差组合 6.45 + 5KG + 150", 6.45, "=B22+527.5"),
    ]
    for r, name, fx, cost in scen:
        w4.row_dimensions[r].height = 22
        w4.cell(row=r, column=1, value=name).font = Font(name=FONT_NAME, size=9, color="262626")
        w4.cell(row=r, column=2, value=fx).number_format = "0.0000"
        w4.cell(row=r, column=3, value=cost).number_format = "#,##0.00"
        w4.cell(row=r, column=4, value=f"=$B$17-C{r}/B{r}-$B$18").number_format = "#,##0.00"
        w4.cell(row=r, column=5, value=f"=D{r}/$B$17").number_format = "0.00%"
        for c in range(1, 6):
            cell = w4.cell(row=r, column=c)
            cell.border = box
            cell.alignment = al_l if c == 1 else al_r
        if r == 36:
            for c in range(1, 6):
                w4.cell(row=r, column=c).fill = fill_accent
        if r == 44:
            w4.cell(row=r, column=4).font = f_loss

    spacer(45)
    bar(46, "盈亏平衡点")
    for r, name, formula, fmt, memo in [
        (47, "汇率平衡点（净利 = 0）", "=B22/(B17-B18)", "0.0000", "人民币需升至此价才归零"),
        (48, "运费可上涨空间", "=(B17-B18)*B7-B22", "#,##0.00", "人民币"),
        (49, "折合计费重上浮", "=B48/75.5", "0.00", "KG，超过即亏"),
    ]:
        w4.row_dimensions[r].height = 24
        w4.cell(row=r, column=1, value=name).font = f_body_b
        w4.cell(row=r, column=2, value=formula).number_format = fmt
        w4.cell(row=r, column=3, value="CNY" if r == 48 else ("KG" if r == 49 else "CNY/USD")).alignment = al_c
        w4.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
        w4.cell(row=r, column=4, value=memo).font = Font(name=FONT_NAME, size=9, color=C_MUTED)
        for c in range(1, 6):
            w4.cell(row=r, column=c).border = box
        w4.cell(row=r, column=2).alignment = al_r

    w4.freeze_panes = "A3"

    out = os.path.join(BASE_DIR, "CO01_订单财务核算与风险模型.xlsx")
    try:
        wb.save(out)
    except PermissionError:
        alt = out.replace(".xlsx", "_new.xlsx")
        wb.save(alt)
        print(f"目标文件被占用，已另存: {alt}")
        raise SystemExit(0)
    print(f"已生成: {out}")
    return out


if __name__ == "__main__":
    build_full_financial_model()





