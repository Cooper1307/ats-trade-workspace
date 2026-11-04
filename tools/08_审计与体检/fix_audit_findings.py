# -*- coding: utf-8 -*-
"""按核验结论修正确定错误（幂等）。用法: python tools/08_审计与体检/fix_audit_findings.py <xlsx路径>
修正项：
  1) Top Commerce €10,290 详情链接贴错（挂到了久保田版页）-> 改回 1800kg 常柴/莱动版页
  2) €11,499 行补上正确的久保田版详情链接
  3) 发动机名 常柴 -> 莱动 KM385B（页面实测 Laidong KM385B）
  4) 久保田 D902 -> 久保田 D722 E4B（页面实测 Kubota D722 E4B）
  5) 出处算式 ±$1 取整修正
  6) JCB 二手市值下限与 S5 统一为 €19,500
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

TC = "https://topcommerce.si/izdelek/mini-bager-jkw18-proline-1800kg"
RULES = [
    ("€10,290 不含税 (详情: %s-kubota-motor/ )" % TC, "€10,290 不含税 (详情: %s/ )" % TC),
    ("€10,290 (不含税) %s-kubota-motor/" % TC, "€10,290 (不含税) %s/" % TC),
    ("常柴", "莱动 KM385B"),
    ("久保田 D902", "久保田 D722 E4B"),
    ("$156~170", "$156~171"),
    ("$460~520", "$461~520"),
    ("$5,350~5,721", "$5,349~5,721"),
    ("二手整备后市值 €18,000 ~ €24,000", "二手整备后市值 €19,500 ~ €24,000"),
]
# 仅当整格同时含 €10,290 与 €11,499 时，给 €11,499 补链接
RULES_CELL = [("€11,499 不含税", "€11,499 不含税 (详情: %s-kubota-motor/ )" % TC, "€10,290")]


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


wb = load_workbook(XL, rich_text=True)
changes = []
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if not c.value:
                continue
            txt = str(c.value)
            new = txt
            for old, rep in RULES:
                if old in new:
                    new = new.replace(old, rep)
            for old, rep, guard in RULES_CELL:
                if old in new and guard in new:
                    new = new.replace(old, rep, 1)
            if new == txt:
                continue
            c.value = rich(new)
            m = URL_RE.search(new)
            if m:
                c.hyperlink = m.group(0)
            changes.append("%s!%s" % (ws.title, c.coordinate))

tmp = XL + ".tmp.xlsx"
wb.save(tmp)
os.replace(tmp, XL)
open("_d.txt", "w", encoding="utf-8").write(
    "%s\n修正 %d 格: %s" % (XL, len(changes), " / ".join(changes)))
