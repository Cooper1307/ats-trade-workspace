# -*- coding: utf-8 -*-
"""补同步 06 包里 3 张被文件名脱敏改名的钳白成图（按槽位编号定位）。"""
import os
import glob
import shutil
import zipfile
import hashlib

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
PKG = os.path.join(BASE, '_AIStudio审校包_20261110', '06_PU穿梭车轮_AIStudio审校包_20261110')
SRC = os.path.join(BASE, '06_pepsen供应商商品_1062634423847', '03_产出', '图位')

# 槽位编号 -> 修后源
MAP = {
    '成图_detail-12_': 'ASTRA-PU_ORANGE_BORE_详情_白底_v1_750.png',
    '成图_main-05_': 'ASTRA-PU_GREEN_BACK_主图_白底_v1_1000.png',
    '成图_main-11_': 'ASTRA-PU_ORANGE_BORE_主图_白底_v1_1000.png',
    # 橙轮卖点图在包内编号 05，也一并保底
    '成图_detail-05_': 'ASTRA-PU_详情D5_橙轮卖点_去标_v1_750.jpg',
}
n = 0
for f in os.listdir(PKG):
    for pre, srcname in MAP.items():
        if not f.startswith(pre):
            continue
        sp = os.path.join(SRC, srcname)
        if not os.path.isfile(sp):
            print('MISS SRC', srcname)
            continue
        shutil.copy2(sp, os.path.join(PKG, f))
        print('synced %-46s <- %s' % (f[:46], srcname))
        n += 1
shutil.make_archive(PKG, 'zip', root_dir=PKG)

# 复核
z = zipfile.ZipFile(PKG + '.zip')
src_md5 = {os.path.basename(p): hashlib.md5(open(p, 'rb').read()).hexdigest()
           for p in glob.glob(os.path.join(SRC, '*')) if os.path.isfile(p)}
ok = 0
for f in z.namelist():
    if not f.startswith('成图_'):
        continue
    h = hashlib.md5(z.read(f)).hexdigest()
    if h in src_md5.values():
        ok += 1
    else:
        print('  STILL DIFF', f[:60])
print('synced', n, '| 包内与源一致:', ok)
print('DONE')
