# -*- coding: utf-8 -*-
r"""补 05 D4 / 07 D4 / 08 D3 三张详情图（确定性，不重绘产品）：
- 05 D4：LandCrown 剩余图去红 logo → 750 宽
- 07 D4：现有 02（S6204Z 金属盖）或 04（红封）→ 750 宽「可选变体」
- 08 D3：det1 特性页裁掉顶部性能宣称区，保留四宫格产品细节 → 750 宽
"""
import os
import cv2
import numpy as np
from PIL import Image

B = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'


def imread_u(p):
    return cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)


def to_pil(bgr):
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert('RGB')


def delogo_red(bgr):
    """抹高饱和红 logo（LANDCROWN），mask 限左上 20%×55%。"""
    h, w = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.int16)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    mask = ((r > 140) & (r - g > 55) & (r - b > 55)).astype(np.uint8) * 255
    mask[int(h * 0.20):, :] = 0
    mask[:, int(w * 0.55):] = 0
    if not mask.any():
        return bgr, 0
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)), iterations=2)
    out = cv2.inpaint(bgr, mask, 5, cv2.INPAINT_TELEA)
    return out, int(mask.sum() // 255)


def emit(src, out, crop=None, delogo=False):
    if not os.path.exists(src):
        print('  MISS', os.path.basename(src))
        return False
    if delogo:
        bgr = imread_u(src)
        bgr, px = delogo_red(bgr)
        im = to_pil(bgr)
        print('  delogo pixels', px)
    else:
        im = Image.open(src).convert('RGB')
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    w, h = im.size
    im = im.resize((750, int(h * 750 / w)), Image.LANCZOS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if out.lower().endswith('.jpg'):
        im.save(out, 'JPEG', quality=92, optimize=True)
    else:
        im.save(out, 'PNG', optimize=True)
    print('  OK', os.path.basename(out), im.size, os.path.getsize(out) // 1024, 'KB')
    return True


# 05 D4：两片分体结构（landcrown_rim_01 是双片展示，去 logo）
emit(os.path.join(B, r'05_叉车轮辋_10寸OTR_13247139\02_素材\外采_20261109\landcrown_rim_01.jpg'),
     os.path.join(B, r'05_叉车轮辋_10寸OTR_13247139\03_产出\图位\ATS-ORW10_详情D4_两片分体结构_v1_750.jpg'),
     delogo=True)

# 07 D4：可选密封变体（现有 04 红封 6204RS，白底单主体）
emit(os.path.join(B, r'07_6204RS轴承_1602005862006\02_素材\主图_现有5张_参考\主图_6204RS轴承_现有04_红封6204RS_20261105.jpg'),
     os.path.join(B, r'07_6204RS轴承_1602005862006\03_产出\图位\ATS-S6204RS_详情D4_可选密封变体_v1_750.jpg'))

# 08 D3：det1 裁掉顶部宣称（y < 0.30），保留四宫格细节
emit(os.path.join(B, r'08_pepsen供应商商品_1040636532392\02_素材\重绘净图_20261104\det1_特性页_残字已抹.png'),
     os.path.join(B, r'08_pepsen供应商商品_1040636532392\03_产出\图位\ATS-DGW-SIC_详情D3_轮面细节_v1_750.png'),
     crop=(0.0, 0.30, 1.0, 1.0))
print('DONE')
