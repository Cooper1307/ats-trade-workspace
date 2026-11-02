# -*- coding: utf-8 -*-
"""
Generate 3 high-resolution (1200x1200) B2B structured detail images for Alibaba.com:
1. Specifications Chart (参数图)
2. Engineering Details & 4-in-1 Features (细节图)
3. Packaging & Logistics Specifications (包装运输图)
"""

import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUTPUT_DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
DEST_DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月26日发品\三菱电梯梯级优化\P图后的结果"
ASSET_HERO_WHITE = os.path.join(OUTPUT_DIR, "img-mvq51t33-f15ca034.png")
ASSET_STAMP = os.path.join(OUTPUT_DIR, "img-mvq537do-1ca30982.png")
ASSET_HERO_VERT = os.path.join(OUTPUT_DIR, "img-mvq4jj9a-6babab2e.png")
ASSET_WAREHOUSE = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月26日发品\三菱电梯梯级优化\采购来源的参考产品来自龙诺机电\三菱自动扶梯铝合金梯级J619003A201(C) 1000mm三菱J型踏步梯阶-淘宝网_files\TB2RpHNefImBKNjSZFlXXc43FXa_!!3407061642.jpg"

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(DEST_DIR, exist_ok=True)

# Colors
C_DARK = (20, 28, 40)
C_PRIMARY = (0, 75, 145)
C_ACCENT_YELLOW = (245, 175, 25)
C_ACCENT_BLUE = (0, 115, 230)
C_BG_LIGHT = (248, 250, 252)
C_CARD_BG = (255, 255, 255)
C_BORDER = (226, 232, 240)
C_TEXT_MAIN = (30, 41, 59)
C_TEXT_MUTED = (100, 116, 139)
C_WHITE = (255, 255, 255)

# Fonts
FONT_DIR = r"C:\Windows\Fonts"
def get_font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

f_h1 = get_font("segoeuib.ttf", 40)
f_h2 = get_font("segoeui.ttf", 22)
f_sec = get_font("segoeuib.ttf", 24)
f_bold = get_font("segoeuib.ttf", 20)
f_body = get_font("segoeui.ttf", 19)
f_sm = get_font("segoeui.ttf", 16)
f_tag = get_font("segoeuib.ttf", 15)


