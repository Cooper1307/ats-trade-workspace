# -*- coding: utf-8 -*-
"""只读：核对 Gemini 6 处 P0 在本地快照里是否有真值支撑。"""
import os
import re
import glob
import html as html_mod

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, '8')
t = open(glob.glob(os.path.join(D, '*.html'))[0], encoding='utf-8', errors='ignore').read()


def strip(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html_mod.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()


KEYS = ['US $ 55', '$55', '55.00', '3500', '200 x 200 x 200', 'Wheelbase',
        'Gradeability', '1050', '0.25', '智能运费模板', '买卖双方协商物流',
        '不符合要求', '13223444', '至少需满足一个核心国家运费可计算',
        '质保', '1000 kg', '5.4', '5400', '2000 x 1200', '8428',
        'Brand', 'Province', 'Hubei', 'FAQ', '卖点']
for k in KEYS:
    idxs = [m.start() for m in re.finditer(re.escape(k), t)][:3]
    if not idxs:
        print('%-30s : (未在 DOM 出现)' % k)
        continue
    for i in idxs[:2]:
        ctx = strip(t[max(0, i - 130):i + 150])
        print('%-30s : %s' % (k, ctx[:200]))
    print('-' * 90)
print('DONE')
