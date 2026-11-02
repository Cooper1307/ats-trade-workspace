# -*- coding: utf-8 -*-
"""修正口径：退差额按独立口径算；更新 R-10 / R-12 文字；尝试合并回原名。"""
import os
import openpyxl

BASE = r'D:\MyData\projects\01-活跃项目\07_外贸业务\11_单据\ATS_Fabian_20261013'
NEW = os.path.join(BASE, 'CO01_订单财务核算与风险模型_new.xlsx')
ORIG = os.path.join(BASE, 'CO01_订单财务核算与风险模型.xlsx')

wb = openpyxl.load_workbook(NEW)
ws = wb['第二单成本利润核算']

GAP = "(B5-(B22-B8-B9)/B7)"
ws['B72'] = ("=ROUND(((B17-" + GAP + "-B6)*0.97-(B22/B7))/(B17-" + GAP + "-B6)*100,2)")
ws.cell(72, 4, "营收扣除差额、再剔除 $76 补款后重算")
ws.cell(72, 5, "承诺退款即把本单独立净利率打到 18% 左右")

ws4 = wb['履约风险与置信度字典']
ws4.cell(12, 4, "43KG × ¥3 = ¥129（折 $19.55），吃掉 1.48 个百分点净利（37.30% → 35.82%）；渠道另加罚款/罚金则不可预估")
ws4.cell(14, 4, "运费报价 $899 与实际成本 $578.41 之间缓冲 $320.59 被全额让出，本单独立净利率由 37.30% 掉到 18.13%（-19.17pp）")
ws4.cell(14, 5, "对外只承诺「费用封顶、出库后不再加收」，不承诺退还差额；差异只在下一单报价中体现，且需 Max 核准")

wb.save(NEW)
print("saved new")

# 尝试合并回原名（WPS 关闭后才可能成功）
try:
    os.replace(NEW, ORIG)
    print("MERGED into original")
except PermissionError:
    print("ORIGINAL STILL LOCKED — 请关闭 WPS 表格后再合并")
