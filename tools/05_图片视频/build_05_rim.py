# -*- coding: utf-8 -*-
r"""05 叉车轮辋：LANDCROWN 白底图 → 红色 logo 精确检测 + inpaint 抹除 → 1000² 主图。
产品为黑/灰轮辋无红色，红色高饱和像素即 logo，可安全定位。
"""
import os
import numpy as np
import cv2
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC = os.path.join(BASE, r'05_叉车轮辋_10寸OTR_13247139\02_素材\外采_20261109')
OUT = os.path.join(BASE, r'05_叉车轮辋_10寸OTR_13247139\03_产出\图位')
os.makedirs(OUT, exist_ok=True)
WHITE = (255, 255, 255)

JOBS = [
    ('landcrown_rim_02.jpg', 'ATS-ORW10_主图01_白底45度_v1_1000.png', '02'),
    ('landcrown_rim_03.jpg', 'ATS-ORW10_主图02_白底正面_v1_1000.png', '03'),
    ('landcrown_rim_05.jpg', 'ATS-ORW10_主图03_白底侧视_v1_1000.png', '05'),
]


def imread_u(path):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)


def imwrite_u(path, img):
    ok, buf = cv2.imencode(os.path.splitext(path)[1], img)
    if ok:
        buf.tofile(path)
    return ok


def remove_red_logo(bgr):
    """检测高饱和红色像素（logo），膨胀后 inpaint 用白底自然填充。"""
    b, g, r = cv2.split(bgr.astype(np.int16))
    mask = ((r > 140) & (r - g > 55) & (r - b > 55)).astype(np.uint8) * 255
    # 只保留左上角小范围（logo 区域），避免膨胀越界啃到轮圈
    h, w = mask.shape[:2]
    mask[int(h * 0.20):, :] = 0
    mask[:, int(w * 0.55):] = 0
    if mask.sum() == 0:
        return bgr, 0
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    mask = cv2.dilate(mask, k, iterations=2)
    out = cv2.inpaint(bgr, mask, 5, cv2.INPAINT_TELEA)
    # inpaint 后把残留偏红像素再钳白
    b2, g2, r2 = cv2.split(out.astype(np.int16))
    resid = ((r2 > 150) & (r2 - g2 > 45) & (r2 - b2 > 45))
    resid[int(h * 0.45):, :] = False
    out[resid] = (255, 255, 255)
    return out, int(mask.sum() // 255)


def square_1000_pil(im):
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
    canvas = Image.new('RGB', (w, bh + 1000 + 20), (240, 240, 240))
    canvas.paste(before.resize((w, bh), Image.LANCZOS), (0, 0))
    canvas.paste(after, (0, bh + 20))
    canvas.save(path, 'PNG', optimize=True)


for src, out, tag in JOBS:
    bgr = imread_u(os.path.join(SRC, src))
    cleaned, npix = remove_red_logo(bgr)
    im = Image.fromarray(cv2.cvtColor(cleaned, cv2.COLOR_BGR2RGB))
    final = square_1000_pil(im)
    p = os.path.join(OUT, out)
    final.save(p, 'PNG', optimize=True)
    print('OK', out, 'logo_px=%d' % npix, os.path.getsize(p) // 1024, 'KB')
    before = Image.open(os.path.join(SRC, src)).convert('RGB')
    compare(before, final, os.path.join(OUT, '_对比_05_去标_%s.png' % tag))
print('DONE')
