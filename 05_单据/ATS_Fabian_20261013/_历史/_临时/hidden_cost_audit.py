# -*- coding: utf-8 -*-
"""二期订单隐形成本排查 + 三档保护价反推。
金额分三类：
  A 已确认（账单/报价/微信确认）
  B 估算（有依据的量级判断，非精确报价）
  C 待核实（存在但无报价）
"""
from decimal import Decimal as D


def R(x):
    return D(x).quantize(D('0.01'))


FX = D('6.60')
PLAT = D('0.97')
BAL = D('76')

# ---------- A 已确认 ----------
A = [
    ("龙诺 2 块梯级（含木架）", D('1300'), "10/26 陈总微信；1380 到深圳含运"),
    ("湖州→深圳短驳", D('80'), "安能，个人垫付"),
    ("FedEx 主运费 43KG×75.5", D('3246.50'), "账单 ZLQQ900049521"),
    ("超规/超重附加费（实收）", D('442.00'), "同上，为规则基数 1.62 倍"),
    ("品牌费 43KG×3", D('129.00'), "中领 Lulu 报价，未书面确认免收"),
]
a_sum = sum(x[1] for x in A)

# ---------- B 估算（按量级，非精确） ----------
B = [
    ("计费重上浮 +3KG", D('226.50'), "75.5×3；首单实测比现场重 2.5KG"),
    ("重新打包加固", D('150.00'), "缠膜/护角/木架加固"),
    ("采购换件溢价", D('200.00'), "拆机件品相不合格需换新件时的差价"),
    ("旺季/燃油上浮（附加费再涨 30%）", D('132.60'), "442×30%；10-12 月航空旺季"),
    ("入仓/提货操作费", D('100.00'), "中领仓库操作，未列入其报价"),
    ("提现手续费与汇损 0.4%", D('60.00'), "按营收 0.4% 估"),
    ("垫资利息 30 天", D('21.00'), "5117.5×5%×30/365"),
]
b_sum = sum(x[1] for x in B)

# ---------- C 待核实（无报价，按量级预留） ----------
C = [
    ("木架熏蒸/IPPC 处理", D('150.00'), "出口木质包装合规要求"),
    ("出口报关与单证", D('300.00'), "若需正式报关而非买单"),
    ("偏远地区附加费", D('300.00'), "巴兰基亚是否列入偏远区待核实"),
    ("计费重再上浮至 +5KG", D('151.00'), "在 B 档 +3KG 基础上再加 2KG"),
]
c_sum = sum(x[1] for x in C)

print("=== 一、成本清单 ===")
for title, rows, tot in [("A 已确认", A, a_sum), ("B 估算", B, b_sum), ("C 待核实", C, c_sum)]:
    print("\n[" + title + "]")
    for n, v, src in rows:
        print("  " + n.ljust(28), str(R(v)).rjust(9), "  ", src)
    print("  小计".ljust(28), str(R(tot)).rjust(9))

base = a_sum
mid = a_sum + b_sum
high = a_sum + b_sum + c_sum

print("\n=== 二、三档成本 ===")
for label, cny in [("账面（仅已确认）", base), ("现实（含估算）", mid), ("极限（估算+待核实）", high)]:
    print(label.ljust(20), "RMB", str(R(cny)).rjust(9), " USD", str(R(cny / FX)).rjust(8))

print("\n=== 三、保 30% 所需 PI（本单独立口径，已剔除 76 补款）===")
for label, cny in [("账面", base), ("现实", mid), ("极限", high)]:
    pi = (cny / FX) / (PLAT - D('0.30')) + BAL
    print(label.ljust(8), "PI >=", str(R(pi)).rjust(9))

print("\n=== 四、再叠 3% 尾部风险准备金（退运/索赔/弃货）===")
for label, cny in [("账面", base), ("现实", mid), ("极限", high)]:
    pi = (cny / FX) / (PLAT - D('0.30') - D('0.03')) + BAL
    print(label.ljust(8), "PI >=", str(R(pi)).rjust(9))

print("\n=== 五、候选报价在不同成本档下的净利率 ===")
print("PI".ljust(9) + "账面".rjust(9) + "现实".rjust(9) + "极限".rjust(9) + "  判定")
for pi in [D('1395'), D('1450'), D('1480'), D('1518'), D('1560'), D('1600')]:
    rev = pi - BAL
    cells = []
    for cny in (base, mid, high):
        pct = (rev * PLAT - cny / FX) / rev * 100
        cells.append(str(R(pct)) + "%")
    ok = "三档全过" if (rev * PLAT - high / FX) / rev * 100 >= 30 else ("现实档过" if (rev * PLAT - mid / FX) / rev * 100 >= 30 else "仅账面过")
    print(str(R(pi)).ljust(9) + "".join(c.rjust(9) for c in cells) + "  " + ok)
