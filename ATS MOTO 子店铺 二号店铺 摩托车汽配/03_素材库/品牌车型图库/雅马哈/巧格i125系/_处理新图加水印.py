# -*- coding: utf-8 -*-
"""处理新图 Gemini_Generated_Image：复制进英文图片，左上角加淡透明logo水印"""
import os
import shutil
from PIL import Image

BASE = r"d:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\03_素材库\品牌车型图库\雅马哈\巧格i125系"
SRC = os.path.join(BASE, "Gemini_Generated_Image_5qd7s25qd7s25qd7.png")
SRC_DIR = os.path.join(BASE, "人工排查可用筛选后", "火花塞NGK", "英文图片")
OUT_DIR = os.path.join(BASE, "人工排查可用筛选后", "火花塞NGK", "英文图片_带水印")
LOGO = r"d:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\公司logo\ATS_MOTO_logo_transparent.png"

NAME = "图00_ngk-c7hsa-gemini-generated-main.png"
# 复制到英文图片
shutil.copy2(SRC, os.path.join(SRC_DIR, NAME))
print("已复制原图:", NAME)

# 透明logo裁剪到内容区
logo = Image.open(LOGO).convert("RGBA")
bbox = logo.getchannel("A").getbbox()
logo = logo.crop(bbox)
lw, lh = logo.size

img = Image.open(SRC).convert("RGBA")
w, h = img.size
tw = int(w * 0.15)  # 宽度占15%
th = int(lh * tw / lw)
lm = logo.resize((tw, th), Image.LANCZOS)
# 半透明处理：整体不透明度 45%，避免盖住文字
alpha = lm.getchannel("A").point(lambda a: int(a * 0.45))
lm.putalpha(alpha)
margin = int(w * 0.035)
x, y = margin, margin  # 左上角
img.alpha_composite(lm, (x, y))
img.convert("RGB").save(os.path.join(OUT_DIR, NAME), "PNG", optimize=True)
print("已生成带水印图:", NAME, "位置", (x, y), "尺寸", (tw, th), "不透明度45%")
