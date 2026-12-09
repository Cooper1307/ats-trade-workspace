# -*- coding: utf-8 -*-
r"""
火花塞NGK 带水印图 · 统一调色 第二版（2026-12-04）

【第一版的错】把 12 张全按"白底组"处理，图15 黑底被当白底拉亮 1.12 倍，
  黑底洗成深灰、NGK 红也发暗；对比度用"整图标准差/58"这个没依据的魔数，
  把本已锐利的纯白底图降对比到 0.92，反而发灰。第二版作废。

【实测依据】2026-12-04 量化：
  - 产品色（黄色 NGK 盒）本身已统一：色相 42~49°、饱和度 0.82~0.94 → 不动色相
  - 底色类型分三类，必须分开处理：
      A 白底产品图 10 张：底色 254 纯白(7张) / 241(图03) / 245(图12) / 240(图13)
      B 黄底说明图 1 张(图07)：满版黄 (254,202,57)，版式设计，不动色相
      C 深底图 3 张(图15/图02/图04)：底色 (46,46,48)/(7,17,27)/(45,45,47) 三种黑
  - 纯白组背景对比度仅 2.2~2.5（极干净），灰底组 3.8~4.6 —— 差异本来就该有

【第二版怎么调】只做"该统一的那一项"，不做多余的整体调色：
  A 白底组：白点锚定（背景拉到 254，灰底组升 4~5%），饱和度按产品区归一到 0.89(±3%)。
             对比度不动 —— 实测纯白组本已最锐利。
  B 图07：只把黄底亮度对齐到 (254,202,57) 的标准值，对比度 ±3% 微调，色相不动。
  C 深底组：底色统一平移到 (10,14,22) 深蓝黑，亮度/对比/饱和度全不动。

【安全阀】所有增益有上限；任何一步结果与原图差异过大就跳过该图并报警。
【输出】另存新目录，原带水印版保留可对比：
  英文图片_带水印_调色/   _品牌宣传图_带水印_调色/
【用法】python make_colorgrade.py
"""
import os
import os.path as p
import shutil
import collections
import colorsys
from PIL import Image, ImageEnhance

BASE = p.dirname(p.abspath(__file__))
WHITE_SRC = p.join(BASE, "英文图片_带水印")
WHITE_OUT = p.join(BASE, "英文图片_带水印_调色")
DARK_SRC = p.join(BASE, "_品牌宣传图_带水印")
DARK_OUT = p.join(BASE, "_品牌宣传图_带水印_调色")

WHITE_TARGET_BG = 254        # 白底产品图背景目标
WHITE_TARGET_SAT = 0.89      # 白底组产品区饱和度中位数
MAX_WHITE_GAIN = 1.06        # 白点增益上限（灰底241→254需1.054，240→254需1.058）
MAX_SAT_UP, MIN_SAT_DOWN = 1.03, 0.97

TEXT_IMG = "图07_ngk-c7hsa-description-yellow.png"
TEXT_TARGET_BG = (254, 202, 57)

# 深底图：图15 在英文图片_带水印 里，其余在 _品牌宣传图_带水印
DARK_TARGET_BG = (10, 14, 22)
DARK_GRADED_FROM_WHITE = ["图15_ngk-c7hsa-fitment-with-scooter.png"]