def text_width(draw, text, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def fit_font(draw, text, font_name, max_size, min_size, max_width):
    for size in range(max_size, min_size - 1, -1):
        font = get_font(font_name, size)
        if text_width(draw, text, font) <= max_width:
            return font
    return get_font(font_name, min_size)


def draw_fit(draw, xy, text, font_name, max_size, min_size, max_width, fill):
    font = fit_font(draw, text, font_name, max_size, min_size, max_width)
    draw.text(xy, text, font=font, fill=fill)
    return font


def draw_wrapped(draw, xy, text, font, max_width, fill, line_spacing=4, max_lines=2):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        if text_width(draw, candidate, font) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and text_width(draw, last + "...", font) > max_width:
            last = last[:-1]
        lines[-1] = last.rstrip() + "..."
    x, y = xy
    line_height = font.getbbox("Ag")[3] - font.getbbox("Ag")[1]
    for index, line in enumerate(lines):
        draw.text((x, y + index * (line_height + line_spacing)), line, font=font, fill=fill)
    return len(lines)


# Helper: Draw header banner
def draw_header(draw, title, subtitle):
    # Top navy blue bar
    draw.rectangle([(0, 0), (1200, 110)], fill=C_DARK)
    # Accent color indicator
    draw.rectangle([(0, 0), (10, 110)], fill=C_ACCENT_YELLOW)
    # Text with measured bounds to prevent header overflow
    draw_fit(draw, (40, 22), title, "segoeuib.ttf", 40, 26, 790, C_WHITE)
    draw_fit(draw, (42, 70), subtitle, "segoeui.ttf", 22, 13, 790, (203, 213, 225))
    # Brand block is right-aligned inside the 1200 px canvas
    brand_font = fit_font(draw, "ATS INTERNATIONAL TRADING", "segoeuib.ttf", 18, 12, 280)
    brand_w = text_width(draw, "ATS INTERNATIONAL TRADING", brand_font)
    draw.text((1160 - brand_w, 40), "ATS INTERNATIONAL TRADING", font=brand_font, fill=C_ACCENT_YELLOW)
    sub_font = fit_font(draw, "COMMERCIAL ELEVATOR PARTS", "segoeui.ttf", 14, 10, 280)
    sub_w = text_width(draw, "COMMERCIAL ELEVATOR PARTS", sub_font)
    draw.text((1160 - sub_w, 65), "COMMERCIAL ELEVATOR PARTS", font=sub_font, fill=(148, 163, 184))

# Helper: Draw bottom footer
def draw_footer(draw):
    draw.rectangle([(0, 1145), (1200, 1200)], fill=(241, 245, 249))
    draw.line([(0, 1145), (1200, 1145)], fill=C_BORDER, width=2)
    footer_text = "ATS INTERNATIONAL TRADING | WUHAN, HUBEI, CHINA | TECHNICAL CROSS-CHECK PRIOR TO DISPATCH"
    draw_fit(draw, (40, 1162), footer_text, "segoeui.ttf", 16, 9, 800, C_TEXT_MUTED)
    tag = "HEAVY-DUTY REINFORCED EXPORT PACKAGING"
    tag_font = fit_font(draw, tag, "segoeuib.ttf", 15, 9, 330)
    tag_w = text_width(draw, tag, tag_font)
    draw.text((1160 - tag_w, 1162), tag, font=tag_font, fill=C_PRIMARY)

print("Starting image 1: Specifications Chart...")

# ==============================================================================
# IMAGE 1: TECHNICAL SPECIFICATIONS (参数图)
# ==============================================================================
img1 = Image.new("RGB", (1200, 1200), C_BG_LIGHT)
d1 = ImageDraw.Draw(img1)
draw_header(d1, "TECHNICAL SPECIFICATIONS", "Model: J619001A201B / J619003A201(C) · 1000mm Type Escalator Step")

# Left Column: Product Visual with Dimensions (x: 40 to 520, y: 140 to 1120)
d1.rounded_rectangle([(40, 140), (520, 1115)], radius=12, fill=C_CARD_BG, outline=C_BORDER, width=2)
d1.text((65, 165), "DIMENSIONAL PROFILE & VISUAL", font=f_sec, fill=C_DARK)
d1.line([(65, 202), (495, 202)], fill=C_BORDER, width=1)

# Paste Hero Image
if os.path.exists(ASSET_HERO_WHITE):
    hero = Image.open(ASSET_HERO_WHITE).convert("RGBA")
    # Resize to fit inside box 440 x 440
    hero.thumbnail((440, 440), Image.Resampling.LANCZOS)
    img1.paste(hero, (60, 230), hero)

# Dimensional Callout Badges on Left Column
d1.rounded_rectangle([(65, 690), (495, 765)], radius=8, fill=(239, 246, 255), outline=(191, 219, 254), width=1)
d1.text((80, 702), "NOMINAL TREAD WIDTH", font=f_tag, fill=C_PRIMARY)
d1.text((80, 725), "1000 mm (Standard Commercial Type 1000)", font=f_bold, fill=C_DARK)

d1.rounded_rectangle([(65, 780), (495, 855)], radius=8, fill=(239, 246, 255), outline=(191, 219, 254), width=1)
d1.text((80, 792), "APPLICABLE INCLINE ANGLE", font=f_tag, fill=C_PRIMARY)
d1.text((80, 815), "30° and 35° Universal Configurations", font=f_bold, fill=C_DARK)

d1.rounded_rectangle([(65, 870), (495, 945)], radius=8, fill=(254, 243, 199), outline=(253, 230, 138), width=1)
d1.text((80, 882), "CONSOLIDATED PACKAGING SPEC", font=f_tag, fill=(180, 83, 9))
d1.text((80, 905), "104 x 44 x 47 cm · 2 PCS / Wooden Crate", font=f_bold, fill=C_DARK)

d1.rounded_rectangle([(65, 960), (495, 1085)], radius=8, fill=(241, 245, 249), outline=C_BORDER, width=1)
d1.text((80, 972), "ENGINEERING VERIFICATION NOTICE", font=f_tag, fill=C_TEXT_MUTED)
notice = "Please share nameplate or side-stamp photos\nprior to order placement for drawing confirmation.\nHelps verify proper alignment and reduce installation delays."
d1.text((80, 1000), notice, font=f_sm, fill=C_TEXT_MUTED)

# Right Column: Specification Data Table (x: 545 to 1160, y: 140 to 1115)
d1.rounded_rectangle([(545, 140), (1160, 1115)], radius=12, fill=C_CARD_BG, outline=C_BORDER, width=2)
d1.text((575, 165), "ENGINEERING SPECIFICATION SHEET", font=f_sec, fill=C_DARK)
d1.line([(575, 202), (1130, 202)], fill=C_BORDER, width=1)

# Specs items
specs = [
    ("Product Name", "Escalator Step / Overhaul Replacement Module"),
    ("Compatible Brand", "Mitsubishi Escalator (J-Type & Standard Series)"),
    ("Reference Part No.", "J619001A201B / J619003A201(C)"),
    ("Nominal Step Width", "1000 mm (Tread Surface Length)"),
    ("Tread Pitch / Teeth", "Precision Longitudinal Non-Slip Grooves"),
    ("Demarcation Border", "3-Sided High-Visibility Yellow Plastic Inserts"),
    ("Guide Rollers", "Pre-Fitted Polyurethane (PU) with Bearings"),
    ("Incline Angle Fit", "30 Degree / 35 Degree Universal Compatibility"),
    ("Base Material", "High-Tensile Die-Cast Aluminum Alloy"),
    ("US HS Tariff Code", "8431.31 (Parts of Escalators & Elevators)"),
    ("Packaging Method", "Consolidated 2 Units / Export Plywood Crate"),
    ("Outer Package Size", "approx. 104 x 44 x 47 cm (Crate Dimensions)"),
    ("Package Gross Weight", "approx. 31.5 kg (including heavy-duty crate)"),
    ("Minimum Order Qty", "1 Set (2 PCS) / 2 PCS (Locked to Crate Unit)"),
    ("Factory Quality Control", "Dimensional Tolerance & Dynamic Balance Tested")
]

start_y = 215
row_h = 58
for i, (label, val) in enumerate(specs):
    y = start_y + i * row_h
    # Alternating row background
    if i % 2 == 1:
        d1.rectangle([(550, y - 4), (1155, y + row_h - 6)], fill=(248, 250, 252))
    label_font = fit_font(d1, label, "segoeuib.ttf", 20, 13, 180)
    d1.text((570, y + 6), label, font=label_font, fill=C_TEXT_MAIN)
    value_font = fit_font(d1, val, "segoeui.ttf", 17, 10, 365)
    d1.text((790, y + 7), val, font=value_font, fill=C_PRIMARY if i in [0, 2, 3, 9, 10] else C_DARK)

draw_footer(d1)
spec_img_path = os.path.join(OUTPUT_DIR, "escalator_step_specifications_1200x1200.png")
img1.save(spec_img_path, quality=95)
print("Saved:", spec_img_path)

# ==============================================================================
# IMAGE 2: 4-IN-1 ENGINEERING DETAILS & HIGHLIGHTS (细节图)
# ==============================================================================
print("Starting image 2: Detail Shot...")
img2 = Image.new("RGB", (1200, 1200), C_BG_LIGHT)
d2 = ImageDraw.Draw(img2)
draw_header(d2, "ENGINEERING CRAFTSMANSHIP & DETAILS", "Key Structural Highlights · Pre-Assembled Commercial Escalator Replacement Module")

# 4 Quadrants
# Q1: Top-Left (40, 140) to (585, 605)
# Q2: Top-Right (615, 140) to (1160, 605)
# Q3: Bottom-Left (40, 630) to (585, 1115)
# Q4: Bottom-Right (615, 630) to (1160, 1115)

def draw_card_base(draw, x1, y1, x2, y2, tag_num, title):
    draw.rounded_rectangle([(x1, y1), (x2, y2)], radius=12, fill=C_CARD_BG, outline=C_BORDER, width=2)
    # Tag
    draw.rounded_rectangle([(x1 + 20, y1 + 18), (x1 + 65, y1 + 45)], radius=6, fill=C_PRIMARY)
    draw.text((x1 + 27, y1 + 22), tag_num, font=f_tag, fill=C_WHITE)
    draw.text((x1 + 75, y1 + 22), title, font=f_sec, fill=C_DARK)
    draw.line([(x1 + 20, y1 + 55), (x2 - 20, y1 + 55)], fill=C_BORDER, width=1)

# Card 1: Precision Tread Teeth
draw_card_base(d2, 40, 140, 585, 605, "01", "Die-Cast Aluminum Non-Slip Tread")
if os.path.exists(ASSET_HERO_WHITE):
    c1_img = Image.open(ASSET_HERO_WHITE).crop((80, 20, 520, 340))
    c1_img.thumbnail((500, 240), Image.Resampling.LANCZOS)
    img2.paste(c1_img, (60, 210))
d2.text((65, 470), "Precision-machined longitudinal teeth pitch ensure anti-slip", font=f_body, fill=C_TEXT_MAIN)
d2.text((65, 500), "grip and seamless meshing with escalator comb plates.", font=f_body, fill=C_TEXT_MAIN)
d2.text((65, 545), "High-pressure die-cast alloy reduces drive motor fatigue.", font=f_sm, fill=C_PRIMARY)

# Card 2: 3-Sided Yellow Demarcation
draw_card_base(d2, 615, 140, 1160, 605, "02", "3-Sided Yellow Demarcation Inserts")
if os.path.exists(ASSET_HERO_VERT):
    c2_img = Image.open(ASSET_HERO_VERT).crop((280, 40, 780, 520))
    c2_img.thumbnail((500, 240), Image.Resampling.LANCZOS)
    img2.paste(c2_img, (635, 210))
    draw_wrapped(d2, (640, 470), "Pre-fitted high-visibility yellow plastic inserts delineate passenger safety boundaries, helping reduce footwear entrapment risk.", f_sm, 480, C_TEXT_MAIN, line_spacing=6, max_lines=3)
    draw_fit(d2, (640, 550), "Impact-resistant polymer for commercial transit use.", "segoeui.ttf", 16, 11, 480, C_PRIMARY)

# Card 3: Polyurethane Guide Rollers
draw_card_base(d2, 40, 630, 585, 1115, "03", "Pre-Installed PU Guide Rollers")
if os.path.exists(ASSET_HERO_WHITE):
    c3_img = Image.open(ASSET_HERO_WHITE).crop((20, 320, 280, 650))
    c3_img.thumbnail((500, 240), Image.Resampling.LANCZOS)
    img2.paste(c3_img, (180, 700))
    draw_wrapped(d2, (65, 960), "Industrial-grade polyurethane roller wheels with precision bearings. Designed to support smooth track glide and low operating noise.", f_sm, 480, C_TEXT_MAIN, line_spacing=6, max_lines=3)
    draw_fit(d2, (65, 1050), "Helps limit lateral friction and guide-rail wear.", "segoeui.ttf", 16, 11, 480, C_PRIMARY)

# Card 4: Authentic Stamped Steel Drawing Code
draw_card_base(d2, 615, 630, 1160, 1115, "04", "Factory Stamped Steel Code Proof")
if os.path.exists(ASSET_STAMP):
    c4_img = Image.open(ASSET_STAMP)
    c4_img.thumbnail((500, 240), Image.Resampling.LANCZOS)
    img2.paste(c4_img, (635, 700))
    draw_wrapped(d2, (640, 960), "Permanent embossed mold code 'J619003A201(C)' on structural frame. Engineered for precise dimensional matching and direct mechanical replacement compatibility with Mitsubishi escalators.", f_sm, 480, C_TEXT_MAIN, line_spacing=6, max_lines=3)

draw_footer(d2)
detail_img_path = os.path.join(OUTPUT_DIR, "escalator_step_details_1200x1200.png")
img2.save(detail_img_path, quality=95)
print("Saved:", detail_img_path)

# ==============================================================================
# IMAGE 3: PACKAGING & LOGISTICS SPECIFICATIONS (包装运输图)
# ==============================================================================
print("Starting image 3: Packaging & Shipping...")
img3 = Image.new("RGB", (1200, 1200), C_BG_LIGHT)
d3 = ImageDraw.Draw(img3)
draw_header(d3, "REINFORCED EXPORT PACKAGING & LOGISTICS", "Heavy-Duty Transport Damage Mitigation · 2-in-1 Consolidated Wooden Crate Standard")

# Top Visual Banner: Warehouse & Packaging Reality (x: 40 to 1160, y: 140 to 520)
d3.rounded_rectangle([(40, 140), (1160, 530)], radius=12, fill=C_CARD_BG, outline=C_BORDER, width=2)
if os.path.exists(ASSET_WAREHOUSE):
    w_img = Image.open(ASSET_WAREHOUSE)
    # Crop center
    w_crop = w_img.crop((0, 100, 750, 480))
    w_crop = w_crop.resize((600, 360), Image.Resampling.LANCZOS)
    img3.paste(w_crop, (50, 155))

# Top-Right Text beside warehouse photo
    draw_fit(d3, (680, 170), "PALLETIZED HEAVY-CARGO PACKAGING", "segoeuib.ttf", 24, 16, 440, C_PRIMARY)
    draw_fit(d3, (680, 215), "Why Paired Consolidated Crating?", "segoeuib.ttf", 20, 14, 440, C_DARK)
    p_desc = (
        "Single-unit packing increases chargeable volumetric weight and may cause courier surcharges.\n"
        "Our consolidated package holds two steps face-to-face in one reinforced export crate\n"
        "measuring approx. 104 x 44 x 47 cm, helping reduce vibration and edge damage risk."
    )
    draw_wrapped(d3, (680, 255), p_desc.replace("\\n", " "), f_sm, 440, C_TEXT_MAIN, line_spacing=8, max_lines=5)

# Bottom 4 Logistics Spec Cards (2x2 grid from y: 555 to 1120)
def draw_logistics_card(draw, x1, y1, x2, y2, tag, title, lines):
    draw.rounded_rectangle([(x1, y1), (x2, y2)], radius=10, fill=C_CARD_BG, outline=C_BORDER, width=2)
    # Tag
    draw.rounded_rectangle([(x1 + 18, y1 + 18), (x1 + 160, y1 + 45)], radius=6, fill=(239, 246, 255), outline=(191, 219, 254))
    draw.text((x1 + 25, y1 + 22), tag, font=f_tag, fill=C_PRIMARY)
    draw.text((x1 + 20, y1 + 60), title, font=f_bold, fill=C_DARK)
    for idx, l in enumerate(lines):
        line_font = fit_font(draw, l, "segoeui.ttf", 17, 10, (x2 - x1) - 40)
        draw.text((x1 + 20, y1 + 100 + idx * 30), l, font=line_font, fill=C_TEXT_MUTED)

# Card 1: Crating Specs
draw_logistics_card(
    d3, 40, 555, 585, 825,
    "LOGISTICS CRATE", "Consolidated Outer Dimensions",
    [
        "• Length: 104 cm | Width: 44 cm | Height: 47 cm",
        "• Packaging Unit: 2 PCS / Heavy-Duty Crate (1 Set)",
        "• Package Volume: approx. 0.215 CBM per crate",
        "• Volumetric Chargeable Weight: approx. 43.0 kg (/5000)"
    ]
)

# Card 2: Weight Specs
draw_logistics_card(
    d3, 615, 555, 1160, 825,
    "WEIGHT SPECS", "Scale-Verified Dispatch Weight",
    [
        "• Net Product Weight: approx. 15.0 kg / Piece",
        "• Gross Weight per Crate: approx. 31.5 kg (Scale verified)",
        "• Heavy-duty export plywood casing + steel strap reinforced",
        "• Fully compliant with airline air cargo pallet safety limits"
    ]
)

# Card 3: International Carriers
draw_logistics_card(
    d3, 40, 850, 585, 1115,
    "CARRIER MODES", "Global Freight & Express Options",
    [
        "• International Express: FedEx Priority, DHL Express, UPS",
        "• Commercial Air Freight: Airport-to-Airport (CA, CZ, MU, EK)",
        "• Ocean Freight: LCL Consolidated Container / FCL for bulk",
        "• Trade Terms Supported: EXW, FOB, CIF, DAP to Door"
    ]
)

# Card 4: Customs & Documentation
draw_logistics_card(
    d3, 615, 850, 1160, 1115,
    "CUSTOMS & TARIFF", "Export Documentation & HS Tariff",
    [
        "• US HS Code: 8431.31 (Parts of Escalators & Elevators)",
        "• Full neutral declaration with Commercial Invoice & Packing List",
        "• Non-fumigation plywood crate exempt from ISPM-15 quarantine",
        "• Smooth customs clearance across North America, EU & LatAm"
    ]
)

draw_footer(d3)
pkg_img_path = os.path.join(OUTPUT_DIR, "escalator_step_packaging_1200x1200.png")
img3.save(pkg_img_path, quality=95)
print("Saved:", pkg_img_path)

# Copy all 3 generated images to destination folder
import shutil
for f in ["escalator_step_specifications_1200x1200.png", "escalator_step_details_1200x1200.png", "escalator_step_packaging_1200x1200.png"]:
    src = os.path.join(OUTPUT_DIR, f)
    dst = os.path.join(DEST_DIR, f)
    shutil.copy2(src, dst)
    print("Copied to destination:", dst)

print("All 3 detail images created successfully!")
