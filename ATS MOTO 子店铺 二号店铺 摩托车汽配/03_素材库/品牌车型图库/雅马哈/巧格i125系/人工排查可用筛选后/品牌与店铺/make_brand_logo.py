# -*- coding: utf-8 -*-
"""品牌与店铺 · 左上 logo 版 + 格式统一（2026-12-07）

4 张店铺/车型图统一处理：
  39 白车街拍 1080x1441 → 左上盖 logo（左上是天空/楼，无标）
  40 哑光黑 225x225    → 左上盖 logo（16% 宽≈36px，档案完整性）
  41 展厅 webp        → 先转 PNG（阿里不收 webp）再盖 logo
  42 门店 AI 图 6.2MB  → 等比缩到长边 2048 + 压缩 ≤5MB → 左上盖 logo
输出 带logo/ 变体目录；原图与 描述.txt 不动。
"""
from PIL import Image
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

LOGO_PATH = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    '..', '..', '..', '..', '..', '..', '公司logo', 'ATS_MOTO_logo_transparent.png'))
LOGO_W = 0.16
INSET_R = 0.025
OUT = '带logo'


def load_logo():
    im = Image.open(LOGO_PATH).convert('RGBA')
    return im.crop(im.getchannel('A').getbbox())


def stamp(img, logo):
    W, H = img.size
    tw = int(W * LOGO_W)
    th = max(1, int(logo.height * tw / logo.width))
    ins = max(8, int(min(W, H) * INSET_R))
    rgba = img.convert('RGBA')
    rgba.alpha_composite(logo.resize((tw, th), Image.LANCZOS), (ins, ins))
    return rgba.convert('RGB')


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    logo = load_logo()
    outdir = os.path.join(here, OUT)
    os.makedirs(outdir, exist_ok=True)

    leaves = sorted(d for d in os.listdir(here)
                    if os.path.isdir(os.path.join(here, d)) and d[:2].isdigit())
    for leaf in leaves:
        d = os.path.join(here, leaf)
        files = [f for f in os.listdir(d)
                 if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
        if not files:
            print('SKIP 无图', leaf)
            continue
        src = os.path.join(d, files[0])
        img = Image.open(src)
        fmt_note = ''
        if src.lower().endswith('.webp'):
            fmt_note = ' webp→PNG'
        img = img.convert('RGB')
        # 42: 太大 → 等比缩到长边 2048
        if max(img.size) > 2048:
            r = 2048.0 / max(img.size)
            img = img.resize((int(img.width * r), int(img.height * r)), Image.LANCZOS)
            fmt_note += ' 缩到长边2048'
        out = stamp(img, logo)
        # 体积守门：>5MB 逐步降画质重存（PNG 用 quantize 兜底）
        dst = os.path.join(outdir, leaf + '.png')
        out.save(dst, 'PNG', optimize=True)
        n = 0
        while os.path.getsize(dst) > 5 * 1024 * 1024 and n < 4:
            q = 90 - n * 10
            tmp = dst.replace('.png', '_q.jpg')
            out.save(tmp, 'JPEG', quality=q, optimize=True)
            os.replace(tmp, dst.replace('.png', '.jpg'))
            if os.path.getsize(dst.replace('.png', '.jpg')) <= 5 * 1024 * 1024:
                os.remove(dst)
                dst = dst.replace('.png', '.jpg')
                break
            else:
                os.remove(dst.replace('.png', '.jpg'))
                out = out.quantize(256).convert('RGB')
                out.save(dst, 'PNG', optimize=True)
            n += 1
        kb = os.path.getsize(dst) / 1024.0
        print('OK %-46s %dx%d %.0fKB %s%s' % (leaf[:46], img.width, img.height, kb, fmt_note, ' [JPG]' if dst.endswith('.jpg') else ''))
    print('完成 → %s/' % OUT)
    return 0


if __name__ == '__main__':
    sys.exit(main())
