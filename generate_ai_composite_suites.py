# -*- coding: utf-8 -*-
"""
Composite 6 Main Images and 6 Detail PDP Images based on newly generated AI scenes:
- Ensures high visual aesthetics & product photography fidelity
- Applies accurate typography & badges: ATS International Trading (No Co, Ltd)
- 1000x1000 px square, clean font hierarchy, zero overlapping
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
SOURCE_DIR = BASE_DIR / "01_原始素材" / "产品发布素材" / "2026年9月25日" / "托盘" / "1008 九脚网格托盘" / "202609260102"
OUTPUT_DIR = SOURCE_DIR / "finished_assets"

OUT_MAIN = OUTPUT_DIR / "01_Hero_Main_Set"
OUT_PDP = OUTPUT_DIR / "02_Detail_PDP_Set"
OUT_MAIN.mkdir(parents=True, exist_ok=True)
OUT_PDP.mkdir(parents=True, exist_ok=True)

# 6 Newly Generated AI Images:
AI_HERO = BASE_DIR / "media-output" / "img-muh9fn8w-8f3299e9.png"
AI_NESTED = BASE_DIR / "media-output" / "img-muh9gg6e-11768fb9.png"
AI_JACK = BASE_DIR / "media-output" / "img-muh9hiof-e6245e6f.png"
AI_MACRO = BASE_DIR / "media-output" / "img-muh9ie5r-8f3413bc.png"
AI_LOADED = BASE_DIR / "media-output" / "img-muh9jg30-cc4797d5.png"
AI_DOCK = BASE_DIR / "media-output" / "img-muh9kh05-bf9eed58.png"

def get_font(size, bold=False):
    font_names = ["arialbd.ttf" if bold else "arial.ttf", "segoeui.ttf", "msyh.ttc"]
    for name in font_names:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()

def draw_top_tag(canvas, title, sub="ATS International Trading"):
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([(40, 40), (480, 105)], fill=(15, 23, 42, 215))
    draw.text((60, 52), sub, fill=(56, 189, 248, 255), font=get_font(13, bold=True))
    draw.text((60, 74), title, fill=(255, 255, 255, 255), font=get_font(18, bold=True))

def draw_pdp_header(canvas, section_name, title, subtitle):
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([(40, 35), (960, 125)], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=1)
    draw.rectangle([(40, 35), (48, 125)], fill=(2, 132, 199, 255))
    draw.text((65, 45), f"ATS International Trading | {section_name}".upper(), fill=(2, 132, 199, 255), font=get_font(14, bold=True))
    draw.text((65, 68), title, fill=(15, 23, 42, 255), font=get_font(24, bold=True))
    draw.text((65, 100), subtitle, fill=(100, 116, 139, 255), font=get_font(13))

# ==============================================================================
# SUITE 1: MAIN IMAGES / LISTING SET (6 IMAGES)
# Minimal text, high visual commercial fidelity
# ==============================================================================

def make_main_suite():
    # Main 01: Pure Hero (Pure AI Studio shot, pristine)
    im1 = Image.open(AI_HERO).convert("RGB").resize((1000, 1000), Image.Resampling.LANCZOS)
    im1.save(OUT_MAIN / "ats-grid-plastic-pallet-1008-main-01-hero.jpg", quality=95, optimize=True)
    print("Main 01 saved")
    
    # Main 02: Dimension Over AI Hero
    im2 = Image.open(AI_HERO).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    draw2 = ImageDraw.Draw(im2)
    draw_top_tag(im2, "1000 x 800 x 140 mm Specifications")
    # Bottom minimal clean badge
    draw2.rectangle([(50, 860), (470, 940)], fill=(241, 245, 249, 235), outline=(203, 213, 225, 255), width=1)
    draw2.rectangle([(510, 860), (950, 940)], fill=(254, 242, 242, 235), outline=(254, 202, 202, 255), width=1)
    draw2.text((70, 875), "STANDARD DIMENSIONS", fill=(30, 41, 59, 255), font=get_font(14, bold=True))
    draw2.text((70, 902), "1000 mm (L) x 800 mm (W) x 140 mm (H)", fill=(51, 65, 85, 255), font=get_font(13))
    draw2.text((530, 875), "SAFETY DIRECTIVE", fill=(185, 28, 28, 255), font=get_font(14, bold=True))
    draw2.text((530, 902), "Racking Load: N/A (Floor Use & Ground Stacking Only)", fill=(153, 27, 27, 255), font=get_font(13))
    im2.convert("RGB").save(OUT_MAIN / "ats-grid-plastic-pallet-1008-main-02-dimension.jpg", quality=95, optimize=True)
    print("Main 02 saved")

    # Main 03: 4-Way Entry Forklift Scene
    im3 = Image.open(AI_JACK).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    draw_top_tag(im3, "4-Way Entry Universal Compatibility")
    im3.convert("RGB").save(OUT_MAIN / "ats-grid-plastic-pallet-1008-main-03-forklift-entry.jpg", quality=95, optimize=True)
    print("Main 03 saved")

    # Main 04: Space-Saving Nestable Stack
    im4 = Image.open(AI_NESTED).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    draw_top_tag(im4, "High-Density Nestable Storage")
    im4.convert("RGB").save(OUT_MAIN / "ats-grid-plastic-pallet-1008-main-04-nestable-stack.jpg", quality=95, optimize=True)
    print("Main 04 saved")

    # Main 05: Loaded Warehouse Ground Storage
    im5 = Image.open(AI_LOADED).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    draw_top_tag(im5, "Heavy-Duty Cargo Floor Storage")
    im5.convert("RGB").save(OUT_MAIN / "ats-grid-plastic-pallet-1008-main-05-cargo-storage.jpg", quality=95, optimize=True)
    print("Main 05 saved")

    # Main 06: Container Shipping Staging
    im6 = Image.open(AI_DOCK).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    draw_top_tag(im6, "Export & Container Logistics Efficiency")
    im6.convert("RGB").save(OUT_MAIN / "ats-grid-plastic-pallet-1008-main-06-export-logistics.jpg", quality=95, optimize=True)
    print("Main 06 saved")

# ==============================================================================
# SUITE 2: DETAIL PAGE / PDP SET (6 IMAGES)
# Rich text, structured cards, engineering & compliance data
# ==============================================================================

def make_pdp_suite():
    # PDP 01: Hero Intro + 3 Cards (over AI Hero background)
    im1 = Image.open(AI_HERO).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    draw_pdp_header(im1, "PRODUCT INTRODUCTION", "1000 x 800 mm Single-Deck 9-Leg Grid Pallet", "Model: ATS-1008 | Material: HDPE/PP | Structure: Injection Molded")
    draw = ImageDraw.Draw(im1)
    cards = [
        ("Nestable Space-Saving", "Hollow legs nest cleanly to minimize storage & return freight."),
        ("4-Way Forklift Entry", "Seamless entry for manual pallet jacks & mechanical forklifts."),
        ("Vented Grid Deck", "Moisture-proof, hygienic airflow, lightweight yet robust.")
    ]
    for i, (title, desc) in enumerate(cards):
        x = 40 + i * 315
        draw.rectangle([(x, 800), (x + 295, 940)], fill=(248, 250, 252, 240), outline=(226, 232, 240, 255), width=1)
        draw.rectangle([(x, 800), (x + 295, 804)], fill=(2, 132, 199, 255))
        draw.text((x + 15, 818), title, fill=(15, 23, 42, 255), font=get_font(15, bold=True))
        words = desc.split()
        draw.text((x + 15, 846), " ".join(words[:4]), fill=(71, 85, 105, 255), font=get_font(13))
        draw.text((x + 15, 870), " ".join(words[4:9]), fill=(71, 85, 105, 255), font=get_font(13))
        draw.text((x + 15, 894), " ".join(words[9:]), fill=(71, 85, 105, 255), font=get_font(13))
    im1.convert("RGB").save(OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-01-hero-intro.jpg", quality=95, optimize=True)
    print("PDP 01 saved")

    # PDP 02: Engineering Dimension & Racking Directive
    im2 = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    model_raw = Image.open(BASE_DIR / "1008塑料托盘上架素材与方案" / "01_原始图片素材" / "05_纯净基准尺寸模型底图_无中文字符.jpg").convert("RGBA")
    tw = 840
    scale = tw / model_raw.width
    th = int(model_raw.height * scale)
    im2.paste(model_raw.resize((tw, th), Image.Resampling.LANCZOS), ((1000 - tw) // 2, 150))
    draw_pdp_header(im2, "ENGINEERING DRAWINGS", "Precision Dimensional Analysis & Tolerance", "Verified against physical mold geometry. Unit: mm")
    draw2 = ImageDraw.Draw(im2)
    draw2.rectangle([(40, 760), (480, 940)], fill=(241, 245, 249, 255), outline=(203, 213, 225, 255), width=1)
    draw2.rectangle([(500, 760), (960, 940)], fill=(254, 242, 242, 255), outline=(254, 202, 202, 255), width=1)
    draw2.text((60, 775), "DIMENSIONAL CHAIN BREAKDOWN", fill=(30, 41, 59, 255), font=get_font(15, bold=True))
    draw2.text((60, 805), "• Outer Size: 1000 mm (L) x 800 mm (W) x 140 mm (H)", fill=(51, 65, 85, 255), font=get_font(13))
    draw2.text((60, 835), "• Long Edge (1000mm): 190 + 235 + 150 + 235 + 190 mm", fill=(51, 65, 85, 255), font=get_font(13))
    draw2.text((60, 865), "• Short Edge (800mm): 125 + 220 + 110 + 220 + 125 mm", fill=(51, 65, 85, 255), font=get_font(13))
    draw2.text((60, 895), "• Height: 140 mm | Closed dimensional chain verified", fill=(51, 65, 85, 255), font=get_font(13))
    draw2.text((520, 775), "STRICT SAFETY & COMPLIANCE MANDATE", fill=(185, 28, 28, 255), font=get_font(15, bold=True))
    draw2.text((520, 805), "• Racking Load: N/A (0 kg) - Designed for floor use only", fill=(153, 27, 27, 255), font=get_font(13))
    draw2.text((520, 835), "• Direct placement on unsupported beam racking is strictly prohibited", fill=(153, 27, 27, 255), font=get_font(13))
    draw2.text((520, 865), "• 4-Way fork entry fully compatible with hand pallet jacks", fill=(71, 85, 105, 255), font=get_font(13))
    draw2.text((520, 895), "• Standardized for international cross-border container packing", fill=(71, 85, 105, 255), font=get_font(13))
    im2.convert("RGB").save(OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-02-dimension-specs.jpg", quality=95, optimize=True)
    print("PDP 02 saved")

    # PDP 03: Macro Grid Details & Polymer Technology
    im3 = Image.open(AI_MACRO).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    draw_pdp_header(im3, "MATERIAL & MOLDING", "Vented Anti-Slip Diamond Grid Deck", "High-pressure injection molding for high-impact durability")
    draw3 = ImageDraw.Draw(im3)
    points = [
        ("Injection Molded Polymer", "Premium high-density HDPE/PP polymer provides structural stiffness."),
        ("Drainage & Airflow Holes", "Grid design facilitates ventilation, rapid drying and liquid runoff."),
        ("Anti-Slip Surface Texture", "Molded micro-ribs and friction pads prevent carton slipping in transit.")
    ]
    for i, (title, desc) in enumerate(points):
        x = 40 + i * 315
        draw3.rectangle([(x, 800), (x + 295, 940)], fill=(15, 23, 42, 230), outline=(56, 189, 248, 180), width=1)
        draw3.text((x + 15, 815), title, fill=(56, 189, 248, 255), font=get_font(14, bold=True))
        words = desc.split()
        draw3.text((x + 15, 842), " ".join(words[:4]), fill=(226, 232, 240, 255), font=get_font(12))
        draw3.text((x + 15, 864), " ".join(words[4:9]), fill=(226, 232, 240, 255), font=get_font(12))
        draw3.text((x + 15, 886), " ".join(words[9:]), fill=(226, 232, 240, 255), font=get_font(12))
    im3.convert("RGB").save(OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-03-grid-material.jpg", quality=95, optimize=True)
    print("PDP 03 saved")

    # PDP 04: Equipment Compatibility (Over AI Jack Image)
    im4 = Image.open(AI_JACK).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    draw_pdp_header(im4, "EQUIPMENT COMPATIBILITY", "Universal 4-Way Entry for Logistics Handling", "Zero bottom runner obstruction guarantees 100% pallet jack usability")
    draw4 = ImageDraw.Draw(im4)
    draw4.rectangle([(40, 680), (960, 940)], fill=(248, 250, 252, 245), outline=(226, 232, 240, 255), width=1)
    draw4.text((65, 700), "EQUIPMENT COMPATIBILITY & APPLICABILITY MATRIX", fill=(15, 23, 42, 255), font=get_font(15, bold=True))
    items = [
        ("Manual Pallet Jacks (Hand Trucks)", "100% 4-Way Entry: Bottomless runner-free structure allows fork wheels to roll freely on floor without jamming."),
        ("Mechanical & Electric Forklifts", "Standard fork opening: 235mm (long side) / 220mm (short side) accommodates standard industrial forks."),
        ("ISPM-15 Fumigation Exempt", "100% synthetic plastic construction eliminates timber pest risks; bypasses quarantine inspection at international customs.")
    ]
    for i, (title, desc) in enumerate(items):
        y = 735 + i * 65
        draw4.ellipse([(65, y + 2), (85, y + 22)], fill=(220, 252, 231, 255), outline=(134, 239, 172, 255), width=1)
        draw4.text((71, y + 4), "✓", fill=(21, 128, 61, 255), font=get_font(13, bold=True))
        draw4.text((100, y), title, fill=(15, 23, 42, 255), font=get_font(14, bold=True))
        draw4.text((100, y + 22), desc, fill=(71, 85, 105, 255), font=get_font(12))
        if i < 2:
            draw4.line([(65, y + 52), (935, y + 52)], fill=(226, 232, 240, 255), width=1)
    im4.convert("RGB").save(OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-04-handling-compatibility.jpg", quality=95, optimize=True)
    print("PDP 04 saved")

    # PDP 05: Nestable Logistics & Stuffing Calculation (Over AI Nested image)
    im5 = Image.open(AI_NESTED).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    draw_pdp_header(im5, "LOGISTICS EFFICIENCY", "Nestable Design Cuts Return Freight Volume", "High-density nesting maximizes container payload and cuts reverse shipping expenses")
    draw5 = ImageDraw.Draw(im5)
    draw5.rectangle([(40, 830), (960, 940)], fill=(15, 23, 42, 240))
    draw5.text((70, 855), "1000 x 800 mm", fill=(56, 189, 248, 255), font=get_font(20, bold=True))
    draw5.text((70, 890), "STANDARD EURO/EXPORT SIZE", fill=(148, 163, 184, 255), font=get_font(12, bold=True))
    draw5.line([(340, 845), (340, 925)], fill=(51, 65, 85, 255), width=1)
    draw5.text((370, 855), "Up to 60%+ Space Saving", fill=(56, 189, 248, 255), font=get_font(20, bold=True))
    draw5.text((370, 890), "EMPTY RETURN SHIPMENT VOLUME", fill=(148, 163, 184, 255), font=get_font(12, bold=True))
    draw5.line([(680, 845), (680, 925)], fill=(51, 65, 85, 255), width=1)
    draw5.text((710, 855), "100% Recyclable Polymer", fill=(56, 189, 248, 255), font=get_font(20, bold=True))
    draw5.text((710, 890), "HIGH-IMPACT ECO-FRIENDLY HDPE", fill=(148, 163, 184, 255), font=get_font(12, bold=True))
    im5.convert("RGB").save(OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-05-nesting-logistics.jpg", quality=95, optimize=True)
    print("PDP 05 saved")

    # PDP 06: Full Technical Specifications Table
    im6 = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    draw_pdp_header(im6, "TECHNICAL DATA SHEET", "Standard Specifications & Operation Guidelines", "Verified manufacturing and loading thresholds for Model ATS-1008")
    draw6 = ImageDraw.Draw(im6)
    highlights = [
        ("STATIC LOAD (REF)", "1,000 - 1,500 KG", "Evenly distributed on floor", False),
        ("DYNAMIC LOAD (REF)", "500 - 800 KG", "Active forklift transit", False),
        ("RACKING LOAD", "N/A (0 KG)", "Floor & nesting use only", True),
        ("PALLET WEIGHT (REF)", "~5.0 - 5.2 KG", "Lightweight manual handling", False)
    ]
    for i, (title, val, sub, is_warn) in enumerate(highlights):
        x = 40 + i * 235
        fill_c = (254, 242, 242, 255) if is_warn else (248, 250, 252, 255)
        border_c = (254, 202, 202, 255) if is_warn else (226, 232, 240, 255)
        val_c = (220, 38, 38, 255) if is_warn else (2, 132, 199, 255)
        draw6.rectangle([(x, 150), (x + 220, 250)], fill=fill_c, outline=border_c, width=1)
        draw6.text((x + 15, 168), title, fill=(100, 116, 139, 255), font=get_font(12, bold=True))
        draw6.text((x + 15, 192), val, fill=val_c, font=get_font(18, bold=True))
        draw6.text((x + 15, 222), sub, fill=(100, 116, 139, 255), font=get_font(11))
    
    table_y = 280
    rows = [
        ("Product Name", "1008 Single-Deck 9-Leg Grid Plastic Pallet"),
        ("Model Number", "ATS-1008 (Reflecting 1000x800mm industry standard)"),
        ("External Dimensions", "1000 mm (Length) x 800 mm (Width) x 140 mm (Height)"),
        ("Material Composition", "High-Density Polyethylene (HDPE) / Polypropylene (PP)"),
        ("Manufacturing Process", "High-Pressure One-Piece Injection Molding (Non-blow molded)"),
        ("Forklift Compatibility", "4-Way Entry: Compatible with Hand Pallet Jacks & Forklifts"),
        ("Surface Finish", "Vented Anti-Slip Diamond Grid Deck"),
        ("Nesting Capability", "Hollow 9-Leg Design, Nestable for Return Freight Savings"),
        ("Racking Load Directive", "N/A (0 kg) - Prohibited on unsupported beam racking without decking")
    ]
    draw6.rectangle([(40, table_y), (960, table_y + len(rows) * 52)], fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=1)
    for i, (label, val) in enumerate(rows):
        cur_y = table_y + i * 52
        bg_row = (248, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255)
        draw6.rectangle([(41, cur_y), (959, cur_y + 51)], fill=bg_row)
        draw6.text((60, cur_y + 16), label, fill=(30, 41, 59, 255), font=get_font(13, bold=True))
        val_color = (185, 28, 28, 255) if "Racking" in label else (51, 65, 85, 255)
        draw6.text((320, cur_y + 16), val, fill=val_color, font=get_font(13))
        draw6.line([(40, cur_y + 51), (960, cur_y + 51)], fill=(226, 232, 240, 255), width=1)
        
    warn_y = table_y + len(rows) * 52 + 25
    draw6.rectangle([(40, warn_y), (960, warn_y + 110)], fill=(254, 242, 242, 255), outline=(254, 202, 202, 255), width=1)
    draw6.rectangle([(40, warn_y), (48, warn_y + 110)], fill=(220, 38, 38, 255))
    draw6.text((65, warn_y + 18), "IMPORTANT SAFETY & COMPLIANCE WARNING", fill=(185, 28, 28, 255), font=get_font(14, bold=True))
    draw6.text((65, warn_y + 44), "1. This 9-leg pallet has no bottom connecting runners. It is strictly forbidden for unsupported high-rack beam storage.", fill=(153, 27, 27, 255), font=get_font(12))
    draw6.text((65, warn_y + 66), "2. Recommended exclusively for flat ground storage, internal workshop turnover, export shipping, and nested freight returns.", fill=(153, 27, 27, 255), font=get_font(12))
    draw6.text((65, warn_y + 88), "3. ATS International Trading is not liable for structural damage resulting from unauthorized high-bay beam placement.", fill=(153, 27, 27, 255), font=get_font(12))
    im6.convert("RGB").save(OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-06-spec-table.jpg", quality=95, optimize=True)
    print("PDP 06 saved")

if __name__ == "__main__":
    make_main_suite()
    make_pdp_suite()
    print("All 12 AI-generated composite images saved successfully!")
