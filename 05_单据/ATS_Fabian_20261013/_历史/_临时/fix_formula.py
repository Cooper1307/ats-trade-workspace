# -*- coding: utf-8 -*-
"""清理辅助单元格：把缓冲差额内联进公式，避免右侧出现孤立数字。"""
import openpyxl

P = r'D:\MyData\projects\01-活跃项目\07_外贸业务\05_单据\ATS_Fabian_20261013\CO01_订单财务核算与风险模型.xlsx'
wb = openpyxl.load_workbook(P)
ws = wb['第二单成本利润核算']

GAP = "(B5-(B22-B8-B9)/B7)"
ws['B71'] = "=ROUND(" + GAP + ",2)"
ws['B72'] = "=ROUND(((B17-" + GAP + ")*0.97-(B22/B7))/(B17-" + GAP + ")*100,2)"
ws['W70'] = None

wb.save(P)
print("ok")
