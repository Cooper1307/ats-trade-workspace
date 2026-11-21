# -*- coding: utf-8 -*-
"""局部重绘抹除第三方标识（确定性 cv2.inpaint，不改产品结构）。

用法：
  python -X utf8 inpaint_delogo.py --dry-run
  python -X utf8 inpaint_delogo.py

纪律：
- 只擦「标识/文字/版式色带」区域，产品本体像素一律保留；
- 每张图输出「原图 | 抹除后」对比图，必须人工目检才能进图位目录；
- 输出不覆盖源图；同名已存在时拒绝写入，除非 --force。
"""
import os
import argparse
import cv2
import numpy as np

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'

# mask 矩形用相对坐标 (x0,y0,x1,y1)，避免写死像素；区域只覆盖标识/文字
JOBS = [
    {
        'name': '09_PEPSEN角标_营销图',
        'src': r'09_pepsen供应商商品_1040084399376\02_素材\URL原图_20261104\Hda307a7a52a748cc94a6e10ed8169249v.jpg',
        'out': r'09_pepsen供应商商品_1040084399376\03_产出\图位\品B_PU包胶轮_详情D4_去标场景_v1_750.png',
        'cmp': r'09_pepsen供应商商品_1040084399376\03_产出\图位\_对比_品B_去标前后.png',
        'rects': [
            (0.690, 0.000, 1.000, 0.090),   # 右上 PEPSEN 红角标
            (0.055, 0.055, 0.400, 0.135),   # Polyurethane 标题
            (0.055, 0.175, 0.500, 0.250),   # Rubber-Coated Wheels
            (0.660, 0.155, 0.960, 0.440),   # 右侧勾选框与特性文字
            (0.000, 0.865, 0.300, 1.000),   # 左下 Customized materials 红块
            (0.340, 0.895, 1.000, 1.000),   # 底部 Factory direct sales 直销字样
        ],
        'crop': None,
        'out_width': 750,
        'white_bg': False,   # 产品是浅灰渐变，全局钳白会伤轮面 → 只做 inpaint
    },
    {
        'name': '04_外采白底_SAXLIFT小标_1',
        'src': r'04_塞尔多瓦客户询盘\02_素材\外采_20261107\IL500X_1.jpg',
        'out': r'04_塞尔多瓦客户询盘\03_产出\图位\ATS-SLT500_主图01_白底45度_v1_1000.png',
        'cmp': r'04_塞尔多瓦客户询盘\03_产出\图位\_对比_04_主图01_去标前后.png',
        'rects': [(0.185, 0.144, 0.270, 0.186)],   # 台面左端 SAXLIFT 红标（放大图÷2 实测）
        'crop': None,
        'white_bg': False,
    },
    {
        'name': '04_外采白底_SAXLIFT小标_3',
        'src': r'04_塞尔多瓦客户询盘\02_素材\外采_20261107\IL500X_3.jpg',
        'out': r'04_塞尔多瓦客户询盘\03_产出\图位\ATS-SLT500_主图02_正面全视_v1_1000.png',
        'cmp': r'04_塞尔多瓦客户询盘\03_产出\图位\_对比_04_主图02_去标前后.png',
        'rects': [(0.218, 0.178, 0.330, 0.232)],   # 台面左端 SAXLIFT 红标（放大图÷2 实测）
        'crop': None,
        'white_bg': False,
    },
    {
        'name': '08_FactoryDirectSales_营销图',
        'src': r'08_pepsen供应商商品_1040636532392\02_素材\URL原图_20261104\H1269ea85efc54fd486f1f8940ae27568Y.png',
        'out': r'08_pepsen供应商商品_1040636532392\03_产出\图位\ATS-DGW-SIC_详情D4_去标场景_v1_750.png',
        'cmp': r'08_pepsen供应商商品_1040636532392\03_产出\图位\_对比_08_去标前后.png',
        'rects': [
            (0.000, 0.000, 0.250, 0.070),   # Casting Process 红条
            (0.000, 0.840, 0.300, 1.000),   # Factory Direct Sales 左下
            (0.300, 0.900, 1.000, 1.000),   # Suitable for... 底部
            (0.060, 0.105, 0.920, 0.180),   # Polyurethane Diamond... 标题
            (0.060, 0.215, 0.640, 0.260),   # Reduces Energy... 宣称
            (0.650, 0.245, 1.000, 0.330),   # Customization supported 胶囊
            (0.600, 0.635, 1.000, 0.870),   # 右下三个勾选框
        ],
        'crop': None,
        'out_width': 750,
    },
]


