# -*- coding: utf-8 -*-
"""Source-gated anatomy callout renderer."""

from PIL import Image, ImageDraw
from asset_pipeline import paste_grounded
from config import CANVAS_SIZE, COLORS, get_font
from utils import draw_callout, draw_footer, draw_header


DEFAULT_CARD_POSITIONS = [
    (48, 190, 270, 84),
    (682, 210, 270, 84),
    (48, 660, 270, 84),
    (682, 680, 270, 84),
]


def render_callout_image(product_asset, product_data, output_path):
    canvas = Image.new("RGBA", CANVAS_SIZE, COLORS["paper"])
    draw_header(canvas, product_data.get("model", "SKU"), product_data.get("short_name", "Machinery Product"), "Visible components")
    draw = ImageDraw.Draw(canvas)

    px, py, pw, ph = paste_grounded(canvas, product_asset, (190, 155, 810, 820), shadow_opacity=26)
    verified = [item for item in product_data.get("callouts", []) if item.get("source")]

    if verified:
        for index, item in enumerate(verified[:4], start=1):
            relative = item.get("anchor", [0.5, 0.5])
            anchor = (px + round(pw * relative[0]), py + round(ph * relative[1]))
            card = tuple(item.get("card_box", DEFAULT_CARD_POSITIONS[index - 1]))
            draw_callout(canvas, anchor, card, index, item["title"], item.get("description", ""))
    else:
        draw.rounded_rectangle([590, 175, 920, 266], radius=12, fill=COLORS["white"], outline=COLORS["line"], width=1)
        draw.text((616, 195), "CALLOUTS DISABLED", fill=COLORS["orange"], font=get_font(15, bold=True, condensed=True))
        draw.text((616, 226), "Add sourced component labels first", fill=COLORS["muted"], font=get_font(13))

    draw_footer(canvas, product_data.get("footer_items", []))
    canvas.convert("RGB").save(output_path, quality=94, optimize=True)
    return output_path
