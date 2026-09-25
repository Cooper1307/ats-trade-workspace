# -*- coding: utf-8 -*-
"""Editorial product-benefit renderer using local compositing only."""

from PIL import Image, ImageDraw, ImageFilter
from asset_pipeline import paste_grounded
from config import CANVAS_SIZE, COLORS, SAFE_MARGIN, get_font
from utils import draw_footer, draw_header, fit_text, wrap_text


def generate_industrial_backdrop():
    """Create a restrained editorial industrial backdrop without fake photo props."""
    canvas = Image.new("RGBA", CANVAS_SIZE, COLORS["paper"])
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 90, 1000, 1000], fill="#EEECE6")
    draw.rectangle([0, 90, 330, 1000], fill=COLORS["dark"])
    draw.rectangle([330, 700, 1000, 1000], fill="#DFDDD6")
    draw.line([(330, 700), (1000, 700)], fill="#C9C6BE", width=2)
    draw.line([(560, 90), (560, 700)], fill="#E1DED7", width=1)
    draw.line([(790, 90), (790, 700)], fill="#E1DED7", width=1)
    glow = Image.new("RGBA", CANVAS_SIZE, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse([425, 130, 955, 660], fill=(255, 250, 238, 135))
    canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    return canvas


def render_scene_image(product_asset, product_data, output_path):
    canvas = generate_industrial_backdrop()
    draw_header(canvas, product_data.get("model", "SKU"), product_data.get("short_name", "Machinery Product"), "Work-area use")
    draw = ImageDraw.Draw(canvas)

    claim = next((item for item in product_data.get("claims", []) if item.get("source")), None)
    if claim:
        draw.text((SAFE_MARGIN, 148), "MATERIAL HANDLING", fill=COLORS["orange_soft"], font=get_font(13, bold=True, condensed=True))
        headline_font = fit_text(draw, claim["title"], 236, 40, min_size=27, bold=True, condensed=True)
        draw.text((SAFE_MARGIN, 184), claim["title"], fill=COLORS["white"], font=headline_font)
        sub_font = get_font(15)
        for idx, line in enumerate(wrap_text(draw, claim.get("description", ""), sub_font, 230, max_lines=3)):
            draw.text((SAFE_MARGIN, 244 + idx * 23), line, fill="#CBD5E1", font=sub_font)
        draw.line([(SAFE_MARGIN, 330), (222, 330)], fill=COLORS["orange"], width=4)

    paste_grounded(canvas, product_asset, (335, 158, 925, 838), shadow_opacity=44, shadow_blur=18)

    use_cases = [item for item in product_data.get("use_cases", []) if item.get("source")]
    if use_cases:
        x, y = SAFE_MARGIN, 742
        for item in use_cases[:3]:
            label = item["label"]
            font = fit_text(draw, label, 220, 14, min_size=11, bold=True, condensed=True)
            width = max(132, min(220, int(draw.textbbox((0, 0), label, font=font)[2] + 30)))
            draw.rounded_rectangle([x, y, x + width, y + 36], radius=18, fill=(255, 255, 255, 226), outline=COLORS["line"], width=1)
            draw.text((x + 15, y + 10), label, fill=COLORS["blue"], font=font)
            x += width + 12

    draw_footer(canvas, product_data.get("footer_items", []))
    canvas.convert("RGB").save(output_path, quality=94, optimize=True)
    return output_path
