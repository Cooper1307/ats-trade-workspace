# -*- coding: utf-8 -*-
r"""修 202611061106 批次主图：
- 目录 6 淡蓝底 → 边界 BFS 钳纯白（黑产品不受影响）
- 目录 3 底部淡水印 → 边界近白钳白
不重绘产品。
"""
import os
from collections import deque
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'
WHITE = (255, 255, 255)


def border_to_white(img, near):
    img = img.convert('RGB')
    w, h = img.size
    px = img.load()
    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if near(px[x, y]) and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if near(px[x, y]) and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    while q:
        x, y = q.popleft()
        px[x, y] = WHITE
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and near(px[nx, ny]):
                seen[ny * w + nx] = 1; q.append((nx, ny))
    return img


def pale(rgb):
    r, g, b = rgb
    return min(r, g, b) >= 205 and (max(r, g, b) - min(r, g, b)) <= 48


JOBS = [
    ('6', 'ATS-ICJ_主图01_白底三视_v1_1000.png', pale),
    ('6', 'ATS-ICJ_主图02_白底组合_v1_1000.png', pale),
    ('3', 'ATS-MLT200_主图01_白底45度_v1_1000.png', lambda c: min(c) >= 238),
]
for n, name, near in JOBS:
    p = os.path.join(BASE, n, '03_产出', '图位', name)
    if not os.path.exists(p):
        print('MISS', n, name)
        continue
    im = border_to_white(Image.open(p).convert('RGB'), near)
    im.save(p, 'PNG', optimize=True)
    px = im.load()
    corners = [min(px[0, 0]), min(px[im.width - 1, 0]), min(px[0, im.height - 1]),
               min(px[im.width - 1, im.height - 1])]
    print('OK', n, name, 'corners', corners)
print('DONE')
