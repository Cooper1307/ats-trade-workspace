# -*- coding: utf-8 -*-
r"""目录 8 主图三张落地（零积分，全部本地 Pillow）：
- 原件归档：02_素材/外部AI重绘_20261110/
- 成图：03_产出/图位/ 1000²，M1/M2 白底图做边界近白钳白 + bbox 居中；M5 场景图只等比缩放
- 质检：尺寸/1:1/四角/EXIF/体积
"""
import os
import shutil
from collections import deque
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'
SRC = BASE  # 三张原件在批次根
ARC = os.path.join(BASE, '8', '02_素材', '外部AI重绘_20261110')
OUT = os.path.join(BASE, '8', '03_产出', '图位')
os.makedirs(ARC, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
WHITE = (255, 255, 255)

JOBS = [
    ('工业剪式升降台产品展示.png', 'ATS-SJL_主图01_白底45度_v1_1000.png', 'clamp'),
    ('工业剪叉式升降台 1000公斤 亚洲欧美.png', 'ATS-SJL_主图02_白底45度_参数标注_v1_1000.png', 'clamp'),
    ('工业工作站与托盘输送线示意图.png', 'ATS-SJL_主图05_工位场景_v1_1000.png', 'plain'),
]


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


def pale(c):
    r, g, b = c
    return min(r, g, b) >= 228 and (max(r, g, b) - min(r, g, b)) <= 22


for src_name, out_name, mode in JOBS:
    sp = os.path.join(SRC, src_name)
    if not os.path.isfile(sp):
        print('MISS', src_name)
        continue
    # 原件归档（复制，原件留在批次根不动）
    dp = os.path.join(ARC, src_name)
    if not os.path.exists(dp):
        shutil.copy2(sp, dp)
    im = Image.open(sp).convert('RGB')
    if mode == 'clamp':
        im = border_to_white(im, pale)
        bw = im.convert('L').point(lambda v: 255 if v < 245 else 0)
        bbox = bw.getbbox()
        if bbox:
            side = int(max(bbox[2] - bbox[0], bbox[3] - bbox[1]) * 1.10)
            cx, cy = (bbox[0] + bbox[2]) // 2, (bbox[1] + bbox[3]) // 2
            canvas = Image.new('RGB', (side, side), WHITE)
            canvas.paste(im, (-(cx - side // 2), -(cy - side // 2)))
            im = canvas
    final = im.resize((1000, 1000), Image.LANCZOS)
    op = os.path.join(OUT, out_name)
    final.save(op, 'PNG', optimize=True)
    px = final.load()
    corners = [min(px[2, 2]), min(px[997, 2]), min(px[2, 997]), min(px[997, 997])]
    exif = bool(final.getexif())
    mb = os.path.getsize(op) / 1048576
    ok = min(corners) >= 245 and not exif and mb < 5
    print('%s %-52s corners%s exif%s MB%.2f' % ('PASS' if ok else 'WARN', out_name[:52],
                                                corners, exif, mb))
print('DONE - 本地生成，零 AI 生图 / 零积分')
