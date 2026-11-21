# -*- coding: utf-8 -*-
r"""采纳第三份报告（v1.3 二次审校）的 M1/M2 白底修正项（量化后修正做法）。

实测：整图 24%~40% 近白像素为 252 而非 255（不是局部 inpaint 伪影，是底色偏灰）。
做法：从四边出发做 4 邻域 BFS，只把「与白底连通、且亮度 232..254 的低饱和近白像素」
钳为纯白 255；产品内部银色高光不与边界连通 → 保留，不失真。
不重绘产品、不 AI 生图、零积分。
"""
import os
from collections import deque
from PIL import Image

D = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\05_叉车轮辋_10寸OTR_13247139\03_产出\图位'
FILES = ['ATS-ORW10_主图01_白底侧视_v1_1000.png',
         'ATS-ORW10_主图02_白底正面_v1_1000.png']


def near_white(p):
    mn, mx = min(p), max(p)
    return mn >= 232 and mx - mn <= 24 and mx < 255


for f in FILES:
    p = os.path.join(D, f)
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
    im.save(p, 'PNG', optimize=True)
    print('%-50s 钳白 %7d px (%.1f%%) -> %dKB' %
          (f[:50], n, 100.0 * n / (w * h), os.path.getsize(p) // 1024))
print('DONE - 本地处理，零 AI 生图 / 零积分')
