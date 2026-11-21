# -*- coding: utf-8 -*-
r"""酌情采纳：修 05 两张主图顶部残留的 LANDCROWN 淡红 logo 残影。
方法：红色/粉色像素检测 + 收紧到顶部 22% 区域 + cv2.inpaint（TELEA）。
产品本体为黑灰金属、无红色，不会误伤；不重绘产品结构。
注意：图上的白色方块是轮辋气门嘴孔透出白底，属产品真实结构，**不动**。
"""
import os
import cv2
import numpy as np
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
D = os.path.join(BASE, '05_叉车轮辋_10寸OTR_13247139', '03_产出', '图位')
FILES = [
    'ATS-ORW10_主图01_白底侧视_v1_1000.png',
    'ATS-ORW10_主图02_白底正面_v1_1000.png',
]

for f in FILES:
    p = os.path.join(D, f)
    if not os.path.isfile(p):
        print('MISS', f)
        continue
    bgr = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)
    h, w = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.int16)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    # 淡红/粉红：R 略高于 G/B，且不是纯白
    mask = (((r - g) > 12) & ((r - b) > 12) & (r > 120)).astype(np.uint8) * 255
    # 只保留顶部 22% 且左侧 65%（logo 原在左上）
    mask[int(h * 0.22):, :] = 0
    mask[:, int(w * 0.65):] = 0
    px = int((mask > 0).sum())
    if px:
        mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), iterations=2)
        bgr = cv2.inpaint(bgr, mask, 4, cv2.INPAINT_TELEA)
        cv2.imencode('.png', bgr)[1].tofile(p)
    print('%-52s mask=%5d px -> %dKB' % (f[:52], px, os.path.getsize(p) // 1024))
print('DONE - 本地处理，零 AI 生图 / 零积分')
