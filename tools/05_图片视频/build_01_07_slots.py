# -*- coding: utf-8 -*-
r"""补 01 控制板 / 07 6204RS 两个空档目录的图位成图（确定性，不重绘产品）。

01 控制板（两品拆分：FSZ / EC500）：
  - 白底主图 1254² → 1000²（纯白底，仅居中缩放 + 边界钳白）
  - 参数表 EN 2000×1500 → 750 宽；接线图 EN/ES 1024×655 → 750 宽
07 6204RS：
  - 图⑤ 木桌实拍 S6204RS → T2 白底化（暖光/木纹钳白，产品不重绘）→ M1 1000²
  - 图① 白底黑封正面 800×684 → M2 1000²
  - D1/D2 由 build_slot_images 的 detail_panel/dim_panel 产出
"""
import os
import importlib.util
from PIL import Image, ImageDraw
from collections import deque

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
WHITE = (255, 255, 255)


def clamp_border_white(img, cut=246):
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


def warm_bg_to_white(img, dist=95):
    """木桌暖光 → 白底：以图片四边的实际颜色为种子，做颜色距离 BFS。
    木纹颜色不均匀，用「与边界种子色的 RGB 距离」自适应判定，避免手调阈值。
    产品（黑胶封/银环）与木纹色距大，不会被吃。"""
    img = img.convert('RGB')
    w, h = img.size
    px = img.load()

    # 四边种子平均色
    seeds = []
    for x in range(w):
        seeds.append(px[x, 0]); seeds.append(px[x, h - 1])
    for y in range(h):
        seeds.append(px[0, y]); seeds.append(px[w - 1, y])
    ar = sum(s[0] for s in seeds) // len(seeds)
    ag = sum(s[1] for s in seeds) // len(seeds)
    ab = sum(s[2] for s in seeds) // len(seeds)

    def bg(x, y):
        r, g, b = px[x, y]
        d = ((r - ar) ** 2 + (g - ag) ** 2 + (b - ab) ** 2) ** 0.5
        return d <= dist

    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if bg(x, y) and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if bg(x, y) and not seen[y * w + x]:
                seen[y * w + x] = 1; q.append((x, y))
    while q:
        x, y = q.popleft()
        px[x, y] = WHITE
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and bg(nx, ny):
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


def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, 'PNG', optimize=True)
    print('  OK', os.path.basename(path), os.path.getsize(path) // 1024, 'KB')


def compare(before, after, path):
    w = 1000
    bh = int(before.height * w / before.width)
    canvas = Image.new('RGB', (w, bh + 1000 + 20), (240, 240, 240))
    canvas.paste(before.resize((w, bh), Image.LANCZOS), (0, 0))
    canvas.paste(after, (0, bh + 20))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    canvas.save(path, 'PNG', optimize=True)


# ============ 01 控制板 ============
D01 = os.path.join(BASE, r'01_控制板_ATS-EC500')
M01 = os.path.join(D01, '02_素材')
O01 = os.path.join(D01, '03_产出', '图位')
print('== 01 控制板 ==')
for sku, src, out in [
    ('ATS-EC500', 'ATS-EC500_图01_白底主图_20261028.png', 'ATS-EC500_主图01_白底正面_v1_1000.png'),
    ('ATS-FSZ', 'ATS-FSZ_图01_白底主图_20261015.png', 'ATS-FSZ_主图01_白底正面_v1_1000.png'),
]:
    im = Image.open(os.path.join(M01, src)).convert('RGB')
    im = clamp_border_white(im)
    im = square_1000(im)
    save(im, os.path.join(O01, out))

# 参数表 / 接线图 → 750 宽
for src, out, maxw in [
    ('ATS-EC500_参数表_EN_20261028.png', 'ATS-EC500_详情D1_参数表_EN_v1_750.png', 750),
    ('ATS-EC500_图02_接线图EN_20261022.png', 'ATS-EC500_详情D2_接线图EN_v1_750.png', 750),
    ('ATS-EC500_图03_接线图ES_20261022.png', 'ATS-EC500_详情D3_接线图ES_v1_750.png', 750),
]:
    im = Image.open(os.path.join(M01, src)).convert('RGB')
    w, h = im.size
    nh = int(h * maxw / w)
    im = im.resize((maxw, nh), Image.LANCZOS)
    save(im, os.path.join(O01, out))

# ============ 07 6204RS ============
D07 = os.path.join(BASE, r'07_6204RS轴承_1602005862006')
M07 = os.path.join(D07, '02_素材', '主图_现有5张_参考')
O07 = os.path.join(D07, '03_产出', '图位')
print('== 07 6204RS ==')
# M1: 木桌实拍 S6204RS → 圆形蒙版白底（轴承是标准圆形，圆外全白、圆内保留）
src5 = os.path.join(M07, '主图_6204RS轴承_现有05_木桌实拍S6204RS_20261105.jpg')
im5 = Image.open(src5).convert('RGB')
w5, h5 = im5.size
# 找产品（暗色轴承）bbox：亮度阈值 < 150 的像素范围
gray = im5.convert('L')
pxs = gray.load()
xs, ys = [], []
for yy in range(0, h5, 2):
    for xx in range(0, w5, 2):
        if pxs[xx, yy] < 120:
            xs.append(xx); ys.append(yy)
if xs:
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r = max(x1 - x0, y1 - y0) // 2
else:
    cx, cy, r = w5 // 2, h5 // 2, int(min(w5, h5) * 0.45)
mask_canvas = Image.new('RGB', (w5, h5), WHITE)
# 圆形内贴原图
circle_mask = Image.new('L', (w5, h5), 0)
ImageDraw.Draw(circle_mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
mask_canvas.paste(im5, (0, 0), circle_mask)
w5final = square_1000(mask_canvas)
save(w5final, os.path.join(O07, 'ATS-S6204RS_主图01_白底45度_v1_1000.png'))
compare(im5, w5final, os.path.join(O07, '_对比_07_主图01_白底化前后.png'))

# M2: 白底黑封正面 → 1000²
src1 = os.path.join(M07, '主图_6204RS轴承_现有01_白底黑封正面_20261105.jpg')
im1 = Image.open(src1).convert('RGB')
m2 = clamp_border_white(im1)
m2 = square_1000(m2)
save(m2, os.path.join(O07, 'ATS-S6204RS_主图02_白底正面_v1_1000.png'))

# D1 参数表 / D2 尺寸图（T3）
ROWS = [
    ('Model', 'S6204RS'),
    ('Type', 'Deep Groove Ball Bearing'),
    ('Bore d', '20 mm'),
    ('Outside Diameter D', '47 mm'),
    ('Width B', '14 mm'),
    ('Structure', 'Single row deep groove'),
    ('Seal', 'RS / 2RS (to be confirmed)'),
    ('Material', 'Stainless steel (S prefix)'),
    ('Precision', 'P0 (to be confirmed)'),
    ('Brand', 'ATS'),
]
DIMS = [('Outside Diameter D', '47'), ('Bore d', '20'), ('Width B', '14')]
d1 = bsi.detail_panel('S6204RS Bearing — Specs', ROWS)
d2 = bsi.dim_panel('S6204RS Bearing', DIMS)
bsi.save(d1, os.path.join(O07, 'ATS-S6204RS_详情D1_参数表_v1_750.png'), dry=False, force=True)
bsi.save(d2, os.path.join(O07, 'ATS-S6204RS_详情D2_尺寸图_v1_750.png'), dry=False, force=True)
print('DONE')
