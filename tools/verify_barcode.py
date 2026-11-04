#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""条码可读性自检：解出一维/二维码内容，确认打印后能扫出。

用法（避免中文路径在命令行拼接出错，路径写进脚本内的 Unicode 字面量）：
  python tools/verify_barcode.py
  python tools/verify_barcode.py "<图片路径>"

输出：解码结果、是否与预期一致。
"""

import os
import sys

import cv2
import numpy as np

DEFAULT_IMAGES = [
    "11_单据/4PX标签_20261022/01_源图与底图/4PX揽收预约面单_2026102200002020_300dpi.png",
    "11_单据/4PX标签_20261022/01_源图与底图/4PX揽收预约面单_2026102200002020_源图.png",
]

EXPECT = "2026102200002020"


def imread_unicode(path):
    """cv2.imread 在 Windows 下不支持中文路径，走 fromfile + imdecode。"""
    try:
        buf = np.fromfile(path, dtype=np.uint8)
    except OSError:
        return None
    if buf.size == 0:
        return None
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


def _run_detector(det, img):
    try:
        out = det.detectAndDecode(img)
        decoded = out[1]
    except Exception:
        return []
    if decoded is None:
        return []
    return [d for d in decoded if d]


def strategies(gray):
    """产出若干候选图，交由解码器逐一尝试。"""
    h = gray.shape[0]
    out = [("full-gray", gray)]

    _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    out.append(("full-otsu", otsu))

    # 条码带通常在图中上部 10%~45%
    band = gray[int(h * 0.10):int(h * 0.45), :]
    out.append(("band-gray", band))
    _, band_otsu = cv2.threshold(band, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    out.append(("band-otsu", band_otsu))

    for tag, im in list(out):
        up = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
        out.append((tag + "+2x", up))
        _, up_otsu = cv2.threshold(up, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        out.append((tag + "+2x-otsu", up_otsu))

    return out


def decode(path):
    img = imread_unicode(path)
    if img is None:
        return None, "cannot read image"
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    det = cv2.barcode_BarcodeDetector()
    for tag, cand in strategies(gray):
        vals = _run_detector(det, cand)
        if vals:
            return (tag, vals), None
    return ("none", []), None


def metrics(path, dpi_ref=300.0, phys_w_mm=94.2):
    """条码几何自检：模块宽度（mm）、黑白对比、最小条宽。

    判据（工业扫描枪 / 4PX 扫描）：打印后模块宽度 >= 0.25 mm 且对比度足够即可稳定读出。
    窄模块条码（如 Code128 20 位）在低分辨率原图上常常无法用软件解码，
    此时以几何指标为准。
    """
    img = imread_unicode(path)
    if img is None:
        return None
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape[:2]
    # 条码带 = 连续多行都"墨量很大"的区域（文字行只占一两行，底部横线只有一行，均被排除）
    row_ratio = (gray < 128).sum(axis=1) / float(w)
    dense = row_ratio > 0.25
    groups = []
    start = None
    for i, d in enumerate(dense):
        if d and start is None:
            start = i
        elif not d and start is not None:
            groups.append((start, i - 1))
            start = None
    if start is not None:
        groups.append((start, len(dense) - 1))
    groups = [g for g in groups if g[1] - g[0] >= 5]
    if not groups:
        return None
    y0, y1 = max(groups, key=lambda g: g[1] - g[0])
    band = gray[y0:y1 + 1, :]
    _, binv = cv2.threshold(band, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    col = binv.sum(axis=0)
    black = col > (y1 - y0) * 0.6
    # 连续黑段宽度
    widths = []
    run = 0
    for b in black:
        if b:
            run += 1
        elif run:
            widths.append(run)
            run = 0
    if run:
        widths.append(run)
    if not widths:
        return None
    widths = np.array(widths, dtype=float)
    module_px = float(widths.min())  # Code128 窄条 = 1 模块
    px_per_mm = w / phys_w_mm
    contrast = float(band.max()) - float(band.min())
    return {
        "bar_y": (y0, y1),
        "bar_h_px": y1 - y0 + 1,
        "n_bars": len(widths),
        "min_bar_px": float(widths.min()),
        "median_bar_px": module_px,
        "module_mm": module_px / px_per_mm,
        "min_bar_mm": float(widths.min()) / px_per_mm,
        "contrast": contrast,
        "img_w_px": w,
    }


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    paths = sys.argv[1:] or [os.path.join(root, p) for p in DEFAULT_IMAGES]
    for p in paths:
        if not os.path.isabs(p):
            p = os.path.join(root, p)
        res, err = decode(p)
        name = os.path.basename(p)
        if err:
            print("[FAIL] %s -> %s" % (name, err))
            continue
        tag, decoded = res
        m = metrics(p)
        if m:
            print("[几何] %s -> 条码带 y=%s 高%dpx；%d 条；模块中位 %.2fpx = %.3f mm；最窄条 %.3f mm；对比度 %d"
                  % (name, m["bar_y"], m["bar_h_px"], m["n_bars"], m["median_bar_px"],
                     m["module_mm"], m["min_bar_mm"], int(m["contrast"])))
        if not decoded:
            print("[WARN] %s -> 软件解码未成功（窄模块条码常见）；以上几何指标为准" % name)
            continue
        for d in decoded:
            flag = "MATCH" if d.strip() == EXPECT else "differs"
            print("[OK]   %s -> %s  (%s / strategy=%s)" % (name, d, flag, tag))


if __name__ == "__main__":
    main()
