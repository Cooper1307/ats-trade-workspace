# -*- coding: utf-8 -*-
"""只读量化：05 主图左上区域 240-252 灰白伪影像素分布，判断是否可安全钳白。"""
import os
import numpy as np
from PIL import Image

D = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\05_叉车轮辋_10寸OTR_13247139\03_产出\图位'
for f in ['ATS-ORW10_主图01_白底侧视_v1_1000.png',
          'ATS-ORW10_主图02_白底正面_v1_1000.png']:
    a = np.array(Image.open(os.path.join(D, f)).convert('RGB')).astype(np.int16)
    h, w = a.shape[:2]
    mn, mx = a.min(2), a.max(2)
    near_white = (mn >= 232) & (mx - mn <= 24) & (mx < 255)
    # 左上 logo 区
    roi = np.zeros((h, w), bool)
    roi[:int(h * .30), :int(w * .55)] = True
    halo = near_white & roi
    print('%s  size=%s' % (f[:44], (w, h)))
    print('   全图近白非纯白像素: %d (%.2f%%)' % (near_white.sum(), 100 * near_white.mean()))
    print('   左上 ROI 内伪影像素: %d (%.2f%%)' % (halo.sum(), 100 * halo.mean()))
    if halo.sum():
        ys, xs = np.where(halo)
        print('   分布 y=%d..%d x=%d..%d  均值亮度=%d' %
              (ys.min(), ys.max(), xs.min(), xs.max(), a[halo].mean()))
        # 是否有暗像素把伪影与边界隔开（判断 BFS 可达性）
        row0 = a[0, :int(w * .55)]
        print('   顶边该段最小亮度=%d  (255 表示与纯白边界连通)' % row0.min())
print('DONE')
