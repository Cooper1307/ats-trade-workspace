# -*- coding: utf-8 -*-
"""修复 E71 #NAME?、B73 悬空引用、两处过时说明文字。"""
import os
import openpyxl

P = r'D:\MyData\projects\01-活跃项目\07_外贸业务\11_单据\ATS_Fabian_20261013\CO01_订单财务核算与风险模型_new.xlsx'
wb = openpyxl.load_workbook(P)
ws = wb['第二单成本利润核算']

# 1) E71：说明文字不能以 = 开头，否则被当公式（且中文减号导致 #NAME?）
ws['E71'] = "B5 减实际运费成本（含品牌费），随 B5 重算"

# 2) B73：原引用已删除的 W70，改为直接引用缓冲金额
ws['B73'] = "=B71"
ws['D73'] = "等于缓冲金额，全额让出"
ws['E73'] = "承诺退差额即把上表 B72 的净利率兑现为 18%"

# 3) D71 / E67 口径同步到 899 与 37.30%
ws['D71'] = "报价 899 − 实际运费成本（含品牌费）"
ws['E67'] = "当前基准：净利 $491.93 / 37.30%（独立口径）"

try:
    wb.save(P)
    print("saved", P)
except PermissionError:
    alt = P.replace('_new.xlsx', '_new2.xlsx')
    wb.save(alt)
    print("BUSY ->", alt)
