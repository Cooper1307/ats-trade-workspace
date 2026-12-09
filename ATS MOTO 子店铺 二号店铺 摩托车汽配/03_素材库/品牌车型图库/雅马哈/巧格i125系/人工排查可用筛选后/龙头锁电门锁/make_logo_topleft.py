# -*- coding: utf-8 -*-
"""巧格i125系 · ATSMOTO logo 固定左上角 · 通用版（2026-12-04）

与启动电机单目录版 (人工排查可用筛选后/启动电机/make_logo_topleft.py) 的区别：
  1. 参数化输入/输出目录（--src/--out），不再写死"英文图片"；
  2. 换掉旧版有缺陷的商标检测：旧版把左上大矩形内所有红/深色像素算包围盒，
     会把皮带主体/红色分解图标注块/料号标签误判成商标（本批 G1-02/03/05、
     G2-02/03/05 全部误判）。
     新版 yamaha_block()：顶部条内找"最宽连续红列段"= YAMAHA wordmark，
     段宽 <8%W 视为无标；间隔<3%W 的红段合并（字标与音叉图标间有空隙）。
  3. B 类标块普遍宽（30~65%W），1:1 挪位放不下 → 统一"裁下→缩放→页脚带"。

处理分支（沿用启动电机批验证过的三分支）：
  A 左上本空   → 直接盖 ATS logo（宽16%、内缩2.5%）
  B 左上有标   → 裁下标块→原位逐行填锚点色→标缩放后放底部白页脚带（比例封顶1:1.3）
  横版/竖版    → 竖版(H>1.05W)填色锚点取 x1-W*0.50 同行像素（本批实测纯白边）

用法（在配件目录下）：
  python -X utf8 make_logo_topleft.py --src 图源目录 --out 输出目录 [--cat A|B]
  默认 --src . --out 英文图_左上logo版；只处理 分拣判定 为 A/B 的叶夹。
输出 PNG 幂等可重跑；源图不动。加水印≠可外发（YAMAHA 标/料号/条形码红线仍在）。
"""
from PIL import Image, ImageStat
import os
import sys
import io
import argparse
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

LOGO_DEFAULT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    '..', '..', '..', '..', '..',
    '公司logo', 'ATS_MOTO_logo_transparent.png')
LOGO_W_RATIO = 0.16
INSET_RATIO = 0.025
MIN_MEAN = 185
MAX_STD = 40


def load_logo(path):
    im = Image.open(path).convert("RGBA")
    return im.crop(im.getchannel("A").getbbox())


def yamaha_block(img):
    """顶部16%条内：红色像素按列统计 → 连续红列段（宽>2%W）→ 间隔<3%W合并 →
    取最宽段为 wordmark；段宽<8%W 或无红 → None。返回 (x0,y0,x1,y1)。"""
    W, H = img.size
    px = img.load()
    zy = int(H * 0.16)
    step = 2
    runs = []
    cur = None
    for x in range(0, W, step):
        n = 0
        for y in range(0, zy, step):
            r, g, b = px[x, y]
            if r > 140 and r - g > 50 and r - b > 50:
                n += 1
        if n > 0:
            if cur is None:
                cur = [x, x]
            else:
                cur[1] = x
        else:
            if cur is not None:
                if cur[1] - cur[0] > W * 0.02:
                    runs.append(cur)
                cur = None
    if cur is not None and cur[1] - cur[0] > W * 0.02:
        runs.append(cur)
    if not runs:
        return None
    merged = [list(runs[0])]
    for a, b in runs[1:]:
        if a - merged[-1][1] < W * 0.03:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    a, b = max(merged, key=lambda r: r[1] - r[0])
    if b - a < W * 0.08:
        return None
    # 只关心**左上角**被占的图：标块起点须在左侧 35% 内。
    # 否则（标在右上/中上）左上角视为空 → 直接盖 logo。
    if a > W * 0.28:
        return None
    ymin = ymax = None
    for y in range(zy):
        n = 0
        for x in range(a, b + 1, step):
            r, g, b2 = px[x, y]
            if r > 140 and r - g > 50 and r - b2 > 50:
                n += 1
        if n > 2:
            if ymin is None:
                ymin = y
            ymax = y
    if ymin is None:
        return None
    # 把红字下方的黑色标语 (Revs Your Heart) 一并纳入标块：
    # 从红字底向下扫，找该 x 区间内仍有深色(近黑)像素的最大 y。
    slog_max = ymax
    for y in range(ymax + 1, min(H, ymax + int(H * 0.08))):
        dark = 0
        for x in range(a, b + 1, step):
            r, g, b2 = px[x, y]
            if max(r, g, b2) < 130:
                dark += 1
        if dark > 1:
            slog_max = y
    pad = int(W * 0.015)
    return (max(0, a - pad), max(0, ymin - pad),
            min(W, b + pad + 2), min(H, slog_max + pad + 2))


