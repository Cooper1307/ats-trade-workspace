# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""启动电机筛选副本 · ATSMOTO logo 水印脚本（2026-12-04）

仿 火花塞NGK/make_watermark.py 思路，但落点不手调：
对每张图的四个角候选区打分——空白 = 平均亮度高 且 局部方差低；
YAMAHA 角标、红条、产品边缘所在角方差高/亮度低，自动让位。
logo 宽 = 图宽 16%（NGK 版口径 15%~18%）。原图（英文图片/）不动，
输出到 英文图片_带水印/，幂等可重跑。
打分全不过线（无空白角）→ 跳过并打印 ⚠，由人工定夺。
"""
from PIL import Image, ImageStat
from os import path as p
import sys

SRC_DIR = "英文图片"
OUT_DIR = "英文图片_带水印"
LOGO_PATH = r"d:\MyData\projects\01-活跃项目\07_外贸业务\ATSMOTO 子店铺 二号店铺 摩托车汽配\公司logo\ATS_MOTO_logo_transparent.png"
LOGO_W_RATIO = 0.16
MIN_MEAN, MAX_STD = 185, 40  # 空白判定线


def load_logo():
    logo = Image.open(LOGO_PATH).convert("RGBA")
    bbox = logo.getchannel("A").getbbox()
    return logo.crop(bbox)


def corner_score(gray, x, y, w, h):
    st = ImageStat.Stat(gray.crop((x, y, x + w, y + h)))
    mean = st.mean[0]
    std = st.stddev[0]
    return mean - 1.5 * std, mean, std


def run():
    base = p.dirname(p.abspath(__file__))
    logo = load_logo()
    lw, lh = logo.size
    done, skipped = 0, []
    outdir = p.join(base, OUT_DIR)
    import os
    os.makedirs(outdir, exist_ok=True)
    for name in sorted(os.listdir(p.join(base, SRC_DIR))):
        if not name.lower().endswith(".png"):
            continue
        srcp = p.join(base, SRC_DIR, name)
        img = Image.open(srcp) if False else Image.open(srcp).convert("RGB")
        W, H = img.size
        tw = int(W * LOGO_W_RATIO)
        th = max(1, int(lh * tw / lw))
        inset = max(12, int(min(W, H) * 0.025))
        gray = img.convert("L")
        zones = {
            "左上": (inset, inset),
            "右上": (W - tw - inset, inset),
            "左下": (inset, H - th - inset),
            "右下": (W - tw - inset, H - th - inset),
        }
        best, bestk = None, None
        for k, (x, y) in zones.items():
            sc, mean, std = corner_score(gray, x, y, tw, th)
            if mean >= MIN_MEAN and std <= MAX_STD and (best is None or sc > best[0]):
                best, bestk = (sc, mean, std, x, y), k
        if best is None:
            skipped.append(name)
            print("⚠ 无合格空白角，跳过:", name)
            continue
        sc, mean, std, x, y = best
        lm = logo.resize((tw, th), Image.LANCZOS)
        rgba = img.convert("RGBA")
        rgba.alpha_composite(lm, (x, y))
        rgba.convert("RGB").save(p.join(outdir, name), "PNG", optimize=True)
        done += 1
        print("OK %s -> %s (亮%.0f 差%.0f) logo@(%d,%d) %dx%d" % (name, bestk, mean, std, x, y, tw, th))
    print("完成 %d 张；跳过 %d 张 %s" % (done, len(skipped), skipped))
    return 0


if __name__ == "__main__":
    sys.exit(run())
