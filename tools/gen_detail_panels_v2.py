# -*- coding: utf-8 -*-
"""悍象 PA 详情面板渲染 v2.1 —— 加大画布(1200) + 整图放入(不裁) + S 比例缩放。
照片面板 w=1200；表格面板 w=750。所有固定像素按 S=w/800 缩放。
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\悍象"
CROP_DIR = os.path.join(ROOT, r"04_改图产物\batch2_cropcheck")
LOGO_PATH = os.path.join(r"D:\MyData\projects\01-活跃项目\07_外贸业务", r"01_原始素材\公司logo图\公司logo图_透明底.png")
OUT_DIR = os.path.join(ROOT, r"01_主机素材\02_详情图")

BG=(255,255,255); HEADER_BG=(31,41,55); ACCENT=(200,16,46); TEXT=(26,26,26)
SUBTEXT=(107,114,128); HERO_BG=(245,245,245); TABLE_BORDER=(229,231,235)

def font(sz, bold=False):
    return ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf", max(8, int(sz)))

F = {}; S_ = 1.0
def set_scale(S):
    global S_
    S_ = S; F.clear()
    F.update(title=font(32*S, True), sub=font(18*S), body=font(19*S), small=font(14*S),
             thead=font(17*S, True), tcell=font(16*S), label=font(16*S, True), group=font(20*S, True))

def tw(draw, t, f):
    try: return draw.textlength(t, font=f)
    except Exception:
        l,_,r,_ = draw.textbbox((0,0), t, font=f); return r-l

def wrap_lines(draw, t, f, max_w):
    words = t.split(); lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if tw(draw, test, f) <= max_w: cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def draw_header(img, draw, title, w):
    h = int(100*S_)
    draw.rectangle([0, 0, w, h], fill=(255,255,255))
    draw.text((int(28*S_), int(32*S_)), title, font=F["title"], fill=HEADER_BG)
    if os.path.exists(LOGO_PATH):
        try:
            logo = Image.open(LOGO_PATH).convert("RGBA")
            lh = int(56*S_); r = lh/logo.height
            logo = logo.resize((int(logo.width*r), lh), Image.LANCZOS)
            img.paste(logo, (w - logo.width - int(24*S_), int(22*S_)), logo)
        except Exception: pass
    draw.rectangle([0, h, w, h+int(6*S_)], fill=ACCENT)
    draw.rectangle([0, h+int(6*S_), w, h+int(8*S_)], fill=(240,240,240))

def draw_footer(img, draw, h, w):
    fh = int(46*S_)
    draw.rectangle([0, h-fh, w, h-fh+int(4*S_)], fill=ACCENT)
    draw.text((int(28*S_), h-fh+int(12*S_)), "ATS International Trading  |  www.atstrading.cn", font=F["small"], fill=SUBTEXT)
    t = "Made by ATS for global buyers"; twd = tw(draw, t, F["small"])
    draw.text((w-int(28*S_)-twd, h-fh+int(12*S_)), t, font=F["small"], fill=SUBTEXT)

def _fit_paste(img, x, y, box_w, box_h, c, cover=False):
    if cover:
        r2 = max(box_w/c.width, box_h/c.height)
        nw, nh = max(1,int(c.width*r2)), max(1,int(c.height*r2))
        c = c.resize((nw, nh), Image.LANCZOS)
        left=max(0,(nw-box_w)//2); top=max(0,(nh-box_h)//2)
        img.paste(c.crop((left,top,left+box_w,top+box_h)), (x,y))
    else:
        r2 = min(box_w/c.width, box_h/c.height)
        nw, nh = max(1,int(c.width*r2)), max(1,int(c.height*r2))
        c = c.resize((nw, nh), Image.LANCZOS)
        ImageDraw.Draw(img).rectangle([x, y, x+box_w, y+box_h], fill=HERO_BG)
        img.paste(c, (x+(box_w-nw)//2, y+(box_h-nh)//2))

def place_fit(img, x, y, box_w, box_h, crop_name, cover=False):
    c = Image.open(os.path.join(CROP_DIR, crop_name)).convert("RGB")
    _fit_paste(img, x, y, box_w, box_h, c, cover)

def place_full(img, x, y, width, crop_name):
    # 按画布宽度铺满，高度按原图比例（大图、完整、不裁、不留灰）
    c = Image.open(os.path.join(CROP_DIR, crop_name)).convert("RGB")
    h = max(1, int(width * c.height / c.width))
    img.paste(c.resize((width, h), Image.LANCZOS), (x, y))
    return h

def draw_label(draw, cx, y, text):
    w_ = tw(draw, text, F["label"]); draw.text((cx - w_/2, y), text, font=F["label"], fill=HEADER_BG)

def draw_bullets(draw, x, y, w, bullets):
    cy = y; indent = int(26*S_); step = F["body"].size + int(6*S_); max_tw = w - x - indent - int(16*S_)
    for b in bullets:
        draw.text((x, cy), "\u25a0", font=F["body"], fill=ACCENT)
        lines = wrap_lines(draw, b, F["body"], max_tw)
        for i, ln in enumerate(lines):
            draw.text((x+indent, cy+i*step), ln, font=F["body"], fill=TEXT)
        cy += len(lines)*step + int(8*S_)
    return cy + int(4*S_)

def draw_table(draw, x, y, w, headers, rows, cw):
    line_step = F["tcell"].size + int(4*S_); pad_v = int(10*S_); table_top = y
    hh = F["thead"].size + pad_v*2
    draw.rectangle([x, y, x+w, y+hh], fill=HEADER_BG)
    cx = x
    for i, hd in enumerate(headers):
        for j, ln in enumerate(wrap_lines(draw, hd, F["thead"], cw[i]-int(14*S_))):
            t = tw(draw, ln, F["thead"]); draw.text((cx+(cw[i]-t)//2, y+pad_v+j*(F["thead"].size+int(3*S_))), ln, font=F["thead"], fill=(255,255,255))
        cx += cw[i]
    y += hh
    for ri, row in enumerate(rows):
        cell_lines = [wrap_lines(draw, str(c), F["tcell"], cw[i]-int(14*S_)) for i, c in enumerate(row)]
        maxn = max(len(cl) for cl in cell_lines); rh = maxn*line_step + pad_v*2
        draw.rectangle([x, y, x+w, y+rh], fill=(249,250,251) if ri%2==0 else (255,255,255))
        cx = x
        for i, lines in enumerate(cell_lines):
            for j, ln in enumerate(lines):
                t = tw(draw, ln, F["tcell"]); draw.text((cx+(cw[i]-t)//2, y+pad_v+j*line_step), ln, font=F["tcell"], fill=TEXT)
            cx += cw[i]
        draw.line([(x,y+rh),(x+w,y+rh)], fill=TABLE_BORDER, width=1); y += rh
    draw.rectangle([x, table_top, x+w, y], outline=TABLE_BORDER, width=1)
    return y

PANELS = [
    {"fn":"悍象-PA电动葫芦-详情图-英文-搭配-09.png","type":"grid2x2","w":1200,
     "title":"Works With Various Lifting Setups","sub":"Mounts on wall brackets, single columns, outdoor cranes or gantries",
     "cells":[("Wall Bracket","crop_09_wall.jpg"),("Single Column","crop_09_column.jpg"),
              ("Outdoor Crane","crop_09_outdoor.jpg"),("Gantry Crane","crop_09_gantry.jpg")]},
    {"fn":"悍象-PA电动葫芦-详情图-英文-试拉-13.png","type":"hero_text","w":1200,
     "title":"Component Proof-Load Test Bench","sub":"Pull-bench proof check on a 200 kg rig (component level)",
     "hero":"crop_13_test.jpg",
     "bullets":["Proof-load pull test on a 200 kg rig before dispatch",
                "Optional wireless remote control available for the same models",
                "Upper limit device cuts power automatically at the top",
                "Quality fittings and hardware across the hoist body"]},
    {"fn":"悍象-PA电动葫芦-详情图-英文-齿轮与铝壳-14.png","type":"hero_pair","w":1200,
     "title":"Hardened Gears, Aluminum Housing","sub":"High-precision gears in a fast-cooling aluminum body",
     "hero":"crop_14_gears.jpg","hero_label":"Heat-treated gear set",
     "pair":[("8-Blade Cooling Fan","crop_14_fan.jpg"),("Aviation Aluminum Housing","crop_14_housing.jpg")]},
    {"fn":"悍象-PA电动葫芦-详情图-英文-电机-15.png","type":"hero_labels","w":1200,
     "title":"Rewind Motor","sub":"New-generation rewind motor: stronger power, longer life",
     "hero":"crop_15_motor.jpg",
     "labels":["Heat-treated forged steel gears","Aviation aluminum finned housing","Silicon steel precision rotor",
               "Stator winding","High-strength friction plate","8-blade full-size cooling fan"]},
    {"fn":"悍象-PA电动葫芦-详情图-英文-配件清单.png","type":"hero_labels","w":1200,
     "title":"What's Included","sub":"Wired pendant controller, brackets, hooks and hardware",
     "hero":"crop_accessories.jpg",
     "labels":["Wired pendant controller","2 x wall mounting brackets","Lifting hooks and pulley",
               "Hardware and fittings","Power plug and cable"],
     "note":"Standard hardware, brackets and wired pendant controller included for PA600."},
    {"fn":"悍象-PA电动葫芦-详情图-英文-尺寸表-03.png","type":"table","w":750,
     "title":"Model Dimensions","sub":"Overall length x height x body width (cm)  |  Single-fall values",
     "headers":["Model","Length","Height","Body Width"],
     "rows":[["PA200","34","35","13"],["PA300","34","35","13"],["PA400","38.5","38","15"],
             ["PA500","39","38","15"],["PA600","39","38","15"],["PA800","41","40","15"],["PA1000","48","45","17"]],
     "cw":[120,180,180,210],
     "note":"Body width is the host body only. Lift height (12 / 6 m) depends on single-fall / double-fall configuration."},
    {"fn":"悍象-PA电动葫芦-详情图-英文-选型-12.png","type":"table","w":750,
     "title":"Choose the Right Model","sub":"Selection guide by use case and duty cycle",
     "headers":["Use Case","Models","Typical Loads","Duty Guidance"],
     "rows":[["Home","PA200 / PA300","Hanging plants, flower pots","Rest 15 min after 10-20 min"],
             ["Home Renovation","PA400 / PA500","Household goods, grain","Rest after 1-1.5 hrs"],
             ["Factory Renovation","PA600 / PA800","Factory fit-out, mid-duty","Rest after 2-2.5 hrs"],
             ["Construction","PA1000","Heavy-duty building sites","Rest after 4 hrs"]],
     "cw":[130,130,190,240],
     "note":"Duty cycles are supplier guidance based on ambient temperature and rated load."},
    {"fn":"悍象-PA电动葫芦-详情图-英文-定制-04.png","type":"hero_labels","w":1200,
     "title":"Custom Voltage and Plugs","sub":"Real plug options, configurable to your market",
     "hero":"crop_plugs_strip.jpg",
     "labels":["Voltages: 110V / 220V / 380V / 440V","CN plug - China","AU plug - Australia / NZ",
               "UK plug - United Kingdom","US plug - USA / Japan","EU plug - Schuko Europe"],
     "note":"Standard PA600 ships 220V with CN plug. Other voltages and plug standards are optional, confirmed before order."},
    {"fn":"悍象-PA电动葫芦-详情图-英文-公司工厂.png","type":"grid2x2","w":1200,"bar":False,
     "title":"Company & Factory Strength","sub":"Partner manufacturing, warehousing and export operations",
     "cells":[("Manufacturing Base","crop_p_building.jpg"),("Assembly & Fitting","crop_p_workshop.jpg"),
              ("Warehouse & Stock","crop_p_racks.jpg"),("Export Loading","crop_p_loading.jpg")],
     "note":"ATS International Trading is an export trading company. Manufacturing is carried out by our selected partner factories; we handle sourcing, quality checks, documentation and shipping."},
]

def render(spec):
    w = spec["w"]; S = w/800.0; set_scale(S)
    H = 4200
    img = Image.new("RGB", (w, H), BG); draw = ImageDraw.Draw(img)
    draw_header(img, draw, spec["title"], w)
    y = int(120*S)
    if spec.get("sub"):
        t = tw(draw, spec["sub"], F["sub"]); draw.text(((w-t)//2, y), spec["sub"], font=F["sub"], fill=SUBTEXT)
        y += F["sub"].size + int(20*S)
    tp = spec["type"]; m = int(24*S)

    if tp == "grid2x2":
        gap = int(16*S); cw = (w - 2*m - gap)//2
        use_bar = spec.get("bar", True); rowgap = int(12*S) if use_bar else int(34*S)
        cells = spec["cells"]
        for ri in range(2):
            rowcells = cells[ri*2:ri*2+2]
            hs = [int(cw * Image.open(os.path.join(CROP_DIR, cn)).height / Image.open(os.path.join(CROP_DIR, cn)).width) for _, cn in rowcells]
            row_h = max(hs)
            for ci, (lab, cn) in enumerate(rowcells):
                cx = m + ci*(cw+gap); cy = y
                c = Image.open(os.path.join(CROP_DIR, cn)).convert("RGB").resize((cw, hs[ci]), Image.LANCZOS)
                img.paste(c, (cx, cy))
                if use_bar:
                    bh = int(38*S); draw.rectangle([cx, cy+hs[ci]-bh, cx+cw, cy+hs[ci]], fill=HEADER_BG)
                    lt = tw(draw, lab, F["label"]); draw.text((cx+(cw-lt)//2, cy+hs[ci]-bh+(bh-F["label"].size)//2), lab, font=F["label"], fill=(255,255,255))
                else:
                    draw_label(draw, cx+cw//2, cy+hs[ci]+int(4*S), lab)
            y += row_h + rowgap
        y += int(6*S)
        if spec.get("note"):
            for ln in wrap_lines(draw, "Note: " + spec["note"], F["small"], w-2*m-int(8*S)):
                draw.text((m, y), ln, font=F["small"], fill=SUBTEXT); y += F["small"].size + int(5*S)

    elif tp == "hero_text":
        hh = place_full(img, m, y, w-2*m, spec["hero"]); y += hh + int(18*S)
        y = draw_bullets(draw, m+int(4*S), y, w, spec["bullets"]) + int(4*S)

    elif tp == "hero_pair":
        hh = place_full(img, m, y, w-2*m, spec["hero"])
        draw_label(draw, w//2, y+hh+int(4*S), spec["hero_label"]); y += hh + int(30*S)
        gap = int(16*S); cw = (w-2*m-gap)//2; maxh = 0
        for i, (lab, cn) in enumerate(spec["pair"]):
            cx = m + i*(cw+gap)
            c = Image.open(os.path.join(CROP_DIR, cn)).convert("RGB")
            ph = max(1, int(cw*c.height/c.width))
            img.paste(c.resize((cw, ph), Image.LANCZOS), (cx, y))
            draw_label(draw, cx+cw//2, y+ph+int(4*S), lab); maxh = max(maxh, ph)
        y += maxh + int(28*S)

    elif tp == "hero_labels":
        hh = place_full(img, m, y, w-2*m, spec["hero"]); y += hh + int(18*S)
        labels = spec["labels"]; col_w = (w-2*m)//2; half = (len(labels)+1)//2
        for i, lab in enumerate(labels):
            col, row = (0 if i < half else 1), (i if i < half else i-half)
            lx = m + col*col_w + int(4*S); ly = y + row*(F["label"].size + int(10*S))
            draw.text((lx, ly), "\u25a0", font=F["label"], fill=ACCENT)
            for j, ln in enumerate(wrap_lines(draw, lab, F["label"], col_w-int(40*S))):
                draw.text((lx+int(22*S), ly+j*(F["label"].size+int(4*S))), ln, font=F["label"], fill=TEXT)
        y += (F["label"].size + int(10*S))*max(half, len(labels)-half) + int(8*S)
        if spec.get("note"):
            for ln in wrap_lines(draw, "Note: " + spec["note"], F["small"], w-2*m-int(8*S)):
                draw.text((m, y), ln, font=F["small"], fill=SUBTEXT); y += F["small"].size + int(5*S)

    elif tp == "table":
        CWS = spec["cw"]; y = draw_table(draw, int(30*S), y, sum(CWS), spec["headers"], spec["rows"], CWS); y += int(18*S)
        if spec.get("note"):
            for ln in wrap_lines(draw, "Note: " + spec["note"], F["small"], w-int(58*S)):
                draw.text((int(30*S), y), ln, font=F["small"], fill=SUBTEXT); y += F["small"].size + int(5*S)

    h_final = y + int(46*S)
    final = img.crop((0, 0, w, h_final)); d2 = ImageDraw.Draw(final)
    draw_footer(final, d2, h_final, w)
    out = os.path.join(OUT_DIR, spec["fn"])
    final.save(out, "PNG", optimize=True)
    return out, w, h_final, os.path.getsize(out)

if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    for s in PANELS:
        out, w, h, sz = render(s)
        print(f"{os.path.basename(out):<48} {w}x{h:<5} {sz/1024:>7.1f} KB")
    print("Done")
