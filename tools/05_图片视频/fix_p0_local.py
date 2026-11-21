# -*- coding: utf-8 -*-
r"""修深度审查发现的 3 处 P0 图片硬伤，全部本地 Pillow/OpenCV，零 AI 生图、零积分：
1) 05 D3 左上角 LANDCROWN 红 logo → 红色像素检测 + cv2.inpaint 重出
2) 06 D5 顶部 High precision / Long lifespan 等绝对化宣称 → 裁掉宣称区
3) 08 D4 去标场景残留大片红色版式色块且产品失真 → 归档弃用，改出 T3 应用说明图
"""
import os
import cv2
import numpy as np
from PIL import Image
import importlib.util

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)
TBC = '[to be confirmed]'


def imread_u(p):
    return cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)


def imwrite_u(p, img):
    ok, buf = cv2.imencode(os.path.splitext(p)[1], img)
    if ok:
        buf.tofile(p)


# ---- 1) 05 D3 去 LANDCROWN 红 logo ----
d05 = os.path.join(BASE, r'05_叉车轮辋_10寸OTR_13247139')
src05 = os.path.join(d05, r'02_素材\外采_20261109\landcrown_rim_06.png')
out05 = os.path.join(d05, r'03_产出\图位\ATS-ORW10_详情D3_两片分体结构_v1_750.jpg')
if os.path.exists(src05):
    bgr = imread_u(src05)
    h, w = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.int16)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    mask = ((r > 140) & (r - g > 55) & (r - b > 55)).astype(np.uint8) * 255
    mask[int(h * 0.25):, :] = 0
    mask[:, int(w * 0.60):] = 0
    px = int((mask > 0).sum())
    if px:
        mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)), iterations=2)
        bgr = cv2.inpaint(bgr, mask, 5, cv2.INPAINT_TELEA)
    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert('RGB')
    im = im.resize((750, int(im.height * 750 / im.width)), Image.LANCZOS)
    im.save(out05, 'JPEG', quality=92, optimize=True)
    print('OK 05 D3 去标  mask像素', px, os.path.getsize(out05) // 1024, 'KB')

# ---- 2) 06 D5 裁掉顶部宣称区 ----
d06 = os.path.join(BASE, r'06_pepsen供应商商品_1062634423847')
src06 = os.path.join(d06, r'02_素材\AI重绘_20261109\AI重绘_06_橙轮卖点海报_含工厂直销需去标_20261109.png')
out06 = os.path.join(d06, r'03_产出\图位\ASTRA-PU_详情D5_橙轮卖点_去标_v1_750.jpg')
if os.path.exists(src06):
    im = Image.open(src06).convert('RGB')
    w, h = im.size
    # 顶部宣称 + 底部营销条与直销标全裁；左右再各裁 3% 去掉蓝色版式边框
    crop = im.crop((int(w * 0.03), int(h * 0.40), int(w * 0.97), int(h * 0.735)))
    crop = crop.resize((750, int(crop.height * 750 / crop.width)), Image.LANCZOS)
    crop.save(out06, 'JPEG', quality=92, optimize=True)
    print('OK 06 D5 裁宣称', crop.size, os.path.getsize(out06) // 1024, 'KB')

# ---- 3) 08 D4 归档 + T3 应用说明补位 ----
d08 = os.path.join(BASE, r'08_pepsen供应商商品_1040636532392')
bad = os.path.join(d08, r'03_产出\图位\ATS-DGW-SIC_详情D4_去标场景_v1_750.png')
arc = os.path.join(d08, r'03_产出\_历史_问题图_20261109')
if os.path.exists(bad):
    os.makedirs(arc, exist_ok=True)
    dst = os.path.join(arc, os.path.basename(bad))
    import shutil
    shutil.move(bad, dst)  # 只挪不删
    print('OK 08 D4 问题图已归档（只挪不删）')
APP = [
    ('Product', 'Diamond Cutting Guide Wheel'),
    ('Typical Use', 'Guide / cutting equipment, wire saw systems'),
    ('Mounting', 'Shaft or bore type, to be confirmed'),
    ('Operating Medium', TBC),
    ('Speed / Load', TBC),
    ('Abrasive Grit', TBC),
    ('Outer Diameter / Bore', TBC),
    ('Replacement', 'Match against the wheel currently in service'),
    ('Fit Check', 'Confirm dimensions against supplied drawing'),
    ('Photo Note', 'Application photos to be supplied'),
    ('Confirmation', 'Specifications subject to written confirmation'),
    ('Brand', 'ATS'),
]
p = os.path.join(d08, r'03_产出\图位\ATS-DGW-SIC_详情D4_应用说明_v1_750.png')
bsi.save(bsi.detail_panel('Guide Wheel — Application', APP), p, dry=False, force=True)
print('OK 08 D4 T3 应用说明')
print('DONE — 全部本地处理，零 AI 生图 / 零积分')
