# -*- coding: utf-8 -*-
"""二期定价：按「本单独立净利率 > 30%」反推，分风险档位。"""
from decimal import Decimal as D


def R(x):
    return D(x).quantize(D('0.01'))


FX = D('6.60')
BUY, DOM, FEDEX, BRAND = D('1300'), D('80'), D('3688.5'), D('129')
BAL = D('76')
PLAT = D('0.97')


def cny(fedex_extra=D('0'), pack=D('0'), buy_extra=D('0')):
    return BUY + buy_extra + DOM + FEDEX + fedex_extra + BRAND + pack


def alone_pct(pi, cost_cny, fx=FX):
    """本单独立口径：从 PI 总额剔除 76 补款后再算。"""
    rev = pi - BAL
    profit = rev * PLAT - cost_cny / fx
    return profit, profit / rev * 100


def pi_for(target, cost_cny, fx=FX):
    """本单独立净利率 = target 所需的 PI 总额（含 76 补款）。"""
    rev_alone = (cost_cny / fx) / (PLAT - target)
    return rev_alone + BAL


base = cny()
p90 = cny(fedex_extra=D('226.5'), pack=D('150'), buy_extra=D('200'))
extreme = cny(fedex_extra=D('377.5'), pack=D('150'))
extreme_fx = cny(fedex_extra=D('377.5'), pack=D('150'))

scenarios = [
    ('基准（品牌费收、43KG、采购 1300）', base, FX),
    ('P90（+3KG、加固 150、采购 +200）', p90, FX),
    ('极端（+5KG、加固 150、汇率 6.50）', extreme_fx, D('6.50')),
]

print('=== 一、成本档位 ===')
for n, c, fx in scenarios:
    print(n.ljust(38), 'RMB', str(R(c)).rjust(9), 'USD', str(R(c / fx)).rjust(8))

print()
print('=== 二、各档 30% 所需 PI 总额（本单独立口径，不含 76 虚高）===')
for n, c, fx in scenarios:
    print(n.ljust(38), 'PI >=', str(R(pi_for(D('0.30'), c, fx))).rjust(9))
print('最严要求（极端档保 30%）:'.ljust(38), 'PI >=', str(R(pi_for(D('0.30'), extreme_fx, D('6.50')))).rjust(9))

print()
print('=== 三、候选报价的达标情况 ===')
cands = [D('1180'), D('1251.37'), D('1306'), D('1382'), D('1391'), D('1430')]
hdr = 'PI总额'.ljust(10) + '本单净利率'.rjust(12)
for n, c, fx in scenarios:
    hdr += ' | ' + n[:12]
print(hdr)
for pi in cands:
    line = str(R(pi)).ljust(10)
    line += (str(R(alone_pct(pi, base)[1])) + '%').rjust(11)
    for n, c, fx in scenarios[1:]:
        p, pct = alone_pct(pi, c, fx)
        line += ' | ' + (str(R(pct)) + '%').rjust(12)
    print(line)

print()
print('=== 四、降本杠杆（换货代后能否回到客户可接受价位）===')
for cut, label in [(D('800'), '运费省 800（换货代/压计费重）'), (D('1200'), '运费省 1200')]:
    for buy_cut, l2 in [(D('0'), ''), (D('200'), ' +采购压 200')]:
        c = base - cut - buy_cut
        c90 = p90 - cut - buy_cut
        print(label + l2.ljust(14),
              '成本RMB', str(R(c)).rjust(8),
              '| 30% 需 PI', str(R(pi_for(D('0.30'), c))).rjust(8),
              '| P90 下 30% 需 PI', str(R(pi_for(D('0.30'), c90))).rjust(8))
