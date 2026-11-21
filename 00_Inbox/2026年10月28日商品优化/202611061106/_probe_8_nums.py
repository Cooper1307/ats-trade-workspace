# -*- coding: utf-8 -*-
"""只读：核对 v2.0 声称的 1050/5.4/210/420/5800 等数值在保存页里的真实语境。"""
import os
import re
import glob
import html as html_mod

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, '8')
t = open(glob.glob(os.path.join(D, '*.html'))[0], encoding='utf-8', errors='ignore').read()


def strip(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html_mod.unescape(s)).strip()


for kw in ['1050', '5.4', '210', '420', '490', '5800', '6.55', 'SJL10',
           'Low Profile', 'Single Scissor', 'Anti-Pinch', 'Trip Bar',
           'Wheelbase', 'Gradeability', '1000 kg', '2000 x 1200']:
    ms = [m.start() for m in re.finditer(re.escape(kw), t)]
    print('=== %-18s x%d' % (kw, len(ms)))
    for i in ms[:3]:
        print('     ', strip(t[max(0, i - 110):i + 130])[:210])
print('DONE')
