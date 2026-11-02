# -*- coding: utf-8 -*-
"""生成英文版参数设置表（PNG），数据源为原始控制器图纸 P00-P06 参数表。"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\01_控制板_ATS-EC500\素材"
OUT_PNG = os.path.join(OUT_DIR, "ATS-EC500_参数表_EN_20261028.png")

F_REG = r"C:\Windows\Fonts\arial.ttf"
F_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

W, H = 2000, 1500
BG = (255, 255, 255)
NAVY = (31, 59, 87)
GREY_TXT = (90, 100, 110)
LINE = (184, 196, 206)
ALT = (242, 245, 248)
RED = (200, 30, 30)
BLACK = (20, 20, 20)

TITLE = "ATS UNIVERSAL ELEVATOR CONTROLLER  ·  PARAMETER SETTINGS"
SUB = ("For 2-9 stop models.  Values below are factory defaults; "
       "confirm the configuration against the nameplate before commissioning.")

ROWS = [
    ("P00", "Arrow display mode",
     "0: Steady, no flashing    /    1: Flashing", "0"),
    ("P01", "Door-open reminder on car call",
     "0: No reminder    /    1: Floor indicator flashes when a call is\npressed while the door is open", "0"),
    ("P02", "Travel time limit between floors",
     "0: Disabled    /    000.0 - 999.9 s", "0000"),
    ("P03", "Time to clear the leveling zone",
     "0: Disabled    /    0.0 - 9.9 s", "00"),
    ("P04", "Run contactor release delay",
     "0: Disabled    /    0.0 - 9.9 s", "00"),
    ("P05", "Emergency stop input type",
     "0: Normally closed (NC)    /    1: Normally open (NO)", "0"),
    ("P06", "Final limit switch input type",
     "0: Normally closed (NC)    /    1: Normally open (NO)", "0"),
]

STEPS = [
    "1.  Press SET.  The display shows  P00.",
    "2.  Press +  or  -  to select a parameter  (P00 - P06).",
    "3.  Press SET again to view the current value of that parameter.",
    "4.  Press +  or  -  to change the value.  Press SHIFT / LEFT to move one digit.",
    "5.  Hold SET for more than 1 second to save and exit.  The display shows  RUN.",
]

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

f_title = ImageFont.truetype(F_BOLD, 50)
f_sub = ImageFont.truetype(F_REG, 27)
f_head = ImageFont.truetype(F_BOLD, 31)
f_cell = ImageFont.truetype(F_REG, 27)
f_pcode = ImageFont.truetype(F_BOLD, 32)
f_def = ImageFont.truetype(F_BOLD, 34)
f_step_t = ImageFont.truetype(F_BOLD, 30)
f_step = ImageFont.truetype(F_REG, 27)
f_foot = ImageFont.truetype(F_REG, 22)

# 标题
d.text((100, 66), TITLE, font=f_title, fill=NAVY)
d.text((100, 138), SUB, font=f_sub, fill=GREY_TXT)
d.line([(100, 190), (W - 100, 190)], fill=NAVY, width=4)

# 表格几何
x0, y0 = 100, 228
cols = [230, 520, 830, 220]          # 合计 1800
xedges = [x0]
for c in cols:
    xedges.append(xedges[-1] + c)
HEAD_H = 78
ROW_H = 104

# 表头
d.rectangle([x0, y0, xedges[-1], y0 + HEAD_H], fill=NAVY)
heads = ["PARAMETER", "FUNCTION", "RANGE AND SETTING", "DEFAULT"]
for i, h in enumerate(heads):
    tw = d.textlength(h, font=f_head)
    d.text((xedges[i] + (cols[i] - tw) / 2, y0 + 24), h, font=f_head, fill=(255, 255, 255))

y = y0 + HEAD_H
for idx, (code, func, rng, dflt) in enumerate(ROWS):
    if idx % 2 == 1:
        d.rectangle([x0, y, xedges[-1], y + ROW_H], fill=ALT)
    # 参数号
    tw = d.textlength(code, font=f_pcode)
    d.text((xedges[0] + (cols[0] - tw) / 2, y + (ROW_H - 38) / 2), code, font=f_pcode, fill=RED)
    # 功能名（可能两行）
    lines = func.split("\n")
    lh = 34
    ty = y + (ROW_H - lh * len(lines)) / 2
    for ln in lines:
        d.text((xedges[1] + 18, ty), ln, font=f_cell, fill=BLACK)
        ty += lh
    # 范围（可能两行）
    lines = rng.split("\n")
    ty = y + (ROW_H - lh * len(lines)) / 2
    for ln in lines:
        d.text((xedges[2] + 18, ty), ln, font=f_cell, fill=BLACK)
        ty += lh
    # 默认值
    tw = d.textlength(dflt, font=f_def)
    d.text((xedges[3] + (cols[3] - tw) / 2, y + (ROW_H - 42) / 2), dflt, font=f_def, fill=RED)
    # 横线
    d.line([(x0, y), (xedges[-1], y)], fill=LINE, width=2)
    y += ROW_H

d.line([(x0, y), (xedges[-1], y)], fill=LINE, width=2)
# 竖线
for xe in xedges:
    d.line([(xe, y0), (xe, y)], fill=LINE, width=2)
d.rectangle([x0, y0, xedges[-1], y], outline=NAVY, width=3)

# 调试说明框
by = y + 44
bh = 74 + len(STEPS) * 46 + 20
d.rectangle([x0, by, xedges[-1], by + bh], outline=NAVY, width=3)
d.rectangle([x0, by, xedges[-1], by + 62], fill=(234, 239, 244))
d.text((x0 + 24, by + 16), "SETTING AND PROGRAMMING", font=f_step_t, fill=NAVY)
sy = by + 82
for s in STEPS:
    d.text((x0 + 26, sy), s, font=f_step, fill=BLACK)
    sy += 46

# 页脚
d.line([(100, H - 96), (W - 100, H - 96)], fill=LINE, width=2)
d.text((100, H - 72), "ATS INTERNATIONAL TRADING   ·   www.atstrading.cn   ·   Rev. A  2026-10-28",
       font=f_foot, fill=GREY_TXT)
d.text((W - 760, H - 72), "Source: original controller drawing, parameter table P00-P06",
       font=f_foot, fill=GREY_TXT)

img.save(OUT_PNG, "PNG", optimize=True)
print("saved", OUT_PNG, os.path.getsize(OUT_PNG))
