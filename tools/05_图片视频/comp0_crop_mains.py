# -*- coding: utf-8 -*-
"""09 拆品A：从 comp0 黑底营销长图裁出两只白色金刚石导轮，产出白底 1000² 主图。

确定性流程（不重绘产品）：
  1) 在 y∈[0.18H, 0.52H] 暗带内按亮度阈值找亮色连通域，取最大 1~2 个 bbox；
  2) 各 bbox 外扩 4% 裁切 → dark_border_to_white 钳白 → despeckle → 非白 bbox 居中 → 1000²；
  3) 每张输出「裁切原图 | 成图」对比图，必须人工目检。

用法：
  python -X utf8 comp0_crop_mains.py --probe   # 只打印 bbox，不写盘
  python -X utf8 comp0_crop_mains.py
"""
import os
import argparse
import cv2
import numpy as np
from collections import deque
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC = os.path.join(BASE, r'09_pepsen供应商商品_1040084399376\02_素材\重绘净图_20261104\comp0_主视觉_拼音已抹.png')
OUTDIR = os.path.join(BASE, r'09_pepsen供应商商品_1040084399376\03_产出\品A_白色金刚石包胶导轮_20261107\图位')
WHITE = (255, 255, 255)


# comp0 为 800×2048 黑底营销长图。逐张目检后固定矩形精裁（相对坐标），
# 避开搭叠区切边：竖立白轮（带轴承+磨料环，主图01）、左下叠放轮组（场景位）。
FIXED = [
    (0.455, 0.250, 0.965, 0.505),   # 竖立白轮：完整单主体
    (0.030, 0.400, 0.560, 0.580),   # 左下叠放轮组：场景/侧视（含磨料环带）
]

# 裁切必然带入相邻搭叠轮的残片 → 当成背景杂物，用白矩形确定性擦除（成图相对坐标）。
# 纪律：矩形只覆盖「另一只轮的残影/背景」，绝不覆盖主产品本体像素。
CLEANUP = {
    0: [(0.000, 0.545, 0.350, 1.000), (0.000, 0.930, 1.000, 1.000)],   # 主图01 左下残片 + 底部残线
    1: [(0.735, 0.130, 1.000, 0.675), (0.000, 0.930, 1.000, 1.000)],   # 主图02 右上残边 + 底部残线
}

# 去噪会把磨料环上的深色颗粒误判成噪点打白（W2 实测），按图开关
DESPECKLE = {0: True, 1: False}


def paint_white(img, rects):
    """白矩形擦除背景杂物（相对坐标）。"""
    from PIL import ImageDraw
    img = img.convert('RGB')
    d = ImageDraw.Draw(img)
    w, h = img.size
    for x0, y0, x1, y1 in rects:
        d.rectangle([int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)], fill=WHITE)
    return img


def find_wheel_bboxes(im):
    """固定矩形（相对→绝对像素），来源＝comp0 逐张目检，不臆测。"""
    w, h = im.size
    return [(int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))
            for x0, y0, x1, y1 in FIXED]


def dark_border_to_white(img, cut=110):
    """从四边 BFS，把与边界相连的暗像素钳白（黑底营销图 → 白底）。"""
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
                seen[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if lum[y][x] < cut and not seen[y * w + x]:
                seen[y * w + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        px[x, y] = WHITE
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and lum[ny][nx] < cut:
                seen[ny * w + nx] = 1
                q.append((nx, ny))
    return img


def despeckle(img, min_area=220, cut=200):
    img = img.convert('RGB')
    w, h = img.size
    px = img.load()
    seen = bytearray(w * h)
    for sy in range(h):
        for sx in range(w):
            idx = sy * w + sx
            if seen[idx]:
                continue
            r, g, b = px[sx, sy]
            if min(r, g, b) >= cut:
                seen[idx] = 1
                continue
            comp, q = [], deque([(sx, sy)])
            seen[idx] = 1
            while q:
                x, y = q.popleft()
                comp.append((x, y))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx]:
                        r2, g2, b2 = px[nx, ny]
                        if min(r2, g2, b2) < cut:
                            seen[ny * w + nx] = 1
                            q.append((nx, ny))
                        else:
                            seen[ny * w + nx] = 1
            if len(comp) < min_area:
                for x, y in comp:
                    px[x, y] = WHITE
    return img


def square_1000(im):
    bbox = im.convert('L').point(lambda v: 255 if v < 245 else 0).getbbox()
    if bbox:
        bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        side = int(max(bw, bh) * 1.18)
        cx, cy = (bbox[0] + bbox[2]) // 2, (bbox[1] + bbox[3]) // 2
        left, top = cx - side // 2, cy - side // 2
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, (-left, -top))
    else:
        w, h = im.size
        side = max(w, h)
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, ((side - w) // 2, (side - h) // 2))
    return canvas.resize((1000, 1000), Image.LANCZOS)


def compare(before, after, path):
    w = 1000
    bh = int(before.height * w / before.width)
    ah = int(after.height * w / after.width)
    canvas = Image.new('RGB', (w, bh + ah + 20), (240, 240, 240))
    canvas.paste(before.resize((w, bh), Image.LANCZOS), (0, 0))
    canvas.paste(after, (0, bh + 20))
    canvas.save(path, 'PNG', optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--probe', action='store_true', help='只打印 bbox，不写盘')
    a = ap.parse_args()
    im = Image.open(SRC).convert('RGB')
    print('source:', SRC, im.size)
    bboxes = find_wheel_bboxes(im)
    print('bboxes (x0,y0,x1,y1):', bboxes)
    if a.probe:
        return
    if not bboxes:
        print('NO BBOX FOUND — abort')
        return
    os.makedirs(OUTDIR, exist_ok=True)
    w, h = im.size
    outs = []
    for i, (x0, y0, x1, y1) in enumerate(bboxes, 1):
        mx, my = int((x1 - x0) * 0.04), int((y1 - y0) * 0.04)
        cx0, cy0 = max(0, x0 - mx), max(0, y0 - my)
        cx1, cy1 = min(w, x1 + mx), min(h, y1 + my)
        crop = im.crop((cx0, cy0, cx1, cy1))
        proc = dark_border_to_white(crop)
        if DESPECKLE.get(i - 1, True):
            proc = despeckle(proc)
        final = square_1000(proc)
        if (i - 1) in CLEANUP:
            final = paint_white(final, CLEANUP[i - 1])
        name = 'ATS-DGW-W%s_主图0%d_白底_%s_v1_1000.png' % (
            i, i, '正面带磨料环' if i == 1 else '侧面全视')
        out = os.path.join(OUTDIR, name)
        final.save(out, 'PNG', optimize=True)
        cmp_path = os.path.join(OUTDIR, '_对比_品A_主图0%d_裁切前后.png' % i)
        compare(crop, final, cmp_path)
        outs.append((name, os.path.getsize(out) // 1024))
        print('OK ->', name, outs[-1][1], 'KB  bbox=', (x0, y0, x1, y1))
    print('DONE:', len(outs), 'mains ->', OUTDIR)


if __name__ == '__main__':
    main()
