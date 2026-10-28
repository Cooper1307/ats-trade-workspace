"""
悍象 PA 电动葫芦 · 批 2 详情图英文面板 · 确定性重排版
PIL-based, zero AI, no text hallucination.
Output: 01_原始素材/产品发布素材/悍象/01_主机素材/02_详情图/悍象-PA电动葫芦-详情图-英文-*.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

# ---------------- Paths ----------------
ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
HERO_PATH = os.path.join(ROOT, r"01_原始素材\产品发布素材\悍象\01_主机素材\01_主图\悍象-PA电动葫芦-主图-白底正面-ATS-01.jpg")
LOGO_PATH = os.path.join(ROOT, r"01_原始素材\公司logo图\公司logo图_透明底.png")
OUT_DIR = os.path.join(ROOT, r"01_原始素材\产品发布素材\悍象\01_主机素材\02_详情图")

# ---------------- Colors ----------------
BG          = (255, 255, 255)
HEADER_BG   = (31, 41, 55)
ACCENT      = (200, 16, 46)
TEXT        = (26, 26, 26)
SUBTEXT     = (107, 114, 128)
HERO_BG     = (245, 245, 245)
TABLE_HEAD  = (31, 41, 55)
TABLE_ALT   = (249, 250, 251)
TABLE_BORDER= (229, 231, 235)

# ---------------- Fonts ----------------
def font(size, bold=False):
    paths = [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
             r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F_TITLE   = font(32, bold=True)
F_SUB     = font(18)
F_BODY    = font(19)
F_SMALL   = font(14)
F_THEAD   = font(17, bold=True)
F_TCELL   = font(16)
F_GROUP   = font(20, bold=True)
F_LOGOTXT = font(22, bold=True)

# ---------------- Helpers ----------------
def text_w(draw, text, font_obj):
    try:
        return draw.textlength(text, font=font_obj)
    except Exception:
        try:
            l, t, r, b = draw.textbbox((0, 0), text, font=font_obj)
            return r - l
        except Exception:
            return len(text) * font_obj.size * 0.5

def wrap_lines(draw, text, font_obj, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if text_w(draw, test, font_obj) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_header(img, draw, title, w):
    # White header — standard corporate look, logo shows in original color
    draw.rectangle([0, 0, w, 100], fill=(255, 255, 255))
    draw.text((28, 32), title, font=F_TITLE, fill=HEADER_BG)
    if os.path.exists(LOGO_PATH):
        try:
            logo = Image.open(LOGO_PATH).convert("RGBA")
            lh = 56
            ratio = lh / logo.height
            logo = logo.resize((int(logo.width * ratio), lh), Image.LANCZOS)
            img.paste(logo, (w - logo.width - 24, 22), logo)
        except Exception:
            draw.text((w - 120, 36), "ATS", font=F_LOGOTXT, fill=HEADER_BG)
    else:
        draw.text((w - 120, 36), "ATS", font=F_LOGOTXT, fill=HEADER_BG)
    # Red accent line + 1px subtle gray for clean separation
    draw.rectangle([0, 100, w, 106], fill=ACCENT)
    draw.rectangle([0, 106, w, 108], fill=(229, 231, 235))

def draw_footer(img, draw, h, w):
    draw.rectangle([0, h - 50, w, h - 46], fill=ACCENT)
    draw.text((28, h - 38), "ATS International Trading  |  www.atstrading.cn", font=F_SMALL, fill=SUBTEXT)
    draw.text((w - 260, h - 38), "Made by ATS for global buyers", font=F_SMALL, fill=SUBTEXT)

def draw_hero(img, draw, y, w, max_h=400):
    if not os.path.exists(HERO_PATH):
        return y
    hero = Image.open(HERO_PATH).convert("RGB")
    avail_w = w - 80
    ratio = min(avail_w / hero.width, max_h / hero.height)
    nw, nh = int(hero.width * ratio), int(hero.height * ratio)
    hero = hero.resize((nw, nh), Image.LANCZOS)
    card_x, card_y = 40, y
    card_w, card_h = w - 80, nh + 20
    draw.rectangle([card_x, card_y, card_x + card_w, card_y + card_h], fill=HERO_BG)
    img.paste(hero, (card_x + (card_w - nw) // 2, card_y + 10))
    return y + card_h + 16

def draw_bullets(draw, x, y, w, bullets, font_obj=F_BODY, color=TEXT):
    cur_y = y
    indent = 28
    max_tw = w - x - indent - 20
    line_step = font_obj.size + 6
    for b in bullets:
        draw.text((x, cur_y), "■", font=font_obj, fill=ACCENT)
        lines = wrap_lines(draw, b, font_obj, max_tw)
        tx = x + indent
        for i, line in enumerate(lines):
            draw.text((tx, cur_y + i * line_step), line, font=font_obj, fill=color)
        cur_y += len(lines) * line_step + 8
    return cur_y + 4

def draw_table(draw, x, y, w, headers, rows, col_widths):
    rh = 44
    table_top = y
    # header row
    draw.rectangle([x, y, x + w, y + rh], fill=TABLE_HEAD)
    cx = x
    for i, hd in enumerate(headers):
        tw = text_w(draw, hd, F_THEAD)
        draw.text((cx + (col_widths[i] - tw) // 2, y + 11), hd, font=F_THEAD, fill=(255, 255, 255))
        cx += col_widths[i]
    y += rh
    # data rows
    for ri, row in enumerate(rows):
        bg = TABLE_ALT if ri % 2 == 0 else (255, 255, 255)
        draw.rectangle([x, y, x + w, y + rh], fill=bg)
        cx = x
        for i, cell in enumerate(row):
            tw = text_w(draw, str(cell), F_TCELL)
            draw.text((cx + (col_widths[i] - tw) // 2, y + 12), str(cell), font=F_TCELL, fill=TEXT)
            cx += col_widths[i]
        draw.line([(x, y + rh), (x + w, y + rh)], fill=TABLE_BORDER, width=1)
        y += rh
    draw.rectangle([x, table_top, x + w, y], outline=TABLE_BORDER, width=1)
    return y

# ---------------- Panel specs ----------------
PANELS = [
    {  # 02
        "fn": "悍象-PA电动葫芦-详情图-英文-场景-02.png",
        "w": 800,
        "title": "High-Floor Lifting Made Easy",
        "sub": "Ideal for renovation, grain handling and window installations",
        "type": "feature",
        "bullets": [
            "Move heavy items safely to upper floors and balconies",
            "Suits renovation lifting, grain stores and window installations",
            "Compact body fits narrow shafts and tight workspaces",
            "Wired pendant standard; wireless remote available as an option",
        ],
    },
    {  # 03
        "fn": "悍象-PA电动葫芦-详情图-英文-尺寸表-03.png",
        "w": 750,
        "title": "Model Dimensions",
        "sub": "Overall length x height x body width (cm)  |  Single-fall values",
        "type": "table",
        "headers": ["Model", "Length", "Height", "Body Width"],
        "rows": [
            ["PA200",  "34",   "35", "13"],
            ["PA300",  "34",   "35", "13"],
            ["PA400",  "38.5", "38", "15"],
            ["PA500",  "39",   "38", "15"],
            ["PA600",  "39",   "38", "15"],
            ["PA800",  "41",   "40", "15"],
            ["PA1000", "48",   "45", "17"],
        ],
        "col_widths": [120, 180, 180, 210],
        "note": "Body width is the host body only. Lift height (12 / 6 m) depends on single-fall / double-fall configuration. Please confirm rope length when ordering.",
    },
    {  # 04
        "fn": "悍象-PA电动葫芦-详情图-英文-定制-04.png",
        "w": 800,
        "title": "Custom Voltage and Plug Standards",
        "sub": "Full model range, configurable to your market",
        "type": "feature",
        "bullets": [
            "Available voltages: 110V / 220V / 380V / 440V",
            "CN plug (Chinese GB) for mainland China",
            "AU plug (Australian AS/NZS 3112) for Australia and New Zealand",
            "UK plug (British BS 1363) for the United Kingdom",
            "US plug (NEMA 1-15 / 5-15) for the United States and Japan",
            "EU plug (Schuko CEE 7) for continental Europe and many other markets",
        ],
    },
    {  # 09
        "fn": "悍象-PA电动葫芦-详情图-英文-搭配-09.png",
        "w": 800,
        "title": "Works With Various Lifting Setups",
        "sub": "Mount on wall brackets, single columns, outdoor cranes or gantries",
        "type": "feature",
        "bullets": [
            "Wall bracket: fixed lifting point on workshop walls",
            "Single column: free-standing post for garages and yards",
            "Outdoor crane: weather-suited setup for open sites",
            "Gantry crane: mobile frame for warehouse and field work",
            "Push or electric trolleys available for I-beam mounting",
            "Trolleys, brackets and frames are optional accessories",
        ],
    },
    {  # 12
        "fn": "悍象-PA电动葫芦-详情图-英文-选型-12.png",
        "w": 750,
        "title": "Choose the Right Model for Your Job",
        "sub": "Selection guide by use case and duty cycle",
        "type": "table",
        "headers": ["Use Case", "Models", "Typical Loads", "Duty Guidance"],
        "rows": [
            ["Home",             "PA200 / PA300",  "Hanging plants, flower pots",         "Rest 15 min after 10-20 min use"],
            ["Home Renovation",  "PA400 / PA500",  "Household goods, grain",              "Rest after 1-1.5 hrs continuous"],
            ["Factory Renovation","PA600 / PA800", "Factory fit-out, mid-duty",           "Rest after 2-2.5 hrs continuous"],
            ["Construction",     "PA1000 / PA1200","Building sites, heavier duty",        "Rest after 4 hrs continuous"],
        ],
        "col_widths": [130, 130, 190, 240],
        "note": "Duty cycles are supplier guidance based on ambient temperature and rated load. Actual safe duty depends on site conditions and load profile.",
    },
    {  # 13
        "fn": "悍象-PA电动葫芦-详情图-英文-试拉与细节-13.png",
        "w": 800,
        "title": "Every Unit Undergoes Overload Test",
        "sub": "Test bench verification before shipping",
        "type": "feature",
        "bullets": [
            "Overload pull test on a 200 kg test rig before dispatch",
            "Optional wireless remote control available for the same models",
            "Upper limit device cuts power automatically at the top position",
            "Splash-proof pendant controller for workshop environments",
            "Quality fittings and hardware across the whole hoist body",
            "CE-marked factory production; check local market requirements",
        ],
    },
    {  # 14
        "fn": "悍象-PA电动葫芦-详情图-英文-齿轮与铝壳-14.png",
        "w": 800,
        "title": "Hardened Gears, Aviation Aluminum Housing",
        "sub": "High-precision gears in a fast-cooling aluminum body",
        "type": "feature",
        "bullets": [
            "High-temperature hardened gears resist damage under heavy loads",
            "Aviation-grade aluminum alloy housing for fast heat conduction",
            "8-blade high-speed fan delivers strong cooling airflow",
            "Enlarged air outlet lowers overall operating temperature",
            "Reduces heat retention during repeated lifting cycles",
            "Designed for long duty cycles in workshop and site use",
        ],
    },
    {  # 15
        "fn": "悍象-PA电动葫芦-详情图-英文-电机优势-15.png",
        "w": 800,
        "title": "Product Advantages & Rewind Motor",
        "sub": "New-generation rewind motor: stronger power, longer life",
        "type": "dual",
        "group1": [
            "High-power motor for stronger lifting output",
            "Dual cooling prevents motor burnout under repeated use",
            "Dual speed: single fall (full height, faster) and double fall (half height, doubled capacity)",
            "Aviation aluminum housing with strong cooling fan",
            "Upper limit emergency stop for safe top position",
        ],
        "group2_header": "Rewind Motor - Key Components",
        "group2": [
            "Heat-treated forged steel gears",
            "Aviation aluminum finned housing",
            "Silicon steel precision rotor",
            "Stator winding",
            "High-strength friction plate",
            "8-blade full-size cooling fan",
        ],
    },
]

# ---------------- Render ----------------
def render_panel(spec):
    w = spec["w"]
    H = 2400  # oversized; will crop
    img = Image.new("RGB", (w, H), BG)
    draw = ImageDraw.Draw(img)

    y = 106
    draw_header(img, draw, spec["title"], w)

    if spec["type"] in ("feature", "dual"):
        y = draw_hero(img, draw, y, w, max_h=400)

    if spec.get("sub"):
        sub = spec["sub"]
        tw = text_w(draw, sub, F_SUB)
        draw.text(((w - tw) // 2, y), sub, font=F_SUB, fill=SUBTEXT)
        y += F_SUB.size + 22

    if spec["type"] == "table":
        cws = spec["col_widths"]
        tw_total = sum(cws)
        y = draw_table(draw, 30, y, tw_total, spec["headers"], spec["rows"], cws)
        y += 22
        if spec.get("note"):
            for line in wrap_lines(draw, "Note: " + spec["note"], F_SMALL, w - 60):
                draw.text((30, y), line, font=F_SMALL, fill=SUBTEXT)
                y += F_SMALL.size + 6
            y += 4
    elif spec["type"] == "feature":
        y = draw_bullets(draw, 40, y, w, spec["bullets"]) + 6
    elif spec["type"] == "dual":
        y = draw_bullets(draw, 40, y, w, spec["group1"]) + 18
        draw.text((40, y), spec["group2_header"], font=F_GROUP, fill=HEADER_BG)
        y += 30
        y = draw_bullets(draw, 40, y, w, spec["group2"]) + 6

    h_final = y + 58
    final = img.crop((0, 0, w, h_final))
    draw2 = ImageDraw.Draw(final)
    draw_footer(final, draw2, h_final, w)

    out = os.path.join(OUT_DIR, spec["fn"])
    final.save(out, "PNG", optimize=True)
    sz = os.path.getsize(out)
    return out, w, h_final, sz

if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"{'File':<55} {'Size':<12} {'Bytes':>10}")
    print("-" * 80)
    for spec in PANELS:
        out, w, h, sz = render_panel(spec)
        print(f"{os.path.basename(out):<55} {w}x{h:<6} {sz/1024:>8.1f} KB")
    print("-" * 80)
    print("Done.")