def imread_unicode(path):
    """cv2.imread 在 Windows 不支持中文路径，走 fromfile + imdecode。"""
    buf = np.fromfile(path, dtype=np.uint8)
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


def imwrite_unicode(path, img):
    ext = os.path.splitext(path)[1]
    ok, buf = cv2.imencode(ext, img)
    if ok:
        buf.tofile(path)
    return ok


def inpaint_rects(img, rects):
    """对指定矩形做 cv2.inpaint；矩形范围外像素原样保留。"""
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    for (x0, y0, x1, y1) in rects:
        xa, ya = int(x0 * w), int(y0 * h)
        xb, yb = int(x1 * w), int(y1 * h)
        cv2.rectangle(mask, (xa, ya), (xb, yb), 255, -1)
    # 边缘轻微膨胀，吃掉抗锯齿残边
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=1)
    out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
    return out, mask


def to_white_bg(img):
    """浅灰渐变/浅色背景统一钳到纯白（只作用于近白像素，不动深色产品）。"""
    b, g, r = cv2.split(img)
    near_white = (b > 205) & (g > 205) & (r > 205)
    img[near_white] = (255, 255, 255)
    return img


def square_1000(img):
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    fg = (gray < 245).astype(np.uint8) * 255
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg, 8)
    # 取最大非白连通域作为产品 bbox（排除散点）
    if n > 1:
        i = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
        x, y, bw, bh = stats[i, :4]
        if bw > 40 and bh > 40:
            side = int(max(bw, bh) * 1.18)
            cx, cy = x + bw // 2, y + bh // 2
            canvas = np.full((side, side, 3), 255, np.uint8)
            x0, y0 = cx - side // 2, cy - side // 2
            sx0, sy0 = max(0, x0), max(0, y0)
            sx1, sy1 = min(w, x0 + side), min(h, y0 + side)
            canvas[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = img[sy0:sy1, sx0:sx1]
            return cv2.resize(canvas, (1000, 1000), interpolation=cv2.INTER_LANCZOS4)
    side = max(h, w)
    canvas = np.full((side, side, 3), 255, np.uint8)
    canvas[(side - h) // 2:(side - h) // 2 + h, (side - w) // 2:(side - w) // 2 + w] = img
    return cv2.resize(canvas, (1000, 1000), interpolation=cv2.INTER_LANCZOS4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    for j in JOBS:
        src = os.path.join(BASE, j['src'])
        outp = os.path.join(BASE, j['out'])
        cmpp = os.path.join(BASE, j['cmp'])
        print('=====', j['name'])
        if not os.path.exists(src):
            print('  MISSING', j['src'])
            continue
        img = imread_unicode(src)
        if img is None:
            print('  CANNOT READ', src)
            continue
        h, w = img.shape[:2]
        print('  src %dx%d  rects=%d  crop=%s' % (h, w, len(j['rects']), j['crop']))
        if a.dry_run:
            print('  DRY ->', j['out'])
            continue
        clean, mask = inpaint_rects(img, j['rects'])
        if j.get('white_bg', True):
            clean = to_white_bg(clean)
        if j['crop']:
            x0, y0, x1, y1 = j['crop']
            clean = clean[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
        if j.get('out_width'):
            tw = j['out_width']
            th = int(clean.shape[0] * tw / clean.shape[1])
            result = cv2.resize(clean, (tw, th), interpolation=cv2.INTER_LANCZOS4)
        else:
            result = square_1000(clean)
        # 对比图（原图缩到同高，标注）
        scale = min(1.0, 700.0 / h)
        a2 = cv2.resize(img, (int(w * scale), int(h * scale)))
        b2 = cv2.resize(result, None, fx=min(1.0, 700.0 / result.shape[0]),
                        fy=min(1.0, 700.0 / result.shape[0]))
        H = max(a2.shape[0], b2.shape[0])
        cmp_img = np.full((H, a2.shape[1] + b2.shape[1] + 20, 3), 255, np.uint8)
        cmp_img[:a2.shape[0], :a2.shape[1]] = a2
        cmp_img[:b2.shape[0], a2.shape[1] + 20:a2.shape[1] + 20 + b2.shape[1]] = b2
        for p in (outp, cmpp):
            if os.path.exists(p) and not a.force:
                print('  SKIP (exists):', os.path.basename(p))
                continue
            imwrite_unicode(p, result if p == outp else cmp_img)
            print('  OK  ->', os.path.basename(p), os.path.getsize(p) // 1024, 'KB')
        # 掩码覆盖率留痕
        print('  mask coverage = %.2f%%' % (100.0 * (mask > 0).sum() / (h * w)))


if __name__ == '__main__':
    main()
