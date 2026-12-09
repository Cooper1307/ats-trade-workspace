# -*- coding: utf-8 -*-
"""产品图 · 大 logo 直贴版（2026-12-09）

用户样板：纯白底产品图，ATS logo 直接放大放左上（约占宽 22%），不加衬板。
杂背景图用白衬板（品牌与店铺 4 张单独处理，不走本脚本）。

处理链（每个配件目录内）：
  源 = 英文图片/（原图，未加过 logo）
  → 若左上有 YAMAHA 标：先裁标→填白→标缩放入底部页脚带（复用已验证逻辑）
  → 再在左上贴大 logo（宽 22%）
  输出 = 英文图片_带logo调色/（覆盖）

例外（白底率 <84% 或特殊版式）：
  - 燃油箱图01/02（顶部英文横幅+标签）：横幅保留、右上标裁除、logo 放右上
  - 燃油箱图14（深色近景）：标区就地填深色、logo 左上
  - 启动电机图01/05（含拼图/分解图）：同裁标+页脚流程

源 英文图片/ 不动；幂等可重跑。
"""
from PIL import Image
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

LOGO_PATH = 'D:/MyData/projects/01-活跃项目/07_外贸业务/ATS MOTO 子店铺 二号店铺 摩托车汽配/公司logo/ATS_MOTO_logo_transparent.png'
LOGO_W = 0.22
INSET_R = 0.025


def load_logo():
    im = Image.open(LOGO_PATH).convert('RGBA')
    return im.crop(im.getchannel('A').getbbox())


def find_mark(img):
    """顶部22%内最宽连续红列段 + 下方黑标语扩展。返回 bbox/None。"""
    W, H = img.size
    px = img.load()
    zy = int(H * 0.22)
    step = 2
    runs, cur = [], None
    for x in range(0, W, step):
        n = 0
        for y in range(0, zy, step):
            r, g, b = px[x, y]
            if r > 140 and r - g > 50 and r - b > 50:
                n += 1
        if n > 0:
            cur = [x, x] if cur is None else [cur[0], x]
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
    # 只处理左上被占的图：标块起点须在左侧 35% 内。
    # 标在右上（如用户样板的 YAMAHA 标）→ 保留不动，左上直接贴 logo。
    if a > W * 0.35:
        return None
    ymin = ymax = None
    for y in range(zy):
        n = 0
        for x in range(a, b + 1, step):
            r, g, b2 = px[x, y]
            if r > 140 and r - g > 50 and r - b2 > 50:
                n += 1
        if n > 2:
            ymin = y if ymin is None else ymin
            ymax = y
    if ymin is None:
        return None
    slog = ymax
    for y in range(ymax + 1, min(H, ymax + int(H * 0.10))):
        dark = sum(1 for x in range(a, b + 1, step)
                   if max(px[x, y]) < 130)
        if dark > 1:
            slog = y
    pad = int(W * 0.015)
    return (max(0, a - pad), max(0, ymin - pad),
            min(W, b + pad + 2), min(H, slog + pad + 2))


def fill_white(img, bbox):
    px = img.load()
    W = img.width
    x0, y0, x1, y1 = bbox
    for y in range(y0, y1):
        c = px[min(W - 1, x1 + 8), y]
        for x in range(x0, x1):
            px[x, y] = (c[0], c[1], c[2])


def stamp(img, logo, big=True):
    W, H = img.size
    tw = int(W * (LOGO_W if big else 0.16))
    th = max(1, int(logo.height * tw / logo.width))
    ins = max(12, int(min(W, H) * INSET_R))
    rgba = img.convert('RGBA')
    rgba.alpha_composite(logo.resize((tw, th), Image.LANCZOS), (ins, ins))
    return rgba.convert('RGB')



def find_mark_any(img):
    """不看左右：顶部22%内最宽连续红列段（用于深底白字标场景）。"""
    W, H = img.size
    px = img.load()
    zy = int(H * 0.22)
    step = 2
    runs, cur = [], None
    for x in range(0, W, step):
        n = 0
        for y in range(0, zy, step):
            r, g, b = px[x, y]
            if r > 140 and r - g > 50 and r - b > 50:
                n += 1
        if n > 0:
            cur = [x, x] if cur is None else [cur[0], x]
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
    ymin = ymax = None
    for y in range(zy):
        n = 0
        for x in range(a, b + 1, step):
            r, g, b2 = px[x, y]
            if r > 140 and r - g > 50 and r - b2 > 50:
                n += 1
        if n > 2:
            ymin = y if ymin is None else ymin
            ymax = y
    if ymin is None:
        return None
    pad = int(W * 0.015)
    return (max(0, a - pad), max(0, ymin - pad),
            min(W, b + pad + 2), min(H, ymax + pad + 2))



