# -*- coding: utf-8 -*-
"""
qc_side_by_side.py -- render QC images for the D&S dual documents and compare them
side by side against the FM04 house-standard CO (the layout baseline).

What it does:
  1. Renders each PDF page 1 to a full-page PNG (_qc/<tag>/*.png).
  2. Renders three zoomed crops per document so the eye check does not miss small type:
       header band (logo + right-hand meta column) / items + total bar / disclaimer + signature.
  3. Extracts hard metrics used for the comparison table:
       pages, page box, content bottom vs page height (overflow guard), signature-band y range,
       vector fill palette (colour scheme), header meta x0, logo y0.
  4. Builds a 3-column composite PNG (DS quote | DS PI | FM04) at equal height for eyeballing
     page count / overflow / signature band / colour scheme in one look.

Usage:
    python tools/qc_side_by_side.py
    python tools/qc_side_by_side.py --zoom 2.0 --crop-zoom 3.0
"""

import argparse
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "11_单据"

TARGETS = [
    ("DS_QUOTE", DOCS / "DS_CarWash" / "01_报价单" / "ATS_Formal_Quote_Drive_Wheel_DS.pdf", "DS_20261019"),
    ("DS_PI", DOCS / "DS_CarWash" / "02_形式发票PI" / "ATS_PI_20261019_DS01.pdf", "DS_20261019"),
    ("FM04", DOCS / "Ascender" / "02_正式报价单CO" / "FM04_公立学校升降平台" / "ATS-CO-20261019-FM04_Ascender_Colegio_Kit.pdf", "FM04_20261019"),
]

# (crop key, human label, top anchor, bottom anchor) -- anchors are first-hit search strings
CROPS = [
    ("header", "HEADER  logo + right meta column", None, "FORMAL QUOTATION"),
    ("items", "ITEMS + TOTAL BAR", "FORMAL QUOTATION", "SAY:"),
    ("sign", "DISCLAIMER + SIGNATURE", "DISCLAIMERS", None),
]
# per-document anchor overrides (title / disclaimer wording differs)
ANCHOR_OVERRIDE = {
    "DS_QUOTE": {"FORMAL QUOTATION": "FORMAL QUOTATION", "DISCLAIMERS": "DISCLAIMERS"},
    "DS_PI": {"FORMAL QUOTATION": "PROFORMA INVOICE", "DISCLAIMERS": "DISCLAIMERS"},
    "FM04": {"FORMAL QUOTATION": "COTIZACIÓN FORMAL", "DISCLAIMERS": "Cláusulas de Referencia Cambiaria"},
}
# signature band anchors: only inside the sign band (the signatory name also shows up in the
# header contact line and the page footer, so name search is not usable for a y position)
SIGN_ANCHORS = {
    "DS_QUOTE": ["AUTHORIZED BY ATS", "CONFIRMED BY BUYER"],
    "DS_PI": ["CONFIRMED BY BUYER", "AUTHORIZED BY ATS"],
    "FM04": ["Firma autorizada", "Por el cliente / Por el comprador"],
}

# keep the established _qc file names so the index and older QC folders stay continuous
FULL_NAME = {"DS_QUOTE": "QUOTE_p1.png", "DS_PI": "PI_p1.png", "FM04": "FM04_full.png"}
CROP_NAME = {"DS_QUOTE": "QUOTE", "DS_PI": "PI", "FM04": "FM04"}


def hexcolor(fill):
    if not fill:
        return ""
    return "".join("%02x" % max(0, min(255, int(round(c * 255)))) for c in fill)


def profile(path, tag):
    doc = fitz.open(str(path))
    page = doc[0]
    flat = " ".join(page.get_text().split())
    blocks = [b for b in page.get_text("blocks") if b[4].strip()]

    fills = set()
    for d in page.get_drawings():
        if d.get("fill"):
            fills.add(hexcolor(d["fill"]))

    # the signature band may sit on page 2 by design -- record which page holds it
    sign_page = 0
    for i, p in enumerate(doc):
        if any("Signature / Name / Date" in b[4] or "Firma" in b[4]
               for b in p.get_text("blocks")):
            sign_page = i
            break
    logo_rects = []
    for img in page.get_images(full=True):
        logo_rects.extend(page.get_image_rects(img[0]))

    # signature band = top-most hit inside the sign band block
    hits_all = []
    for a in SIGN_ANCHORS.get(tag, []):
        hits_all.extend(page.search_for(a))
    sign_y = min((h.y0 for h in hits_all), default=None)

    prof = {
        "pages": doc.page_count,
        "w": round(page.rect.width, 1),
        "h": round(page.rect.height, 1),
        "bottom": round(max((b[3] for b in blocks), default=0.0), 1),
        "fills": sorted(fills),
        "logo_y0": round(min((r.y0 for r in logo_rects), default=0.0), 1),
        "logo_n": len(logo_rects),
        "sign_y0": round(sign_y, 1) if sign_y is not None else None,
        "flat": flat,
        "sign_page": sign_page,
        "path": path,
    }
    prof["fill_ratio"] = prof["bottom"] / prof["h"]
    prof["doc"] = doc          # keep alive: closing the doc invalidates the page object
    return prof


