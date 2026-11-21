# -*- coding: utf-8 -*-
"""切片 + 验证脚本（只做文件系统图像操作，不改文档）

源图：CodeBuddy 附件 image.0dedea9ec0.png（621x532，5合1拼版）
输出：assets/raw_slices/ 5 张
验证：_verify/ 下生成拼版缩略对照图 + 铭牌 3x 放大图
"""
import os
import shutil
from PIL import Image, ImageDraw

SRC = r"C:\Users\Lenovo\AppData\Local\CodeBuddyExtension\Data\db68e682-cd0f-4c02-a7f1-93abc945482a\CodeBuddyIDE\db68e682-cd0f-4c02-a7f1-93abc945482a\history\fa1bf09654a0f6a3057cd5f7a9584538\e72cc41decf74058878f693a1f34a2cc\assets\image.0dedea9ec0.png"

BASE = r"d:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\20261109_SWE120电磁制动器发品"
IN_DIR = os.path.join(BASE, "input")
OUT_DIR = os.path.join(BASE, "assets", "raw_slices")
VER_DIR = os.path.join(BASE, "_verify")

for d in (IN_DIR, OUT_DIR, VER_DIR):
    os.makedirs(d, exist_ok=True)

src_copy = os.path.join(IN_DIR, "input_source_621x532.png")
shutil.copy2(SRC, src_copy)

img = Image.open(SRC).convert("RGB")
W, H = img.size
print(f"[INFO] source size = {W}x{H}")

# 5 个子图切片定义 (x1, y1, x2, y2) —— 2列x3行，右下空白
slices = {
    "asset_01_top_view_raw.png": (0, 0, 310, 184),          # 俯视整机+齿轮套+插头
    "asset_02_bottom_spline_raw.png": (310, 0, 621, 184),   # 仰视花键摩擦盘
    "asset_03_side_profile_raw.png": (0, 184, 310, 356),    # 侧视线圈厚度与线束
    "asset_04_flange_mount_raw.png": (310, 184, 621, 356),  # 正立面安装法兰定位孔
    "asset_05_nameplate_raw.png": (0, 356, 310, 532),       # 原厂 Warner Electric 铭牌特写
}

crops = []
for filename, box in slices.items():
    cropped = img.crop(box)
    save_path = os.path.join(OUT_DIR, filename)
    cropped.save(save_path)
    crops.append((filename, cropped))
    print(f"[SUCCESS] {filename}  box={box}  size={cropped.size[0]}x{cropped.size[1]}")

# 拼版缩略对照图（带文件名标签）
thumb_w = 300
cols = 3
rows = 2
pad = 12
label_h = 26
cell_h = int(max(c.height * thumb_w / c.width for _, c in crops)) + label_h
sheet = Image.new("RGB", (cols * (thumb_w + pad) + pad, rows * (cell_h + pad) + pad), (245, 245, 245))
draw = ImageDraw.Draw(sheet)
for i, (name, c) in enumerate(crops):
    r, cc = divmod(i, cols)
    th = int(c.height * thumb_w / c.width)
    thumb = c.resize((thumb_w, th))
    x = pad + cc * (thumb_w + pad)
    y = pad + r * (cell_h + pad) + label_h
    sheet.paste(thumb, (x, y))
    draw.text((x, y - label_h + 6), name, fill=(0, 0, 0))
sheet_path = os.path.join(VER_DIR, "slices_contact_sheet.png")
sheet.save(sheet_path)
print(f"[SUCCESS] contact sheet -> {sheet_path}")

# 铭牌 3x 放大（用于逐字核对件号/力矩/功率）
nameplate = img.crop((0, 356, 310, 532)).resize((310 * 3, 176 * 3), Image.LANCZOS)
np_path = os.path.join(VER_DIR, "nameplate_zoom3x.png")
nameplate.save(np_path)
print(f"[SUCCESS] nameplate zoom -> {np_path}")

print("[DONE]")
