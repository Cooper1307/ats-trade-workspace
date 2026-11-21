# -*- coding: utf-8 -*-
r"""采纳 AI Studio v1.3 二次审校的「白底不纯」发现，批量修复 9 张白底产品图。

方法与 05 相同：从四边 BFS，只钳「与白底连通、亮度 232..254 低饱和」像素为 255。
场景图（工位场景）与刻字特写跳过——背景本该是环境色 / 胎面有浅色区，钳白有失真风险。
不重绘产品、不 AI 生图、零积分。
"""
import os
from collections import deque
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
JOBS = [
    ('06_pepsen供应商商品_1062634423847/03_产出/图位/ASTRA-PU_ORANGE_BORE_详情_白底_v1_750.png', 69.02),
    # 09 品B D4 为深灰场景 inpaint 去标图，非白底产品图，钳白会放大补块边缘 → 已从清单剔除（2026-11-11）
    ('06_pepsen供应商商品_1062634423847/03_产出/图位/ASTRA-PU_ORANGE_BORE_主图_白底_v1_1000.png', 47.23),
    ('03_PU承载轮_80x75-6204/03_产出/图位/ATS-PUW8075-6204_详情D5_结构分解_EN_v1_750.png', 39.36),
    ('06_pepsen供应商商品_1062634423847/03_产出/图位/ASTRA-PU_详情D5_橙轮卖点_去标_v1_750.jpg', 25.27),
    ('202611061106/5/03_产出/图位/ATS-S6204RS_主图04_红封正面_v1_1000.png', 13.18),
    ('07_6204RS轴承_1602005862006/03_产出/图位/ATS-S6204RS_主图03_白底45度_6204RS红封变体_v1_1000.png', 13.17),
    ('202611061106/5/03_产出/图位/ATS-S6204RS_主图03_三只混装_v1_1000.png', 11.66),
    ('06_pepsen供应商商品_1062634423847/03_产出/图位/ASTRA-PU_GREEN_BACK_主图_白底_v1_1000.png', 2.24),
]


def near_white(p):
    mn, mx = min(p), max(p)
    return mn >= 232 and mx - mn <= 24 and mx < 255


for rel, before in JOBS:
    p = os.path.join(BASE, rel.replace('/', os.sep))
    if not os.path.isfile(p):
        print('MISS', rel)
        continue
    im = Image.open(p).convert('RGB')
    w, h = im.size
    px = im.load()
    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if near_white(px[x, y]) and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if near_white(px[x, y]) and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    n = 0
    while q:
        x, y = q.popleft()
        px[x, y] = (255, 255, 255); n += 1
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and near_white(px[nx, ny]):
                seen[ny * w + nx] = 1; q.append((nx, ny))
    if p.lower().endswith('.jpg'):
        im.save(p, 'JPEG', quality=92, optimize=True)
    else:
        im.save(p, 'PNG', optimize=True)
    print('%-64s %5.2f%%->钳白%7dpx -> %dKB' %
          (os.path.basename(rel)[:64], before, n, os.path.getsize(p) // 1024))
print('DONE - 本地处理，零 AI 生图 / 零积分')
