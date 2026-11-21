# -*- coding: utf-8 -*-
r"""2 号：Geolift SLP15 外采白底图 → 抹机身 GEOLIFT 白字 → 1000² 主图 + 750 详情。
机身红色为纯色，cv2.inpaint 局部填充不伤结构；不重绘产品。
"""
import os
import cv2
import numpy as np
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'
SRC = os.path.join(BASE, r'2\02_素材\外采_20261109\Geolift_SLP15_15T_scissor_pallet_truck.jpg')
OUT = os.path.join(BASE, r'2\03_产出\图位')
CMP = os.path.join(BASE, r'2\02_素材\外采_20261109')
os.makedirs(OUT, exist_ok=True)
WHITE = (255, 255, 255)


def imread_u(p):
    return cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)


def imwrite_u(p, img):
    ok, buf = cv2.imencode(os.path.splitext(p)[1], img)
    if ok:
        buf.tofile(p)


bgr = imread_u(SRC)
h, w = bgr.shape[:2]
mask = np.zeros((h, w), np.uint8)
# 白色竖排 GEOLIFT 字，目检相对坐标（576×500）
x0, y0, x1, y1 = 0.437, 0.225, 0.487, 0.410
cv2.rectangle(mask, (int(x0 * w), int(y0 * h)), (int(x1 * w), int(y1 * h)), 255, -1)
# 只抹「近白且落在红色机身上」的像素，避免吃掉叉架/黄黑警示条
rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
white_px = (rgb[:, :, 0] > 175) & (rgb[:, :, 1] > 175) & (rgb[:, :, 2] > 175)
mask[~white_px] = 0
mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1)
covered = int((mask > 0).sum()) / (h * w) * 100
cleaned = cv2.inpaint(bgr, mask, 5, cv2.INPAINT_TELEA)
im = Image.fromarray(cv2.cvtColor(cleaned, cv2.COLOR_BGR2RGB)).convert('RGB')

# 前后对比
before = Image.open(SRC).convert('RGB')
cmp = Image.new('RGB', (before.width * 2 + 16, before.height), (235, 235, 235))
cmp.paste(before, (0, 0))
cmp.paste(im, (before.width + 16, 0))
imwrite_u(os.path.join(CMP, '_对比_2_去GEOLIFT字前后.png'),
          cv2.cvtColor(np.asarray(cmp), cv2.COLOR_RGB2BGR))

# 1000² 主图：bbox 居中留白
bw = im.convert('L').point(lambda v: 255 if v < 245 else 0)
bbox = bw.getbbox()
if bbox:
    side = int(max(bbox[2] - bbox[0], bbox[3] - bbox[1]) * 1.14)
    cx, cy = (bbox[0] + bbox[2]) // 2, (bbox[1] + bbox[3]) // 2
    canvas = Image.new('RGB', (side, side), WHITE)
    canvas.paste(im, (-(cx - side // 2), -(cy - side // 2)))
else:
    side = max(im.size)
    canvas = Image.new('RGB', (side, side), WHITE)
    canvas.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
main = canvas.resize((1000, 1000), Image.LANCZOS)
p = os.path.join(OUT, 'ATS-SLP15_主图01_白底45度_v1_1000.png')
main.save(p, 'PNG', optimize=True)
print('OK main', os.path.getsize(p) // 1024, 'KB | mask coverage %.2f%%' % covered)

# 750 详情
dh = int(im.height * 750 / im.width)
im.resize((750, dh), Image.LANCZOS).save(
    os.path.join(OUT, 'ATS-SLP15_详情D1_产品全视_v1_750.jpg'), 'JPEG', quality=92, optimize=True)
print('DONE')
