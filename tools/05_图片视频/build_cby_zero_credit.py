# -*- coding: utf-8 -*-
r"""搬运车零积分成图：全部本地 Pillow，不联网、不生图、不调 AI 服务。
- 主图：4 张 1600² 白底原图 → 边界钳白 + bbox 居中 + 1000²；左上角贴官方 ATS_logo.png（现成文件）
- 详情：3 张 T3 矢量信息图，参数全 [to be confirmed]，不写价格/载荷/质保
"""
import os
import importlib.util
from collections import deque
from PIL import Image

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)

BATCH = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'
SRC = os.path.join(BATCH, '8', '02_素材', '实拍_20261110')
OUT = os.path.join(BATCH, '03_产出', '搬运车_CBY25', '图位')
os.makedirs(OUT, exist_ok=True)
LOGO = r'd:\MyData\projects\01-活跃项目\07_外贸业务\11_单据\_assets\ATS_logo.png'
WHITE = (255, 255, 255)
TBC = '[to be confirmed]'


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


def paste_logo(canvas):
    if not os.path.isfile(LOGO):
        print('  logo missing, skip')
        return canvas
    lg = Image.open(LOGO).convert('RGBA')
    tw = int(canvas.width * 0.15)
    lg.thumbnail((tw, tw), Image.LANCZOS)
    x, y = int(canvas.width * 0.04), int(canvas.height * 0.04)
    canvas.paste(lg, (x, y), lg)
    return canvas


MAINS = [
    ('H0521db05d1384fa7bc4ca4f6fce2cf29c_conv.png', 'ATS-CBY25_主图01_白底45度_v1_1000.png'),
    ('Hde1d197ef4654c70b073bc4d623ffaf3t_conv.png', 'ATS-CBY25_主图02_白底右侧视_v1_1000.png'),
    ('Heaeafd6f2ef74316a789edc0749b443fK_conv.png', 'ATS-CBY25_主图03_白底左侧视_v1_1000.png'),
    ('H87c0d501fb6a444b9ed404d1b14d290a1_conv.png', 'ATS-CBY25_主图04_白底俯视_v1_1000.png'),
]
for src, out in MAINS:
    sp = os.path.join(SRC, src)
    if not os.path.isfile(sp):
        print('MISS', src)
        continue
    im = Image.open(sp).convert('RGB')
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
    final = paste_logo(final)
    op = os.path.join(OUT, out)
    final.save(op, 'PNG', optimize=True)
    px = final.load()
    corners = [min(px[2, 2]), min(px[997, 2]), min(px[2, 997]), min(px[997, 997])]
    print('%s %-48s corners%s MB%.2f' % ('PASS' if min(corners) >= 245 else 'WARN',
                                          out[:48], corners, os.path.getsize(op) / 1048576))

# ---------- T3 详情（参数全 TBC，不写价格/载荷/质保/交期） ----------
D1 = [
    ('Product', 'Manual Hydraulic Pallet Jack (Standard Series)'),
    ('Model', TBC), ('Rated Load', TBC), ('Fork Length', TBC),
    ('Fork Width', TBC), ('Lowered Height', TBC), ('Max Lift Height', TBC),
    ('Hydraulic Pump', TBC), ('Steering / Load Wheels', TBC),
    ('Net / Gross Weight', TBC), ('Packing Dimensions', TBC),
    ('Brand', 'ATS'),
]
D2 = [
    ('Installation', 'Indoor flat warehouse flooring'),
    ('Pallet Fit', 'Standard Euro / regional pallets, to be confirmed'),
    ('Gradient Limit', TBC), ('Load Distribution', 'Evenly distributed across both forks'),
    ('Site Check', 'Floor condition verified by the buyer'),
    ('Options', TBC), ('Commissioning', TBC),
    ('Photo Note', 'Application photos to be supplied'),
    ('Confirmation', 'Specifications subject to written confirmation'),
    ('Brand', 'ATS'),
]
D3 = [
    ('Packing Method', TBC), ('Handle Position', TBC),
    ('Pallet / Skid', TBC), ('Carton / Crate Size', TBC),
    ('Gross Weight', TBC), ('Container Loading', TBC),
    ('Marking', 'Neutral packing, subject to confirmation'),
    ('Documents', 'Commercial invoice / packing list / bill of lading'),
    ('Lead Time', TBC), ('Freight Terms', TBC),
    ('Packing Photo', 'to be supplied - T3 info panel for now'),
    ('Brand', 'ATS'),
]
for name, title, rows in [
    ('ATS-CBY25_详情D1_参数表_v1_750.png', 'Pallet Jack - Specs', D1),
    ('ATS-CBY25_详情D2_安装与使用说明_v1_750.png', 'Pallet Jack - Application', D2),
    ('ATS-CBY25_详情D3_包装与装运_v1_750.png', 'Pallet Jack - Packing', D3),
]:
    bsi.save(bsi.detail_panel(title, rows), os.path.join(OUT, name), dry=False, force=True)
print('DONE - 全部本地生成，零 AI 生图 / 零积分')