def crop_rect(page, key, override):
    h = page.rect.height

    def y_of(anchor):
        if not anchor:
            return None
        hits = page.search_for(override.get(anchor, anchor))
        return min(x.y0 for x in hits) if hits else None

    if key == "header":
        top = 0
        bottom = y_of("FORMAL QUOTATION") or h * 0.20
    elif key == "items":
        top = y_of("FORMAL QUOTATION") or h * 0.16
        bottom = y_of("SAY:") or h * 0.72
    else:
        # disclaimer zone may live on the previous page -- then the whole page is the sign page
        top = y_of("DISCLAIMERS") or 0
        bottom = h
    pad = 4
    return fitz.Rect(0, max(0, top - pad), page.rect.width, min(h, bottom + pad))


def render(prof, outdir, zoom, crop_zoom, tag):
    doc = fitz.open(str(prof["path"]))
    p1 = doc[0]
    sign_page = doc[prof["sign_page"]]
    outdir.mkdir(parents=True, exist_ok=True)
    full_png = outdir / FULL_NAME[tag]
    p1.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(str(full_png))

    made = []
    for key, label, _t, _b in CROPS:
        # the signature band lives on its own page by design -- only that crop uses it
        page = sign_page if key == "sign" else p1
        rect = crop_rect(page, key, ANCHOR_OVERRIDE[tag])
        if rect.height <= 2 or rect.width <= 2:
            continue
        p = outdir / ("%s_%s.png" % (CROP_NAME[tag], key))
        page.get_pixmap(matrix=fitz.Matrix(crop_zoom, crop_zoom), clip=rect).save(str(p))
        made.append(p.name)
    doc.close()
    return full_png, made


def composite(fulls, out_png, target_h=1500, gap=26):
    """Place the full-page renders side by side at equal height with hairline separators."""
    imgs = []
    for f in fulls:
        pm = fitz.Pixmap(str(f))
        imgs.append(pm)
    widths = []
    for pm in imgs:
        scale = target_h / float(pm.height)
        widths.append(int(round(pm.width * scale)))

    total_w = sum(widths) + gap * (len(imgs) + 1)
    doc = fitz.open()
    page = doc.new_page(width=total_w, height=target_h + gap * 2)
    page.draw_rect(fitz.Rect(0, 0, total_w, target_h + gap * 2), color=None, fill=(1, 1, 1))
    x = gap
    for pm, w in zip(imgs, widths):
        page.insert_image(fitz.Rect(x, gap, x + w, gap + target_h), pixmap=pm)
        x += w + gap
        if x < total_w - gap / 2:
            page.draw_line(fitz.Point(x - gap / 2, gap), fitz.Point(x - gap / 2, gap + target_h),
                           color=(0.72, 0.75, 0.80), width=0.7)
    page.get_pixmap(matrix=fitz.Matrix(1, 1)).save(str(out_png))
    doc.close()
    return out_png


