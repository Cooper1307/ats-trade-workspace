# -*- coding: utf-8 -*-
"""
Pallet asset generation script (Enhanced Cutout):
Renders:
1. 1000x1000 Pure White Master Hero Image (Clean mask of pallet body with 0 lines)
2. 1000x1000 Vector/Precision Dimension Diagram
Cost: 0 API Token / 0 USD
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

def render_master_hero_clean(base_img_path, output_path):
    """
    Carefully isolates the blue pallet from the dimension lines in 05_纯净基准尺寸模型底图_无中文字符.jpg.
    Since the pallet is blue and the background/lines are near-white/grey/black,
    we can detect the blue pallet pixels and create a pure cutout.
    """
    img = Image.open(base_img_path).convert("RGB")
    w, h = img.size
    
    # Let's inspect RGB: Pallet is strong blue: B > R + 20 and B > G + 15
    # Or HSV / RGB thresholding:
    pallet_mask = Image.new("L", (w, h), 0)
    img_data = img.load()
    mask_data = pallet_mask.load()
    
    # The pallet body is bounded strictly inside:
    # x: 100 to 810, y: 180 to 455
    for y in range(150, 465):
        for x in range(95, 820):
            r, g, b = img_data[x, y]
            # Blue pallet detection (blue channel dominant over red and not white)
            if b > r + 15 and b > 40 and r < 210 and g < 220:
                mask_data[x, y] = 255
            elif b > 70 and r < 120 and g < 150: # shadow/darker blue areas
                mask_data[x, y] = 255

    # Slight dilation/smooth on mask
    mask_smooth = pallet_mask.filter(ImageFilter.MaxFilter(3))
    mask_smooth = mask_smooth.filter(ImageFilter.GaussianBlur(1.0))
    
    # Crop to pallet bounding box
    bbox = mask_smooth.getbbox()
    if not bbox:
        bbox = (95, 175, 815, 460)
        
    pallet_cropped = img.crop(bbox)
    mask_cropped = mask_smooth.crop(bbox)
    
    # Target size on 1000x1000 canvas (~820px wide)
    target_w = 820
    scale = target_w / pallet_cropped.width
    target_h = int(pallet_cropped.height * scale)
    
    resized_pallet = pallet_cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    resized_mask = mask_cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    # Create pure white canvas
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    
    # Ground shadow under pallet
    shadow = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    cx = 500
    cy = (1000 - target_h) // 2 + target_h - 15
    s_draw.ellipse([cx - 360, cy - 25, cx + 360, cy + 25], fill=(15, 23, 42, 35))
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    canvas.alpha_composite(shadow)
    
    # Paste pallet using mask
    offset_x = (1000 - target_w) // 2
    offset_y = (1000 - target_h) // 2
    canvas.paste(resized_pallet, (offset_x, offset_y), resized_mask)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.convert("RGB").save(output_path, quality=95, optimize=True)
    print(f"[OK] Pure White Master Hero rendered: {output_path}")

def render_master_dimension(base_img_path, output_path):
    img = Image.open(base_img_path).convert("RGBA")
    w, h = img.size
    
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    
    # Top Header Banner
    draw.rectangle([(0, 0), (1000, 115)], fill=(248, 250, 252, 255))
    draw.line([(0, 115), (1000, 115)], fill=(226, 232, 240, 255), width=2)
    
    font_brand = get_font(15, bold=True)
    font_title = get_font(25, bold=True)
    font_sub = get_font(14, bold=False)
    
    draw.text((50, 22), "ATS INDUSTRIAL LOGISTICS | VERIFIED SPECIFICATIONS", fill=(100, 116, 139, 255), font=font_brand)
    draw.text((50, 48), "1000 x 800 x 140 mm Nestable 9-Leg Grid Plastic Pallet", fill=(15, 23, 42, 255), font=font_title)
    draw.text((50, 83), "Model: ATS-1008  |  Structure: Single-Deck 9-Leg  |  Entry: 4-Way Entry", fill=(71, 85, 105, 255), font=font_sub)
    
    # Scale and center the diagram
    scale = 880 / w
    target_w = int(w * scale)
    target_h = int(h * scale)
    resized_diagram = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    offset_x = (1000 - target_w) // 2
    offset_y = 150 + (620 - target_h) // 2
    
    canvas.paste(resized_diagram, (offset_x, offset_y), resized_diagram if resized_diagram.mode == 'RGBA' else None)
    
    # Bottom Info Cards
    draw.rectangle([(50, 795), (480, 940)], fill=(241, 245, 249, 255), outline=(203, 213, 225, 255), width=1)
    draw.rectangle([(510, 795), (950, 940)], fill=(254, 242, 242, 255), outline=(254, 202, 202, 255), width=1)
    
    font_card_h = get_font(15, bold=True)
    font_card_body = get_font(13, bold=False)
    
    draw.text((70, 810), "VERIFIED DIMENSIONS (MM)", fill=(30, 41, 59, 255), font=font_card_h)
    draw.text((70, 838), "• Outer Dimensions: 1000 (L) x 800 (W) x 140 (H) mm", fill=(51, 65, 85, 255), font=font_card_body)
    draw.text((70, 864), "• 1000mm Side: 190 + 235 + 150 + 235 + 190 mm", fill=(51, 65, 85, 255), font=font_card_body)
    draw.text((70, 890), "• 800mm Side: 125 + 220 + 110 + 220 + 125 mm", fill=(51, 65, 85, 255), font=font_card_body)
    draw.text((70, 915), "• Pallet Height: 140 mm | Net Legs: 9 Independent Legs", fill=(51, 65, 85, 255), font=font_card_body)
    
    font_warn_h = get_font(15, bold=True)
    font_warn_body = get_font(13, bold=False)
    
    draw.text((530, 810), "SAFETY & COMPLIANCE DIRECTIVE", fill=(185, 28, 28, 255), font=font_warn_h)
    draw.text((530, 838), "• Racking Load: N/A (0 kg) - Floor & Nesting Use Only", fill=(153, 27, 27, 255), font=font_warn_body)
    draw.text((530, 864), "• Unsupported Beam Racking is Strictly Prohibited", fill=(153, 27, 27, 255), font=font_warn_body)
    draw.text((530, 890), "• 4-Way Entry Compatible with Pallet Jacks & Forklifts", fill=(71, 85, 105, 255), font=font_warn_body)
    draw.text((530, 915), "• Nestable Hollow Feet: Saves Shipping & Return Volume", fill=(71, 85, 105, 255), font=font_warn_body)
    
    font_foot = get_font(12, bold=False)
    draw.text((50, 960), "*All dimensions in mm. Verified against ATS master engineering drawing. Disclaimers binding for floor use.", fill=(148, 163, 184, 255), font=font_foot)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.convert("RGB").save(output_path, quality=95, optimize=True)
    print(f"[OK] Master Dimension rendered: {output_path}")

if __name__ == "__main__":
    base_dir = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
    raw_img = base_dir / "05_归档" / "批次_20261102_顶层收敛" / "发品专案_1008塑料托盘" / "01_原始图片素材" / "05_纯净基准尺寸模型底图_无中文字符.jpg"
    
    out_hero = base_dir / "08_生图工作流" / "output_showcase" / "ATS-1008" / "ATS-1008_01_Hero.jpg"
    out_dim = base_dir / "08_生图工作流" / "output_showcase" / "ATS-1008" / "ATS-1008_02_Dimension.jpg"
    
    render_master_hero_clean(str(raw_img), str(out_hero))
    render_master_dimension(str(raw_img), str(out_dim))
