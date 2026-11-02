# -*- coding: utf-8 -*-
"""合并第 61-63 行 C/D 列文本，消除文字溢出到 E 列的视觉错位。"""
import openpyxl

P = r'D:\MyData\projects\01-活跃项目\07_外贸业务\11_单据\ATS_Fabian_20261013\CO01_订单财务核算与风险模型_new2.xlsx'
wb = openpyxl.load_workbook(P)
ws = wb['第二单成本利润核算']

for r in (61, 62, 63):
    c_val = ws.cell(r, 3).value or ""
    d_val = ws.cell(r, 4).value or ""
    merged = c_val.rstrip("。") + "；" + d_val if d_val else c_val
    ws.cell(r, 3, merged)
    ws.cell(r, 4, None)

wb.save(P)
print("saved")
for r in (61, 62, 63):
    print(r, "|", ws.cell(r, 2).value, "||", ws.cell(r, 3).value)
