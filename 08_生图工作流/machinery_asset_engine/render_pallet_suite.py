# -*- coding: utf-8 -*-
"""
Pallet Full Suite Renderer (ATS-1008):
Generates all 5 standardized images for Alibaba.com (1000x1000 px, 1:1, RGB 255 pure white):
1. ATS-1008_01_Hero.jpg: Pure White Hero
2. ATS-1008_02_Dimension.jpg: Precision Dimension & Safety Directive
3. ATS-1008_03_Structure_Bottom.jpg: Bottom View (9 Hollow Nestable Legs)
4. ATS-1008_04_Entry_Feature.jpg: 4-Way Entry & Grid Ventilation Focus
5. ATS-1008_05_SpecTable.jpg: Verified Specifications & Handling Summary

Zero Token / Zero Cost / Local Python PIL Execution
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

def draw_standard_header(draw, category_tag, title_text, subtitle_text):
    # Top banner background
    draw.rectangle([(0, 0), (1000, 115)], fill=(248, 250, 252, 255))
    draw.line([(0, 115), (1000, 115)], fill=(226, 232, 240, 255), width=2)
    
    font_cat = get_font(14, bold=True)
    font_title = get_font(24, bold=True)
    font_sub = get_font(14, bold=False)
    
    draw.text((50, 20), category_tag.upper(), fill=(100, 116, 139, 255), font=font_cat)
    draw.text((50, 46), title_text, fill=(15, 23, 42, 255), font=font_title)
    draw.text((50, 82), subtitle_text, fill=(71, 85, 105, 255), font=font_sub)

def draw_standard_footer(draw, text="*Verified against ATS master engineering drawing. Dimensions in millimeters (mm)."):
    font_foot = get_font(12, bold=False)
    draw.text((50, 965), text, fill=(148, 163, 184, 255), font=font_foot)

def render_slot3_bottom_view(raw_img_path, output_path):
    """
    Renders 03_Structure_Bottom:
    Focuses on 9 independent hollow legs, drainage holes, and rib structure.
    """
    img = Image.open(raw_img_path).convert("RGBA")
    
    # 03 is 1500x996 with white background.
    # We clean the white background to pure RGB(255,255,255)
    # Crop to pallet body
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    
    draw_standard_header(
        draw,
        "ATS INDUSTRIAL LOGISTICS | STRUCTURAL DESIGN",
        "Bottom Structure: 9 Hollow Runners & Reinforced Ribs",
        "Model: ATS-1008  |  Drainage Holes  |  Single-Deck Nestable Base"
    )
    
    # Resize pallet from 1500x996 to fit width ~880px
    scale = 880 / img.width
    target_w = int(img.width * scale)
    target_h = int(img.height * scale)
    resized_img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    # Center vertically in upper-middle area (y: 140 to 760)
    offset_x = (1000 - target_w) // 2
    offset_y = 150 + (600 - target_h) // 2
    
    canvas.paste(resized_img, (offset_x, offset_y), resized_img)
    
    # Feature Cards at the bottom
    # 3 horizontal highlight cards (y: 790 to 940)
    card_w = 280
    gap = 25
    start_x = 50
    
    features = [
        ("9 HOLLOW LEGS", "Nestable hollow feet enable compact stacking, saving ocean freight and storage space.", (37, 99, 235)),
        ("REINFORCED RIBS", "Dense cross-ribbing beneath grid deck enhances overall surface rigidity and load stability.", (15, 23, 42)),
        ("DRAINAGE & CLEANING", "Through-hole feet facilitate liquid drainage and thorough washing for hygiene standards.", (13, 148, 136))
    ]
    
    font_ch = get_font(14, bold=True)
    font_cb = get_font(12, bold=False)
    
    for i, (title, desc, color) in enumerate(features):
        cx = start_x + i * (card_w + gap)
        draw.rectangle([(cx, 790), (cx + card_w, 940)], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=1)
        # Accent bar
        draw.rectangle([(cx, 790), (cx + card_w, 794)], fill=color)
        draw.text((cx + 16, 808), title, fill=color, font=font_ch)
        
        # Word wrap description
        words = desc.split()
        lines = []
        cur_line = []
        for word in words:
            cur_line.append(word)
            if draw.textlength(" ".join(cur_line), font=font_cb) > (card_w - 32):
                cur_line.pop()
                lines.append(" ".join(cur_line))
                cur_line = [word]
        if cur_line:
            lines.append(" ".join(cur_line))
            
        ly = 836
        for line in lines:
            draw.text((cx + 16, ly), line, fill=(71, 85, 105, 255), font=font_cb)
            ly += 18
            
    draw_standard_footer(draw, "*Industrial injection molded structure. All hollow feet feature rounded corner chamfers.")
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.convert("RGB").save(output_path, quality=95, optimize=True)
    print(f"[OK] Slot 3 (Structure Bottom) rendered: {output_path}")

def render_slot4_entry_features(hero_cutout_path, output_path):
    """
    Renders 04_Entry_Feature:
    Demonstrates 4-Way Entry compatibility and Vented Deck functionality.
    """
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    
    draw_standard_header(
        draw,
        "ATS INDUSTRIAL LOGISTICS | LOGISTICS COMPATIBILITY",
        "4-Way Universal Entry & Vented Grid Surface",
        "Model: ATS-1008  |  Forklifts & Hand Pallet Jacks  |  Moisture Resistant"
    )
    
    # Load the pure hero cutout
    hero = Image.open(hero_cutout_path).convert("RGBA")
    
    # Scale to ~760px
    scale = 760 / hero.width
    target_w = int(hero.width * scale)
    target_h = int(hero.height * scale)
    resized_hero = hero.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    offset_x = (1000 - target_w) // 2
    offset_y = 170
    
    canvas.paste(resized_hero, (offset_x, offset_y), resized_hero)
    
    # Callout Indicators on the image
    # Indicator 1: 4-Way Entry arrow banners
    # Indicator 2: Vented deck
    
    # Bottom Comparison / Application Cards (y: 770 to 940)
    card_w = 435
    start_y = 770
    
    # Left Card: Handling Equipment Compatibility
    draw.rectangle([(50, start_y), (50 + card_w, start_y + 175)], fill=(241, 245, 249, 255), outline=(203, 213, 225, 255), width=1)
    draw.rectangle([(50, start_y), (50 + card_w, start_y + 4)], fill=(37, 99, 235))
    
    font_h = get_font(15, bold=True)
    font_b = get_font(13, bold=False)
    
    draw.text((70, start_y + 16), "FORKLIFT & PALLET JACK COMPATIBILITY", fill=(30, 41, 59, 255), font=font_h)
    draw.text((70, start_y + 46), "• 4-Way Forklift Entry (Mechanical & Electric)", fill=(51, 65, 85, 255), font=font_b)
    draw.text((70, start_y + 74), "• 4-Way Manual Pallet Jack Compatible (No Bottom Skids)", fill=(51, 65, 85, 255), font=font_b)
    draw.text((70, start_y + 102), "• Smooth Beveled Tapered Entry Chamfers on all feet", fill=(51, 65, 85, 255), font=font_b)
    draw.text((70, start_y + 130), "• Smooth transition reduces pallet edge chipping & wear", fill=(71, 85, 105, 255), font=font_b)
    
    # Right Card: Grid Deck Advantages
    draw.rectangle([(515, start_y), (515 + card_w, start_y + 175)], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=1)
    draw.rectangle([(515, start_y), (515 + card_w, start_y + 4)], fill=(16, 185, 129))
    
    draw.text((535, start_y + 16), "VENTED MESH DECK BENEFITS", fill=(6, 95, 70, 255), font=font_h)
    draw.text((535, start_y + 46), "• Open Diamond Vented Deck: Air Circulation & Ventilation", fill=(51, 65, 85, 255), font=font_b)
    draw.text((535, start_y + 74), "• Anti-Moisture & Water Drainage: Ideal for cold chain/food", fill=(51, 65, 85, 255), font=font_b)
    draw.text((535, start_y + 102), "• Lightweight Handling: Reduces operator fatigue in warehouse", fill=(51, 65, 85, 255), font=font_b)
    draw.text((535, start_y + 130), "• Recyclable Eco-Friendly Polyethylene/Polypropylene", fill=(71, 85, 105, 255), font=font_b)
    
    draw_standard_footer(draw, "*No bottom runners design allows manual pallet truck wheels to roll freely in all 4 directions.")
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.convert("RGB").save(output_path, quality=95, optimize=True)
    print(f"[OK] Slot 4 (Entry Feature) rendered: {output_path}")

def render_slot5_spec_table(output_path):
    """
    Renders 05_SpecTable:
    Comprehensive Verified Technical Data Table & Warehouse Safety Directives.
    """
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    
    draw_standard_header(
        draw,
        "ATS INDUSTRIAL LOGISTICS | TECHNICAL SPECIFICATION SHEET",
        "Product Specifications & Operational Parameters",
        "Model: ATS-1008  |  ISO Standard Medium Handling Pallet  |  Export Grade"
    )
    
    # Table Structure (y: 145 to 730)
    table_x = 50
    table_y = 145
    table_w = 900
    row_h = 48
    
    specs = [
        ("Product Model", "ATS-1008 (Commercial Standard 1008)", "Verified"),
        ("Dimensions (L x W x H)", "1000 x 800 x 140 mm", "Verified"),
        ("1000 mm Side Openings", "190 mm (Leg) + 235 mm (Entry) + 150 mm (Center) + 235 mm + 190 mm", "Verified"),
        ("800 mm Side Openings", "125 mm (Leg) + 220 mm (Entry) + 110 mm (Center) + 220 mm + 125 mm", "Verified"),
        ("Deck Structure", "Single-Deck, Open Diamond Grid Deck (Vented)", "Verified"),
        ("Runner Configuration", "9 Independent Hollow Feet (Nestable Design)", "Verified"),
        ("Entry Type", "4-Way Entry (Compatible with Forklifts & Manual Pallet Jacks)", "Verified"),
        ("Standard Color", "Industrial Blue (Custom colors available on OEM volume)", "Verified"),
        ("Racking Load Rating", "0 kg / Not Applicable (Floor / Stacking Use Only)", "Strict Binding"),
        ("Handling Environment", "Warehouse floor staging, truck loading, export shipping", "Recommended"),
        ("Primary Material", "High-Density Polyethylene (HDPE) / Polypropylene (PP)", "Industrial Grade"),
        ("Stacking / Nesting", "Nestable hollow feet for maximum space-saving volume", "Verified")
    ]
    
    font_th = get_font(13, bold=True)
    font_tb_label = get_font(13, bold=True)
    font_tb_val = get_font(13, bold=False)
    font_tag = get_font(11, bold=True)
    
    # Header Row
    draw.rectangle([(table_x, table_y), (table_x + table_w, table_y + 40)], fill=(241, 245, 249, 255))
    draw.line([(table_x, table_y + 40), (table_x + table_w, table_y + 40)], fill=(203, 213, 225, 255), width=2)
    
    draw.text((table_x + 20, table_y + 12), "PARAMETER", fill=(71, 85, 105, 255), font=font_th)
    draw.text((table_x + 280, table_y + 12), "SPECIFICATION VALUE", fill=(71, 85, 105, 255), font=font_th)
    draw.text((table_x + 780, table_y + 12), "STATUS", fill=(71, 85, 105, 255), font=font_th)
    
    cur_y = table_y + 40
    for idx, (param, val, status) in enumerate(specs):
        bg = (255, 255, 255, 255) if idx % 2 == 0 else (248, 250, 252, 255)
        draw.rectangle([(table_x, cur_y), (table_x + table_w, cur_y + row_h)], fill=bg)
        draw.line([(table_x, cur_y + row_h), (table_x + table_w, cur_y + row_h)], fill=(241, 245, 249, 255), width=1)
        
        draw.text((table_x + 20, cur_y + 15), param, fill=(30, 41, 59, 255), font=font_tb_label)
        draw.text((table_x + 280, cur_y + 15), val, fill=(51, 65, 85, 255), font=font_tb_val)
        
        # Status pill
        tag_color = (220, 38, 38) if "Strict" in status else (16, 185, 129)
        draw.rectangle([(table_x + 775, cur_y + 12), (table_x + 880, cur_y + 36)], fill=(255, 255, 255, 255), outline=tag_color, width=1)
        draw.text((table_x + 785, cur_y + 17), status.upper(), fill=tag_color, font=font_tag)
        
        cur_y += row_h
        
    draw.rectangle([(table_x, table_y), (table_x + table_w, cur_y)], outline=(203, 213, 225, 255), width=1)
    
    # Safety Banner at bottom (y: 780 to 940)
    draw.rectangle([(50, 755), (950, 940)], fill=(254, 242, 242, 255), outline=(254, 202, 202, 255), width=1)
    draw.rectangle([(50, 755), (950, 760)], fill=(220, 38, 38))
    
    font_alert_h = get_font(15, bold=True)
    font_alert_b = get_font(13, bold=False)
    
    draw.text((75, 775), "CRITICAL SAFETY & EXCLUSION DIRECTIVE (NO RACKING)", fill=(185, 28, 28, 255), font=font_alert_h)
    draw.text((75, 805), "1. Nine-leg (9-runner) plastic pallets have no bottom connecting perimeter boards.", fill=(153, 27, 27, 255), font=font_alert_b)
    draw.text((75, 832), "2. NEVER place this pallet on open unsupported beam racks. Direct beam racking may cause deflection or collapse.", fill=(153, 27, 27, 255), font=font_alert_b)
    draw.text((75, 859), "3. Intended strictly for warehouse ground staging, floor turnover, nestable return logistics, and container shipping.", fill=(153, 27, 27, 255), font=font_alert_b)
    draw.text((75, 886), "4. If racking storage is mandatory, solid shelf decking panels or wire mesh decks must be pre-installed on rack beams.", fill=(153, 27, 27, 255), font=font_alert_b)
    draw.text((75, 913), "5. For custom load ratings (Static/Dynamic lab certification), contact ATS technical sales prior to contract sign-off.", fill=(71, 85, 105, 255), font=font_alert_b)
    
    draw_standard_footer(draw, "*ATS Import & Export Trading Co., Ltd. Technical Specification Guarantee. Unit: mm.")
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.convert("RGB").save(output_path, quality=95, optimize=True)
    print(f"[OK] Slot 5 (Spec Table) rendered: {output_path}")

if __name__ == "__main__":
    base_dir = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
    raw_bottom = base_dir / "05_归档" / "批次_20261102_顶层收敛" / "发品专案_1008塑料托盘" / "01_原始图片素材" / "03_同款底面仰视实拍_白底九脚中空.jpg"
    hero_cutout = base_dir / "08_生图工作流" / "output_showcase" / "ATS-1008" / "ATS-1008_01_Hero.jpg"
    
    out_s3 = base_dir / "08_生图工作流" / "output_showcase" / "ATS-1008" / "ATS-1008_03_Structure_Bottom.jpg"
    out_s4 = base_dir / "08_生图工作流" / "output_showcase" / "ATS-1008" / "ATS-1008_04_Entry_Feature.jpg"
    out_s5 = base_dir / "08_生图工作流" / "output_showcase" / "ATS-1008" / "ATS-1008_05_SpecTable.jpg"
    
    render_slot3_bottom_view(str(raw_bottom), str(out_s3))
    render_slot4_entry_features(str(hero_cutout), str(out_s4))
    render_slot5_spec_table(str(out_s5))
