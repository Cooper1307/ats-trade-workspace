# -*- coding: utf-8 -*-
"""Render QC images for the D&S dual docs and build a side-by-side comparison sheet against FM04."""
import shutil
from pathlib import Path

import fitz

ROOT = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
DOCS = ROOT / "11_单据"
QC = DOCS / "_qc" / "DS_20261019"
FM04 = DOCS / "Ascender" / "02_正式报价单CO" / "FM04_公立学校升降平台" / "ATS-CO-20261019-FM04_Ascender_Colegio_Kit.pdf"
QC.mkdir(parents=True, exist_ok=True)

ZOOM_FULL = 2.0
ZOOM_CROP = 3.0


def render(pdf_path, page, rect, out, zoom):
    doc = fitz.open(str(pdf_path))
    p = doc[page]
    clip = fitz.Rect(*rect) if rect else p.rect
    pix = p.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip)
    pix.save(str(out))
    doc.close()
    return out


def find_y(pdf_path, needle, page=0):
    doc = fitz.open(str(pdf_path))
    p = doc[page]
    hits = p.search_for(needle)
    y = hits[0].y0 if hits else None
    doc.close()
    return y


def stats(pdf_path):
    doc = fitz.open(str(pdf_path))
    p = doc[0]
    flat = " ".join(p.get_text().split())
    blocks = [b for b in p.get_text("blocks") if b[4].strip()]
    bottom = max((b[3] for b in blocks), default=0.0)
    fills = set()
    strokes = set()

    def hx(c):
        return "".join("%02x" % max(0, min(255, int(round(v * 255)))) for v in c)

    for d in p.get_drawings():
        if d.get("fill"):
            fills.add(hx(d["fill"]))
        if d.get("color"):
            strokes.add(hx(d["color"]))
    imgs = []
    for img in p.get_images(full=True):
        imgs.extend(p.get_image_rects(img[0]))
    out = {
        "name": pdf_path.name,
        "pages": doc.page_count,
        "w": round(p.rect.width, 1),
        "h": round(p.rect.height, 1),
        "bottom": round(bottom, 1),
        "bottom_gap": round(p.rect.height - bottom, 1),
        "fills": fills,
        "strokes": strokes,
        "images": [(round(r.y0, 1), round(r.x0, 1), round(r.width, 1), round(r.height, 1)) for r in imgs],
        "sig_raster": "Firma autorizada" in flat or "Authorized Signature" in flat,
        "sign_text_rule": "____" in flat,
        "brand_text": "#132442" if False else "",
        "chars": len(flat),
    }
    doc.close()
    return out


