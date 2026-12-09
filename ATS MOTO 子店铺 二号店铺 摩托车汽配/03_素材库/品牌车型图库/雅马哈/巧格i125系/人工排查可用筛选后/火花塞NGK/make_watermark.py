# -*- coding: utf-8 -*-
r"""
火花塞NGK 英文图 · 逐图定制水印 + 素材整理（2026-12-04 第三版，唯一入口脚本）

【逐图水印】2026-12-04 逐张 Read 原图排查后，每张单独定 logo 落点：
  图01/10/16  YAMAHA横幅图：四角全占→左侧箱体下方白窄带
  图06 结构图：左上压Corrugations→左下空白带
  图11 套筒图：右上压套筒→左侧NGK圆标下方空白
  图13：右上原位置切红线→上移缩小让出红线
  图15 黑底：反白logo放右下黑台面
  图07 满版文字图：文字水印"ATSMOTO"放右下黄底（不用图形logo）
  图00/03/05/12：角落空白实心
  图14/02/04（深色海报）：在 _品牌宣传图/，不加水印

【素材整理】把巧格i125系外层 6 张 Gemini_Generated_Image_*.png 原图
  移入 火花塞NGK/原图_Gemini/（幂等：已移过自动跳过）。

原图（英文图片/）不动，输出覆盖到 英文图片_带水印/。幂等可复跑。
用法：python make_watermark.py
"""
import os
import os.path as p
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE = p.dirname(p.abspath(__file__))
QIAOGE_DIR = p.abspath(p.join(BASE, "..", ".."))          # 巧格i125系/
SRC_DIR = p.join(BASE, "英文图片")
OUT_DIR = p.join(BASE, "英文图片_带水印")
GEMINI_DIR = p.join(BASE, "原图_Gemini")
POSTER_SRC_DIR = p.join(BASE, "_品牌宣传图")
POSTER_OUT_DIR = p.join(BASE, "_品牌宣传图_带水印")
LOGO_PATH = r"d:\MyData\projects\01-活跃项目\07_外贸业务\ATSMOTO 子店铺 二号店铺 摩托车汽配\公司logo\ATS_MOTO_logo_transparent.png"

# (文件名, logo左上x, 左上y, logo目标宽, 是否反白) —— 坐标按 2048/1694 级原图像素定，
# 小图(图16=1024)按比例缩放坐标（脚本自动处理）
JOBS = [
    ("图00_ngk-c7hsa-gemini-generated-main.png",      81,    81,  340, False),
    ("图01_ngk-c7hsa-yamaha-fitment-banner.png",     120,  1085,  280, False),
    ("图03_ngk-genuine-product-white.png",            67,    67,  240, False),
    ("图05_ngk-c7hsa-socket-white.png",               81,    81,  300, False),
    ("图06_ngk-spark-plug-structure-en-alt.png",      85,  1255,  280, False),
    ("图10_ngk-multi-model-spec-sheet.png",          120,  1085,  280, False),
    ("图11_ngk-genuine-quality-banner.png",           50,   380,  240, False),
    ("图12_ngk-genuine-spark-plugs-lineup.png",       61,    61,  270, False),
    ("图13_ngk-c7hsa-4629-with-socket.png",         1434,    40,  220, False),
    ("图15_ngk-c7hsa-fitment-with-scooter.png",     1400,  2095,  250, False),
    ("图16_ngk-c7hsa-yamaha-box-plain.png",           55,   545,  150, False),
]

# 2026-12-04 用户改口径：品牌海报也加水印（正常色 logo，半透明融入深底）
POSTER_JOBS = [
    ("图02_ngk-genuine-dark-poster.png",        110,  120,  300),
    ("图04_ngk-nickel-copper-dark-poster.png",  110,  130,  280),
]

# 图07 满版文字图：文字水印
TEXT_JOB = ("图07_ngk-c7hsa-description-yellow.png", "ATSMOTO", 56, 60, 80, (31, 62, 122, 195))

