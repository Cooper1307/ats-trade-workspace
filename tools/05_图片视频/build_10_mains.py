# -*- coding: utf-8 -*-
r"""10 号（洗涤龙 PU 轮）主图成图：从供方 ibank 产品图确定性裁切/放大。
- M1: ibank_product_05.jpg 已是白底单主体（448²）→ 放大到 1000²（LANCZOS），边界近白钳纯白。
- M2: ibank_product_02.jpg 单只 45° 实拍（车间背景）→ 目检固定矩形裁主体 → 暗/杂背景钳白。
不重绘产品，只做白底抠图与居中；输出前后对比图供目检。
"""
import os
from PIL import Image, ImageDraw
from collections import deque

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC = os.path.join(BASE, r'10_pepsen供应商商品_1092282096319\02_素材\外采_20261109')
OUT = os.path.join(BASE, r'10_pepsen供应商商品_1092282096319\03_产出\图位')
os.makedirs(OUT, exist_ok=True)
WHITE = (255, 255, 255)


def clamp_border_white(img, cut=246):
    """把与四边相连的近白像素钳纯白（保产品内部高光/轮芯）。"""
    img = img.convert('RGB')
    w, h = img.size
    px = img.load()
    seen = bytearray(w * h)
    q = deque()
    def near(x, y):
        r, g, b = px[x, y]
        return min(r, g, b) >= cut
    for x in range(w):
        for y in (0, h - 1):
            if near(x, y) and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if near(x, y) and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    while q:
        x, y = q.popleft()
        px[x, y] = WHITE
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and near(nx, ny):
                seen[ny * w + nx] = 1; q.append((nx, ny))
    return img


def dark_border_to_white(img, cut=120):
    """车间暗背景 BFS 钳白（只钳与边界相连的暗像素）。"""
    img = img.convert('RGB')
    w, h = img.size
    px = img.load()
    lum = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            lum[y][x] = (r * 299 + g * 587 + b * 114) // 1000
    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if lum[y][x] < cut and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if lum[y][x] < cut and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    while q:
        x, y = q.popleft()
        px[x, y] = WHITE
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and lum[ny][nx] < cut:
                seen[ny * w + nx] = 1; q.append((nx, ny))
    return img


def square_1000(im):
    bw = im.convert('L').point(lambda v: 255 if v < 245 else 0)
    bbox = bw.getbbox()
    w, h = im.size
    if bbox:
        bwid, bhei = bbox[2] - bbox[0], bbox[3] - bbox[1]
        side = int(max(bwid, bhei) * 1.16)
        cx, cy = (bbox[0] + bbox[2]) // 2, (bbox[1] + bbox[3]) // 2
        left, top = cx - side // 2, cy - side // 2
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, (-left, -top))
    else:
        side = max(w, h)
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, ((side - w) // 2, (side - h) // 2))
    return canvas.resize((1000, 1000), Image.LANCZOS)


def compare(before, after, path):
    w = 1000
    bh = int(before.height * w / before.width)
    ah = 1000
    canvas = Image.new('RGB', (w, bh + ah + 20), (240, 240, 240))
    canvas.paste(before.resize((w, bh), Image.LANCZOS), (0, 0))
    canvas.paste(after, (0, bh + 20))
    canvas.save(path, 'PNG', optimize=True)


# --- M1：白底单主体放大 ---
im5 = Image.open(os.path.join(SRC, 'ibank_product_05.jpg')).convert('RGB')
m1 = clamp_border_white(im5)
m1 = square_1000(m1)
n1 = 'ATS-TWW-PU_主图01_白底正面_v1_1000.png'
m1.save(os.path.join(OUT, n1), 'PNG', optimize=True)
compare(im5, m1, os.path.join(OUT, '_对比_10_主图01_放大前后.png'))
print('OK', n1)

# --- M2：45° 单只实拍裁主体（目检固定矩形，避开左上角红轮与背景杂物）---
im2 = Image.open(os.path.join(SRC, 'ibank_product_02.jpg')).convert('RGB')
w, h = im2.size
crop = im2.crop((int(0.06 * w), int(0.02 * h), int(0.94 * w), int(0.99 * h)))
m2 = dark_border_to_white(crop, cut=110)
m2 = square_1000(m2)
n2 = 'ATS-TWW-PU_主图02_白底45度_v1_1000.png'
m2.save(os.path.join(OUT, n2), 'PNG', optimize=True)
compare(crop, m2, os.path.join(OUT, '_对比_10_主图02_裁切前后.png'))
print('OK', n2)
print('DONE ->', OUT)
