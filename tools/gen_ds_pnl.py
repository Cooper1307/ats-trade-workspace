#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 ATS-DW100-280 驱动轮「成本—利润—杂费—成本控制」测算表（xlsx）。

版式原则（2026-11-02 用户要求重做）
----------------------------------
一张主表从上往下读，顺序就是生意顺序：
  ① 收入  →  ② 成本  →  ③ 杂费  →  ④ 利润  →  ⑤ 成本控制范围
五个场景横向并排（首单 8 件 / 100 件 / 300 件现价 / 300 件改后 / 500 件），
一眼看出「哪个量赚、哪个量亏、要做到 20%/30% 厂价得压到多少」。

三张表：
  1. 一页看懂   —— 主表，损益式
  2. 参数       —— 唯一输入区，改这里全表联动
  3. 压价对照   —— 厂价 vs 净利率的两列对照，用来看谈判落在哪

口径
----
* 汇率：用户 2026-11-02 定，内部精算一律 **6.6**（实盘 CFETS 6.7146；报价单 FX Base 6.7208，不追溯）
* 平台费：3.0%（实测 27.64 / 921.20）
* 对客价：报价单/PI v1.2（8 件 42.65；100 件 36.98；300 件 34.85 为已发现价，39.35 为改后目标价）
* 厂价：博盛 2026-10-19 13:29 微信成交（打样 270 / 批量 240 / 模具 1800，含税 13%）

用法
----
    python tools/gen_ds_pnl.py
    python tools/gen_ds_pnl.py --out <路径.xlsx>