# Gemini 原图 → 库内对应关系
GEMINI_MAP = {
    "Gemini_Generated_Image_5qd7s25qd7s25qd7.png": "图00_ngk-c7hsa-gemini-generated-main",
    "Gemini_Generated_Image_ordituordituordi.png": "图02_ngk-genuine-dark-poster",
    "Gemini_Generated_Image_3n5j6a3n5j6a3n5j.png": "图03_ngk-genuine-product-white",
    "Gemini_Generated_Image_ocbpt6ocbpt6ocbp.png": "图04_ngk-nickel-copper-dark-poster",
    "Gemini_Generated_Image_3xp5kz3xp5kz3xp5.png": "图05_ngk-c7hsa-socket-white",
    "Gemini_Generated_Image_pk98bgpk98bgpk98.png": "图07_ngk-c7hsa-description-yellow",
}


def load_logo(invert):
    """
    invert=True 会把深蓝染成白色 —— 但本 logo 的 "T" 是负空间镂空，
    染白后字母间缝隙被填平，ATS 会糊成一块白斑（2026-12-04 实测，图15 翻车）。
    深底图一律用原色 logo（白块+深蓝字在黑底上对比清晰），不要反白。
    保留此分支仅供日后有真正的反白版 logo 文件时使用。
    """
    logo = Image.open(LOGO_PATH).convert("RGBA")
    bbox = logo.getchannel("A").getbbox()
    logo = logo.crop(bbox)
    if invert:
        r, g, b, a = logo.split()
        white = Image.new("L", logo.size, 255)
        logo = Image.merge("RGBA", (white, white, white, a))
        logo.putalpha(logo.getchannel("A").point(lambda v: int(v * 0.88)))
    return logo


def add_logo(name, x, y, tw, invert, src_dir=None, out_dir=None, opacity=None):
    src = p.join(src_dir or SRC_DIR, name)
    out = p.join(out_dir or OUT_DIR, name)
    if not p.exists(src):
        print("[缺原图]", name)
        return
    logo = load_logo(invert)
    if opacity is not None:
        logo.putalpha(logo.getchannel("A").point(lambda v: int(v * opacity)))
    lw, lh = logo.size
    img = Image.open(src).convert("RGBA")
    w, h = img.size
    # JOBS 坐标均为各图自身像素绝对坐标（逐张看图定，无需缩放）
    th = int(lh * tw / lw)
    lm = logo.resize((tw, th), Image.LANCZOS)
    if x + tw > w or y + th > h:
        print("[警告越界]", name, (x, y), (tw, th))
        return
    img.alpha_composite(lm, (x, y))
    img.convert("RGB").save(out, "PNG", optimize=True)
    print("[logo]", p.relpath(out, BASE), "at", (x, y), (tw, th), "反白" if invert else "实心")


def add_text(name, text, size, right_pad, bottom_pad, color):
    src = p.join(SRC_DIR, name)
    if not p.exists(src):
        print("[缺原图]", name)
        return
    img = Image.open(src).convert("RGBA")
    w, h = img.size
    font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", size)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text((w - tw - right_pad, h - th - bottom_pad), text, font=font, fill=color)
    out = Image.alpha_composite(img, layer)
    out.convert("RGB").save(p.join(OUT_DIR, name), "PNG", optimize=True)
    print("[文字水印]", name)


def move_gemini():
    os.makedirs(GEMINI_DIR, exist_ok=True)
    moved = 0
    for gname, mapped in GEMINI_MAP.items():
        src = p.join(QIAOGE_DIR, gname)
        dst = p.join(GEMINI_DIR, gname)
        if p.exists(src):
            shutil.move(src, dst)
            moved += 1
            print("[移入]", gname, "→", "原图_Gemini/  (对应 " + mapped + ")")
        elif p.exists(dst):
            pass  # 已移过
        else:
            print("[外层缺]", gname)
    print("[gemini] 本次移动 %d 张，库内现有 %d 张" % (moved, len(os.listdir(GEMINI_DIR))))


def run():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(POSTER_OUT_DIR, exist_ok=True)
    for job in JOBS:
        add_logo(*job)
    add_text(*TEXT_JOB)
    # 品牌海报：正常色 logo，85% 不透明度融入深底；描述文件同步复制
    for name, x, y, tw in POSTER_JOBS:
        add_logo(name, x, y, tw, False, src_dir=POSTER_SRC_DIR,
                 out_dir=POSTER_OUT_DIR, opacity=0.85)
        src_desc = p.join(POSTER_SRC_DIR, p.splitext(name)[0] + "_描述.txt")
        if p.exists(src_desc):
            shutil.copy2(src_desc, p.join(POSTER_OUT_DIR, p.basename(src_desc)))
    move_gemini()


if __name__ == "__main__":
    run()
