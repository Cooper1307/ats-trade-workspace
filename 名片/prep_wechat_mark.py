"""从用户提供的微信个人名片二维码里，抠出中心的官方微信图标，重着色成微信绿。
输出：名片/mark_wechat.png（透明底、微信绿 #07C160 的两枚聊天气泡图标）
用法：python prep_wechat_mark.py
"""
import os
import numpy as np
import cv2
from scipy import ndimage
from PIL import Image

SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\电子名片\Weixin Image_20261007164435_985_260.png"
OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\名片\mark_wechat.png"
GREEN = (7, 193, 96)          # 微信品牌绿 #07C160

img = cv2.imdecode(np.fromfile(SRC, dtype=np.uint8), cv2.IMREAD_COLOR)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
h, w = gray.shape
print("src:", w, "x", h)

# 二维码范围
ok, pts = cv2.QRCodeDetector().detect(gray)
if not ok:
    raise SystemExit("未检测到二维码")
x, y, bw, bh = cv2.boundingRect(pts.astype(np.float32))
print("qr bbox:", x, y, bw, bh)

# 只在二维码中心区域找那块实心黑色方块（= 微信图标底板）
cx, cy = x + bw // 2, y + bh // 2
hw, hh = int(bw * 0.20), int(bh * 0.20)
roi = gray[cy - hh:cy + hh, cx - hw:cx + hw]
dark = (roi < 128).astype(np.uint8)
lab, n = ndimage.label(dark, structure=np.ones((3, 3)))
if n == 0:
    raise SystemExit("中心未找到图标底板")
sizes = ndimage.sum(dark, lab, range(1, n + 1))
big = int(np.argmax(sizes)) + 1
sl = ndimage.find_objects(lab == big)[0]
print("plate size:", sl[1].stop - sl[1].start, "x", sl[0].stop - sl[0].start)

px, py = cx - hw + sl[1].start, cy - hh + sl[0].start
pw, ph = sl[1].stop - sl[1].start, sl[0].stop - sl[0].start

# 底板是圆角方块：外围四角属于二维码白底，必须先做蒙版，否则白角会被当成图标笔画
plate = (lab == big)
plate = ndimage.binary_fill_holes(plate)                      # 填实圆角方块
plate = ndimage.binary_erosion(plate, iterations=3)           # 内缩，避开边缘抗锯齿

M = 3
sub = gray[py + M:py + ph - M, px + M:px + pw - M].astype(np.float32)
# 注意：plate 是 ROI 坐标系，要按方块在 ROI 内的偏移 sl 取，不能直接用 M
sub_plate = plate[sl[0].start + M:sl[0].stop - M, sl[1].start + M:sl[1].stop - M]
print("glyph crop:", sub.shape[1], "x", sub.shape[0], "plate px:", int(sub_plate.sum()))

# 底板是黑的、图标是白的 → 亮度即图标的 alpha
alpha = np.clip((sub - 90.0) / (235.0 - 90.0), 0, 1)
alpha = np.where(sub_plate, alpha, 0)          # 只保留底板内部的笔画
alpha = np.where(alpha < 0.10, 0, alpha)
alpha = np.clip(alpha / max(alpha.max(), 1e-6), 0, 1)

# 裁掉图标四周的透明留白，让图标真正填满自己的盒子（否则缩到小尺寸时显小）
ys, xs = np.where(alpha > 0.15)
alpha = alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
print("trimmed glyph:", alpha.shape[1], "x", alpha.shape[0])

out = np.zeros((*alpha.shape, 4), np.uint8)
out[..., 0], out[..., 1], out[..., 2] = GREEN
out[..., 3] = (alpha * 255).round().astype(np.uint8)
Image.fromarray(out, "RGBA").save(OUT, optimize=True)
print("saved:", OUT, (out.shape[1], out.shape[0]))