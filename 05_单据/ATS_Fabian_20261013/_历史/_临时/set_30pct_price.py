# -*- coding: utf-8 -*-
"""按「任何情形下本单独立净利率 > 30%」重设二期运费报价，并新增档位表。"""
import openpyxl
from openpyxl.styles import Font, PatternFill

P = r'D:\MyData\projects\01-活跃项目\07_外贸业务\05_单据\ATS_Fabian_20261013\CO01_订单财务核算与风险模型.xlsx'
wb = openpyxl.load_workbook(P)
ws = wb['第二单成本利润核算']

# 1) 运费报价 684 -> 899，令总额 = 420 + 899 + 76 = 1395
ws['B5'] = 899
ws['E5'] = "对客收取。按「极端档仍 >30%」反推：1395 − 货值 420 − 补款 76"
ws['E3'] = "对客报价。货值不因守利润而再上调，压力全部落在运费缓冲"

# 2) 结论行重写
ws['B58'] = ("现报价 $1,395：本单独立净利 $491.93（37.30%），P90 档 30.67%，极端档 30.22%。"
             "旧价 $1,180 的 30.26% 靠 $76 补款撑起，剔除补款后仅 25.67%，不满足 >30% 硬线，已作废。")
ws['E58'] = ""

# 3) 敞口区块文字改为动态口径
ws['E71'] = "=B5 − 实际运费成本（含品牌费），随 B5 重算"
ws['E72'] = "承诺退款即按右侧实际净利率结算，等于把整单缓冲让出"

# 4) 新增「30% 硬线定价档位」区块
row = 75
ws.cell(row, 1, "30% 硬线定价档位（本单独立口径，已剔除补款虚高）").font = Font(bold=True, size=11)
hdr = ["成本档位", "人民币成本", "美元成本", "保 30% 所需 PI", "本单独立净利率", "结论"]
for i, h in enumerate(hdr, start=1):
    c = ws.cell(row + 1, i, h)
    c.font = Font(bold=True)
    c.fill = PatternFill("solid", fgColor="DDEBF7")

tiers = [
    ("基准：品牌费收、43KG、采购 1300", "=B22", '=ROUND(B22/B7,2)', "=ROUND(B22/B7/0.67+B6,2)", 0),
    ("P90：+3KG、加固 150、采购 +200", "=B22+576.5", "=ROUND((B22+576.5)/B7,2)", "=ROUND((B22+576.5)/B7/0.67+B6,2)", 1),
    ("极端：+5KG、加固 150、汇率 6.50", "=B22+527.5", "=ROUND((B22+527.5)/6.5,2)", "=ROUND((B22+527.5)/6.5/0.67+B6,2)", 2),
]
for i, (a, b, c_, d, kind) in enumerate(tiers, start=2):
    r = row + i
    ws.cell(r, 1, a)
    ws.cell(r, 2, b)
    ws.cell(r, 3, c_)
    ws.cell(r, 4, d)
    if kind == 0:
        ws.cell(r, 5, "=ROUND(((B17-B6)*0.97-B23)/(B17-B6)*100,2)")
    elif kind == 1:
        ws.cell(r, 5, "=ROUND(((B17-B6)*0.97-(B22+576.5)/B7)/(B17-B6)*100,2)")
    else:
        ws.cell(r, 5, "=ROUND(((B17-B6)*0.97-(B22+527.5)/6.5)/(B17-B6)*100,2)")
    ws.cell(r, 6, "现价 $1,395 已覆盖" if kind != 0 else "现价 $1,395 有 7.3pp 富余")

ws.cell(row + 5, 1, "让步底线").font = Font(bold=True)
ws.cell(row + 5, 2, "=ROUND((B22+576.5)/B7/0.67+B6,2)")
ws.cell(row + 5, 3, "USD")
ws.cell(row + 5, 4, "P90 档刚好 30% 的 PI；低于此价不接")
ws.cell(row + 5, 5, "=ROUND($B$76/B17*100,1)")
ws.cell(row + 5, 6, "% 让步后净利率")

ws.cell(row + 6, 1, "降本杠杆").font = Font(bold=True)
ws.cell(row + 6, 2, "运费每压 ¥800，P90 档保 30% 所需 PI 下降约 $183")
ws.cell(row + 6, 4, "换货代是唯一能把价格拉回 $1,200 区间的路径；纯抬价会把客户逼走")

try:
    wb.save(P)
    print('saved', P)
except PermissionError:
    alt = P.replace('.xlsx', '_new.xlsx')
    wb.save(alt)
    print('BUSY_SAVED_TO', alt)
print("saved")
