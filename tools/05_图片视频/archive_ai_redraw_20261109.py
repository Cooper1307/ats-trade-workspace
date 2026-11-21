# -*- coding: utf-8 -*-
r"""把用户外部 AI 重绘的 8 张可用图归档到对应商品目录 02_素材/AI重绘_20261109/。
复制不移动（保留 D 盘原件）。不可用的 2 张不归档，脚本只打印说明。
归属依据：2026-11-09 逐张目检（见台账）。
"""
import os
import shutil

SRC = r'D:\MyData\Download\Edge\2025年12月8日~'
BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'

# (源文件名, 目标目录, 目标文件名)
JOBS = [
    # ---- 06 PU 穿梭车轮（红 PU + 铝芯；橙/黄为同系列变体）----
    ('红色聚氨酯工业滚轮产品图.png', '06_pepsen供应商商品_1062634423847',
     'AI重绘_06_红PU轮_白底正面_20261109.png'),
    ('橙色工业滚轮与金属轮毂.png', '06_pepsen供应商商品_1062634423847',
     'AI重绘_06_橙PU轮_白底45度_20261109.png'),
    ('聚氨酯穿梭车轮产品概览-2.png', '06_pepsen供应商商品_1062634423847',
     'AI重绘_06_产品概览_参数表版_20261109.png'),
    ('聚氨酯穿梭车工业轮产品概览-1.png', '06_pepsen供应商商品_1062634423847',
     'AI重绘_06_产品概览_竖版_20261109.png'),
    ('精密工程聚氨酯工业脚轮产品海报.png', '06_pepsen供应商商品_1062634423847',
     'AI重绘_06_六宫格规格拼图_海报_20261109.png'),
    ('聚氨酯工业轮广告海报.png', '06_pepsen供应商商品_1062634423847',
     'AI重绘_06_橙轮卖点海报_含工厂直销需去标_20261109.png'),
    # ---- 03 PU 承载轮 80×75-6204（内孔为 6204 轴承）----
    ('轴承结构示意图.png', '03_PU承载轮_80x75-6204',
     'AI重绘_03_结构分解_6204轴承孔_20261109.png'),
    # ---- 10 洗涤龙 PU 轮（青绿色轮缘）----
    ('青绿色橡胶金属滚轮 (4).png', '10_pepsen供应商商品_1092282096319',
     'AI重绘_10_青绿PU轮_白底正面_20261109.png'),
]

UNUSABLE = [
    ('工业展会中的高位堆垛车展台 (1).png', '展会现场照，含 RITONG 锐通 / Juli 第三方品牌 + 大量中文标牌，内容级不可用'),
    ('六宫格机械电气零件产品拼图.png', 'WARNER ELECTRIC 电磁离合器（PK 10 FIB / 7524283）+ UL 认证标，非本批商品'),
]

copied, missing = [], []
for src_name, dst_dir, dst_name in JOBS:
    sp = os.path.join(SRC, src_name)
    if not os.path.exists(sp):
        missing.append(src_name)
        continue
    out_dir = os.path.join(BASE, dst_dir, '02_素材', 'AI重绘_20261109')
    os.makedirs(out_dir, exist_ok=True)
    dp = os.path.join(out_dir, dst_name)
    shutil.copy2(sp, dp)
    copied.append((dst_dir, dst_name, os.path.getsize(dp) // 1024))

print('=== 已归档 %d 张 ===' % len(copied))
for d, n, kb in copied:
    print('  %-38s %-46s %5dKB' % (d[:38], n, kb))
if missing:
    print('=== 源文件缺失 ===')
    for m in missing:
        print('  ', m)
print('=== 不归档（%d 张）===' % len(UNUSABLE))
for n, why in UNUSABLE:
    print('  %s\n     -> %s' % (n, why))