"""
from __future__ import annotations

import argparse
import pathlib

from openpyxl import Workbook
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "11_单据" / "DS_CarWash" / "03_成本测算" / "ATS-DW100-280_成本收入利润_20261102.xlsx"

NAVY = "1F3864"
HDR_FILL = PatternFill("solid", fgColor=NAVY)
SEC_FILL = PatternFill("solid", fgColor="D9E2F3")
TOTAL_FILL = PatternFill("solid", fgColor="FFF2CC")
GOOD_FILL = PatternFill("solid", fgColor="E2EFDA")
BAD_FILL = PatternFill("solid", fgColor="FCE4D6")
HDR_FONT = Font(bold=True, color="FFFFFF", size=10)
SEC_FONT = Font(bold=True, size=11, color=NAVY)
TITLE_FONT = Font(bold=True, size=15, color=NAVY)
NOTE_FONT = Font(italic=True, size=9, color="808080")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
MONEY = '#,##0;[Red]-#,##0'
MONEY2 = '#,##0.00;[Red]-#,##0.00'
PCT = '0.0%'

SCENARIOS = [
    # (列, 表头, 数量, 对客单价, 是否含运费收入, 是否打样)
    ("C", "首单 8 件\n(现单 DAP)", 8, 42.65, True, True),
    ("D", "100 件\n@36.98 (已发)", 100, 36.98, False, False),
    ("E", "300 件\n@34.85 (现价)", 300, 34.85, False, False),
    ("F", "300 件\n@39.35 (改后)", 300, 39.35, False, False),
    ("G", "500 件\n@39.35 (年框)", 500, 39.35, False, False),
]


def main() -> None:
    ap = argparse.ArgumentParser(description="生成 DS 驱动轮损益表（阅读优先版）")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()

    # ============ 参数 ============
    p = wb.active
    p.title = "参数"
    p["A1"] = "参数（只改这一页，主表自动重算）"
    p["A1"].font = TITLE_FONT
    p["A2"] = "🔒 内部件，含厂价与利润，严禁外发"
    p["A2"].font = NOTE_FONT

    p["A4"], p["B4"], p["C4"] = "项目", "值", "说明"
    for c in ("A4", "B4", "C4"):
        p[c].fill = HDR_FILL
        p[c].font = HDR_FONT
        p[c].border = BOX

    params = [
        ("汇率 USD→CNY", 6.6, "用户 2026-11-02 定，精算一徾 6.6（实盘 6.7146，报价单 6.7208 不追溯）"),
        ("平台服务费率", 0.03, "阿里信保实测 27.64 / 921.20 = 3.0%"),
        ("打样厂价 (CNY/件)", 270, "博盛微信成交价，含税 13%"),
        ("批量厂价 (CNY/件)", 240, "同上（原报价 300）"),
        ("模具费 (CNY/套)", 1800, "专属双腔模，归 ATS"),
        ("对客到门运费 (USD)", 294.80, "PI v1.2 明细行 3"),
        ("运费实付 (USD)", 208, "【待核】旧档口径，货代确认后改本格"),
        ("是否取得 13% 专票", "是", "是 / 否；「是」时批量成本 ÷1.13（出口退税前提）"),
        ("批量成本 (CNY/件，含税票处理)", '=IF(B12="是",B8/1.13,B8)', "自动计算，勿手改"),
        ("出口杂费 (CNY/单)", 0, "报关/港杂/银行费，暂计 0，待实报"),
        ("模具对客收费 (USD)", 285, "PI 一次性模具费，对客属收入；成本端另计 1800 CNY"),
    ]
    for i, (name, val, note) in enumerate(params, start=5):
        p.cell(row=i, column=1, value=name).border = BOX
        c = p.cell(row=i, column=2, value=val)
        c.border = BOX
        c.font = Font(bold=True)
        p.cell(row=i, column=3, value=note).border = BOX
        p.cell(row=i, column=3).alignment = Alignment(wrap_text=True)
    p["B5"].number_format = "0.0000"
    p["B6"].number_format = PCT
    for r in (7, 8, 9, 10, 11, 13, 14):
        p[f"B{r}"].number_format = MONEY
    p["B12"].fill = PatternFill("solid", fgColor="FFF2CC")
    p["B11"].fill = BAD_FILL
    p.column_dimensions["A"].width = 30
    p.column_dimensions["B"].width = 14
    p.column_dimensions["C"].width = 62

    # ============ 一页看懂（主表） ============
    s = wb.create_sheet("一页看懂", 0)
    s["A1"] = "ATS-DW100-280 驱动轮 · 成本 / 利润 / 杂费 / 成本控制"
    s["A1"].font = TITLE_FONT
    s["A2"] = "读法：从上往下就是一笔生意的顺序。第一行是量，最后一段是「要做到目标利润，成本最多能给多少」。汇率按 6.6。"
    s["A2"].font = NOTE_FONT

    hdr_row = 4
    s.cell(row=hdr_row, column=1, value="项目")
    for col, head, *_ in SCENARIOS:
        s[f"{col}{hdr_row}"] = head
    for j in range(1, 7):
        c = s.cell(row=hdr_row, column=j)
        c.fill = HDR_FILL
        c.font = HDR_FONT
        c.border = BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    s.row_dimensions[hdr_row].height = 34

    def section(row: int, text: str) -> None:
        s.cell(row=row, column=1, value=text)
        for j in range(1, 7):
            s.cell(row=row, column=j).fill = SEC_FILL
            s.cell(row=row, column=j).border = BOX
        s.cell(row=row, column=1).font = SEC_FONT

    def line(row: int, label: str, fmt: str | None = MONEY, bold: bool = False, fill: PatternFill | None = None) -> None:
        c0 = s.cell(row=row, column=1, value=label)
        c0.border = BOX
        if bold:
            c0.font = Font(bold=True)
        for j in range(2, 7):
            c = s.cell(row=row, column=j)
            if fmt:
                c.number_format = fmt
            c.border = BOX
            if bold:
                c.font = Font(bold=True)
            if fill:
                c.fill = fill

    R = dict(qty=7, price=8, rev_goods=9, rev_freight=10, rev_usd=11, rev_cny=12,
             plant_unit=15, plant_cost=16, mold=17, mold_credit=18, freight_cost=19, cost_total=20,
             fee=23, other=24, fee_total=25,
             net=28, net_pc=29, margin=30,
             be_freight=33, cap20=34, cap30=35, gap=36)

    section(6, "一、收入")
    line(R["qty"], "数量 (pcs)", "#,##0")
    line(R["price"], "对客单价 (USD/pc)", MONEY2)
    line(R["rev_goods"], "货值 + 模具收入 (USD)")
    line(R["rev_freight"], "运费收入 (USD)")
    line(R["rev_usd"], "收入合计 (USD)", bold=True)
    line(R["rev_cny"], "收入合计 (CNY)", bold=True)

    section(14, "二、成本（付给工厂与货代）")
    line(R["plant_unit"], "厂价 (CNY/pc，含税票处理)")
    line(R["plant_cost"], "厂价成本 (CNY)")
    line(R["mold"], "模具费 (CNY)")
    line(R["mold_credit"], "模具抵扣 (CNY，负数冲减)")
    line(R["freight_cost"], "运费实付 (CNY)")
    line(R["cost_total"], "成本小计 (CNY)", bold=True)

    section(22, "三、杂费")
    line(R["fee"], "平台服务费 (CNY，3%)")
    line(R["other"], "出口杂费 (CNY)")
    line(R["fee_total"], "杂费小计 (CNY)", bold=True)

    section(27, "四、利润")
    line(R["net"], "净利润 (CNY)", bold=True, fill=TOTAL_FILL)
    line(R["net_pc"], "单件净利 (CNY/pc)")
    line(R["margin"], "净利率", PCT, bold=True, fill=TOTAL_FILL)

    section(32, "五、成本控制范围（要做到目标利润，成本最多能给多少）")
    line(R["be_freight"], "① 保本运费 (USD)：超过就亏")
    line(R["cap20"], "② 做到 20% 净利，厂价最多 (CNY/pc)")
    line(R["cap30"], "③ 做到 30% 净利，厂价最多 (CNY/pc)")
    line(R["gap"], "④ 与现厂价差距（30%，负数=还要再压）")

    rate = "'参数'!$B$5"
    fee = "'参数'!$B$6"
    tax = f'IF(\'参数\'!$B$12="是",1.13,1)'

    for col, _head, qty, price, has_freight, is_proto in SCENARIOS:
        s[f"{col}{R['qty']}"] = qty
        s[f"{col}{R['price']}"] = price
        s[f"{col}{R['rev_goods']}"] = (
            f"={col}{R['qty']}*{col}{R['price']}+'参数'!$B$15" if is_proto else f"={col}{R['qty']}*{col}{R['price']}"
        )
        s[f"{col}{R['rev_freight']}"] = "='参数'!$B$10" if has_freight else 0
        s[f"{col}{R['rev_usd']}"] = f"={col}{R['rev_goods']}+{col}{R['rev_freight']}"
        s[f"{col}{R['rev_cny']}"] = f"={col}{R['rev_usd']}*{rate}"

        s[f"{col}{R['plant_unit']}"] = "='参数'!$B$7" if is_proto else "='参数'!$B$13"
        s[f"{col}{R['plant_cost']}"] = f"={col}{R['qty']}*{col}{R['plant_unit']}"
        s[f"{col}{R['mold']}"] = "='参数'!$B$9" if is_proto else 0
        if is_proto or (qty == 100):
            s[f"{col}{R['mold_credit']}"] = 0
        elif qty == 300:
            s[f"{col}{R['mold_credit']}"] = f"=-100*{rate}"
        else:
            s[f"{col}{R['mold_credit']}"] = f"=-285*{rate}"
        s[f"{col}{R['freight_cost']}"] = f"='参数'!$B$11*{rate}" if has_freight else 0
        s[f"{col}{R['cost_total']}"] = (
            f"={col}{R['plant_cost']}+{col}{R['mold']}+{col}{R['mold_credit']}+{col}{R['freight_cost']}"
        )

        s[f"{col}{R['fee']}"] = f"={col}{R['rev_cny']}*{fee}"
        s[f"{col}{R['other']}"] = "='参数'!$B$14"
        s[f"{col}{R['fee_total']}"] = f"={col}{R['fee']}+{col}{R['other']}"

        s[f"{col}{R['net']}"] = f"={col}{R['rev_cny']}-{col}{R['cost_total']}-{col}{R['fee_total']}"
        s[f"{col}{R['net_pc']}"] = f"={col}{R['net']}/{col}{R['qty']}"
        s[f"{col}{R['margin']}"] = f"={col}{R['net']}/{col}{R['rev_cny']}"

        if has_freight:
            s[f"{col}{R['be_freight']}"] = (
                f"=({col}{R['rev_cny']}*(1-{fee})-({col}{R['cost_total']}-{col}{R['freight_cost']}))/{rate}"
            )
        else:
            s[f"{col}{R['be_freight']}"] = "—"

        s[f"{col}{R['cap20']}"] = f"=(1-{fee}-0.2)*{col}{R['price']}*{rate}*{tax}"
        s[f"{col}{R['cap30']}"] = f"=(1-{fee}-0.3)*{col}{R['price']}*{rate}*{tax}"
        s[f"{col}{R['gap']}"] = f"={col}{R['cap30']}-'参数'!$B$8"

    # 主表视觉
    s.column_dimensions["A"].width = 34
    for col in "CDEFG":
        s.column_dimensions[col].width = 16
    s.freeze_panes = "B5"

    notes = [
        (38, "怎么读这张表"),
        (39, "① 一、二、三、四是同一笔生意的四段，净利润 = 收入 − 成本 − 杂费；"),
        (40, "② 首单有运费进销差（收 294.80 / 付 208），批量是 FOB，没有运费收入，这也是首单看起来不亏的原因；"),
        (41, "③ 第五段才是谈判用的数字：做到 20% / 30% 时厂价上限多少，和现价 240 差多少——差距就是你要压的幅度；"),
        (42, "④ 300 件 @34.85 那列是「已发现价」，看它是为了知道不改会有多亏；39.35 那列是改后目标。"),
        (43, "⑤ 参数页 B12 改「否」，可看没有 13% 专票时的真实水平。"),
    ]
    for r, text in notes:
        c = s.cell(row=r, column=1, value=text)
        c.font = Font(bold=(r == 38), size=9, color=NAVY if r == 38 else "595959")
        c.alignment = Alignment(wrap_text=False)

    # ============ 压价对照 ============
    q = wb.create_sheet("压价对照")
    q["A1"] = "压价对照：厂价每降 10 元，净利率能涨多少"
    q["A1"].font = TITLE_FONT
    q["A2"] = "只看三档：100 件（现价 36.98）、300 件（改后 39.35）、500 件（年框 39.35）。绿色 ≥30%，黄色 20~30%，红色 <20%。"
    q["A2"].font = NOTE_FONT

    heads = ["厂价 (CNY/pc)", "100 件 @36.98", "300 件 @39.35"]
    for j, h in enumerate(heads, start=1):
        c = q.cell(row=4, column=j, value=h)
        c.fill = HDR_FILL
        c.font = HDR_FONT
        c.border = BOX
        c.alignment = Alignment(horizontal="center", wrap_text=True)

    prices = [240, 230, 225, 220, 210, 200, 195, 190, 185, 180]
    sell = [36.98, 39.35]
    for i, cny in enumerate(prices, start=5):
        cc = q.cell(row=i, column=1, value=cny)
        cc.number_format = MONEY
        cc.font = Font(bold=True)
        cc.border = BOX
        for j, sp in enumerate(sell, start=2):
            c = q.cell(
                row=i,
                column=j,
                value=f"=({sp}*'参数'!$B$5*(1-'参数'!$B$6)-$A{i}/{tax})/({sp}*'参数'!$B$5)",
            )
            c.number_format = PCT
            c.border = BOX
        if cny == 240:
            for j in (1, 2, 3):
                q.cell(row=i, column=j).fill = BAD_FILL

    q.conditional_formatting.add(
        f"B5:C{4 + len(prices)}",
        ColorScaleRule(
            start_type="num", start_value=-0.05, start_color="F8696B",
            mid_type="num", mid_value=0.20, mid_color="FFEB84",
            end_type="num", end_value=0.35, end_color="63BE7B",
        ),
    )
    q["A17"] = "谈判锚点"
    q["A17"].font = Font(bold=True, size=10)
    q["A18"] = "• 100 件：要 20% → 厂价 ≤ ¥212；要 30% → ≤ ¥185"
    q["A19"] = "• 300 件（对客改到 39.35）：要 30% → 厂价 ≤ ¥197"
    q["A20"] = "• 现厂价 ¥240 的位置：100 件仅 10.0%、300 件仅 15.1% —— 这就是必须压的原因"
    q["A21"] = "• 500 件另有模具抵扣 285 美元，等效再放宽约 ¥3.8/件（本表未计，属保守读数）"
    for r in (18, 19, 20, 21):
        q.cell(row=r, column=1).font = Font(size=9, color="595959")
    q.column_dimensions["A"].width = 56
    for col in "BC":
        q.column_dimensions[col].width = 17
    q.freeze_panes = "A5"

    wb.save(out)
    print(f"saved: {out}")


if __name__ == "__main__":
    main()
