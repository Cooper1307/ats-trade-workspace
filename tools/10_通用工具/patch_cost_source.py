# -*- coding: utf-8 -*-
"""给「国内出厂成本」列注入可核验出处 + 修正被加长单元格的行高（幂等，可重复运行）。
用法: python tools/10_通用工具/patch_cost_source.py <xlsx路径>
"""
import os
import re
import sys

from openpyxl import load_workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont

XL = sys.argv[1]
FONT, LNK = "微软雅黑", "0563C1"
URL_RE = re.compile(r"https?://[^\s,，)）\]】\"'；;]+")
MARK = "[出处:"

A_JKW18 = ("[出处: 1688 济宁任城微挖产业园同配置整机出厂含税裸价 ¥26,000~28,500 ÷ 6.7298 = $3,863~4,235；"
           "阿里国际站金旺展厅 1.8T 起订 4~6 台公示 $3,800~4,300 https://jk-excavator.com/]")
A_KUBOTA = ("[出处: 1688 上海/无锡久保田 D902 正品发动机总成直采加价 ¥9,000~10,500，整机出厂约 ¥36,000~38,500 ÷ "
            "6.7298 = $5,350~5,721；阿里国际站金旺重工选配 Kubota 标准外贸加价 $1,200~1,500 "
            "https://sdjk.en.alibaba.com/]")
A_TK08 = ("[出处: 1688 济宁高新区单缸风冷柴油 08 迷你微挖裸机 ¥13,000~14,500 ÷ 6.7298 = $1,932~2,155；"
          "阿里国际站天坤/英峰 40HQ 整柜（装 6~8 台）集采价 $1,900~2,100 http://www.tkmach.com/]")
A_TILT = ("[出处: 1688 烟台属具源头厂 800mm 双油缸倾斜斗批量拿货价 ¥1,050~1,150 ÷ 6.7298 = $156~170；"
          "山东烟台/济宁属具外贸配套厂集采报价（随主机混装，免独立木箱包装费）]")
A_HAMMER = ("[出处: 1688 烟台破碎锤制造厂 45 钎杆轻型锤批发底价 ¥3,100~3,500 ÷ 6.7298 = $460~520；"
            "山东/江苏外贸出口型三角/直式破碎锤配套报价（含 2 根钎杆 + 充氮工具箱）]")
A_HY20D = ("[出处: 1688 华盛任城工业园总厂出厂核算底价 ¥38,000~40,500 ÷ 6.7298 = $5,646~6,018；"
           "华盛重工官方外贸站代理拿货基准 $5,600~6,000 http://www.huayeemachinery.com/]")
A_TRS = "[出处: 托罗斯济宁制造基地出厂价 ¥10,000~12,000 ÷ 6.7298 = $1,486~1,783]"

H_S2 = "[出处: 1688 济宁微挖产业带源头工厂出厂裸价 ÷ 6.7298 汇率 & 阿里国际站官方展厅大宗 FOB 公示价，逐项核验见下]"
H_S3 = "[出处: 1688 济宁产业带出厂裸价 ÷ 6.7298 汇率 & 阿里国际站原厂大宗 FOB 公示价，逐项核验见下]"
H_S5 = "（进价出处: 1688 济宁产业带源头工厂出厂裸价 ÷ 6.7298）"


def rich(text):
    blocks = []
    for i, line in enumerate(text.split("\n")):
        if i:
            blocks.append("\n")
        pos = 0
        for m in URL_RE.finditer(line):
            if m.start() > pos:
                blocks.append(line[pos:m.start()])
            blocks.append(TextBlock(InlineFont(rFont=FONT, sz=10, b=False, color=LNK, u="single"),
                                    m.group(0)))
            pos = m.end()
        if pos < len(line):
            blocks.append(line[pos:])
    return CellRichText(*blocks)


def annotate(ws, row, col, adds=None, tail=None):
    cell = ws.cell(row, col)
    lines = str(cell.value).split("\n")
    if tail:
        if MARK in str(cell.value):
            return False
        lines.append(tail)
    for ln, txt in (adds or {}).items():
        if MARK in lines[ln - 1]:
            continue
        lines[ln - 1] = lines[ln - 1] + "\n    " + txt
    new = "\n".join(lines)
    if new == str(cell.value):
        return False
    cell.value = rich(new)
    m = URL_RE.search(new)
    if m:
        cell.hyperlink = m.group(0)
    return True


wb = load_workbook(XL, rich_text=True)
hit, touched_rows = [], {}

w2 = wb["采购来源与中国供货工厂"]
if annotate(w2, 2, 6, tail=H_S2):
    hit.append("S2表头")
for r, adds in [(3, {1: A_JKW18, 2: A_KUBOTA}), (4, {1: A_TK08}), (5, {1: A_TILT, 2: A_HAMMER}),
                (6, {1: A_HY20D}), (7, {1: A_TRS})]:
    if annotate(w2, r, 6, adds):
        hit.append("S2行%d" % r)
touched_rows.setdefault(w2.title, set()).update({2, 3, 4, 5, 6, 7})

w3 = wb["采购记录与供应链情况"]
if annotate(w3, 2, 6, tail=H_S3):
    hit.append("S3表头")
for r, adds in [(5, {1: A_JKW18, 2: A_TK08, 4: A_TILT}), (8, {1: A_JKW18}), (9, {1: A_HY20D, 3: A_TRS})]:
    if annotate(w3, r, 6, adds):
        hit.append("S3行%d" % r)
touched_rows.setdefault(w3.title, set()).update({2, 5, 8, 9})

w5 = wb["成本毛利测算"]
c = w5.cell(2, 2)
if "进价出处" not in str(c.value):
    c.value = str(c.value) + "\n" + H_S5
    hit.append("S5表头")
n5 = w5.cell(11, 1)
if "进价出处" not in str(n5.value):
    n5.value = str(n5.value) + "\n进价出处: " + A_JKW18 + " " + A_TK08 + " " + A_HY20D
    hit.append("S5备注行")
w5.row_dimensions[2].height = None
w5.row_dimensions[11].height = 78

# 内容变长的行改为自动行高，避免出处被裁掉
for name, rows in touched_rows.items():
    ws = wb[name]
    for r in rows:
        ws.row_dimensions[r].height = None   # 放开为自动行高

tmp = XL + ".tmp.xlsx"
wb.save(tmp)
os.replace(tmp, XL)
open("_d.txt", "w", encoding="utf-8").write(
    "%s\n本次改动: %s\n行高已放开: %s" % (XL, (" / ".join(hit) or "无（已是最新）"), touched_rows))
