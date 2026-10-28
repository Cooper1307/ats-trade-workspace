"""批 2 图优先重排 · 裁切坐标核对（红框预览）
生成带红框+标签的缩略预览，供人工核对裁切区。
"""
import os
from PIL import Image, ImageDraw, ImageFont

SRC  = r"D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\悍象\01_主机素材\02_详情图"
PREV = r"D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\悍象\04_改图产物\batch2_cropcheck"
os.makedirs(PREV, exist_ok=True)

def font(sz, bold=False):
    return ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf", sz)

# num -> filename
FILES = {
    "02": "悍象-PA电动葫芦-场景图-高楼层吊运-02.jpg",
    "04": "悍象-PA电动葫芦-定制图-电压插头五国标-04.jpg",
    "09": "悍象-PA电动葫芦-搭配图-多种吊运机组合-09.jpg",
    "13": "悍象-PA电动葫芦-卖点图-大功率电机与细节-13.jpg",
    "14": "悍象-PA电动葫芦-卖点图-高温淬火齿轮与铝壳-14.jpg",
    "15": "悍象-PA电动葫芦-卖点图-复绕电机剖面-15.jpg",
}

# num -> [(label, (x0,y0,x1,y1)), ...]   (原图像素坐标)
CROPS = {
    "04": [
        ("cn", (12, 352, 200, 560)), ("au", (185, 352, 388, 560)), ("uk", (370, 352, 742, 565)),
        ("us", (12, 585, 372, 715)), ("eu", (378, 548, 742, 712)),
    ],
    "09": [
        ("Wall Bracket", (25, 110, 385, 478)), ("Single Column", (405, 110, 775, 478)),
        ("Outdoor Crane", (25, 592, 390, 1035)), ("Gantry Crane", (400, 592, 775, 1035)),
    ],
    "13": [
        ("test", (88, 452, 505, 1012)),
    ],
    "14": [
        ("gears", (85, 255, 707, 722)),
        ("fan", (85, 1558, 372, 1745)), ("housing", (398, 1558, 705, 1745)),
    ],
    "15": [
        ("motor", (85, 1445, 708, 1832)),
    ],
}

if __name__ == "__main__":
    for num, fn in FILES.items():
        if num not in CROPS:
            continue
        img = Image.open(os.path.join(SRC, fn)).convert("RGB")
        W, H = img.size
        # --- extract crops + thumbnails ---
        thumbs = []
        TH_H = 360
        for label, (x0, y0, x1, y1) in CROPS[num]:
            crop = img.crop((x0, y0, x1, y1))
            # save full crop for composition
            crop.save(os.path.join(PREV, f"crop_{num}_{label}.jpg"), quality=92)
            # thumb
            r = TH_H / crop.height
            t = crop.resize((int(crop.width * r), TH_H), Image.LANCZOS)
            thumbs.append((label, t))
        # --- overlay (boxes on downscaled original) ---
        tw = 620
        th = int(H * tw / W)
        ov = img.resize((tw, th), Image.LANCZOS)
        d = ImageDraw.Draw(ov)
        f = font(15, bold=True)
        sx, sy = tw / W, th / H
        for label, (x0, y0, x1, y1) in CROPS[num]:
            d.rectangle([x0*sx, y0*sy, x1*sx, y1*sy], outline=(255, 0, 0), width=3)
            tb = d.textbbox((0, 0), label, font=f)
            lx = x0*sx; ly = max(0, y0*sy - 20)
            d.rectangle([lx, ly, lx + (tb[2]-tb[0]) + 8, ly + 20], fill=(255, 255, 255))
            d.text((lx + 4, ly + 2), label, font=f, fill=(255, 0, 0))
        ov.save(os.path.join(PREV, f"cropcheck_{num}.png"))
        # --- contact sheet of extracted crops ---
        pad, cols = 12, 4
        rows = (len(thumbs) + cols - 1) // cols
        cell_w = max(t.width for _, t in thumbs) + pad * 2
        sheet_w = cell_w * cols
        sheet_h = (TH_H + 34) * rows + 10
        sheet = Image.new("RGB", (sheet_w, sheet_h), (250, 250, 250))
        sd = ImageDraw.Draw(sheet)
        fs = font(14, bold=True)
        for i, (label, t) in enumerate(thumbs):
            cx = (i % cols) * cell_w + pad
            cy = (i // cols) * (TH_H + 34) + 10
            sd.rectangle([cx, cy, cx + (cell_w - pad * 2), cy + TH_H], fill=(255,255,255))
            tx = cx + ((cell_w - pad*2) - t.width)//2
            sheet.paste(t, (tx, cy))
            sd.text((cx + 2, cy + TH_H + 6), label, font=fs, fill=(200, 16, 46))
        sheet.save(os.path.join(PREV, f"cs_{num}.jpg"), quality=90)
        print(f"{num}: extracted {len(thumbs)} crops -> cs_{num}.jpg")
    print("Done ->", PREV)
