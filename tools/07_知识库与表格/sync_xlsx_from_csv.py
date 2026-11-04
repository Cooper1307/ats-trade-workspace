# -*- coding: utf-8 -*-
"""把 CSV 合并版的新增信源 URL 同步进 xlsx。
原则：只改与 CSV 有差异的单元格；公式单元格、数值单元格一律保护；格式/合并/超链接按需重建。
用法：python tools/07_知识库与表格/sync_xlsx_from_csv.py
"""
import csv
import os
import re
import sys

from openpyxl import load_workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont

XL = sys.argv[1] if len(sys.argv) > 1 else "04_审核记录/欧洲九大背调_20261013/欧洲九家目标客户背调与采购渠道分析_20261013.xlsx"  # 2026-10-18 整理轨：随组归位
CV = "04_审核记录/欧洲九大背调_20261013/欧洲九家目标客户背调与采购渠道分析_20261013_AIStudio合并版.csv"

BRAND = "132442"
LNK = "0563C1"
FONT = "微软雅黑"
URL_RE = re.compile(r"https?://[^\s,，)）\]】\"']+")


def rich(text, first_bold=False):
    """首行可选加粗；行内 URL 片段染蓝加下划线。"""
    blocks = []
    for i, line in enumerate(text.split("\n")):
        pre = "\n" if i else ""      # 换行并入后续内容块，避免纯空白 run 被吞
        if i == 0 and first_bold:
            blocks.append(TextBlock(InlineFont(rFont=FONT, sz=10, b=True, color=BRAND), line))
            continue
        pos = 0
        first = True
        for m in URL_RE.finditer(line):
            if m.start() > pos:
                blocks.append((pre if first else "") + line[pos:m.start()])
                first = False
            blocks.append(TextBlock(InlineFont(rFont=FONT, sz=10, b=False, color=LNK, u="single"),
                                    (pre if first else "") + m.group(0)))
            first = False
            pos = m.end()
        if pos < len(line):
            blocks.append((pre if first else "") + line[pos:])
            first = False
        if first:
            blocks.append(pre)
    return CellRichText(*blocks)


wb = load_workbook(XL, rich_text=True)
recs = list(csv.reader(open(CV, encoding="utf-8-sig")))[1:]

by_sheet = {}
for r in recs:
    by_sheet.setdefault(r[0], []).append(r[2:14])

total_changed = 0
log = []
for ws in wb.worksheets:
    rows = by_sheet.get(ws.title)
    if rows is None:
        log.append("!! 无匹配记录：%s" % ws.title)
        continue
    live = [r for r in range(1, ws.max_row + 1)
            if any(ws.cell(r, c).value not in (None, "") for c in range(1, 13))]
    if len(live) != len(rows):
        log.append("!! 行数不匹配 %s: xlsx=%d csv=%d" % (ws.title, len(live), len(rows)))
        continue

    skip = set()
    for rng in ws.merged_cells.ranges:
        for rr in range(rng.min_row, rng.max_row + 1):
            for cc in range(rng.min_col, rng.max_col + 1):
                if (rr, cc) != (rng.min_row, rng.min_col):
                    skip.add((rr, cc))

    n = 0
    for xr, rec in zip(live, rows):
        for c in range(1, 13):
            new = rec[c - 1].replace("\r", "")
            if not new:
                continue
            if (xr, c) in skip:
                continue
            cell = ws.cell(xr, c)
            cur = cell.value
            if isinstance(cur, (int, float)):
                continue                      # 数值（含公式引用源）保护
            if isinstance(cur, str) and cur.startswith("="):
                continue                      # 公式保护
            cur_txt = str(cur)
            # 文本不同，或 CSV 为多行而当前格已丢换行 -> 都要重建
            if cur_txt.strip() == new.strip() and not ("\n" in new and "\n" not in cur_txt):
                continue
            was_rich = isinstance(cur, CellRichText)
            cell.value = rich(new, first_bold=was_rich) if (was_rich or "http" in new) else new
            m = URL_RE.search(new)
            if m:
                cell.hyperlink = m.group(0)
            elif cell.hyperlink:
                cell.hyperlink = None
            n += 1
    total_changed += n
    log.append("%-22s 同步 %d 格" % (ws.title, n))

tmp = XL + ".tmp.xlsx"
wb.save(tmp)
os.replace(tmp, XL)
log.append("合计同步 %d 格 -> %s" % (total_changed, XL))
open("_d.txt", "w", encoding="utf-8").write("\n".join(log))
