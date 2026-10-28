"""把官方 LOGO 处理成名片可用的素材。
输入：00_Inbox/_网页AI交付包_FBYS-HA_20261003/03_公司logo/公司logo图.png（1080² 白底、四周大白边）
输出：
  名片/logo.png        裁掉白边 + 去白底转透明（原始深蓝，用于浅色底）
  名片/logo_white.png  同形状的白色版（用于深色底）
用法：python prep_logo.py
"""
import os
import numpy as np
from PIL import Image

SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\_网页AI交付包_FBYS-HA_20261003\03_公司logo\公司logo图.png"
OUT_DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\名片"

THRESH = 246          # 亮度高于此值视为背景
PAD_RATIO = 0.035     # 裁切后四周留白（相对内容宽度）

img = Image.open(SRC).convert("RGB")
a = np.asarray(img).astype(np.float32)
gray = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)

ink = gray < THRESH                       # 有墨区域
ys, xs = np.where(ink)
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
w, h = x1 - x0 + 1, y1 - y0 + 1
pad = int(round(max(w, h) * PAD_RATIO))
y0, y1 = max(0, y0 - pad), min(a.shape[0] - 1, y1 + pad)
x0, x1 = max(0, x0 - pad), min(a.shape[1] - 1, x1 + pad)

rgb = a[y0:y1 + 1, x0:x1 + 1]
g = gray[y0:y1 + 1, x0:x1 + 1]

# 抗锯齿 alpha：越深越实，白底自然归零
lo, hi = g.min(), THRESH
alpha = np.clip((hi - g) / max(hi - lo, 1e-6), 0, 1)
alpha = np.where(alpha < 0.04, 0, alpha)          # 清掉极浅噪点
alpha8 = (alpha * 255).round().astype(np.uint8)

# 主色：取最深 10% 像素的中位色
solid = rgb[alpha > 0.9]
brand = np.median(solid, axis=0).astype(int) if solid.size else np.array([18, 43, 86])
print("brand rgb:", tuple(brand), "#%02X%02X%02X" % tuple(brand))
print("trim:", (x0, y0, x1, y1), "->", (x1 - x0 + 1, y1 - y0 + 1))

def save(path, color):
    out = np.zeros((rgb.shape[0], rgb.shape[1], 4), np.uint8)
    out[..., 0], out[..., 1], out[..., 2] = color
    out[..., 3] = alpha8
    Image.fromarray(out, "RGBA").save(path, optimize=True)
    print("saved:", path, out.shape[1::-1])

save(os.path.join(OUT_DIR, "logo.png"), tuple(int(v) for v in brand))
save(os.path.join(OUT_DIR, "logo_white.png"), (237, 242, 248))