def stamp_plate(img, logo):
    """白底圆角衬板 + 淡阴影 + logo（深底图专用）。"""
    from PIL import ImageDraw, ImageFilter
    W, H = img.size
    lw = int(W * 0.22)
    lh = max(1, int(logo.height * lw / logo.width))
    pad_x = max(8, int(lw * 0.14))
    pad_y = max(6, int(lh * 0.16))
    pw, ph = lw + pad_x * 2, lh + pad_y * 2
    ins = max(10, int(min(W, H) * 0.025))
    radius = max(6, int(min(pw, ph) * 0.18))
    base = img.convert('RGBA')
    sp = max(4, radius // 2)
    sh = Image.new('RGBA', (pw + sp * 2, ph + sp * 2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([sp, sp, sp + pw, sp + ph],
                                          radius=radius, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(2, radius // 2)))
    base.alpha_composite(sh, (ins - sp, ins - sp))
    pl = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    ImageDraw.Draw(pl).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=radius,
                                         fill=(255, 255, 255, 255))
    base.alpha_composite(pl, (ins, ins))
    base.alpha_composite(logo.resize((lw, lh), Image.LANCZOS), (ins + pad_x, ins + pad_y))
    return base.convert('RGB')


def process(src_img, logo, mode):
    img = src_img.convert('RGB').copy()
    W, H = img.size
    if mode == 'banner':
        bbox = find_mark(img)
        if bbox and bbox[0] > W * 0.5:
            fill_white(img, bbox)
        tw = int(W * LOGO_W)
        th = max(1, int(logo.height * tw / logo.width))
        ins = max(12, int(min(W, H) * INSET_R))
        rgba = img.convert('RGBA')
        rgba.alpha_composite(logo.resize((tw, th), Image.LANCZOS), (W - tw - ins, ins))
        return rgba.convert('RGB')
    if mode == 'darkfill':
        # 深底图：标就地填深色（硬边不可避免，但用最暗色贴近底色），
        # logo 改用白底衬板（深蓝 logo 压深色看不清）
        bbox = find_mark(img) or find_mark_any(img)
        if bbox:
            px = img.load()
            x0, y0, x1, y1 = bbox
            y1 = min(H, y1 + int(H * 0.12))
            samples = []
            for yy in range(y1, min(H, y1 + int(H * 0.20)), 3):
                for xx in range(x0, min(W, x0 + int(W * 0.25)), 3):
                    samples.append(px[xx, yy])
            if not samples:
                samples = [px[x, y1] for x in range(x0, x1, 5)]
            lum = sorted(samples, key=lambda p: sum(p))
            dark = lum[:max(1, len(lum) // 4)]
            c = tuple(int(sorted(p[i] for p in dark)[len(dark) // 2]) for i in range(3))
            for y in range(y0, y1):
                for x in range(x0, x1):
                    px[x, y] = c
        return stamp_plate(img, logo)
    # mark：左上标 → 裁下填白 → 缩放入底部页脚带 → 贴大 logo
    bbox = find_mark(img)
    if bbox is None:
        return stamp(img, logo, big=True)
    x0, y0, x1, y1 = bbox
    pw, ph = x1 - x0, y1 - y0
    patch = img.crop(bbox)
    fill_white(img, bbox)
    need = ph + int(H * 0.03)
    canvas = Image.new("RGB", (W, H + need), (255, 255, 255))
    canvas.paste(img, (0, 0))
    s = max(0.3, min(0.8, (need - int(H * 0.01)) / float(ph)))
    nw, nh = max(1, int(pw * s)), max(1, int(ph * s))
    canvas.paste(patch.resize((nw, nh), Image.LANCZOS),
                 ((W - nw) // 2, H + (need - nh) // 2))
    return stamp(canvas, logo, big=True)


# 每个目录的例外映射
SPECIAL = {
    '燃油箱': {'图01': 'banner', '图02': 'banner', '图14': 'darkfill'},
    '启动电机': {},
}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    logo = load_logo()
    total = 0
    for acc in ['燃油箱', '启动电机']:
        srcdir = os.path.join(here, acc, '英文图片')
        outdir = os.path.join(here, acc, '英文图片_带logo调色')
        if not os.path.isdir(srcdir):
            continue
        os.makedirs(outdir, exist_ok=True)
        special = SPECIAL.get(acc, {})
        for f in sorted(os.listdir(srcdir)):
            if not f.endswith('.png'):
                continue
            key = f[:3]
            mode = special.get(key, 'mark')
            src = Image.open(os.path.join(srcdir, f))
            out = process(src, logo, mode)
            out.save(os.path.join(outdir, f), 'PNG', optimize=True)
            total += 1
            print('OK %-6s %-44s [%s] %dx%d' % (acc, f[:44], mode, out.width, out.height))
    print('完成 %d 张' % total)
    return 0


if __name__ == '__main__':
    sys.exit(main())
