# -*- coding: utf-8 -*-
"""
Production Pipeline for ATS-1008 Plastic Pallet
Generates Two High-Quality Suites (Each 6 Images, 1000x1000 JPG):
Suite 1: Main Images / Listing Set (01_Hero_Main_Set) - Clean, Commercial, Low Text
Suite 2: Detail Page / PDP Set (02_Detail_PDP_Set) - Structured, High Information, Multi-level Copy

Rules:
- 1000x1000 px, 1:1 Aspect Ratio, JPG Q=95
- Company Name: "ATS International Trading" (No Co, Ltd)
- Model: ATS-1008
- Dimensions: 1000 x 800 x 140 mm
- Racking Load: N/A (Floor Use Only)
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
SOURCE_DIR = BASE_DIR / "01_原始素材" / "产品发布素材" / "2026年9月25日" / "托盘" / "1008 九脚网格托盘" / "202609260102"
RAW_IMG_DIR = BASE_DIR / "1008塑料托盘上架素材与方案" / "01_原始图片素材"
OUTPUT_DIR = SOURCE_DIR / "finished_assets"

OUT_MAIN = OUTPUT_DIR / "01_Hero_Main_Set"
OUT_PDP = OUTPUT_DIR / "02_Detail_PDP_Set"
OUT_MAIN.mkdir(parents=True, exist_ok=True)
OUT_PDP.mkdir(parents=True, exist_ok=True)

# Assets
RAW_CUTOUT = SOURCE_DIR / "ats-grid-plastic-pallet-1008-cutout-raw-01.png"
RAW_MODEL_IMG = RAW_IMG_DIR / "05_纯净基准尺寸模型底图_无中文字符.jpg"
RAW_BOTTOM_IMG = RAW_IMG_DIR / "03_同款底面仰视实拍_白底九脚中空.jpg"
RAW_FACTORY_IMG = RAW_IMG_DIR / "04_同款室外水泥地俯视实拍_现货样图.jpg"

BG_WAREHOUSE = BASE_DIR / "media-output" / "img-muh97vk3-6e290f02.png"
BG_DOCK = BASE_DIR / "media-output" / "img-muh98swp-bdbbc571.png"

def get_font(size, bold=False):
    font_names = ["arialbd.ttf" if bold else "arial.ttf", "segoeui.ttf", "msyh.ttc"]
    for name in font_names:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()

def draw_header_banner(canvas, category, title, sub):
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([(40, 35), (960, 125)], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=1)
    draw.rectangle([(40, 35), (48, 125)], fill=(2, 132, 199, 255))
    
    font_cat = get_font(14, bold=True)
    font_title = get_font(24, bold=True)
    font_sub = get_font(13, bold=False)
    
    draw.text((65, 45), f"ATS International Trading | {category}".upper(), fill=(2, 132, 199, 255), font=font_cat)
    draw.text((65, 68), title, fill=(15, 23, 42, 255), font=font_title)
    draw.text((65, 100), sub, fill=(100, 116, 139, 255), font=font_sub)

# ==============================================================================
# SUITE 1: MAIN IMAGES / LISTING SET (6 IMAGES)
# Minimal text, high visual commercial fidelity, 1000x1000
# ==============================================================================

def make_main_01_hero():
    """Main 01: 100% Pure White Compliant Hero (L0 only)"""
    pallet = Image.open(RAW_CUTOUT).convert("RGBA")
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    
    target_w = 840
    scale = target_w / pallet.width
    target_h = int(pallet.height * scale)
    pallet_res = pallet.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    # Contact shadow
    shadow = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    cx, cy = 500, (1000 - target_h) // 2 + target_h - 10
    s_draw.ellipse([cx - 380, cy - 25, cx + 380, cy + 25], fill=(15, 23, 42, 35))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(shadow)
    
    offset_x = (1000 - target_w) // 2
    offset_y = (1000 - target_h) // 2
    canvas.paste(pallet_res, (offset_x, offset_y), pallet_res)
    
    out_path = OUT_MAIN / "ats-grid-plastic-pallet-1008-main-01-hero.jpg"
    canvas.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] Main 01 Hero: {out_path.name}")

def make_main_02_dimension():
    """Main 02: Essential Dimensions (Clean, only key measurements)"""
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    model_img = Image.open(RAW_MODEL_IMG).convert("RGBA")
    
    # Scale model
    target_w = 860
    scale = target_w / model_img.width
    target_h = int(model_img.height * scale)
    res_model = model_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    canvas.paste(res_model, ((1000 - target_w) // 2, 140), res_model)
    
    draw = ImageDraw.Draw(canvas)
    # Header minimal
    font_brand = get_font(15, bold=True)
    font_title = get_font(26, bold=True)
    draw.text((50, 40), "ATS International Trading", fill=(2, 132, 199, 255), font=font_brand)
    draw.text((50, 68), "1000 x 800 x 140 mm Engineering Specifications", fill=(15, 23, 42, 255), font=font_title)
    
    # Bottom minimal clean badge
    draw.rectangle([(50, 850), (470, 935)], fill=(241, 245, 249, 255), outline=(203, 213, 225, 255), width=1)
    draw.rectangle([(510, 850), (950, 935)], fill=(254, 242, 242, 255), outline=(254, 202, 202, 255), width=1)
    
    f_h = get_font(15, bold=True)
    f_p = get_font(13, bold=False)
    draw.text((70, 865), "STANDARD DIMENSIONS", fill=(30, 41, 59, 255), font=f_h)
    draw.text((70, 895), "1000 mm (L) x 800 mm (W) x 140 mm (H)", fill=(51, 65, 85, 255), font=f_p)
    
    draw.text((530, 865), "SAFETY DIRECTIVE", fill=(185, 28, 28, 255), font=f_h)
    draw.text((530, 895), "Racking Load: N/A (Floor Use & Ground Stacking Only)", fill=(153, 27, 27, 255), font=f_p)
    
    out_path = OUT_MAIN / "ats-grid-plastic-pallet-1008-main-02-dimension.jpg"
    canvas.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] Main 02 Dimension: {out_path.name}")

def make_main_03_scene():
    """Main 03: Photorealistic Warehouse Scene Composite (Product placed in AI Warehouse)"""
    bg = Image.open(BG_WAREHOUSE).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    pallet = Image.open(RAW_CUTOUT).convert("RGBA")
    
    # Place pallet on ground in lower half
    target_w = 680
    scale = target_w / pallet.width
    target_h = int(pallet.height * scale)
    pallet_res = pallet.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    offset_x = (1000 - target_w) // 2
    offset_y = 520
    
    # Contact shadow on floor
    shadow = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    cx, cy = offset_x + target_w // 2, offset_y + target_h - 15
    s_draw.ellipse([cx - 320, cy - 25, cx + 320, cy + 25], fill=(10, 15, 25, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(20))
    bg.alpha_composite(shadow)
    
    bg.paste(pallet_res, (offset_x, offset_y), pallet_res)
    
    # Clean top tag
    draw = ImageDraw.Draw(bg)
    draw.rectangle([(40, 40), (460, 105)], fill=(15, 23, 42, 200))
    f_b = get_font(13, bold=True)
    f_t = get_font(18, bold=True)
    draw.text((60, 50), "ATS International Trading", fill=(56, 189, 248, 255), font=f_b)
    draw.text((60, 72), "Modern Warehouse & Logistics Storage", fill=(255, 255, 255, 255), font=f_t)
    
    out_path = OUT_MAIN / "ats-grid-plastic-pallet-1008-main-03-scene.jpg"
    bg.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] Main 03 Scene: {out_path.name}")

def make_main_04_dock():
    """Main 04: Loading Dock Scene (Forklift environment)"""
    bg = Image.open(BG_DOCK).convert("RGBA").resize((1000, 1000), Image.Resampling.LANCZOS)
    pallet = Image.open(RAW_CUTOUT).convert("RGBA")
    
    target_w = 660
    scale = target_w / pallet.width
    target_h = int(pallet.height * scale)
    pallet_res = pallet.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    offset_x = (1000 - target_w) // 2
    offset_y = 540
    
    shadow = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    cx, cy = offset_x + target_w // 2, offset_y + target_h - 15
    s_draw.ellipse([cx - 310, cy - 22, cx + 310, cy + 22], fill=(10, 15, 25, 95))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    bg.alpha_composite(shadow)
    
    bg.paste(pallet_res, (offset_x, offset_y), pallet_res)
    
    # Tag
    draw = ImageDraw.Draw(bg)
    draw.rectangle([(40, 40), (480, 105)], fill=(15, 23, 42, 200))
    f_b = get_font(13, bold=True)
    f_t = get_font(18, bold=True)
    draw.text((60, 50), "ATS International Trading", fill=(56, 189, 248, 255), font=f_b)
    draw.text((60, 72), "4-Way Forklift Entry & Fast Transit", fill=(255, 255, 255, 255), font=f_t)
    
    out_path = OUT_MAIN / "ats-grid-plastic-pallet-1008-main-04-dock.jpg"
    bg.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] Main 04 Dock: {out_path.name}")

def make_main_05_factory():
    """Main 05: Real Sample Physical Verification (Direct Shot)"""
    im = Image.open(RAW_FACTORY_IMG).convert("RGB")
    # Crop center 2250x2250 to make it 1:1
    w, h = im.size
    left = (w - h) // 2
    im_square = im.crop((left, 0, left + h, h)).resize((1000, 1000), Image.Resampling.LANCZOS)
    
    draw = ImageDraw.Draw(im_square)
    # Minimal corner badges
    draw.rectangle([(40, 40), (380, 100)], fill=(15, 23, 42, 210))
    draw.rectangle([(680, 40), (960, 100)], fill=(255, 255, 255, 230))
    
    f_badge_h = get_font(14, bold=True)
    f_badge_sub = get_font(12, bold=False)
    draw.text((60, 52), "FACTORY DIRECT SHOT", fill=(56, 189, 248, 255), font=f_badge_h)
    draw.text((60, 74), "100% Genuine Production Sample", fill=(226, 232, 240, 255), font=f_badge_sub)
    
    draw.text((700, 52), "ATS-1008 PALLET", fill=(15, 23, 42, 255), font=f_badge_h)
    draw.text((700, 74), "ATS International Trading", fill=(2, 132, 199, 255), font=f_badge_sub)
    
    out_path = OUT_MAIN / "ats-grid-plastic-pallet-1008-main-05-factory-shot.jpg"
    im_square.save(out_path, quality=95, optimize=True)
    print(f"[OK] Main 05 Factory Shot: {out_path.name}")

def make_main_06_nestable():
    """Main 06: Nestable Stacking Capability (Space-Saving)"""
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    pallet = Image.open(RAW_CUTOUT).convert("RGBA")
    
    target_w = 660
    scale = target_w / pallet.width
    target_h = int(pallet.height * scale)
    p_res = pallet.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    # 4 Stacked layers
    base_x = (1000 - target_w) // 2
    base_y = 520
    step = 42
    
    # Ground shadow under stack
    shadow = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    cx, cy = 500, base_y + target_h - 10
    s_draw.ellipse([cx - 340, cy - 25, cx + 340, cy + 25], fill=(15, 23, 42, 40))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(shadow)
    
    for i in range(4):
        y_pos = base_y - (3 - i) * step
        canvas.paste(p_res, (base_x, y_pos), p_res)
        
    draw = ImageDraw.Draw(canvas)
    draw_header_banner(canvas, "LOGISTICS ADVANTAGE", "Space-Saving Nestable Stacking", "Hollow 9-leg design allows nested return freight efficiency")
    
    # Minimal callout card
    draw.rectangle([(300, 860), (700, 935)], fill=(240, 249, 255, 255), outline=(186, 230, 253, 255), width=1)
    f_c1 = get_font(16, bold=True)
    f_c2 = get_font(13, bold=False)
    draw.text((330, 875), "HIGH-DENSITY NESTABLE RETURN", fill=(2, 132, 199, 255), font=f_c1)
    draw.text((330, 905), "Reduces empty pallet return shipping volume", fill=(71, 85, 105, 255), font=f_c2)
    
    out_path = OUT_MAIN / "ats-grid-plastic-pallet-1008-main-06-nestable-stack.jpg"
    canvas.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] Main 06 Nestable: {out_path.name}")

# ==============================================================================
# SUITE 2: DETAIL PAGE / PDP SET (6 IMAGES)
# Rich text, structured parameter cards, compliance & operations
# ==============================================================================

def make_pdp_01_hero_banner():
    """PDP 01: Top Banner & Model Introduction"""
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    pallet = Image.open(RAW_CUTOUT).convert("RGBA")
    
    target_w = 780
    scale = target_w / pallet.width
    target_h = int(pallet.height * scale)
    pallet_res = pallet.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    # Shadow
    shadow = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    cx, cy = 500, 260 + target_h - 15
    s_draw.ellipse([cx - 360, cy - 25, cx + 360, cy + 25], fill=(15, 23, 42, 35))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(shadow)
    
    canvas.paste(pallet_res, ((1000 - target_w) // 2, 240), pallet_res)
    
    draw_header_banner(canvas, "PRODUCT OVERVIEW", "1000 x 800 mm Single-Deck 9-Leg Grid Pallet", "Model: ATS-1008 | Material: HDPE/PP | Structure: Injection Molded")
    
    # Bottom 3 Feature Cards
    draw = ImageDraw.Draw(canvas)
    cards = [
        ("Nestable Space-Saving", "Hollow legs nest cleanly to minimize storage & return freight."),
        ("4-Way Forklift Entry", "Seamless entry for manual pallet jacks & mechanical forklifts."),
        ("Vented Grid Deck", "Moisture-proof, hygienic airflow, lightweight yet robust.")
    ]
    for i, (title, desc) in enumerate(cards):
        x = 40 + i * 315
        draw.rectangle([(x, 780), (x + 295, 930)], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=1)
        draw.rectangle([(x, 780), (x + 295, 784)], fill=(2, 132, 199, 255))
        draw.text((x + 15, 800), title, fill=(15, 23, 42, 255), font=get_font(15, bold=True))
        # Word wrap desc
        words = desc.split()
        l1 = " ".join(words[:4])
        l2 = " ".join(words[4:9])
        l3 = " ".join(words[9:])
        draw.text((x + 15, 830), l1, fill=(71, 85, 105, 255), font=get_font(13))
        draw.text((x + 15, 852), l2, fill=(71, 85, 105, 255), font=get_font(13))
        draw.text((x + 15, 874), l3, fill=(71, 85, 105, 255), font=get_font(13))
        
    out_path = OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-01-hero-intro.jpg"
    canvas.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] PDP 01: {out_path.name}")

def make_pdp_02_dimension_specs():
    """PDP 02: Full Technical Dimension Sheet with Chain Analysis"""
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    model_img = Image.open(RAW_MODEL_IMG).convert("RGBA")
    
    target_w = 840
    scale = target_w / model_img.width
    target_h = int(model_img.height * scale)
    res_model = model_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    canvas.paste(res_model, ((1000 - target_w) // 2, 150), res_model)
    
    draw_header_banner(canvas, "ENGINEERING DRAWINGS", "Precision Dimensional Analysis & Tolerance", "Verified against physical mold geometry. Unit: mm")
    
    draw = ImageDraw.Draw(canvas)
    # Bottom Detailed Spec Cards
    draw.rectangle([(40, 760), (480, 940)], fill=(241, 245, 249, 255), outline=(203, 213, 225, 255), width=1)
    draw.rectangle([(500, 760), (960, 940)], fill=(254, 242, 242, 255), outline=(254, 202, 202, 255), width=1)
    
    f_h = get_font(15, bold=True)
    f_p = get_font(13, bold=False)
    
    draw.text((60, 775), "DIMENSIONAL CHAIN BREAKDOWN", fill=(30, 41, 59, 255), font=f_h)
    draw.text((60, 805), "• Outer Size: 1000 mm (L) x 800 mm (W) x 140 mm (H)", fill=(51, 65, 85, 255), font=f_p)
    draw.text((60, 835), "• Long Edge (1000mm): 190 + 235 + 150 + 235 + 190 mm", fill=(51, 65, 85, 255), font=f_p)
    draw.text((60, 865), "• Short Edge (800mm): 125 + 220 + 110 + 220 + 125 mm", fill=(51, 65, 85, 255), font=f_p)
    draw.text((60, 895), "• Height: 140 mm | Closed dimensional chain verified", fill=(51, 65, 85, 255), font=f_p)
    
    draw.text((520, 775), "STRICT SAFETY & COMPLIANCE MANDATE", fill=(185, 28, 28, 255), font=f_h)
    draw.text((520, 805), "• Racking Load: N/A (0 kg) - Designed for floor use only", fill=(153, 27, 27, 255), font=f_p)
    draw.text((520, 835), "• Direct placement on unsupported beam racking is strictly prohibited", fill=(153, 27, 27, 255), font=f_p)
    draw.text((520, 865), "• 4-Way fork entry fully compatible with hand pallet jacks", fill=(71, 85, 105, 255), font=f_p)
    draw.text((520, 895), "• Standardized for international cross-border container packing", fill=(71, 85, 105, 255), font=f_p)
    
    out_path = OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-02-dimension-specs.jpg"
    canvas.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] PDP 02: {out_path.name}")

def make_pdp_03_structure():
    """PDP 03: Bottom 9-Leg Structure & Drainage Grid"""
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    draw_header_banner(canvas, "STRUCTURAL DESIGN", "9 Independent Hollow Legs & Reinforcement Ribs", "Engineered for optimal load distribution and hygienic drainage")
    
    # Inset bottom view image
    bottom_img = Image.open(RAW_BOTTOM_IMG).convert("RGBA")
    target_w = 880
    scale = target_w / bottom_img.width
    target_h = int(bottom_img.height * scale)
    res_b = bottom_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    canvas.paste(res_b, ((1000 - target_w) // 2, 160), res_b)
    
    draw = ImageDraw.Draw(canvas)
    # Bottom 3 structural points
    points = [
        ("9 Hollow Foot Pillars", "Designed for seamless nesting; hollow structure reduces weight without sacrificing rigidity."),
        ("Reinforced Rib Grid", "High-density ribbed lattice prevents deck sagging and distributes cargo load evenly."),
        ("Hygienic Flow-Through", "Perforated design prevents liquid accumulation, ideal for cold chain and food logistics.")
    ]
    for i, (title, desc) in enumerate(points):
        x = 40 + i * 315
        draw.rectangle([(x, 770), (x + 295, 940)], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=1)
        draw.rectangle([(x, 770), (x + 295, 774)], fill=(2, 132, 199, 255))
        draw.text((x + 15, 790), title, fill=(15, 23, 42, 255), font=get_font(15, bold=True))
        words = desc.split()
        l1 = " ".join(words[:4])
        l2 = " ".join(words[4:9])
        l3 = " ".join(words[9:])
        draw.text((x + 15, 820), l1, fill=(71, 85, 105, 255), font=get_font(13))
        draw.text((x + 15, 845), l2, fill=(71, 85, 105, 255), font=get_font(13))
        draw.text((x + 15, 870), l3, fill=(71, 85, 105, 255), font=get_font(13))
        
    out_path = OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-03-structure-ribs.jpg"
    canvas.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] PDP 03: {out_path.name}")

def make_pdp_04_handling():
    """PDP 04: Handling Equipment Compatibility & 4-Way Entry"""
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    draw_header_banner(canvas, "EQUIPMENT COMPATIBILITY", "Universal 4-Way Entry for Logistics Handling", "Zero bottom runner obstruction guarantees 100% pallet jack usability")
    
    # Inset product
    pallet = Image.open(RAW_CUTOUT).convert("RGBA")
    target_w = 680
    scale = target_w / pallet.width
    target_h = int(pallet.height * scale)
    p_res = pallet.resize((target_w, target_h), Image.Resampling.LANCZOS)
    canvas.paste(p_res, ((1000 - target_w) // 2, 170), p_res)
    
    draw = ImageDraw.Draw(canvas)
    # 4-way entry badges over image
    draw.rectangle([(390, 480), (610, 525)], fill=(15, 23, 42, 220))
    draw.text((410, 495), "↔ 4-WAY FORK ENTRY ↕", fill=(56, 189, 248, 255), font=get_font(14, bold=True))
    
    # Compatibility Table / Cards
    draw.rectangle([(40, 580), (960, 940)], fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=1)
    draw.text((65, 605), "EQUIPMENT COMPATIBILITY & APPLICABILITY MATRIX", fill=(15, 23, 42, 255), font=get_font(16, bold=True))
    
    items = [
        ("Manual Pallet Jacks (Hand Trucks)", "100% 4-Way Entry: Bottomless runner-free structure allows fork wheels to roll freely on floor without jamming."),
        ("Mechanical & Electric Forklifts", "Standard fork opening: 235mm (long side) / 220mm (short side) accommodates standard industrial forks."),
        ("Temperature Range (-20°C to +60°C)", "Weatherproof polymer construction remains durable in cold storage, reefers, and ambient warehouse environments."),
        ("ISPM-15 Fumigation Exempt", "100% synthetic plastic construction eliminates timber pest risks; bypasses quarantine inspection at international customs.")
    ]
    
    for i, (title, desc) in enumerate(items):
        y = 650 + i * 70
        draw.ellipse([(65, y + 2), (85, y + 22)], fill=(220, 252, 231, 255), outline=(134, 239, 172, 255), width=1)
        draw.text((71, y + 4), "✓", fill=(21, 128, 61, 255), font=get_font(13, bold=True))
        draw.text((100, y), title, fill=(15, 23, 42, 255), font=get_font(14, bold=True))
        draw.text((100, y + 22), desc, fill=(71, 85, 105, 255), font=get_font(12))
        if i < 3:
            draw.line([(65, y + 55), (935, y + 55)], fill=(226, 232, 240, 255), width=1)
            
    out_path = OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-04-handling-compatibility.jpg"
    canvas.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] PDP 04: {out_path.name}")

def make_pdp_05_nesting():
    """PDP 05: Nestable Logistics & Container Stuffing Calculation"""
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    draw_header_banner(canvas, "LOGISTICS EFFICIENCY", "Nestable Design Cuts Return Freight Volume", "High-density nesting maximizes container payload and cuts reverse shipping expenses")
    
    pallet = Image.open(RAW_CUTOUT).convert("RGBA")
    target_w = 640
    scale = target_w / pallet.width
    target_h = int(pallet.height * scale)
    p_res = pallet.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    base_x = (1000 - target_w) // 2
    base_y = 480
    step = 38
    
    # Shadow
    shadow = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    cx, cy = 500, base_y + target_h - 10
    s_draw.ellipse([cx - 330, cy - 22, cx + 330, cy + 22], fill=(15, 23, 42, 40))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(shadow)
    
    for i in range(4):
        y_pos = base_y - (3 - i) * step
        canvas.paste(p_res, (base_x, y_pos), p_res)
        
    draw = ImageDraw.Draw(canvas)
    
    # Left & Right Callout Cards
    draw.rectangle([(40, 150), (320, 260)], fill=(240, 249, 255, 255), outline=(186, 230, 253, 255), width=1)
    draw.text((60, 170), "Hollow Leg Nesting", fill=(2, 132, 199, 255), font=get_font(15, bold=True))
    draw.text((60, 198), "Legs slide cleanly into deck", fill=(71, 85, 105, 255), font=get_font(13))
    draw.text((60, 220), "cavities without jamming.", fill=(71, 85, 105, 255), font=get_font(13))
    
    draw.rectangle([(680, 150), (960, 260)], fill=(240, 249, 255, 255), outline=(186, 230, 253, 255), width=1)
    draw.text((700, 170), "Container Optimization", fill=(2, 132, 199, 255), font=get_font(15, bold=True))
    draw.text((700, 198), "Significantly higher quantity", fill=(71, 85, 105, 255), font=get_font(13))
    draw.text((700, 220), "per 20GP & 40HQ container.", fill=(71, 85, 105, 255), font=get_font(13))
    
    # Bottom Metric Banner
    draw.rectangle([(40, 840), (960, 940)], fill=(15, 23, 42, 255))
    
    draw.text((70, 865), "1000 x 800 mm", fill=(56, 189, 248, 255), font=get_font(20, bold=True))
    draw.text((70, 898), "STANDARD EURO/EXPORT SIZE", fill=(148, 163, 184, 255), font=get_font(12, bold=True))
    
    draw.line([(340, 855), (340, 925)], fill=(51, 65, 85, 255), width=1)
    
    draw.text((370, 865), "Up to 60%+ Space Saving", fill=(56, 189, 248, 255), font=get_font(20, bold=True))
    draw.text((370, 898), "EMPTY RETURN SHIPMENT VOLUME", fill=(148, 163, 184, 255), font=get_font(12, bold=True))
    
    draw.line([(680, 855), (680, 925)], fill=(51, 65, 85, 255), width=1)
    
    draw.text((710, 865), "100% Recyclable Polymer", fill=(56, 189, 248, 255), font=get_font(20, bold=True))
    draw.text((710, 898), "HIGH-IMPACT ECO-FRIENDLY HDPE", fill=(148, 163, 184, 255), font=get_font(12, bold=True))
    
    out_path = OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-05-nesting-logistics.jpg"
    canvas.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] PDP 05: {out_path.name}")

def make_pdp_06_spec_table():
    """PDP 06: Full Technical Specifications & Compliance Disclaimer Table"""
    canvas = Image.new("RGBA", (1000, 1000), (255, 255, 255, 255))
    draw_header_banner(canvas, "TECHNICAL DATA SHEET", "Standard Specifications & Operation Guidelines", "Verified manufacturing and loading thresholds for Model ATS-1008")
    
    draw = ImageDraw.Draw(canvas)
    
    # 4 Top Highlight Cards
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
        draw.rectangle([(x, 150), (x + 220, 250)], fill=fill_c, outline=border_c, width=1)
        draw.text((x + 15, 168), title, fill=(100, 116, 139, 255), font=get_font(12, bold=True))
        draw.text((x + 15, 192), val, fill=val_c, font=get_font(18, bold=True))
        draw.text((x + 15, 222), sub, fill=(100, 116, 139, 255), font=get_font(11))
        
    # Full Table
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
    
    draw.rectangle([(40, table_y), (960, table_y + len(rows) * 52)], fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=1)
    
    for i, (label, val) in enumerate(rows):
        cur_y = table_y + i * 52
        bg_row = (248, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255)
        draw.rectangle([(41, cur_y), (959, cur_y + 51)], fill=bg_row)
        draw.text((60, cur_y + 16), label, fill=(30, 41, 59, 255), font=get_font(13, bold=True))
        val_color = (185, 28, 28, 255) if "Racking" in label else (51, 65, 85, 255)
        draw.text((320, cur_y + 16), val, fill=val_color, font=get_font(13))
        draw.line([(40, cur_y + 51), (960, cur_y + 51)], fill=(226, 232, 240, 255), width=1)
        
    # Bottom Legal Warning Box
    warn_y = table_y + len(rows) * 52 + 25
    draw.rectangle([(40, warn_y), (960, warn_y + 110)], fill=(254, 242, 242, 255), outline=(254, 202, 202, 255), width=1)
    draw.rectangle([(40, warn_y), (48, warn_y + 110)], fill=(220, 38, 38, 255))
    
    draw.text((65, warn_y + 18), "IMPORTANT SAFETY & COMPLIANCE WARNING", fill=(185, 28, 28, 255), font=get_font(14, bold=True))
    draw.text((65, warn_y + 44), "1. This 9-leg pallet has no bottom connecting runners. It is strictly forbidden for unsupported high-rack beam storage.", fill=(153, 27, 27, 255), font=get_font(12))
    draw.text((65, warn_y + 66), "2. Recommended exclusively for flat ground storage, internal workshop turnover, export shipping, and nested freight returns.", fill=(153, 27, 27, 255), font=get_font(12))
    draw.text((65, warn_y + 88), "3. ATS International Trading is not liable for structural damage resulting from unauthorized high-bay beam placement.", fill=(153, 27, 27, 255), font=get_font(12))
    
    out_path = OUT_PDP / "ats-grid-plastic-pallet-1008-pdp-06-spec-table.jpg"
    canvas.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"[OK] PDP 06: {out_path.name}")

if __name__ == "__main__":
    print("Generating Suite 1: Main Images / Listing Set (6 images)...")
    make_main_01_hero()
    make_main_02_dimension()
    make_main_03_scene()
    make_main_04_dock()
    make_main_05_factory()
    make_main_06_nestable()
    
    print("\nGenerating Suite 2: Detail Page / PDP Set (6 images)...")
    make_pdp_01_hero_banner()
    make_pdp_02_dimension_specs()
    make_pdp_03_structure()
    make_pdp_04_handling()
    make_pdp_05_nesting()
    make_pdp_06_spec_table()
    
    print("\n[ALL COMPLETE] Total 12 images generated successfully.")