def fill_mark_area(img, bbox):
    """标块原位逐行填色。锚点 = (x1 + 8px) 或 (x0-8px) 处同行像素；竖版加
    x1-W*0.50 处采样兜底。纯色带直接填，渐变带按左右锚点线性插值。"""
    W, H = img.size
    px = img.load()
    x0, y0, x1, y1 = bbox
    portrait = H > W * 1.05
    for y in range(y0, y1):
        rx = min(W - 1, x1 + 8)
        lx = max(0, x0 - 8)
        a = px[lx, y]
        b = px[rx, y]
        # 左右锚点都接近白 → 直接填右锚点色（避免渐变污染）
        if min(a[:3]) > 235 and min(b[:3]) > 235:
            c = b
        else:
            span = float(max(1, x1 - x0))
            c = None
        for x in range(x0, x1):
            if c is not None:
                px[x, y] = (c[0], c[1], c[2])
            else:
                t = (x - x0) / span
                px[x, y] = (int(a[0] + (b[0] - a[0]) * t),
                            int(a[1] + (b[1] - a[1]) * t),
                            int(a[2] + (b[2] - a[2]) * t))


def corner_clean(img, x, y, w, h):
    st = ImageStat.Stat(img.convert("L").crop((x, y, x + w, y + h)))
    return st.mean[0] >= MIN_MEAN and st.stddev[0] <= MAX_STD


def stamp_logo(img, logo):
    W, H = img.size
    tw = int(W * LOGO_W_RATIO)
    th = max(1, int(logo.height * tw / logo.width))
    inset = max(12, int(min(W, H) * INSET_RATIO))
    rgba = img.convert("RGBA")
    rgba.alpha_composite(logo.resize((tw, th), Image.LANCZOS), (inset, inset))
    return rgba.convert("RGB")


def process(img, logo):
    """返回 (新图, tag)。"""
    W, H = img.size
    bbox = yamaha_block(img)
    if bbox is None:
        return stamp_logo(img, logo), "A直接盖"
    x0, y0, x1, y1 = bbox
    pw, ph = x1 - x0, y1 - y0
    patch = img.crop(bbox)
    fill_mark_area(img, bbox)
    # 试右下角
    mx = W - pw - int(W * 0.02)
    my = H - ph - int(H * 0.02)
    if pw < W * 0.40 and ph < H * 0.30 and corner_clean(img, mx, my, pw, ph):
        img.paste(patch, (mx, my))
        return stamp_logo(img, logo), "B标挪右下"
    # 页脚带：比例封顶 1:1.3
    need = ph + int(H * 0.04)
    if (H + need) > W * 1.30 and H > W * 0.90:  # 横/近方版：带高封顶
        need = max(1, int(W * 1.30) - H)
    nb = need
    canvas = Image.new("RGB", (W, H + nb), (255, 255, 255))
    canvas.paste(img, (0, 0))
    s = min(0.8, (nb - int(H * 0.02)) / float(ph)) if ph > 0 else 1.0
    s = max(0.3, s)
    nw, nh = max(1, int(pw * s)), max(1, int(ph * s))
    canvas.paste(patch.resize((nw, nh), Image.LANCZOS),
                 ((W - nw) // 2, H + (nb - nh) // 2))
    return stamp_logo(canvas, logo), "B标入页脚带+%dpx(缩%.2f)" % (nb, s)


def read_cat(desc_path):
    try:
        with io.open(desc_path, encoding='utf-8-sig') as f:
            for line in f:
                m = re.search(r'分拣判定[：:]\s*([ABCD])', line)
                if m:
                    return m.group(1)
    except OSError:
        pass
    return '?'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='.')
    ap.add_argument('--out', default='英文图_左上logo版')
    ap.add_argument('--logo', default=LOGO_DEFAULT)
    ap.add_argument('--cat', default='AB', help='处理哪些分拣类（默认 AB）')
    args = ap.parse_args()

    logo = load_logo(args.logo)
    made = skipped = 0
    for leaf in sorted(os.listdir(args.src)):
        d = os.path.join(args.src, leaf)
        if not os.path.isdir(d):
            continue
        img_p = os.path.join(d, leaf + '.png')
        if not os.path.exists(img_p):
            continue
        cat = read_cat(os.path.join(d, '描述.txt'))
        if cat not in args.cat:
            continue
        img = Image.open(img_p).convert('RGB')
        out, tag = process(img, logo)
        os.makedirs(args.out, exist_ok=True)
        out.save(os.path.join(args.out, leaf + '.png'), 'PNG', optimize=True)
        made += 1
        print('OK %-46s %s out=%dx%d' % (leaf[:46], tag, out.width, out.height))
    print('完成 %d 张（cat=%s）→ %s/' % (made, args.cat, args.out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
