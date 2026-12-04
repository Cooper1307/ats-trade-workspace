# -*- coding: utf-8 -*-
"""图07是满版文字说明图，顶部黑边太窄。改为右下角放半透明logo，不盖正文"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = r"d:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\03_素材库\品牌车型图库\雅马哈\巧格i125系\人工排查可用筛选后\火花塞NGK"
SRC = os.path.join(BASE, "英文图片", "图07_ngk-c7hsa-description-yellow.png")
OUT = os.path.join(BASE, "英文图片_带水印", "图07_ngk-c7hsa-description-yellow.png")

img = Image.open(SRC).convert("RGBA")
w, h = img.size

# 用文字水印代替logo：深蓝色 "ATS MOTO" 半透明，放右下角黄色空白区
# 找一个系统字体
font_path = r"C:\Windows\Fonts\arialbd.ttf"
font_size = 56
try:
    font = ImageFont.truetype(font_path, font_size)
except:
    font = ImageFont.load_default()

text = "ATS MOTO"
bbox = ImageDraw.Draw(img).textbbox((0, 0), text, font=font)
tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

# 半透明文字层
layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
d = ImageDraw.Draw(layer)
# 深蓝色 #1F3E7A，55%透明
d.text((w - tw - 60, h - th - 80), text, font=font, fill=(31, 62, 122, 195))
img = Image.alpha_composite(img, layer)
img.convert("RGB").save(OUT, "PNG", optimize=True)
print("done", text, "size", font_size)
