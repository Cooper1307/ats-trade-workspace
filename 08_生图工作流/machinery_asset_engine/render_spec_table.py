# -*- coding: utf-8 -*-
"""Source-gated specification card renderer with overflow-safe layout."""

from PIL import Image, ImageDraw
from asset_pipeline import paste_grounded
from config import CANVAS_SIZE, COLORS, SAFE_MARGIN, get_font
from utils import draw_footer, draw_header, fit_text


FIELD_LABELS = {
    "capacity": "Rated load",
    "max_lift_height": "Max lift height",
    "min_height": "Min height",
    "platform_size": "Platform size",
    "wheel_diameter": "Wheel diameter",
    "net_weight": "Net weight",
    "moq": "MOQ",
    "lead_time": "Lead time",
}


def _single_model_rows(product_data):
    sources = product_data.get("sources", {})
    return [(label, str(product_data[field])) for field, label in FIELD_LABELS.items() if product_data.get(field) and sources.get(field)]


def render_spec_table_image(product_asset, product_data, output_path):
    canvas = Image.new("RGBA", CANVAS_SIZE, COLORS["white"])
    draw_header(canvas, product_data.get("model", "SKU"), product_data.get("short_name", "Machinery Product"), "Product data")
    draw = ImageDraw.Draw(canvas)

    paste_grounded(canvas, product_asset, (68, 150, 385, 520), shadow_opacity=24)
    verified_count = len(_single_model_rows(product_data))
    draw.text((SAFE_MARGIN, 558), "VERIFIED SPECIFICATIONS", fill=COLORS["orange"], font=get_font(13, bold=True, condensed=True))
    draw.text((SAFE_MARGIN, 586), f"{verified_count} sourced field{'s' if verified_count != 1 else ''} shown", fill=COLORS["ink_soft"], font=get_font(15))

    comparison = [row for row in product_data.get("comparison_models", []) if row.get("source")]
    if comparison:
        headers = ["Parameter"] + [row["model"] for row in comparison[:3]]
        rows = []
        fields = product_data.get("comparison_fields", [])
        for field in fields:
            rows.append([field["label"]] + [row.get("values", {}).get(field["key"], "") for row in comparison[:3]])
    else:
        headers = ["Parameter", product_data.get("model", "Current model")]
        rows = [list(row) for row in _single_model_rows(product_data)]

    tx, ty, table_width = 420, 150, 524
    col_count = len(headers)
    first_width = 196 if col_count == 2 else 176
    remaining = table_width - first_width
    col_widths = [first_width] + [remaining // (col_count - 1)] * (col_count - 1)
    col_widths[-1] += table_width - sum(col_widths)
    header_h = 54
    row_h = 56

    draw.rounded_rectangle([tx, ty, tx + table_width, ty + header_h + max(1, len(rows)) * row_h], radius=12, fill=COLORS["paper"], outline=COLORS["line"], width=1)
    draw.rounded_rectangle([tx, ty, tx + table_width, ty + header_h], radius=12, fill=COLORS["dark"])
    draw.rectangle([tx, ty + 28, tx + table_width, ty + header_h], fill=COLORS["dark"])

    x = tx
    for index, header in enumerate(headers):
        font = fit_text(draw, header, col_widths[index] - 22, 14, min_size=10, bold=True, condensed=True)
        draw.text((x + 12, ty + 18), header, fill=COLORS["white"] if index == 0 else COLORS["orange_soft"], font=font)
        x += col_widths[index]

    if rows:
        y = ty + header_h
        for row_index, row in enumerate(rows):
            fill = COLORS["white"] if row_index % 2 else "#F3F1EC"
            draw.rectangle([tx, y, tx + table_width, y + row_h], fill=fill)
            draw.line([(tx, y + row_h), (tx + table_width, y + row_h)], fill=COLORS["line"], width=1)
            x = tx
            for col_index, value in enumerate(row):
                font = fit_text(draw, value, col_widths[col_index] - 22, 14, min_size=10, bold=col_index == 0, mono=col_index > 0)
                draw.text((x + 12, y + 19), value, fill=COLORS["ink"] if col_index == 0 else COLORS["blue"], font=font)
                x += col_widths[col_index]
            y += row_h
    else:
        draw.text((tx + 24, ty + 88), "No verified specification values", fill=COLORS["ink"], font=get_font(18, bold=True))
        draw.text((tx + 24, ty + 122), "Add values and sources in the product JSON.", fill=COLORS["muted"], font=get_font(13))

    draw_footer(canvas, product_data.get("footer_items", []))
    canvas.convert("RGB").save(output_path, quality=94, optimize=True)
    return output_path
