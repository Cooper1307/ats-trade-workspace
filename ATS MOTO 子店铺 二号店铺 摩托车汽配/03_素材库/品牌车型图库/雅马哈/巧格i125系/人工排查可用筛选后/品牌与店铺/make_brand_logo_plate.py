# -*- coding: utf-8 -*-
"""品牌与店铺 · logo 加白底衬板版（2026-12-09）

用户反馈："logo 直接覆盖左上角还是不太对"——深蓝 logo 压在杂乱背景上发脏。
本版做法：logo 背后垫一块白色圆角衬板（带淡阴影），logo 缩到衬板内。
任何背景上都清楚，电商常见贴标做法。输出 带logo_衬板/ 变体。
原图与 带logo/（旧直贴版）都保留，便于对比；描述.txt 不动。
"""
from PIL import Image, ImageDraw, ImageFilter
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

LOGO_PATH = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    '..', '..', '..', '..', '..', '..', '公司logo', 'ATS_MOTO_logo_transparent.png'))
# 源：各叶夹内原图（不经 带logo/，避免旧 logo 残影）
OUT = '带logo_衬板'


def load_logo():
    im = Image.open(LOGO_PATH).convert('RGBA')
    return im.crop(im.getchannel('A').getbbox())


def add_plate(img, logo):
    """左上角：白色圆角衬板 + 淡阴影 + logo 居中。"""
    W, H = img.size
    # logo 宽度 = 图宽 16%（与原口径一致），但要在衬板里留内边距
    lw = int(W * 0.16)
    lh = max(1, int(logo.height * lw / logo.width))
    pad_x = max(8, int(lw * 0.16))   # 衬板内左右留白
    pad_y = max(6, int(lh * 0.18))
    plate_w = lw + pad_x * 2
    plate_h = lh + pad_y * 2
    inset = max(10, int(min(W, H) * 0.025))  # 衬板距图边
    radius = max(6, int(min(plate_w, plate_h) * 0.18))

    base = img.convert('RGBA')

    # 阴影层：衬板外扩模糊的黑色半透明
    shadow_pad = max(4, radius // 2)
    sh = Image.new('RGBA', (plate_w + shadow_pad * 2, plate_h + shadow_pad * 2), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.rounded_rectangle(
        [shadow_pad, shadow_pad, shadow_pad + plate_w, shadow_pad + plate_h],
        radius=radius, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(2, radius // 2)))
    base.alpha_composite(sh, (inset - shadow_pad, inset - shadow_pad))

    # 衬板层：白色圆角
    plate = Image.new('RGBA', (plate_w, plate_h), (0, 0, 0, 0))
    dp = ImageDraw.Draw(plate)
    dp.rounded_rectangle([0, 0, plate_w - 1, plate_h - 1], radius=radius,
                         fill=(255, 255, 255, 255))
    base.alpha_composite(plate, (inset, inset))

    # logo 居中贴到衬板里
    lg = logo.resize((lw, lh), Image.LANCZOS)
    base.alpha_composite(lg, (inset + pad_x, inset + pad_y))
    return base.convert('RGB')


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    logo = load_logo()
    outdir = os.path.join(here, OUT)
    os.makedirs(outdir, exist_ok=True)
    leaves = sorted(d for d in os.listdir(here)
                    if os.path.isdir(os.path.join(here, d)) and d[:2].isdigit())
    for leaf in leaves:
        d = os.path.join(here, leaf)
        imgs = [x for x in os.listdir(d) if x.lower().endswith(('.png','.jpg','.jpeg','.webp'))]
        if not imgs:
            continue
        src = os.path.join(d, imgs[0])
        img = Image.open(src).convert('RGB')
        # 与直贴版同口径：>2048 等比缩
        if max(img.size) > 2048:
            r = 2048.0 / max(img.size)
            img = img.resize((int(img.width*r), int(img.height*r)), Image.LANCZOS)
        f = leaf + '.png'
        out = add_plate(img, logo)
        dst = os.path.join(outdir, os.path.splitext(f)[0] + '.png')
        out.save(dst, 'PNG', optimize=True)
        kb = os.path.getsize(dst) / 1024.0
        print('OK %-48s %dx%d %.0fKB' % (f[:48], out.width, out.height, kb))
    print('完成 → %s/' % OUT)
    return 0


if __name__ == '__main__':
    sys.exit(main())
