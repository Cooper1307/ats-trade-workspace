# -*- coding: utf-8 -*-
"""处理剩余5张Gemini图：深色海报归宣传图；白底图加45%透明logo水印"""
import os, shutil
from PIL import Image

BASE = r"d:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\03_素材库\品牌车型图库\雅马哈\巧格i125系"
DST = os.path.join(BASE, "人工排查可用筛选后", "火花塞NGK")
SRC_DIR = os.path.join(DST, "英文图片")
OUT_DIR = os.path.join(DST, "英文图片_带水印")
PROMO = os.path.join(DST, "_品牌宣传图")
LOGO = r"d:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\公司logo\ATS_MOTO_logo_transparent.png"

# 分类: (原文件名, 输出名, 类型, 水印位置)
ITEMS = [
    ("Gemini_Generated_Image_ordituordituordi.png", "图02_ngk-genuine-dark-poster.png", "promo", None),
    ("Gemini_Generated_Image_3n5j6a3n5j6a3n5j.png", "图03_ngk-genuine-product-white.png", "product", "left"),
    ("Gemini_Generated_Image_ocbpt6ocbpt6ocbp.png", "图04_ngk-nickel-copper-dark-poster.png", "promo", None),
    ("Gemini_Generated_Image_3xp5kz3xp5kz3xp5.png", "图05_ngk-c7hsa-socket-white.png", "product", "left"),
    ("Gemini_Generated_Image_pk98bgpk98bgpk98.png", "图06_ngk-c7hsa-description-yellow.png", "product", "topbar"),
]

logo = Image.open(LOGO).convert("RGBA")
bbox = logo.getchannel("A").getbbox()
logo = logo.crop(bbox)
lw, lh = logo.size

for srcname, outname, kind, pos in ITEMS:
    src = os.path.join(BASE, srcname)
    if not os.path.exists(src):
        print("MISSING", srcname); continue
    img = Image.open(src).convert("RGBA")
    # 原图复制到英文图片（深色海报除外，只放宣传图）
    if kind == "product":
        shutil.copy2(src, os.path.join(SRC_DIR, outname))
        w, h = img.size
        tw = int(w * 0.15)
        th = int(lh * tw / lw)
        lm = logo.resize((tw, th), Image.LANCZOS)
        lm.putalpha(lm.getchannel("A").point(lambda a: int(a * 0.45)))
        margin = int(w * 0.035)
        if pos == "left":
            x, y = margin, margin
        elif pos == "topbar":
            # 顶部黑边高度约60px，logo缩小到高度50px以内，放黑边中央
            th2 = min(35, int(h * 0.015))
            tw2 = int(lw * th2 / lh)
            lm = logo.resize((tw2, th2), Image.LANCZOS)
            lm.putalpha(lm.getchannel("A").point(lambda a: int(a * 0.45)))
            x, y = int((w - tw2) / 2), 8  # 黑边内居中，留8px上边距
        img.alpha_composite(lm, (x, y))
        img.convert("RGB").save(os.path.join(OUT_DIR, outname), "PNG", optimize=True)
        print("WATERMARKED", outname, pos, (x, y))
    else:
        shutil.copy2(src, os.path.join(PROMO, outname))
        print("PROMO", outname)