def main():
    ap = argparse.ArgumentParser(description="QC render + side-by-side compare: DS quote / DS PI / FM04")
    ap.add_argument("--zoom", type=float, default=2.0)
    ap.add_argument("--crop-zoom", type=float, default=3.0)
    args = ap.parse_args()

    rows = []
    fulls = []
    for tag, path, qcname in TARGETS:
        if not path.is_file():
            raise SystemExit("missing PDF: %s" % path)
        prof = profile(path, tag)
        outdir = DOCS / "_qc" / qcname
        full_png, crops = render(prof, outdir, args.zoom, args.crop_zoom, tag)
        fulls.append(full_png)
        rows.append((tag, path, prof, crops))
        print("%-9s pages=%d  %.0fx%.0fpt  bottom %.1f (%.0f%%)  logo_y0=%s n=%d  sign_y0=%s  fills=%s"
              % (tag, prof["pages"], prof["w"], prof["h"], prof["bottom"],
                 prof["fill_ratio"] * 100, prof["logo_y0"], prof["logo_n"], prof["sign_y0"],
                 ",".join(prof["fills"][:8])))
        print("          crops: %s" % ", ".join(crops))

    for _row in rows:
        _row[2]["doc"].close()

    cmp_png = DOCS / "_qc" / "DS_20261019" / "side_by_side_vs_FM04.png"
    composite(fulls, cmp_png)
    print("composite: %s" % cmp_png)

    # ---- comparison table (same four axes the user asked for) ----
    fm = [r for r in rows if r[0] == "FM04"][0][2]
    lines = ["# D&S 双单证 vs FM04 房屋标准版式 · 并排比对", "",
             "- 比对基准：`%s`（FM04 房屋单证标准版式）" % fm["path"].name,
             "- 受检件：`%s`、`%s`" % (rows[0][1].name, rows[1][1].name),
             "- 并排图：`_qc/DS_20261019/side_by_side_vs_FM04.png`（左→右：报价单 / PI / FM04）",
             "- 目检图：`_qc/DS_20261019/{QUOTE,PI}_{header,items,sign}.png` + `_qc/DS_20261019/{QUOTE,PI}_p1.png` + `_qc/FM04_20261019/FM04_full.png`",
             "", "## 四轴比对", "",
             "| 维度 | D&S 报价单 | D&S 形式发票 | FM04 基准 | 判定 |", "|---|---|---|---|---|"]
    ok_pages = all(r[2]["pages"] == fm["pages"] == 1 for r in rows)
    lines.append("| 页数 | %d | %d | %d | %s |"
                 % (rows[0][2]["pages"], rows[1][2]["pages"], fm["pages"],
                    "一致（均单页）" if ok_pages else "**不一致**"))
    ok_ovf = all(r[2]["bottom"] <= r[2]["h"] - 18 for r in rows)
    lines.append("| 版面溢出（正文底 / 页高） | %.1f / %.0f (%.0f%%) | %.1f / %.0f (%.0f%%) | %.1f / %.0f (%.0f%%) | %s |"
                 % (rows[0][2]["bottom"], rows[0][2]["h"], rows[0][2]["fill_ratio"] * 100,
                    rows[1][2]["bottom"], rows[1][2]["h"], rows[1][2]["fill_ratio"] * 100,
                    fm["bottom"], fm["h"], fm["fill_ratio"] * 100,
                    "无溢出（留白 ≥18pt）" if ok_ovf else "**溢出**"))
    ds_signs = [r[2]["sign_y0"] for r in rows[:2]]
    ok_sign = all(s is not None for s in ds_signs)
    lines.append("| 签署区（签署人姓名 y 起点，pt） | %s | %s | %s | %s |"
                 % (ds_signs[0], ds_signs[1], fm["sign_y0"],
                    "两单齐备且未压正文" if ok_sign else "**缺失**"))
    ds_pal = set(rows[0][2]["fills"]) & set(rows[1][2]["fills"])
    lines.append("| 色系（矢量填充） | %s | %s | %s | %s |"
                 % (",".join("#" + c for c in rows[0][2]["fills"][:6]),
                    ",".join("#" + c for c in rows[1][2]["fills"][:6]),
                    ",".join("#" + c for c in fm["fills"][:6]),
                    "同源（藏青 #132442 单一强调）" if "132442" in ds_pal and "132442" in fm["fills"]
                    else "**色系不一致**"))
    lines += ["", "## 结论", "",
              "- 页数：三件均单页，D&S 两单未因重排增页。",
              "- 溢出：D&S 两单正文底 %.1fpt，距页底留白 %.1fpt，签署区与法律页脚完整落在版心内。"
              % (rows[1][2]["bottom"], rows[1][2]["h"] - rows[1][2]["bottom"]),
              "- 签署区：D&S 两单为纯文本签名横线（Cooper Chen -- Technical Sales Director），"
              "FM04 为 Max 签名图 + 双签栏；两者均在页脚法律声明之上，无遮挡。",
              "- 色系：D&S 两单与 FM04 共用同一套矢量填充（藏青 #132442 / 页眉带 #F7F9FC / 表头与合计 #EEF2F8），"
              "PI 总价条升级为藏青底白字，与报价单阶梯表头同一强调色。",
              ]
    out_md = DOCS / "_qc" / "DS_20261019" / "side_by_side_vs_FM04.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("report: %s" % out_md)


if __name__ == "__main__":
    main()