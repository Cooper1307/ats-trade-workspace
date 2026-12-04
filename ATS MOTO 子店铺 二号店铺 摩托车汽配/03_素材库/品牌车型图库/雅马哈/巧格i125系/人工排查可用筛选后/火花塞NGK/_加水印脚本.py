# -*- coding: utf-8 -*-
"""
火花塞NGK英文图片 · 批量加水印（2026-12-04）
方案：图14移入 _品牌宣传图/ 单独存放；其余8张白底图统一在右上角加 ATS MOTO logo 水印。
原图不动，输出到 英文图片_带水印/。
"""
import os
import shutil
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "英文图片")
OUT = os.path.join(BASE, "英文图片_带水印")
PROMO = os.path.join(BASE, "_品牌宣传图")
LOGO = r"d:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\公司logo\ATS_MOTO_logo_transparent.png"

os.makedirs(OUT, exist_ok=True)
os.makedirs(PROMO, exist_ok=True)

# A: 图14 移到宣传图文件夹（连同描述文件）
for name in ["图14_ngk-c7hsa-fitment-banner-again.png", "图14_ngk-c7hsa-fitment-banner-again_描述.txt"]:
    src = os.path.join(SRC, name)
    if os.path.exists(src):
        shutil.move(src, os.path.join(PROMO, name))
        print("MOVED to _品牌宣传图:", name)

# 透明logo裁剪到内容边界
logo = Image.open(LOGO).convert("RGBA")
bbox = logo.getchannel("A").getbbox()
if bbox is None:
    raise RuntimeError("logo没有透明内容，无法裁剪")
logo = logo.crop(bbox)
logo_w0, logo_h0 = logo.size

MARGIN_RATIO = 0.04   # 距边缘4%
WIDTH_RATIO = 0.18    # logo宽度占图宽18%
OPACITY = 0.45        # 不透明度45%，淡透明水印，不盖住文字

count = 0
for name in sorted(os.listdir(SRC)):
    if not name.lower().endswith(".png"):
        continue
    img = Image.open(os.path.join(SRC, name)).convert("RGBA")
    w, h = img.size
    target_w = int(w * WIDTH_RATIO)
    target_h = int(logo_h0 * target_w / logo_w0)
    lm = logo.resize((target_w, target_h), Image.LANCZOS)
    if OPACITY < 1:
        alpha = lm.getchannel("A").point(lambda a: int(a * OPACITY))
        lm.putalpha(alpha)
    margin = int(w * MARGIN_RATIO)
    if name.startswith("图00_"):
        # 新图右上角有YAMAHA标志和适配文字，水印放左上角
        x, y = margin, margin
    else:
        x = w - margin - target_w
        y = margin
    img.alpha_composite(lm, (x, y))
    out_path = os.path.join(OUT, name)
    img.convert("RGB").save(out_path, "PNG", optimize=True)
    # 一并复制描述文件
    desc = name[:-4] + "_描述.txt"
    desc_path = os.path.join(SRC, desc)
    if os.path.exists(desc_path):
        shutil.copy2(desc_path, os.path.join(OUT, desc))
    print("WATERMARKED:", name, "logo位置", (x, y), "尺寸", (target_w, target_h))
    count += 1

print("完成，共处理", count, "张。输出目录:", OUT)
