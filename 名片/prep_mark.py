"""从官方 LOGO 中拆出「地球」元素，做成名片用的淡色水印素材。
输出：名片/mark.png（透明底、品牌蓝、地球图形）
用法：python prep_mark.py
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\_网页AI交付包_FBYS-HA_20261003\03_公司logo\公司logo图.png"
OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\名片\mark.png"
BRAND = (19, 36, 66)

a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
gray = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
mask = gray < 246

lab, n = ndimage.label(mask, structure=np.ones((3, 3)))
h, w = mask.shape
print("components:", n)

keep = np.zeros_like(mask)
for i, sl in enumerate(ndimage.find_objects(lab), start=1):
    ys, xs = sl
    area = int((lab[sl] == i).sum())
    if area >= 30 and ys.stop < h * 0.40 and xs.start > w * 0.70:   # 右上独立块 = 地球
        keep |= (lab == i)
        print(f"  keep comp{i}: bbox=({xs.start},{ys.start},{xs.stop},{ys.stop}) area={area}")

ys, xs = np.where(keep)
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
pad = int(round(max(x1 - x0, y1 - y0) * 0.18))
y0, y1 = max(0, y0 - pad), min(h - 1, y1 + pad)
x0, x1 = max(0, x0 - pad), min(w - 1, x1 + pad)
print("globe bbox:", (x0, y0, x1, y1), "size:", (x1 - x0 + 1, y1 - y0 + 1))

sub_keep = keep[y0:y1 + 1, x0:x1 + 1]
sub_gray = gray[y0:y1 + 1, x0:x1 + 1]
alpha = np.clip((225 - sub_gray) / (225 - 40), 0, 1)      # 收紧白场，滤掉 JPG 噪点
alpha = np.where(sub_keep, alpha, 0)
alpha = np.where(alpha < 0.08, 0, alpha)

out = np.zeros((*sub_keep.shape, 4), np.uint8)
out[..., 0], out[..., 1], out[..., 2] = BRAND
out[..., 3] = (alpha * 255).round().astype(np.uint8)
Image.fromarray(out, "RGBA").save(OUT, optimize=True)
print("saved:", OUT)