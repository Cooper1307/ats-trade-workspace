# -*- coding: utf-8 -*-
"""给 xlsx 中所有含 URL 的单元格挂上可点击超链接（每格首个 URL）。
xlsx 格式限制：一个单元格只能承载 1 个超链接，其余 URL 以文本形式保留、可复制。
用法：python tools/07_知识库与表格/linkify_xlsx.py [xlsx路径]
"""
import os
import re
import sys

from openpyxl import load_workbook

XL = sys.argv[1] if len(sys.argv) > 1 else "04_审核记录/欧洲九大背调_20261013/欧洲九家目标客户背调与采购渠道分析_20261013.xlsx"  # 2026-10-18 整理轨：随组归位
URL_RE = re.compile(r"https?://[^\s,，)）\]】\"'；;、]+")

wb = load_workbook(XL, rich_text=True)
added = 0
already = 0
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            v = c.value
            if v is None or "http" not in str(v):
                continue
            if c.hyperlink:
                already += 1
                continue
            m = URL_RE.search(str(v))
            if m:
                c.hyperlink = m.group(0)
                added += 1

tmp = XL + ".tmp.xlsx"
wb.save(tmp)
os.replace(tmp, XL)
print("新增可点击链接 %d 个（原有 %d 个）-> %s" % (added, already, XL))
