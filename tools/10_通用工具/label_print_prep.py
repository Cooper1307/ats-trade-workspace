#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""打印件准备工具：把电子面单 PNG 变成可直接 1:1 打印的高清 PNG + 定尺寸 PDF。

适用：4PX 揽收预约面单 / 运单标签等「带条码」图片。

关键点：
  1. 条码图用「整数倍最近邻」放大 —— 边缘保持硬边，绝不用 LANCZOS（柔化会让条码扫不出）。
  2. PDF 页面 = 目标纸张尺寸（默认 100x100mm 热敏标签），图像按「原图 1:1 物理尺寸」居中放置，
     不拉伸填满，避免横向变形导致 Code128 读不出。
  3. 原图另存一份，不覆盖。

用法：
  python tools/10_通用工具/label_print_prep.py -i 输入.png -o 输出目录 --name 前缀 [--w-mm 100 --h-mm 100] [--scale 3]
"""

import argparse
import os

from PIL import Image
import fitz

DEFAULT_SRC_DPI = 96.0  # 浏览器/截图默认密度，用于还原原图像素对应的物理尺寸


def main():
    ap = argparse.ArgumentParser(description="电子面单打印件准备")
    ap.add_argument("-i", "--input", required=True, help="源 PNG")
    ap.add_argument("-o", "--outdir", required=True, help="输出目录")
    ap.add_argument("--name", required=True, help="输出文件名（不含扩展名）")
    ap.add_argument("--w-mm", type=float, default=100.0, help="PDF 页面宽 mm")
    ap.add_argument("--h-mm", type=float, default=100.0, help="PDF 页面高 mm")
    ap.add_argument("--scale", type=int, default=3, help="整数倍最近邻放大倍数")
    ap.add_argument("--dpi", type=int, default=300, help="输出 PNG 的标称 dpi")
    ap.add_argument("--fit", choices=["center", "width"], default="center",
                    help="center=按 1:1 物理尺寸居中（不放大）；width=等比放大到铺满页宽（垂直方向居中裁切）")
    ap.add_argument("--zoom", type=float, default=1.0,
                    help="center 模式下的缩小比例：1.0=1:1 物理尺寸；0.8=印成 80%% 大小居中")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    im = Image.open(args.input)
    im = im.convert("RGB")
    src_w, src_h = im.size

    # 原图的 1:1 物理尺寸
    phys_w_mm = src_w / DEFAULT_SRC_DPI * 25.4
    phys_h_mm = src_h / DEFAULT_SRC_DPI * 25.4

    # 1) 原图存档
    orig_path = os.path.join(args.outdir, "%s_原图.png" % args.name)
    im.save(orig_path, dpi=(int(DEFAULT_SRC_DPI), int(DEFAULT_SRC_DPI)))

    # 2) 整数倍最近邻高清版
    big = im.resize((src_w * args.scale, src_h * args.scale), Image.NEAREST)
    hd_path = os.path.join(args.outdir, "%s_%ddpi.png" % (args.name, args.dpi))
    big.save(hd_path, dpi=(args.dpi, args.dpi))

    # 3) 定尺寸 PDF：图像按 1:1 物理尺寸居中
    doc = fitz.open()
    page_w = args.w_mm * 72.0 / 25.4
    page_h = args.h_mm * 72.0 / 25.4
    page = doc.new_page(width=page_w, height=page_h)
    x0 = (page_w - phys_w_mm * 72.0 / 25.4) / 2.0
    y0 = (page_h - phys_h_mm * 72.0 / 25.4) / 2.0
    rect = fitz.Rect(
        x0, y0,
        x0 + phys_w_mm * 72.0 / 25.4,
        y0 + phys_h_mm * 72.0 / 25.4,
    )
    if args.fit == "center" and args.zoom != 1.0:
        # 缩小：等比缩后居中，条码模块随之变窄（须复核模块宽仍 > 0.25mm）
        phys_w_mm *= args.zoom
        phys_h_mm *= args.zoom
        x0 = (page_w - phys_w_mm * 72.0 / 25.4) / 2.0
        y0 = (page_h - phys_h_mm * 72.0 / 25.4) / 2.0
        rect = fitz.Rect(
            x0, y0,
            x0 + phys_w_mm * 72.0 / 25.4,
            y0 + phys_h_mm * 72.0 / 25.4,
        )
    if args.fit == "width":
        # 等比放大到铺满页宽：模块变宽、扫描更稳；垂直方向居中，超出部分裁切
        rect = fitz.Rect(0, 0, page_w, page_w * (src_h / float(src_w)))
        y_shift = (page_h - rect.height) / 2.0
        rect = fitz.Rect(0, y_shift, page_w, y_shift + rect.height)
        phys_w_mm = args.w_mm
    page.insert_image(rect, filename=hd_path)
    pdf_path = os.path.join(args.outdir, "%s_%gx%gmm.pdf" % (args.name, args.w_mm, args.h_mm))
    doc.save(pdf_path, deflate=True)
    doc.close()

    print("source      : %s (%dx%d px)" % (args.input, src_w, src_h))
    print("1:1 physical: %.1f x %.1f mm" % (phys_w_mm, phys_h_mm))
    print("hd png      : %s (%dx%d px @ %d dpi, NEAREST x%d)" % (hd_path, big.width, big.height, args.dpi, args.scale))
    print("pdf         : %s (page %.1fx%.1f mm, image centered, no stretch)" % (pdf_path, args.w_mm, args.h_mm))
    print("orig        : %s" % orig_path)


if __name__ == "__main__":
    main()
