# -*- coding: utf-8 -*-
"""Reusable drawing primitives with overflow-safe text layout."""

import math
from PIL import Image, ImageDraw
from config import COLORS, SAFE_MARGIN, get_font


def text_width(draw, text, font):
    box = draw.textbbox((0, 0), str(text), font=font)
    return box[2] - box[0]


def fit_text(draw, text, max_width, start_size, min_size=11, bold=False, condensed=False, mono=False):
    value = str(text)
    for size in range(start_size, min_size - 1, -1):
        font = get_font(size, bold=bold, condensed=condensed, mono=mono)
        if text_width(draw, value, font) <= max_width:
            return font
    return get_font(min_size, bold=bold, condensed=condensed, mono=mono)


def wrap_text(draw, text, font, max_width, max_lines=2):
    words = str(text).split()
    if not words:
        return []
    lines = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if text_width(draw, candidate, font) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
            if len(lines) == max_lines - 1:
                break
    remaining_index = sum(len(line.split()) for line in lines)
    remaining = words[remaining_index:]
    current = " ".join(remaining) if remaining else current
    while text_width(draw, current, font) > max_width and len(current) > 4:
        current = current[:-2].rstrip() + "..."
    lines.append(current)
    return lines[:max_lines]


def draw_rule(draw, xy, width, color=None):
    x, y = xy
    draw.line([(x, y), (x + width, y)], fill=color or COLORS["line"], width=1)


def draw_header(image, model_code, product_name, section_label):
    """Slim editorial header that leaves the product area visually dominant."""
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, 1000, 90], fill=COLORS["white"])
    draw.line([(0, 89), (1000, 89)], fill=COLORS["line"], width=1)

    section_font = fit_text(draw, section_label.upper(), 180, 14, bold=True, condensed=True)
    draw.text((SAFE_MARGIN, 29), section_label.upper(), fill=COLORS["orange"], font=section_font)
    draw.line([(SAFE_MARGIN, 56), (SAFE_MARGIN + 142, 56)], fill=COLORS["orange"], width=3)

    model_font = get_font(28, bold=True, condensed=True)
    model_x = 232
    draw.text((model_x, 22), model_code, fill=COLORS["blue"], font=model_font)

    name_x = model_x + text_width(draw, model_code, model_font) + 24
    name_font = fit_text(draw, product_name, 1000 - SAFE_MARGIN - name_x, 19, min_size=14)
    draw.text((name_x, 29), product_name, fill=COLORS["ink"], font=name_font)


def draw_footer(image, items):
    """Footer is data-driven; omit it entirely when no verified items exist."""
    verified = [str(item) for item in items if item]
    if not verified:
        return
    draw = ImageDraw.Draw(image)
    x0, y0, x1, y1 = SAFE_MARGIN, 930, 1000 - SAFE_MARGIN, 966
    draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=COLORS["dark"])
    segment_width = (x1 - x0) / len(verified)
    for index, item in enumerate(verified):
        left = int(x0 + segment_width * index)
        right = int(x0 + segment_width * (index + 1))
        font = fit_text(draw, item, right - left - 24, 13, min_size=10, bold=index == 0, condensed=True)
        width = text_width(draw, item, font)
        draw.text((left + (right - left - width) // 2, y0 + 11), item, fill=COLORS["white"] if index else COLORS["orange_soft"], font=font)
        if index:
            draw.line([(left, y0 + 9), (left, y1 - 9)], fill="#475569", width=1)


def draw_arrow_head(draw, tip, angle, length=11, width=6, fill=None):
    fill = fill or COLORS["dimension"]
    x, y = tip
    p1 = (x - length * math.cos(angle) + width * math.sin(angle), y - length * math.sin(angle) - width * math.cos(angle))
    p2 = (x - length * math.cos(angle) - width * math.sin(angle), y - length * math.sin(angle) + width * math.cos(angle))
    draw.polygon([tip, p1, p2], fill=fill)


def draw_dimension_line(draw, p1, p2, value, label, orientation="vertical", text_side="right"):
    color = COLORS["dimension"]
    draw.line([p1, p2], fill=color, width=2)
    if orientation == "vertical":
        draw_arrow_head(draw, p1, math.pi / 2, fill=color)
        draw_arrow_head(draw, p2, -math.pi / 2, fill=color)
        draw.line([(p1[0] - 9, p1[1]), (p1[0] + 9, p1[1])], fill=color, width=2)
        draw.line([(p2[0] - 9, p2[1]), (p2[0] + 9, p2[1])], fill=color, width=2)
        cx, cy = p1[0], (p1[1] + p2[1]) // 2
        value_font = get_font(20, bold=True, mono=True)
        label_font = get_font(11, condensed=True)
        box_width = max(text_width(draw, value, value_font), text_width(draw, label.upper(), label_font)) + 24
        box_height = 52
        x = cx + 14 if text_side == "right" else cx - box_width - 14
        y = cy - box_height // 2
    else:
        draw_arrow_head(draw, p1, 0, fill=color)
        draw_arrow_head(draw, p2, math.pi, fill=color)
        draw.line([(p1[0], p1[1] - 9), (p1[0], p1[1] + 9)], fill=color, width=2)
        draw.line([(p2[0], p2[1] - 9), (p2[0], p2[1] + 9)], fill=color, width=2)
        cx, cy = (p1[0] + p2[0]) // 2, p1[1]
        value_font = get_font(20, bold=True, mono=True)
        label_font = get_font(11, condensed=True)
        box_width = max(text_width(draw, value, value_font), text_width(draw, label.upper(), label_font)) + 24
        box_height = 52
        x = cx - box_width // 2
        y = cy + 12

    draw.rounded_rectangle([x, y, x + box_width, y + box_height], radius=7, fill=COLORS["white"], outline=COLORS["line"], width=1)
    draw.text((x + 12, y + 7), value, fill=COLORS["ink"], font=value_font)
    draw.text((x + 12, y + 32), label.upper(), fill=COLORS["muted"], font=label_font)


def draw_callout(image, anchor, card_box, number, title, description):
    draw = ImageDraw.Draw(image, "RGBA")
    cx, cy, cw, ch = card_box
    card_mid = (cx if anchor[0] < cx else cx + cw, cy + ch // 2)
    elbow = ((anchor[0] + card_mid[0]) // 2, card_mid[1])
    line_color = COLORS["blue"]
    draw.line([anchor, elbow, card_mid], fill=line_color, width=2)
    ax, ay = anchor
    draw.ellipse([ax - 5, ay - 5, ax + 5, ay + 5], fill=line_color, outline=COLORS["white"], width=2)

    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=10, fill=(255, 255, 255, 244), outline=COLORS["line"], width=1)
    image.alpha_composite(overlay)

    draw = ImageDraw.Draw(image)
    draw.ellipse([cx + 14, cy + 14, cx + 38, cy + 38], fill=COLORS["orange"])
    num_font = get_font(14, bold=True, condensed=True)
    draw.text((cx + 21, cy + 18), str(number), fill=COLORS["white"], font=num_font)
    title_font = fit_text(draw, title, cw - 62, 16, min_size=13, bold=True, condensed=True)
    draw.text((cx + 48, cy + 13), title, fill=COLORS["ink"], font=title_font)
    desc_font = fit_text(draw, description, cw - 28, 12, min_size=10)
    lines = wrap_text(draw, description, desc_font, cw - 28, max_lines=2)
    for idx, line in enumerate(lines):
        draw.text((cx + 14, cy + 43 + idx * 15), line, fill=COLORS["muted"], font=desc_font)
