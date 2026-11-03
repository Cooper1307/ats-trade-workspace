# -*- coding: utf-8 -*-
"""
Pallet asset generation script (Polygonal Clean Mask):
Isolates only the blue pallet body by polygon mask of the actual 3D isometric pallet shape.
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def get_font(size, bold=False):
    font_names = ["arialbd.ttf" if bold else "arial.ttf", "segoeui.ttf", "msyh.ttc"]
    for name in font_names:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()

def render_master_hero_polygon(base_img_path, output_path):
    img = Image.open(base_img_path).convert("RGBA")
    w, h = img.size
    
    # In 05_纯净基准尺寸模型底图_无中文字符.jpg (905x513):
    # The pallet's outer vertices in the 905x513 coordinate space:
    # Top-left corner: (188, 345) -> wait, let's trace:
    # Far-left corner of deck: (100, 360)
    # Far-top-back corner of deck: (390, 185)
    # Far-right-back corner of deck: (800, 230)
    # Far-right front corner of deck: (775, 415) - wait, rightmost corner is around (800, 360)
    
    # Instead of hardcoding imperfect coordinates, let's flood-fill or use a tight polygon bounding the blue hull:
    # Let's inspect the blue pixels and use a connected component or convex hull of the pallet!
    img_rgb = img.convert("RGB")
    data = img_rgb.load()
    
    # We create a mask where pixel is clearly part of the pallet (blue)
    mask = Image.new("L", (w, h), 0)
    m_data = mask.load()
    
    for y in range(h):
        for x in range(w):
            r, g, b = data[x, y]
            # Pallet is distinctly blue (B significantly greater than R and G)
            # Lines are black/grey (R~G~B) or white (R,G,B > 240)
            if b > 70 and (b - r) > 22 and (b - g) > 15 and (r + g + b) < 680:
                m_data[x, y] = 255
                
    # Close any internal holes in the grid deck (morphological closing)
    # Dilation then erosion
    mask_closed = mask.filter(ImageFilter.MaxFilter(5))
    mask_closed = mask_closed.filter(ImageFilter.MinFilter(5))
    mask_closed = mask_closed.filter(ImageFilter.GaussianBlur(1.0))
    
    bbox = mask_closed.getbbox()
    if not bbox:
        bbox = (95, 180, 805, 460)
        
    pallet_cropped = img.crop(bbox)
    mask_cropped = mask_closed.crop(bbox)
    
    # 1000x1000 canvas
    target_w = 840
    scale = target_w / pallet_cropped.width
    target_h = int(pallet_cropped.height * scale)
    
    resized_pallet = pallet_cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    resized_mask = mask_cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    
    # Ground shadow
    shadow = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    cx = 500
    cy = (1000 - target_h) // 2 + target_h - 10
    s_draw.ellipse([cx - 380, cy - 22, cx + 380, cy + 22], fill=(15, 23, 42, 32))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(shadow)
    
    offset_x = (1000 - target_w) // 2
    offset_y = (1000 - target_h) // 2
    canvas.paste(resized_pallet, (offset_x, offset_y), resized_mask)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.convert("RGB").save(output_path, quality=95, optimize=True)
    print(f"[OK] Polygon-Cleaned Master Hero rendered: {output_path}")

if __name__ == "__main__":
    base_dir = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
    raw_img = base_dir / "05_归档" / "批次_20261102_顶层收敛" / "发品专案_1008塑料托盘" / "01_原始图片素材" / "05_纯净基准尺寸模型底图_无中文字符.jpg"
    out_hero = base_dir / "08_生图工作流" / "output_showcase" / "ATS-1008" / "ATS-1008_01_Hero.jpg"
    render_master_hero_polygon(str(raw_img), str(out_hero))