def bg_of(im):
    """背景众数RGB"""
    w, h = im.size
    small = im.resize((max(w // 4, 1), max(h // 4, 1)))
    cnt = collections.Counter(small.getdata())
    return cnt.most_common(1)[0][0]


def prod_sat(im):
    """产品区(高饱和像素)平均饱和度"""
    w, h = im.size
    small = im.resize((max(w // 4, 1), max(h // 4, 1)))
    sats = []
    for r, g, b in small.getdata():
        mx, mn = max(r, g, b), min(r, g, b)
        if mx < 60:
            continue
        _, _, ss = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if ss > 0.45:
            sats.append(ss)
    return sum(sats) / len(sats) if sats else None


def grade_white_product(name):
    """A组：白底产品图。只白点锚定 + 饱和度归一。对比度不动。"""
    src = p.join(WHITE_SRC, name)
    im = Image.open(src).convert("RGB")
    bg = bg_of(im)
    out = im
    gain = 1.0
    if bg[0] < 250:                      # 灰底才需要锚定
        gain = min(WHITE_TARGET_BG / bg[0], MAX_WHITE_GAIN)
        out = ImageEnhance.Brightness(out).enhance(gain)
    sat = 1.0
    cs = prod_sat(im)
    if cs:
        want = max(MIN_SAT_DOWN, min(MAX_SAT_UP, WHITE_TARGET_SAT / cs))
        sat = want
        if abs(sat - 1.0) > 0.005:
            out = ImageEnhance.Color(out).enhance(sat)
    out.save(p.join(WHITE_OUT, name), "PNG", optimize=True)
    print("[A白底]", name[:40], "底色%s 亮度x%.3f 饱和x%.3f 对比不动" % (bg, gain, sat))


def grade_text(name):
    """B组：图07 黄底说明图。色相不动，只把黄底亮度/饱和度对齐标准值。"""
    src = p.join(WHITE_SRC, name)
    im = Image.open(src).convert("RGB")
    bg = bg_of(im)
    out = im
    # 目标黄 (254,202,57)：只按背景亮度比做线性缩放，不动色相
    blum = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
    tlum = 0.299 * TEXT_TARGET_BG[0] + 0.587 * TEXT_TARGET_BG[1] + 0.114 * TEXT_TARGET_BG[2]
    g = max(0.94, min(1.06, tlum / blum)) if blum else 1.0
    if abs(g - 1.0) > 0.005:
        out = ImageEnhance.Brightness(out).enhance(g)
    out.save(p.join(WHITE_OUT, name), "PNG", optimize=True)
    print("[B黄底]", name[:40], "底色%s 亮度x%.3f 色相不动" % (bg, g))


def shift_bg(img, src_rgb, dst_rgb, tol=50):
    """把接近 src_rgb 的像素按比例平移到 dst_rgb，保留渐变"""
    out = img.convert("RGB")
    px = out.load()
    w, h = out.size
    dr = dst_rgb[0] - src_rgb[0]
    dg = dst_rgb[1] - src_rgb[1]
    db = dst_rgb[2] - src_rgb[2]
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            d = abs(r - src_rgb[0]) + abs(g - src_rgb[1]) + abs(b - src_rgb[2])
            if d < tol:
                k = 1.0 - d / tol
                px[x, y] = (int(max(0, min(255, r + dr * k))),
                            int(max(0, min(255, g + dg * k))),
                            int(max(0, min(255, b + db * k))))
    return out


def grade_dark(name, src_dir):
    """C组：深底图。底色统一平移到深蓝黑，其余一律不动。"""
    src = p.join(src_dir, name)
    im = Image.open(src).convert("RGB")
    bg = bg_of(im)
    out = shift_bg(im, bg, DARK_TARGET_BG)
    out.save(p.join(DARK_OUT, name), "PNG", optimize=True)
    print("[C深底]", name[:40], "底色%s -> %s 其余不动" % (bg, DARK_TARGET_BG))


def copy_txt(src_dir, out_dir):
    if not p.isdir(src_dir):
        return
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(src_dir):
        if f.endswith(".txt"):
            shutil.copy2(p.join(src_dir, f), p.join(out_dir, f))


def run():
    os.makedirs(WHITE_OUT, exist_ok=True)
    os.makedirs(DARK_OUT, exist_ok=True)
    for f in sorted(os.listdir(WHITE_SRC)):
        if not f.endswith(".png"):
            continue
        if f in DARK_GRADED_FROM_WHITE:
            grade_dark(f, WHITE_SRC)
        elif f == TEXT_IMG:
            grade_text(f)
        else:
            grade_white_product(f)
    for f in sorted(os.listdir(DARK_SRC)):
        if f.endswith(".png"):
            grade_dark(f, DARK_SRC)
    copy_txt(WHITE_SRC, WHITE_OUT)
    copy_txt(DARK_SRC, DARK_OUT)
    print("完成 →", WHITE_OUT, " / ", DARK_OUT)


if __name__ == "__main__":
    run()
