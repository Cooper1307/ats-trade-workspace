# -*- coding: utf-8 -*-
r"""重出所有 T3 详情图以套用修正后的页脚主体（全大写）。
只重出由 build_slot_images.detail_panel / dim_panel 生成的、文件名带「详情D」且尺寸 750 宽的图；
不碰实拍主图、不碰外部交付件、不动后台。零积分。
按各生成脚本重跑即可（脚本都带 __main__ 保护、幂等 force=True）。
"""
import os
import subprocess
import sys

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
SCRIPTS = [
    'build_t3_gaps.py',
    'build_d34_t3_20261109.py',
    'build_10_d1d2.py',
    'build_pina_d1d2.py',
    'build_1106_t3_details.py',
    'build_zero_credit_slots.py',
    'build_8_zero_credit.py',
    'build_cby_zero_credit.py',
    'build_10_d1d2.py',
]
seen = set()
for s in SCRIPTS:
    if s in seen:
        continue
    seen.add(s)
    p = os.path.join(TOOLS, s)
    if not os.path.isfile(p):
        print('SKIP missing', s)
        continue
    r = subprocess.run([sys.executable, '-X', 'utf8', p],
                       capture_output=True, text=True, encoding='utf-8', errors='ignore')
    ok = [x for x in r.stdout.splitlines() if x.startswith('  OK') or x.startswith('OK ')]
    print('%-36s rc=%s  outputs=%d' % (s, r.returncode, len(ok)))
    if r.returncode != 0:
        print('   stderr:', r.stderr[:300])
print('DONE')
