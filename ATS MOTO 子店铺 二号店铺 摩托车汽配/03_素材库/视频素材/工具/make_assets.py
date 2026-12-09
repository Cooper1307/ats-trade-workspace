# -*- coding: utf-8 -*-
"""
视频商品片素材生成器：logo角标 / 标题条 / 字幕条
- 尺寸按 1080x1920 成片设计；字幕自动量宽，超 960px 抛错（不静默裁字）。
- 产物落 assets/，供 build_*.py 调用。幂等可复跑。
用法：python make_assets.py
"""
import os
import os.path as p
from PIL import Image, ImageDraw, ImageFont, ImageFilter  # noqa 占位行，下行覆盖

BASE = p.dirname(p.abspath(__file__))
ASSETS = p.join(BASE, "assets")
LOGO_SRC = r"d:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\公司logo\ATS_MOTO_logo_transparent.png"
FONT_BD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_RG = r"C:\Windows\Fonts\arial.ttf"
MAX_TEXT_W = 960
os.makedirs(ASSETS, exist_ok=True)


def make_logo(out="logo_normal.png", tw=260):
    """品牌原色角标，限宽 tw，带柔和投影（浅底/深底都清晰）。"""
    logo = Image.open(LOGO_SRC).convert("RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    logo = logo.resize((tw, int(logo.size[1] * tw / logo.size[0])), Image.LANCZOS)
    logo.putalpha(logo.getchannel("A").point(lambda v: int(v * 0.92)))
    lw, lh = logo.size
    pad = 26
    canvas = Image.new("RGBA", (lw + pad * 2, lh + pad * 2), (0, 0, 0, 0))
    sh = Image.new("L", canvas.size, 0)
    sh.paste(logo.getchannel("A"), (pad + 5, pad + 6))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow.putalpha(sh.point(lambda v: int(v * 0.65)))
    canvas = Image.alpha_composite(canvas, shadow)
    canvas.alpha_composite(logo, (pad, pad))
    canvas.save(p.join(ASSETS, out))
    print("logo:", out, canvas.size)


def make_banner(lines, out, bg_alpha=235, big=52, small=40):
    """圆角深色底条 + 居中行 [(text, 'big'|'small')]；文字超宽抛 ValueError。"""
    fb = ImageFont.truetype(FONT_BD, big)
    fs = ImageFont.truetype(FONT_RG, small)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    sizes, height = [], 72
    for text, kind in lines:
        f = fb if kind == "big" else fs
        b = probe.textbbox((0, 0), text, font=f)
        tw, th = b[2] - b[0], b[3] - b[1]
        if tw > MAX_TEXT_W:
            raise ValueError("文字超宽 %d>%d：%r —— 请拆行" % (tw, MAX_TEXT_W, text))
        sizes.append((text, f, tw, th))
        height += th + 30
    img = Image.new("RGBA", (1080, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([40, 20, 1040, height - 20], radius=26, fill=(10, 12, 18, bg_alpha))
    y = 52
    for text, f, tw, th in sizes:
        b = d.textbbox((0, 0), text, font=f)
        d.text(((1080 - tw) // 2 - b[0], y - b[1]), text, font=f, fill=(255, 255, 255, 255))
        y += th + 30
    img.save(p.join(ASSETS, out))
    print("banner:", out, img.size)


if __name__ == "__main__":
    make_logo()
    make_banner([("C7HSA SPARK PLUG", "big")], "title_ngk.png", bg_alpha=150, big=88)
    make_banner([
        ("Demo models in video:", "big"),
        ("Honda Wave / XRM / TMX125", "big"),
        ("Not sure? Match the code on your old plug", "small"),
        ("(e.g. C7HSA) before ordering", "small"),
    ], "caption_ngk.png")
    make_banner([
        ("Starter Motor", "big"),
        ("For Yamaha Mio i125 series [verify fitment]", "small"),
        ("Fast cranking, stable performance", "small"),
        ("Contact us for fitment list", "small"),
    ], "caption_mio.png")
    make_banner([
        ("Spark Plug for Scooters", "big"),
        ("& Cub Bikes", "big"),
        ("Match the code on your old plug before ordering", "small"),
        ("Contact us for the fitment list", "small"),
    ], "caption_fb.png")
    print("all assets ->", ASSETS)