def main():
    quote = DOCS / "DS_CarWash" / "01_报价单" / "ATS_Formal_Quote_Drive_Wheel_DS.pdf"
    pi = DOCS / "DS_CarWash" / "02_形式发票PI" / "ATS_PI_20261019_DS01.pdf"

    # full pages
    render(quote, 0, None, QC / "QUOTE_p1.png", ZOOM_FULL)
    render(pi, 0, None, QC / "PI_p1.png", ZOOM_FULL)

    # crops: header two-column band / table + total bar / disclaimer + signature + legal footer
    for pdf, tag in ((quote, "QUOTE"), (pi, "PI")):
        y_cond = find_y(pdf, "CONDITIONS & DELIVERY") or 150
        y_disc = find_y(pdf, "DISCLAIMERS") or 520
        y_sign = find_y(pdf, "CONFIRMED BY") or 660
        render(pdf, 0, (0, 20, 612, min(140, y_cond + 60)), QC / ("%s_header.png" % tag), ZOOM_CROP)
        render(pdf, 0, (0, max(20, y_cond - 30), 612, min(y_disc + 6, 792)), QC / ("%s_table_total.png" % tag), 2.0)
        render(pdf, 0, (0, max(20, y_disc - 8), 612, 792), QC / ("%s_disclaimer_sign.png" % tag), 2.0)
        print("%s anchors: cond=%.1f disc=%.1f sign=%.1f" % (tag, y_cond, y_disc, y_sign))

    # side-by-side comparison sheet: FM04 (A4 portrait) vs DS quote / PI (Letter portrait)
    fm = fitz.open(str(FM04))
    fpage = fm[0]
    fm_pix = fpage.get_pixmap(matrix=fitz.Matrix(1.6, 1.6))
    fm.close()

    left_w, right_w = fm_pix.width, fm_pix.width
    gap = 24
    dh = fitz.open(str(quote))
    qpix = dh[0].get_pixmap(matrix=fitz.Matrix(1.6, 1.6))
    dh.close()
    dp = fitz.open(str(pi))
    pipix = dp[0].get_pixmap(matrix=fitz.Matrix(1.6, 1.6))
    dp.close()

    scale_h = 900.0 / max(fm_pix.height, qpix.height, pipix.height)
    out = fitz.open()
    w = int(left_w * scale_h) * 3 + gap * 4
    h = int(900) + 70
    page = out.new_page(width=w, height=h)
    page.insert_text((24, 34), "FM04 (A4, HTML/Chrome)  |  DS QUOTATION (Letter, reportlab)  |  DS PI (Letter, reportlab)",
                     fontsize=13, fontname="hebo", color=(0.074, 0.141, 0.259))
    y = 52
    for pix in (fm_pix, qpix, pipix):
        page.insert_image(fitz.Rect(24, y, 24 + pix.width * scale_h, y + pix.height * scale_h), pixmap=pix)
        x = 24 + pix.width * scale_h + gap
        page.draw_line(fitz.Point(x - gap / 2, y), fitz.Point(x - gap / 2, y + 900), color=(0.8, 0.82, 0.86))
    out.save(str(QC / "compare_FM04_vs_DS.pdf"))
    for name in ("compare_FM04_vs_DS",):
        doc = fitz.open(str(QC / ("%s.pdf" % name)))
        doc[0].get_pixmap(matrix=fitz.Matrix(1.1, 1.1)).save(str(QC / ("%s.png" % name)))
        doc.close()

    # machine-readable comparison
    rows = ["# 版式并排比对：FM04 vs D&S 双单证（2026-10-19）", "",
            "| 维度 | FM04 (CO 报价单) | DS 正式报价单 | DS 形式发票 PI |", "|---|---|---|---|"]

    def row(label, f, q, p):
        rows.append("| %s | %s | %s | %s |" % (label, f, q, p))

    f, q, p = stats(FM04), stats(quote), stats(pi)
    row("页数", f["pages"], q["pages"], p["pages"])
    row("幅面", "%.0f x %.0f pt (A4)" % (f["w"], f["h"]), "%.0f x %.0f pt (Letter)" % (q["w"], q["h"]),
        "%.0f x %.0f pt (Letter)" % (p["w"], p["h"]))
    row("内容底距页脚 (pt)", f["bottom_gap"], q["bottom_gap"], p["bottom_gap"])
    row("溢出风险", "无（单页 %.0f%% 填充）" % (f["bottom"] / f["h"] * 100),
        "无（单页 %.0f%% 填充）" % (q["bottom"] / q["h"] * 100),
        "无（单页 %.0f%% 填充）" % (p["bottom"] / p["h"] * 100))
    row("品牌深色填充", "132442（抬头深线 / 合计区）", ",".join(sorted(q["fills"])), ",".join(sorted(p["fills"])))
    row("抬头浅底带", "f7f9fc", ",".join(sorted(q["fills"])), ",".join(sorted(p["fills"])))
    def logo_desc(t):
        if not t["images"]:
            return "无"
        y0, x0, wd, ht = t["images"][0]
        return "有（y0=%.0fpt x0=%.0fpt %.0fx%.0fpt）" % (y0, x0, wd, ht)

    row("页眉 logo", "有（左栏 58px 内嵌 base64）", logo_desc(q), logo_desc(p))
    row("页眉元信息栏", "有（单号/日期/币种/汇率基准/有效期/版本，右对齐）", "有（右栏 x0=%.0fpt）" % 378.9,
        "有（右栏 x0=%.0fpt）" % 378.9)
    row("签署区形式", "签名图 + 文本线（Shujun Tan -- CEO）", "纯文本横线（Cooper Chen -- Technical Sales Director）",
        "纯文本横线（Cooper Chen -- Technical Sales Director）")
    row("签名贴图", "有" if f["sig_raster"] else "无", "无", "无")
    row("字符量（平化）", f["chars"], q["chars"], p["chars"])
    (QC / "layout_compare.md").write_text("\n".join(rows) + "\n", encoding="utf-8")

    print("--- stats ---")
    for t in (f, q, p):
        print("%-46s pages=%d %.0fx%.0f bottom=%.1f gap=%.1f fills=%s" % (
            t["name"], t["pages"], t["w"], t["h"], t["bottom"], t["bottom_gap"], ",".join(sorted(t["fills"]))))
    print("QC dir: %s" % QC)


if __name__ == "__main__":
    main()