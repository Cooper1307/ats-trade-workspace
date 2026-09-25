# -*- coding: utf-8 -*-
"""Deterministic product cutout, crop, placement, and shadow utilities."""

from collections import deque
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter


def _is_near_white(pixel, threshold=242, channel_spread=18):
    r, g, b, *_ = pixel
    return min(r, g, b) >= threshold and max(r, g, b) - min(r, g, b) <= channel_spread


def remove_border_connected_white(image, threshold=242, feather=1.2):
    """Remove only near-white pixels connected to the canvas border.

    This avoids deleting enclosed white labels or highlights on the product.
    """
    src = image.convert("RGBA")
    width, height = src.size
    pixels = src.load()
    visited = bytearray(width * height)
    background = Image.new("L", src.size, 0)
    bg_pixels = background.load()
    queue = deque()

    def enqueue(x, y):
        idx = y * width + x
        if visited[idx]:
            return
        visited[idx] = 1
        if _is_near_white(pixels[x, y], threshold=threshold):
            queue.append((x, y))

    for x in range(width):
        enqueue(x, 0)
        enqueue(x, height - 1)
    for y in range(height):
        enqueue(0, y)
        enqueue(width - 1, y)

    while queue:
        x, y = queue.popleft()
        bg_pixels[x, y] = 255
        if x > 0:
            enqueue(x - 1, y)
        if x + 1 < width:
            enqueue(x + 1, y)
        if y > 0:
            enqueue(x, y - 1)
        if y + 1 < height:
            enqueue(x, y + 1)

    if feather:
        background = background.filter(ImageFilter.GaussianBlur(feather))
    alpha = ImageChops.invert(background)
    alpha = ImageChops.multiply(src.getchannel("A"), alpha)
    src.putalpha(alpha)
    return src


def prepare_product_asset(source_path, cache_dir):
    """Create and cache a transparent, tightly cropped product asset."""
    source = Path(source_path)
    cache = Path(cache_dir)
    cache.mkdir(parents=True, exist_ok=True)
    output = cache / f"{source.stem}_cutout.png"

    if output.exists() and output.stat().st_mtime >= source.stat().st_mtime:
        return Image.open(output).convert("RGBA"), str(output)

    image = Image.open(source).convert("RGBA")
    cutout = remove_border_connected_white(image)
    bbox = cutout.getbbox()
    if not bbox:
        raise ValueError(f"No foreground product detected in {source}")
    cutout = cutout.crop(bbox)
    cutout.save(output, "PNG", optimize=True)
    return cutout, str(output)


def fit_rgba(image, box):
    """Resize an RGBA image to fit a box without distortion."""
    left, top, right, bottom = box
    max_width = right - left
    max_height = bottom - top
    scale = min(max_width / image.width, max_height / image.height)
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    resized = image.resize(size, Image.Resampling.LANCZOS)
    x = left + (max_width - size[0]) // 2
    y = top + (max_height - size[1]) // 2
    return resized, (x, y)


def paste_grounded(canvas, product, box, shadow_opacity=46, shadow_blur=16, shadow_offset=10):
    """Place a transparent product with a restrained floor-contact shadow."""
    product, position = fit_rgba(product, box)
    x, y = position
    alpha_bbox = product.getchannel("A").getbbox()
    if alpha_bbox:
        left, top, right, bottom = alpha_bbox
        shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(shadow)
        shadow_width = max(50, right - left - 40)
        cx = x + (left + right) // 2
        ground_y = y + bottom + shadow_offset
        draw.ellipse(
            [cx - shadow_width // 2, ground_y - 10, cx + shadow_width // 2, ground_y + 10],
            fill=(15, 23, 42, shadow_opacity),
        )
        shadow = shadow.filter(ImageFilter.GaussianBlur(shadow_blur))
        canvas.alpha_composite(shadow)
    canvas.alpha_composite(product, dest=position)
    return position[0], position[1], product.width, product.height
