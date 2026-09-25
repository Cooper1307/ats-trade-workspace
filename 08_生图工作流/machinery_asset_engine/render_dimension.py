# -*- coding: utf-8 -*-
"""Source-gated dimension infographic renderer."""

from PIL import Image, ImageDraw
from asset_pipeline import paste_grounded
from config import CANVAS_SIZE, COLORS, SAFE_MARGIN, get_font
from utils import draw_dimension_line, draw_footer, draw_header, fit_text


def _verified_rows(product_data):
    labels = {
        "capacity": "Rated load",
        "max_lift_height": "Max lift height",
        "min_height": "Min height",
        "platform_size": "Platform size",
        "wheel_diameter": "Wheel diameter",
        "net_weight": "Net weight",
    }
    rows = []
    sources = product_data.get("sources", {})
    for field, label in labels.items():
        if product_data.get(field) and sources.get(field):
            rows.append((label, str(product_data[field])))
    return rows


def render_dimension_image(product_asset, product_data, output_path):
    canvas = Image.new("RGBA", CANVAS_SIZE, COLORS["paper"])
    draw_header(canvas, product_data.get("model", "SKU"), product_data.get("short_name", "Machinery Product"), "Verified dimensions")
    draw = ImageDraw.Draw(canvas)

    box = (74, 150, 650, 770)
    px, py, pw, ph = paste_grounded(canvas, product_asset, box, shadow_opacity=30)

    sources = product_data.get("sources", {})
    if product_data.get("max_lift_height") and sources.get("max_lift_height"):
        draw_dimension_line(
            draw,
            (px + pw + 34, py + 8),
            (px + pw + 34, py + ph - 10),
            f"{product_data['max_lift_height']} mm",
            "Max lift height",
            orientation="vertical",
        )
    if product_data.get("platform_length") and sources.get("platform_length"):
        draw_dimension_line(
            draw,
            (px + 10, py + ph + 38),
            (px + pw - 10, py + ph + 38),
            f"{product_data['platform_length']} mm",
            "Platform length",
            orientation="horizontal",
        )

    rows = _verified_rows(product_data)
    card = (680, 154, 944, 154 + max(168, 78 + len(rows) * 62))
    draw.rounded_rectangle(card, radius=16, fill=COLORS["white"], outline=COLORS["line"], width=1)
    draw.text((704, 180), "VERIFIED DATA", fill=COLORS["orange"], font=get_font(13, bold=True, condensed=True))
    draw.text((704, 209), "Only sourced values are shown", fill=COLORS["muted"], font=get_font(12))
    draw.line([(704, 238), (920, 238)], fill=COLORS["line"], width=1)

    y = 260
    if rows:
        for label, value in rows:
            draw.text((704, y), label.upper(), fill=COLORS["muted"], font=get_font(11, condensed=True))
            value_font = fit_text(draw, value, 212, 18, min_size=13, bold=True, mono=True)
            draw.text((704, y + 19), value, fill=COLORS["ink"], font=value_font)
            y += 62
    else:
        draw.text((704, 270), "Dimensions pending", fill=COLORS["ink"], font=get_font(18, bold=True))
        draw.text((704, 301), "Add sourced values to enable arrows", fill=COLORS["muted"], font=get_font(12))

    draw.text((SAFE_MARGIN, 846), "DATA STATUS", fill=COLORS["blue"], font=get_font(12, bold=True, condensed=True))
    note_font = get_font(16)
    status_text = f"{len(rows)} sourced dimension field{'s' if len(rows) != 1 else ''} available"
    draw.text((SAFE_MARGIN, 872), status_text, fill=COLORS["ink_soft"], font=note_font)
    draw_footer(canvas, product_data.get("footer_items", []))
    canvas.convert("RGB").save(output_path, quality=94, optimize=True)
    return output_path
