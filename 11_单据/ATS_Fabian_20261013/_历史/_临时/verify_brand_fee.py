# -*- coding: utf-8 -*-
"""独立复算第 5 页关键格，确认公式期望值。"""
from decimal import Decimal as D


def R(x):
    return D(x).quantize(D('0.01'))


fx = D('6.60')
b3, b4, b5, b6 = D('210'), D('2'), D('684'), D('76')
b8, b9, b10, b11 = D('1300'), D('80'), D('3688.5'), D('129')

b14 = b3 * b4
b17 = b14 + b5 + b6
b18 = R(b17 * D('0.03'))
b22 = b8 + b9 + b10 + b11
b23 = b22 / fx
b25 = b17 - (b23 + b18)
b26 = b25 / b17 * 100

gap = b5 - (b22 - b8 - b9) / fx
pct_refund = ((b17 - gap) * D('0.97') - b23) / (b17 - gap) * 100

checks = {
    'B17 总收入': (b17, D('1180.00')),
    'B18 平台费': (R(b18), D('35.40')),
    'B22 人民币成本': (R(b22), D('5197.50')),
    'B23 折美元': (R(b23), D('787.50')),
    'B25 净利': (R(b25), D('357.10')),
    'B26 净利率': (R(b26), D('30.26')),
    'B68 品牌费折美元': (R(b11 / fx), D('19.55')),
    'B69 品牌费 pp': (R((b11 / fx) / b17 * 100), D('1.66')),
    'B71 运费缓冲': (R(gap), D('105.59')),
    'B72 退差额后净利率': (R(pct_refund), D('23.70')),
}

ok = True
for k, (got, exp) in checks.items():
    flag = 'OK ' if got == exp else 'DIFF'
    if got != exp:
        ok = False
    print(flag, k, got, '期望', exp)

print('ALL MATCH' if ok else 'MISMATCH')
