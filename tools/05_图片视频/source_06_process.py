# -*- coding: utf-8 -*-
"""Generate main (1000x1000) and detail (750) images for AstraRoll PU wheels.
Uses existing utilities: dark_border_to_white, despeckle, square_1000.
No inpainting needed as images are clean (no visible logo).
"""
import os
from pathlib import Path
from PIL import Image
import numpy as np
import cv2

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
SRC_DIR = os.path.join(BASE, r'06_pepsen供应商商品_1062634423847\02_素材\外采_20261107')
OUT_DIR = os.path.join(BASE, r'06_pepsen供应商商品_1062634423847\03_产出\图位')
os.makedirs(OUT_DIR, exist_ok=True)
WHITE = (255,255,255)

# reuse functions from inpaint_delogo.py (dark border to white, despeckle, square)
def dark_border_to_white(img, cut=110):
    img = img.convert('RGB')
    w,h = img.size
    px = img.load()
    lum = [[0]*w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r,g,b = px[x,y]
            lum[y][x] = (r*299+g*587+b*114)//1000
    seen = bytearray(w*h)
    from collections import deque
    q = deque()
    for x in range(w):
        for y in (0,h-1):
            if lum[y][x] < cut and not seen[y*w+x]:
                seen[y*w+x]=1; q.append((x,y))
    for y in range(h):
        for x in (0,w-1):
            if lum[y][x] < cut and not seen[y*w+x]:
                seen[y*w+x]=1; q.append((x,y))
    while q:
        x,y = q.popleft()
        px[x,y]=WHITE
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny = x+dx, y+dy
            if 0<=nx<w and 0<=ny<h and not seen[ny*w+nx] and lum[ny][nx] < cut:
                seen[ny*w+nx]=1; q.append((nx,ny))
    return img

def despeckle(img, min_area=220, cut=200):
    img = img.convert('RGB')
    w,h = img.size
    px = img.load()
    seen = bytearray(w*h)
    for sy in range(h):
        for sx in range(w):
            idx = sy*w+sx
            if seen[idx]: continue
            r,g,b = px[sx,sy]
            if min(r,g,b) >= cut:
                seen[idx]=1
                continue
            comp=[]; from collections import deque
            q=deque([(sx,sy)]); seen[idx]=1
            while q:
                x,y = q.popleft(); comp.append((x,y))
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    nx,ny = x+dx, y+dy
                    if 0<=nx<w and 0<=ny<h and not seen[ny*w+nx]:
                        r2,g2,b2 = px[nx,ny]
                        if min(r2,g2,b2) < cut:
                            seen[ny*w+nx]=1; q.append((nx,ny))
                        else:
                            seen[ny*w+nx]=1
            if len(comp) < min_area:
                for x,y in comp:
                    px[x,y]=WHITE
    return img

def square_1000(im):
    bw = im.convert('L').point(lambda v: 255 if v < 245 else 0)
    bbox = bw.getbbox()
    w, h = im.size
    if bbox:
        bwid, bhei = bbox[2] - bbox[0], bbox[3] - bbox[1]
        side = int(max(bwid, bhei) * 1.18)
        cx, cy = (bbox[0] + bbox[2]) // 2, (bbox[1] + bbox[3]) // 2
        left, top = cx - side // 2, cy - side // 2
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, (-left, -top))
    else:
        side = max(w, h)
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, ((side - w) // 2, (side - h) // 2))
    return canvas.resize((1000, 1000), Image.LANCZOS)

# 逐张目检后登记（2026-11-07）：文件号 -> 颜色/角度/是否单主体
META = {
    '01': ('GREEN_FRONT', '绿色 PU 轮正面（带轴承）', True),
    '02': ('GREEN_BACK', '绿色 PU 轮背面（铝芯侧）', True),
    '03': ('ORANGE_45', '橙色 PU 轮 45° 侧视', True),
    '04': ('YELLOW_FRONT', '黄色 PU 轮正面（铝辐条芯）', True),
    '05': ('YELLOW_45', '黄色 PU 轮 45° 侧视', True),
    '06': ('PAIR_TEXT', '黄绿双轮＋英文字样（营销排版）', False),
    '07': ('ORANGE_BORE', '橙色 PU 轮（光孔铝芯）', True),
    '08': ('RED_BOLT', '红色 PU 轮（铝盘带安装孔）', True),
    '09': ('BEIGE_BEARING', '米色 PU 轮（带轴承与压板）', True),
    '10': ('BEIGE_45', '米色 PU 轮 45° 侧视', True),
}


def process_one(src_path, num):
    tag, desc, single = META[num]
    im = Image.open(src_path).convert('RGB')
    proc = dark_border_to_white(im)
    proc = despeckle(proc)
    main = square_1000(proc)
    dw = 750
    dh = int(proc.height * dw / proc.width)
    detail = proc.resize((dw, dh), Image.LANCZOS)
    main_name = f'ASTRA-PU_{tag}_主图_白底_v1_1000.png'
    detail_name = f'ASTRA-PU_{tag}_详情_白底_v1_750.png'
    main.save(os.path.join(OUT_DIR, main_name), 'PNG', optimize=True)
    detail.save(os.path.join(OUT_DIR, detail_name), 'PNG', optimize=True)
    print('OK ->', num, tag, 'single=%s' % single, desc)


files = sorted(Path(SRC_DIR).glob('AstraRoll_PU_*.jpg'),
               key=lambda p: int(p.stem.split('_')[-1]))
for f in files:
    num = f.stem.split('_')[-1]
    process_one(str(f), num)
print('DONE', len(files))
