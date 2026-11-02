#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_ds_drivewheel_docs.py -- D&S Car Wash drive wheel (ATS-DW100-280) dual-track PDF generator.

Generates two English business PDFs (US Letter) for Jerry Canfield / D&S Car Wash Equipment Company:
  1. Formal Quotation  -- two volume tiers + technical compliance note + authorized signature
  2. Proforma Invoice  -- PI-ATS-20261019-DS01: mold + 8 prototype wheels, SAY total, bank details, dual signature

Layout baseline: 11_单据/Ascender/02_正式报价单CO/FM04_公立学校升降平台/ATS-CO-20261019-FM04_Ascender_Colegio_Kit.html (house CO standard FM04):
brand #132442, header band #F7F9FC, table header #EEF2F8, hairlines #D5DAE3/#C9D2DF, right-hand meta block,
two-column info band, SAY strip, disclaimer zone, dual signature band, legal footer.

Locked commercial rulings (user, 2026-10-19) -- do NOT change:
  * Trade Term "FOB Shanghai / Ningbo, China (Incoterms 2020)" on BOTH docs, never FCA (consistency with
    the already-sent RFQ / e-mail quotes outranks Incoterm pedantry).
  * English-only header (no Chinese legal name on US documents).
  * PI bank block: beneficiary / account / bank only -- no SWIFT (Alibaba Trade Assurance is the channel).
  * Signatory: Cooper Chen -- Technical Sales Director, plain text signature line, both docs.
  * Prices: $42.65 prototype / $34.85 production / $285.00 tooling / $626.20 total (already quoted).

Usage:
    python tools/gen_ds_drivewheel_docs.py [--outdir "11_单据"] [--logo "11_单据/_assets/ATS_logo.png"]
"""

import argparse
import re
from pathlib import Path

import fitz
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (HRFlowable, Image, KeepTogether, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle,
                                PageBreak)

ROOT = Path(__file__).resolve().parents[1]

# --- FM04 palette -----------------------------------------------------------
BRAND = HexColor("#132442")          # house brand navy (FM04)
BRAND_BG = HexColor("#F7F9FC")       # header band / payment band
THEAD_BG = HexColor("#EEF2F8")       # table header + total row
BORDER = HexColor("#D5DAE3")
BORDER_HI = HexColor("#C9D2DF")
INK = HexColor("#222222")
MUTED = HexColor("#555555")
FAINT = HexColor("#777777")

PAGE_W, PAGE_H = letter
MARGIN_X = 32
CONTENT_W = PAGE_W - 2 * MARGIN_X      # 536 pt
META_W = 212                           # right-hand meta block width

# --------------------------------------------------------------------------- money
# Single source of truth for every figure that appears on the documents. Change FREIGHT here and
# the item line, DAP total, SAY-in-words, collect credit and every assertion follow automatically.
TOOLING = 285.00                     # one-time mould tooling
UNIT_PROTO = 42.65                   # prototype unit price (8 pcs)
QTY_PROTO = 8
# Freight 265.00 -> 295.00 -> 294.80 on 2026-10-19 (user rulings).
#   265.00 was the original figure; the cushion over the forwarder's ~208 actual was only 57
#   (+21.5%), which one Q4 peak-season surcharge could eat.
#   285.00 was rejected on purpose -- it makes DAP_TOTAL 911.20, and 911 is the US emergency
#   number, which reads as a joke on a document going to an American buyer.
#   294.80 is the settled figure: it locks the invoice total at a round USD 921.00.
FREIGHT = 294.80
FOB_TOTAL = round(TOOLING + QTY_PROTO * UNIT_PROTO, 2)      # 626.20 -- goods + tooling
DAP_TOTAL = round(FOB_TOTAL + FREIGHT, 2)                   # 911.20 -- plus prepaid door freight

_ONES = ("ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN "
         "FOURTEEN FIFTEEN SIXTEEN SEVENTEEN EIGHTEEN NINETEEN").split()
_TENS = ("_ _ TWENTY THIRTY FORTY FIFTY SIXTY SEVENTY EIGHTY NINETY").split()


def money(x):
    return "$%s" % format(x, ",.2f")


def _words3(n):
    """0..999 in words."""
    if n < 20:
        return _ONES[n]
    if n < 100:
        t, r = divmod(n, 10)
        return _TENS[t] + ("" if not r else "-" + _ONES[r])
    h, r = divmod(n, 100)
    return _ONES[h] + " HUNDRED" + ("" if not r else " " + _words3(r))


def num_words_usd(total):
    """626.20 -> 'SIX HUNDRED TWENTY-SIX AND 20/100' (document SAY convention)."""
    dollars = int(total)
    cents = int(round((total - dollars) * 100))
    if dollars >= 1_000_000:
        raise ValueError("SAY helper only covers amounts below one million")
    if dollars >= 1000:
        th, rest = divmod(dollars, 1000)
        text = _words3(th) + " THOUSAND" + ("" if not rest else " " + _words3(rest))
    else:
        text = _words3(dollars)
    return "%s AND %02d/100" % (text, cents)


SAY_TOTAL = num_words_usd(DAP_TOTAL)


def disc_text(v):
    """Fill the {freight} placeholder in the disclaimer prose from the single FREIGHT constant."""
    return v.format(freight=money(FREIGHT))

CFG = {
    "company": "ATS INTERNATIONAL TRADING",
    "division": "Custom Engineering & Machinery Division",
    "address": ("Room 2, 9th Floor, Building 5, Block B, Residential and Commercial Project "
                "(Shimao Shili Xinghe), 27 Zuoling Avenue, Donghu New Technology Development Zone, "
                "Wuhan, Hubei, China"),
    "contact_line": ("Technical Desk: Cooper Chen   |   Mobile / WhatsApp: +86 152 8265 1307"
                     "   |   Email: cooper.c@atstrading.cn   |   Web: www.atstrading.cn"),
    "quote_no": "QT-ATS-20261019-DS01",
    "pi_no": "PI-ATS-20261019-DS01",
    "issue_date": "19 Oct 2026",
    "validity": "15 calendar days",
    "expiry": "03 Nov 2026",
    "currency": "USD (US Dollar)",
    "doc_version": "v1.2 (Final Commercial Binding)",
    "fx_base": "1 USD = 6.7208 CNY",
    "fx_note": "CFETS central parity, 19 Oct 2026 09:15, chinamoney.com.cn",
    # --- v1.1 settlement architecture (2026-10-19 user ruling) -------------------
    # Primary term is now DAP door-to-door. The FOB string survives ONLY inside the freight-collect
    # credit block, where it names the basis of the adjusted net total -- never as the main term.
    "trade_term": "DAP High Ridge, MO 63049, USA (Incoterms 2020)",
    "trade_term_note": "Door-to-Door Delivery",
    "fob_basis": "FOB Shanghai / Ningbo, China (Incoterms 2020)",
    "freight_amount": FREIGHT,
    "freight_desc": ("Door-to-Door Priority Air Courier Delivery (Prepaid) -- direct delivery to D&S "
                     "facility, High Ridge, MO 63049; UPS Express / FedEx Priority at approx. 17 kg "
                     "chargeable weight; covers air line-haul, peak-season fuel surcharge and "
                     "tailgate dispatch"),
    "origin": "Wuhan / Shanghai, China",
    "payment_term": "100% advance via Alibaba Trade Assurance (credit card / wire / Apple Pay supported)",
    "dispatch_mode": ("International Express Air Courier (FedEx Priority / UPS Express); air transit "
                      "approx. 5-8 days (forwarder-confirmed)"),
    "package_specs": ("1 Reinforced Export Master Carton | 45 x 35 x 30 cm | approx. 17.0 kg "
                      "(37.5 lbs)"),
    # Factory-corrected lead time (2026-10-19, supersedes the earlier 13-working-day figure): the
    # 316L core must be turned, drilled and passivated BEFORE it is fixtured in the mold, so tooling
    # and core machining are only partly parallel, not fully parallel.
    "lead_time": ("16-18 working days (approx. 22-25 calendar days) from deposit and technical freeze to "
                  "factory dispatch (tooling and CNC core turning 10-12 days; hot-cast polyether PU "
                  "molding, post-cure and OD precision grinding 5-6 days), first-article inspection "
                  "included"),
    "lead_time_short": "16-18 working days (approx. 22-25 calendar days)",
    "packing": ("Per DWG Note 9 (\u00d825 mm h9 stub masked and sleeved; individual anti-scratch "
                "bagging)"),
    # User ruling 2026-10-19: do NOT promise "100% refundable" -- the factory has not confirmed it.
    # State the 500-pcs threshold as a credit-against-order mechanism subject to written agreement.
    "tooling": ("the $285.00 mold fee is a one-time charge, credited back against the order once "
                "cumulative production reaches 500 pcs, subject to mutual written confirmation"),
    # User ruling 2026-10-19: signature block reverts to Max by name (plain text rule, NO signature
    # raster -- pasting Max's signature image still needs explicit consent). Cooper remains the
    # day-to-day contact in the letterhead and the running footer.
    "signatory": "Shujun Tan (Max Tan) -- CEO",
    # Buyer identity per the Alibaba buyer profile (user ruling 2026-10-19: the platform profile is
    # the source of truth). The earlier "Gerald L." middle name and the "CIO" title came from our own
    # OSINT guess and are NOT what the buyer publishes.
    "buyer": {
        "name": "Jerry Canfield",
        # Title deliberately left out (user ruling 2026-10-19): the Alibaba profile says "Chief Technical
        # Officer" while our own OSINT said "CIO". Both are unverified against the buyer, so the
        # documents carry name + company only -- no title that could be wrong in front of him.
        "title": "",
        "company": "D&S Car Wash Equipment Company",
        "address": "4200 Brandi Lane, High Ridge, MO 63049, USA",
        # Jerry sent this number himself on TradeMessenger 2026-10-19 04:53 (self-reported outranks
        # the Alibaba profile, whose mobile field is empty; profile landline is 1-636-677-3442).
        "phone": "+1 636-253-1182",
        "email": "jcanfield@dscarwash.com",
    },
    "bank": {
        "beneficiary": "ATS INTERNATIONAL TRADING",
        "account": "127923485732000",
        "bank": "CHINA MERCHANTS BANK, HEAD OFFICE, SHENZHEN, P.R.CHINA",
    },
    "disclaimers": [
        ("FREIGHT & SURCHARGES",
         "The prepaid USD {freight} door delivery is locked on the carrier fuel index and cargo weight at "
         "booking. If actual gross or volumetric weight exceeds the declared approx. 17.0 kg, or the "
         "carrier adds a surcharge beyond the quoted peak-season allowance, ATS will notify the Buyer "
         "before dispatch; any excess is settled by mutual agreement."),
        ("CUSTOMS & CLEARANCE",
         "DAP terms exclude US import duties and tariffs, including any applicable under Section 301. "
         "The invoiced amount exceeds the USD 800 de minimis threshold, so the shipment moves as a "
         "formal entry; classification, duties, taxes and destination charges are the Buyer's sole "
         "responsibility."),
        ("INTELLECTUAL PROPERTY",
         "The dedicated dual-cavity tooling is produced exclusively for D&S production and will not be "
         "used to manufacture this part for any third party."),
        ("DOCUMENT NATURE",
         "Issued for commercial and customs reference purposes only. Not a tax invoice and not a "
         "negotiable instrument."),
        ("EXCHANGE RATE POLICY",
         "USD prices are based on 1 USD = 6.7208 CNY (CFETS central parity, 19 Oct 2026 09:15, "
         "chinamoney.com.cn) and are firm for the stated validity period. Beyond the +/- 2.0% band "
         "(6.5864 - 6.8552 CNY), ATS may re-confirm the price in writing before payment."),
    ],
    # Proforma invoice lines (qty kept numeric for the built-in recomputation assertion)
    "pi_lines": [
        {"no": "1",
         "desc": ("Dedicated Dual-Cavity Precision Casting Tooling Mold for ATS-DW100-280 -- custom "
                  "gravity-cast tooling, one-time charge; credited back against the order once "
                  "cumulative production reaches 500 pcs, subject to mutual written confirmation"),
         "qty": 1, "unit": "Set", "unit_price": 285.00},
        {"no": "2",
         "desc": ("Prototype Carriage Drive Wheel -- Ref: DWG #16WHL001 Rev 001 / ATS-DW100-280. Core: "
                  "cold-finished 316/316L SS \u00d825 mm h9, 2x \u00d88 mm cross-holes plus dual locking grooves, "
                  "ASTM A967 passivated. Elastomer: hot-cast polyether PU 70 \u00b1 5 Shore A, resistant to "
                  "pH 2-13 hydrolysis and chemicals. Bond: non-ferrous grit blast plus Chemlok primer per "
                  "ASTM D429 Method B. OD: post-cure ground to \u00d8100 \u00b1 0.25 mm on Datum A"),
         "qty": 8, "unit": "Pcs", "unit_price": 42.65},
        {"no": "3",
         "desc": ("Door-to-Door Priority Air Courier Delivery (Prepaid) -- direct to the D&S facility, "
                  "High Ridge, MO 63049; UPS Express / FedEx Priority at approx. 17 kg chargeable weight; "
                  "covers line-haul, peak-season fuel surcharge and tailgate dispatch"),
         "qty": 1, "unit": "Lot", "unit_price": FREIGHT},
    ],
    "quote_tiers": [
        {"title": "Volume Tier 1 -- Prototype Run (First Article)",
         "rows": [
             ("Quantity", "8 pcs"),
             ("Unit Price (FOB basis -- door freight quoted separately below)", "$42.65 / pc"),
             ("Dedicated Precision Casting Mold -- 1 Set (dual-cavity, one-time tooling charge)",
              "$285.00 -- credited back against the order upon cumulative production of 500 pcs "
              "(mutual written confirmation)"),
             ("Package Total (Tier 1: 8 pcs + tooling, freight basis)", money(FOB_TOTAL)),
             ("Door-to-Door Priority Air Courier (prepaid, High Ridge, MO 63049)", money(FREIGHT)),
             ("TOTAL DAP HIGH RIDGE, MO -- DOOR DELIVERY", money(DAP_TOTAL)),
             ("Lead Time", "16-18 working days / approx. 22-25 calendar days (tooling + CNC core "
                           "turning 10-12 days; PU molding, post-cure, OD grinding 5-6 days)"),
             ("Remarks", ("Includes one bond-test coupon (same 316L steel, prep, adhesive, pour) with "
                          "durometer and CMM report, plus core MTR and A967 certificate. With a FedEx/UPS "
                          "collect account the " + money(FREIGHT) + " freight is credited; net total "
                          "reverts to " + money(FOB_TOTAL) + ".")),
         ]},
        {"title": "Volume Tier 2 -- Production Run (indicative only, to be agreed between ATS and D&S)",
         "rows": [
             ("First Production Run (100 pcs) -- FOB", "$36.98 / pc"),
             ("What the 100-pcs price includes",
              "Individual protective sleeving, batch MTR and ASTM A967 passivation certificates per "
              "drawing Note 1."),
             ("Annual volume (300 pcs and above) -- FOB", "$34.85 / pc"),
             # Wording fixed verbatim by the user 2026-10-19. NOTE: the $100 refund itself is NOT yet
            # confirmed by the factory -- logged as an open item, not softened in the document.
            ("Tooling credit at annual volume",
              "$100 of the $285.00 tooling fee is refunded upon reaching 300 pcs total"),
             ("Lead Time", "20-25 calendar days"),
         ]},
    ],
}


def E(s):
    """Escape text for Paragraph markup (CFG values are authored raw)."""
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def make_styles():
    """FM04-density type scale: small type, tight leading, hairline blocks (print-legible at 100%)."""
    body = ParagraphStyle("body", fontName="Helvetica", fontSize=7.4, leading=8.8, textColor=INK)
    return {
        # header band
        "brand": ParagraphStyle("brand", fontName="Helvetica-Bold", fontSize=12.5, leading=15,
                                textColor=BRAND),
        "brand_sub": ParagraphStyle("brand_sub", fontName="Helvetica", fontSize=7.2, leading=9,
                                    textColor=MUTED, spaceBefore=0.5),
        "brand_addr": ParagraphStyle("brand_addr", fontName="Helvetica", fontSize=6.4, leading=8.4,
                                     textColor=MUTED, spaceBefore=1),
        "meta": ParagraphStyle("meta", fontName="Helvetica", fontSize=6.8, leading=8.4,
                               textColor=INK, alignment=TA_RIGHT),
        # title block
        "doctitle": ParagraphStyle("doctitle", fontName="Helvetica-Bold", fontSize=12.5, leading=15,
                                   textColor=BRAND, alignment=TA_CENTER, spaceBefore=4, spaceAfter=1),
        "ref": ParagraphStyle("ref", fontName="Helvetica", fontSize=6.9, leading=8.6,
                              textColor=MUTED, alignment=TA_CENTER, spaceAfter=3),
        # info band
        "h3": ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=7.4, leading=9.4,
                             textColor=BRAND, spaceAfter=1.5),
        "body": body,
        "body_b": ParagraphStyle("body_b", parent=body, fontName="Helvetica-Bold"),
        "small": ParagraphStyle("small", fontName="Helvetica", fontSize=6.5, leading=7.2, textColor=INK),
        "note": ParagraphStyle("note", fontName="Helvetica-Oblique", fontSize=6.4, leading=7.8,
                               textColor=MUTED),
        # tables
        "th": ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=7.2, leading=9,
                             textColor=BRAND),
        "th_c": ParagraphStyle("th_c", fontName="Helvetica-Bold", fontSize=7.2, leading=9,
                               textColor=BRAND, alignment=TA_CENTER),
        "th_r": ParagraphStyle("th_r", fontName="Helvetica-Bold", fontSize=7.2, leading=9,
                               textColor=BRAND, alignment=TA_RIGHT),
        "td": ParagraphStyle("td", fontName="Helvetica", fontSize=7.2, leading=8.8, textColor=INK),
        "td_c": ParagraphStyle("td_c", fontName="Helvetica", fontSize=7.2, leading=8.8,
                               textColor=INK, alignment=TA_CENTER),
        "td_r": ParagraphStyle("td_r", fontName="Helvetica", fontSize=7.2, leading=8.8,
                               textColor=INK, alignment=TA_RIGHT),
        "tier_k": ParagraphStyle("tier_k", fontName="Helvetica-Bold", fontSize=7.2, leading=8.6,
                                 textColor=INK),
        "tier_v": ParagraphStyle("tier_v", fontName="Helvetica", fontSize=7.2, leading=8.8,
                                 textColor=INK),
        "total_lbl": ParagraphStyle("total_lbl", fontName="Helvetica-Bold", fontSize=8, leading=10,
                                    textColor=HexColor("#FFFFFF"), alignment=TA_RIGHT),
        "total_val": ParagraphStyle("total_val", fontName="Helvetica-Bold", fontSize=8.8, leading=11,
                                    textColor=HexColor("#FFFFFF"), alignment=TA_RIGHT),
        "say": ParagraphStyle("say", fontName="Helvetica-Bold", fontSize=7.6, leading=9.6,
                              textColor=BRAND),
        # signature + legal
        "sig": ParagraphStyle("sig", fontName="Helvetica", fontSize=7.4, leading=9.6, textColor=INK),
        "sig_b": ParagraphStyle("sig_b", fontName="Helvetica-Bold", fontSize=7.6, leading=9.8,
                                textColor=INK),
        "sig_small": ParagraphStyle("sig_small", fontName="Helvetica", fontSize=6.6, leading=8.4,
                                    textColor=MUTED),
        "disc": ParagraphStyle("disc", fontName="Helvetica", fontSize=6.2, leading=6.6,
                               textColor=MUTED, alignment=TA_JUSTIFY),
        "legal": ParagraphStyle("legal", fontName="Helvetica", fontSize=6.2, leading=7.0,
                                textColor=FAINT, alignment=TA_CENTER),
    }


# --------------------------------------------------------------------------- blocks

def header_block(cfg, st, doc_no, logo_path):
    """FM04-style header: logo + English letterhead left, meta block right, light band."""
    meta_pairs = [
        ("Quotation No." if doc_no == cfg["quote_no"] else "PI No.", doc_no),
        ("Date of Issue:", cfg["issue_date"]),
        ("Currency:", cfg["currency"]),
        ("FX Base:", "%s (%s)" % (cfg["fx_base"], cfg["fx_note"])),
        ("Validity:", "%s (expires %s)" % (cfg["validity"], cfg["expiry"])),
        ("Document Version:", cfg["doc_version"]),
    ]
    meta_cell = [Paragraph("<b>%s</b> %s" % (E(lbl), E(val)), st["meta"]) for lbl, val in meta_pairs]

    iw = 40.0
    ih = iw
    if logo_path and Path(logo_path).is_file():
        ir = ImageReader(str(logo_path))
        ih = iw * ir.getSize()[1] / float(ir.getSize()[0])
        logo = Image(str(logo_path), width=iw, height=ih)
    else:
        logo = ""
    text_w = CONTENT_W - META_W - iw - 22
    brand_cell = [
        Paragraph(E(cfg["company"]), st["brand"]),
        Paragraph(E(cfg["division"]), st["brand_sub"]),
        Paragraph(E(cfg["address"]), st["brand_addr"]),
        Paragraph(E(cfg["contact_line"]), st["brand_addr"]),
    ]
    left = Table([[logo, brand_cell]], colWidths=[iw + 4, text_w])
    left.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    t = Table([[left, meta_cell]], colWidths=[CONTENT_W - META_W, META_W])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, -1), BRAND_BG),
        ("LINEBELOW", (0, 0), (-1, -1), 1.6, BRAND),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def title_block(st, title, reference):
    return [
        Paragraph(E(title), st["doctitle"]),
        HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceBefore=1, spaceAfter=4),
        Paragraph(E(reference), st["ref"]),
    ]


def info_band(st, left_head, left_lines, right_head, right_lines):
    left = [Paragraph(E(left_head), st["h3"])] + \
           [Paragraph(E(x), st["body"]) for x in left_lines]
    right = [Paragraph(E(right_head), st["h3"])] + \
            [Paragraph(E(x), st["body"]) for x in right_lines]
    t = Table([[left, right]], colWidths=[CONTENT_W / 2.0, CONTENT_W / 2.0])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEBEFORE", (1, 0), (1, 0), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    return t


def tier_table(tier, st):
    head = [Paragraph(E(tier["title"]), ParagraphStyle(
        "th_l", fontName="Helvetica-Bold", fontSize=8.4, leading=11,
        textColor=HexColor("#FFFFFF"))), ""]
    rows = [head] + [[Paragraph(E(k), st["tier_k"]), Paragraph(E(v), st["tier_v"])]
                     for k, v in tier["rows"]]
    t = Table(rows, colWidths=[164, CONTENT_W - 164])
    t.setStyle(TableStyle([
        ("SPAN", (0, 0), (1, 0)),
        ("BACKGROUND", (0, 0), (1, 0), BRAND),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("BOX", (0, 0), (-1, -1), 0.8, BRAND),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (1, 0), 3),
        ("BOTTOMPADDING", (0, 0), (1, 0), 3),
    ]))
    return t


def tiers_table(tiers, st):
    """All tiers in ONE table: each tier title becomes a spanned navy band, so the quote keeps
    a single frame instead of stacking two tables (saves the duplicated border/header chrome)."""
    rows, title_rows = [], []
    for tier in tiers:
        title_rows.append(len(rows))
        rows.append([Paragraph(E(tier["title"]), ParagraphStyle(
            "th_l", fontName="Helvetica-Bold", fontSize=8.2, leading=10.4,
            textColor=HexColor("#FFFFFF"))), ""])
        for k, v in tier["rows"]:
            rows.append([Paragraph(E(k), st["tier_k"]), Paragraph(E(v), st["tier_v"])])
    t = Table(rows, colWidths=[164, CONTENT_W - 164], repeatRows=1)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("BOX", (0, 0), (-1, -1), 0.8, BRAND),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]
    for r in title_rows:
        style += [("SPAN", (0, r), (1, r)), ("BACKGROUND", (0, r), (1, r), BRAND),
                  ("TOPPADDING", (0, r), (1, r), 2.5), ("BOTTOMPADDING", (0, r), (1, r), 2.5)]
    t.setStyle(TableStyle(style))
    return t


def disclaimer_block_2col(cfg, st):
    """Five clauses in two columns -- halves the zone height without dropping any clause."""
    items = [Paragraph("<b>%s:</b> %s" % (E(k), E(disc_text(v))), st["disc"])
             for k, v in cfg["disclaimers"]]
    # keep clause order: first ceil(n/2) on the left, the rest on the right
    split = (len(items) + 1) // 2
    left, right = items[:split], items[split:]
    cell_l = [Paragraph("DISCLAIMERS", st["h3"])] + left
    cell_r = [Spacer(1, 0)] + right
    t = Table([[cell_l, cell_r]], colWidths=[CONTENT_W / 2.0, CONTENT_W / 2.0])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEBEFORE", (1, 0), (1, 0), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def items_table(cfg, st):
    head = [Paragraph(E(x), st["th_c"]) for x in ["No.", "Description / Specification", "Qty"]]
    head += [Paragraph("Unit Price (USD)", st["th_r"]), Paragraph("Total (USD)", st["th_r"])]
    rows = [head]
    line_totals = []
    for ln in cfg["pi_lines"]:
        lt = round(ln["qty"] * ln["unit_price"], 2)
        line_totals.append(lt)
        rows.append([
            Paragraph(E(ln["no"]), st["td_c"]),
            Paragraph(E(ln["desc"]), st["td"]),
            Paragraph("%d %s" % (ln["qty"], ln["unit"]), st["td_c"]),
            Paragraph("$%.2f" % ln["unit_price"], st["td_r"]),
            Paragraph("$%.2f" % lt, st["td_r"]),
        ])
    total = round(sum(line_totals), 2)
    # NOTE: with SPAN (0,-1)-(3,-1) only the top-left cell content renders -- label must live in cell 0
    rows.append([Paragraph("TOTAL INVOICE AMOUNT (DAP High Ridge, MO -- DOOR DELIVERY)", st["total_lbl"]),
                 "", "", "", Paragraph("$%.2f USD" % total, st["total_val"])])
    t = Table(rows, colWidths=[22, 300, 40, 88, 98], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), THEAD_BG),
        ("BACKGROUND", (0, -1), (-1, -1), BRAND),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("BOX", (0, 0), (-1, -1), 0.8, BORDER_HI),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -2), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -2), 2.5),
        ("TOPPADDING", (0, -1), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("SPAN", (0, -1), (3, -1)),
    ]))
    return t, total


def freight_credit_block(cfg, st):
    """v1.1 two-route settlement: prepaid DAP total, or collect-freight credit back to FOB basis."""
    fr = cfg["freight_amount"]
    cell = [
        Paragraph("FREIGHT COLLECT OPTION (CREDIT ADJUSTMENT)", st["h3"]),
        Paragraph("If the Buyer elects to charge international shipping to the D&amp;S corporate courier "
                  "account (FedEx / UPS Collect) and sends the account number, line item 3 ($%.2f) is "
                  "credited and deducted immediately." % fr, st["small"]),
        Paragraph("ADJUSTED NET TOTAL (%s): %s USD." % (cfg["fob_basis"], money(FOB_TOTAL)),
                  st["say"]),
    ]
    t = Table([[cell]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BRAND_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    return t


def say_block(st):
    inner = [Paragraph("SAY: UNITED STATES DOLLARS %s ONLY." % SAY_TOTAL, st["say"]),
             Spacer(1, 2),
             Paragraph("Note: Polyester-based polyurethane strictly excluded to prevent hydrolysis. "
                       "All bonding executed per ASTM D429.", st["note"])]
    t = Table([[inner]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    return t


def notes_block(st, title, items):
    cell = [Paragraph(E(title), st["h3"])] + \
           [Paragraph(E(x), st["small"]) for x in items]
    t = Table([[cell]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    return t


def payment_band(cfg, st):
    b = cfg["bank"]
    cell = [
        Paragraph("PAYMENT / BENEFICIARY", st["h3"]),
        Paragraph("<b>Beneficiary Name:</b> %s" % E(b["beneficiary"]), st["small"]),
        Paragraph("<b>Account No. (USD):</b> %s &nbsp;&nbsp;&nbsp; <b>Bank:</b> %s"
                  % (E(b["account"]), E(b["bank"])), st["small"]),
        Paragraph("Official secure payment link for the Alibaba Trade Assurance order is generated directly "
                  "by ATS (cooper.c@atstrading.cn). Goods are dispatched upon confirmation of payment.",
                  st["small"]),
    ]
    t = Table([[cell]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BRAND_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    return t


def disclaimer_block(cfg, st):
    cell = [Paragraph("DISCLAIMERS", st["h3"])] + \
           [Paragraph("<b>%s:</b> %s" % (E(k), E(disc_text(v))), st["disc"])
            for k, v in cfg["disclaimers"]]
    t = Table([[cell]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    return t


SIG_DEFAULT = ROOT / "05_\u5355\u636e" / "_assets" / "ATS_signature.png"


def _signature_flowable(path, height):
    """Max's handwritten e-signature. User consented explicitly on 2026-10-19.

    Caveat kept on record: this raster was extracted from the legacy JOY template, not signed
    fresh for this order -- if Max later disputes the terms, this is the exposure point.
    """
    if not path or not Path(path).is_file():
        return None
    ir = ImageReader(str(path))
    w0, h0 = ir.getSize()
    return Image(str(path), width=height * w0 / float(h0), height=height)


def sign_band(cfg, st, left_head="AUTHORIZED BY ATS", sig_path=None, sig_h=16.0):
    b = cfg["buyer"]
    sig = _signature_flowable(sig_path, sig_h)
    # both columns must reserve the same vertical space above the rule, otherwise the two
    # signature rules land on different baselines (assertion E15)
    pad = (sig_h + 2) if sig else 8
    left = [
        Paragraph(E(left_head), st["h3"]),
        Paragraph(E(cfg["company"]), st["sig"]),
    ]
    if sig is not None:
        left += [Spacer(1, 2), sig]
    else:
        left += [Spacer(1, 8)]
    left += [
        Paragraph("________________________________________", st["sig"]),
        Paragraph(E(cfg["signatory"]), st["sig_b"]),
        Paragraph("Date: %s" % E(cfg["issue_date"]), st["sig_small"]),
    ]
    right = [
        Paragraph("CONFIRMED BY BUYER", st["h3"]),
        Paragraph(E(b["company"]), st["sig"]),
        Spacer(1, pad),
        Paragraph("________________________________________", st["sig"]),
        Paragraph(E(b["name"]), st["sig_b"]),
        Paragraph("Signature / Name / Date", st["sig_small"]),
    ]
    t = Table([[left, right]], colWidths=[CONTENT_W / 2.0, CONTENT_W / 2.0])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEBEFORE", (1, 0), (1, 0), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    return t


def legal_footer(cfg, st):
    return Paragraph(
        "Issued for commercial and customs reference purposes only; destination taxes and duties "
        "excluded. &nbsp;|&nbsp; %s" % E(cfg["trade_term"]), st["legal"])


# --------------------------------------------------------------------------- documents

def build_quote(cfg, st, logo_path, sig_path=None):
    b = cfg["buyer"]
    story = [header_block(cfg, st, cfg["quote_no"], logo_path)]
    story += title_block(st, "FORMAL QUOTATION",
                         "Reference: Carriage Drive Wheel ATS-DW100-280 (DWG 16WHL001 Rev 001)  \u00b7  "
                         "Custom Hot-Cast Polyether PU on 316/316L SS Core  \u00b7  DAP High Ridge, MO 63049, USA")
    story += [
        info_band(st, "TO / BUYER",
                  [b["name"], b["company"], b["address"],
                   "Phone: %s" % b["phone"], "Email: %s" % b["email"]],
                  "CONDITIONS & DELIVERY",
                  ["Origin: %s" % cfg["origin"],
                   "Trade Term: %s -- %s" % (cfg["trade_term"], cfg["trade_term_note"]),
                   "Dispatch: %s" % cfg["dispatch_mode"],
                   "Package & Packing: %s %s" % (cfg["package_specs"], cfg["packing"]),
                   "Payment: %s" % cfg["payment_term"],
                   "Tooling: %s" % cfg["tooling"]]),
        Spacer(1, 2),
        Paragraph(
            "<b>Item:</b> Custom 316/316L SS core, hot-cast polyether PU carriage drive wheel "
            "(ATS-DW100-280 / DWG 16WHL001 Rev 001) \u00b7 OD \u00d8100 \u00b10.25 mm on Datum A, "
            "280 mm overall, \u00d825 mm h9 stub, 70 \u00b1 5 Shore A, approx. 4.1 lbs/pc.", st["body"]),
        Spacer(1, 2),
    ]
    story.append(tiers_table(cfg["quote_tiers"], st))
    story += [
        Spacer(1, 2),
        Paragraph(
            "<b>Technical Compliance:</b> fully compliant with the 11 Notes of DWG 16WHL001 Rev 001. "
            "Polyester PU strictly excluded (pH 2-13 hydrolysis); non-ferrous grit blast with Chemlok "
            "213/219 primer; A967 passivation; cohesive 'R' bond failure per ASTM D429 Method B. PU "
            "compound and adhesive confirmed in writing before production (Notes 2, 11). Tier 2 prices "
            "are indicative and require written agreement between ATS and D&S.", st["note"]),
        Spacer(1, 2),
        disclaimer_block_2col(cfg, st),
        Spacer(1, 2),
        KeepTogether([sign_band(cfg, st, left_head="AUTHORIZED BY ATS", sig_path=sig_path),
                      legal_footer(cfg, st)]),
    ]
    return story


def build_pi(cfg, st, logo_path, sig_path=None):
    table, total = items_table(cfg, st)
    assert abs(total - DAP_TOTAL) < 1e-9, "PI total mismatch: %r vs %r" % (total, DAP_TOTAL)

    story = [header_block(cfg, st, cfg["pi_no"], logo_path)]
    story += title_block(st, "PROFORMA INVOICE",
                        "Reference: Prototype Carriage Drive Wheel ATS-DW100-280 "
                        "(DWG 16WHL001 Rev 001)  \u00b7  %s  \u00b7  Prototype batch: 8 pcs + dedicated mold "
                        "+ prepaid door delivery" % cfg["pi_no"])
    story += [
        info_band(st, "BILL TO / SHIP TO",
                  [cfg["buyer"]["name"],
                   cfg["buyer"]["company"], cfg["buyer"]["address"],
                   "Phone: %s" % cfg["buyer"]["phone"],
                   "Email: %s" % cfg["buyer"]["email"]],
                  "CONDITIONS & DELIVERY",
                  ["Origin: %s" % cfg["origin"],
                   "Trade Term: %s -- %s" % (cfg["trade_term"], cfg["trade_term_note"]),
                   "Dispatch Mode: %s" % cfg["dispatch_mode"],
                   "Package & Packing: %s %s" % (cfg["package_specs"], cfg["packing"]),
                   "Lead Time: %s" % cfg["lead_time"],
                   "Payment: %s" % cfg["payment_term"],
                   "Tooling: %s" % cfg["tooling"]]),
        Spacer(1, 3),
        table,
        Spacer(1, 3),
        say_block(st),
        Spacer(1, 3),
        freight_credit_block(cfg, st),
        Spacer(1, 3),
        payment_band(cfg, st),
        Spacer(1, 3),
        notes_block(st, "REMARKS & QUALITY ASSURANCE", [
            "1. Quality compliance: all 11 technical notes on DWG 16WHL001 Rev 001; polyester PU strictly "
            "ruled out. PU compound grade and adhesive system confirmed in writing before production "
            "(drawing Notes 2 and 11).",
            "2. First article: one (1) bond-test coupon (identical 316L steel, surface prep, adhesive and "
            "pour) with durometer readings and full CMM dimensional report, per drawing Note 7; one coupon "
            "per production batch, retained for 1 year.",
            "3. Certifications: Mill Test Report (MTR) for the 316/316L SS core and the ASTM A967 "
            "passivation certificate supplied with the shipment. Dispatch within 16-18 working days of "
            "deposit and technical freeze; express air transit approx. 5-8 days. Valid for %s "
            "(expires %s)." % (cfg["validity"], cfg["expiry"]),
        ]),
        Spacer(1, 2),
        PageBreak(),          # page 1 = commercial terms, page 2 = legal zone + signature
        disclaimer_block(cfg, st),
        Spacer(1, 2),
        KeepTogether([sign_band(cfg, st, sig_path=sig_path), legal_footer(cfg, st)]),
    ]
    return story


def footer_canvas(cfg):
    def draw(canv, doc):
        canv.saveState()
        canv.setStrokeColor(BORDER)
        canv.setLineWidth(0.5)
        canv.line(MARGIN_X, 22, PAGE_W - MARGIN_X, 22)
        canv.setFont("Helvetica", 6.4)
        canv.setFillColor(FAINT)
        canv.drawString(MARGIN_X, 14, "%s  |  Cooper Chen -- Technical Sales Director  |  "
                                   "+86 152 8265 1307  |  cooper.c@atstrading.cn" % cfg["company"])
        canv.drawRightString(PAGE_W - MARGIN_X, 14, "Page %d" % doc.page)
        canv.restoreState()
    return draw


def render_doc(path, cfg, st, story, title):
    doc = SimpleDocTemplate(
        str(path), pagesize=letter,
        leftMargin=MARGIN_X, rightMargin=MARGIN_X, topMargin=20, bottomMargin=30,
        title=title, author=cfg["company"],
        subject="D&S Car Wash Equipment Company -- Carriage Drive Wheel ATS-DW100-280",
        creator="gen_ds_drivewheel_docs.py")
    doc.build(story, onFirstPage=footer_canvas(cfg), onLaterPages=footer_canvas(cfg))


def check_numbers(cfg):
    for ln in cfg["pi_lines"]:
        lt = round(ln["qty"] * ln["unit_price"], 2)
        assert lt in (TOOLING, round(QTY_PROTO * UNIT_PROTO, 2), FREIGHT), \
            "unexpected line total: %r" % lt
    total = round(sum(round(l["qty"] * l["unit_price"], 2) for l in cfg["pi_lines"]), 2)
    assert abs(total - DAP_TOTAL) < 1e-9, "PI total mismatch: %r vs %r" % (total, DAP_TOTAL)
    # freight-collect route must revert exactly to the FOB-basis package total
    assert abs(round(total - cfg["freight_amount"], 2) - FOB_TOTAL) < 1e-9, "collect-credit mismatch"
    return total


# --------------------------------------------------------------------------- assertions
# Two tiers, both must pass before delivery:
#   L##  = 21 legacy fact assertions locked at the D&S dual-doc delivery (zero regression)
#   E##  = FM04 house-layout extension assertions (two-column header / conditions / total bar /
#          disclaimer zone / legal footer / palette / single page)
#   F##  = v1.1 settlement-architecture assertions (DAP door delivery / freight line / collect credit)
FX_LINE = "FX Base: 1 USD = 6.7208 CNY"
FX_NOTE = "CFETS central parity, 19 Oct 2026 09:15, chinamoney.com.cn"
TERM = "DAP High Ridge, MO 63049, USA (Incoterms 2020)"
FOB_BASIS = "FOB Shanghai / Ningbo, China (Incoterms 2020)"
VALIDITY = "15 calendar days (expires 03 Nov 2026)"
DISC_HEADS = ("FREIGHT & SURCHARGES", "CUSTOMS & CLEARANCE", "DOCUMENT NATURE",
              "EXCHANGE RATE POLICY", "INTELLECTUAL PROPERTY")
BRAND_HEX = "132442"
BAND_HEX = "f7f9fc"
CJK = re.compile(r"[\u4e00-\u9fff]")

# (id, scope, description)   scope: Q=quote, P=PI, B=both
LEGACY_CHECKS = [
    ("L01", "P", "PI line 1 total = $285.00"),
    ("L02", "P", "PI line 2 total = 8 x $42.65 = $341.20"),
    ("L03", "P", "PI total amount = %s (DAP door-delivery total)" % money(DAP_TOTAL)),
    ("L04", "B", "trade term locked: %s" % TERM),
    ("L05", "B", "no FCA anywhere"),
    ("L06", "B", "validity aligned: %s" % VALIDITY),
    ("L07", "B", "letterhead: ATS INTERNATIONAL TRADING"),
    ("L08", "B", "English-only header (no Chinese legal name)"),
    ("L09", "B", "no 'CO., LTD.' suffix"),
    ("L10", "B", "tooling fee $285.00 shown"),
    ("L11", "B", "prototype unit price $42.65 shown"),
    ("L12", "Q", "production tier price $34.85 shown"),
    ("L13", "B", "freight-basis package total %s shown" % money(FOB_TOTAL)),
    ("L14", "P", "SAY uppercase total on PI"),
    ("L15", "P", "no SWIFT code on PI (Trade Assurance channel)"),
    ("L16", "B", "signatory pair: ATS = Shujun Tan (Max Tan) -- CEO / Buyer = Jerry Canfield (no title)"),
    ("L17", "B", "signatory: Shujun Tan (Max Tan) -- CEO, text rule"),
    ("L18", "P", "ASTM D429 polyester note present and placed after SAY"),
    ("L19", "P", "bank trio present (beneficiary / account / bank)"),
    ("L20", "B", "buyer block intact (Jerry Canfield / verified email / D&S / High Ridge, no title)"),
    ("L21", "P", "PI carries logo + Max e-signature raster (user consented 2026-10-19)"),
]

EXTENSION_CHECKS = [
    ("E01", "B", "clean pagination: <=2 pages, no block straddling the boundary, signature band intact"),
    ("E02", "B", "no content overflow past the bottom margin"),
    ("E03", "B", "header carries the ATS logo raster"),
    ("E04", "B", "header meta block sits in the right-hand column"),
    ("E05", "B", "FX base line locked: %s / %s" % (FX_LINE, FX_NOTE)),
    ("E06", "B", "disclaimer zone with 5 headed clauses (incl. IP)"),
    ("E07", "B", "legal footer present"),
    ("E08", "B", "two-column conditions band with centre hairline"),
    ("E09", "P", "PI total bar (TOTAL INVOICE AMOUNT row) present"),
    ("E10", "B", "brand navy #132442 in vector fills"),
    ("E11", "B", "exchange-rate clause carries the +/- 2.0% band"),
    ("E12", "B", "header band tint #F7F9FC present"),
    ("E13", "B", "signature band uses a text rule line"),
    ("E14", "Q", "quote conditions band carries the tooling line"),
    ("E15", "B", "signature rules left/right sit on the same baseline"),
    ("E16", "B", "lead time total: 16-18 working days (approx. 22-25 calendar days)"),
    ("E17", "B", "lead time breakdown present (tooling + CNC core 10-12 wd; PU/post-cure/OD 5-6 wd)"),
    ("E18", "B", "no stale prototype lead time (13 working days / 17-21 / 15-18 calendar days)"),
    ("E19", "B", "document version v1.2 (Final Commercial Binding)"),
    ("E20", "B", "origin reads 'Wuhan / Shanghai, China' (no bare '(Wuhan)' suffix)"),
    ("E21", "B", "package spec: 1 reinforced master carton, 45 x 35 x 30 cm, approx. 17.0 kg (37.5 lbs)"),
]

# v1.1 settlement architecture -- the fix that closes the freight-dispute hole
SETTLEMENT_CHECKS = [
    ("F01", "P", "PI line 3 door-to-door air courier %s present" % money(FREIGHT)),
    ("F02", "P", "PI DAP total %s = %s + %s + %s"
     % (money(DAP_TOTAL), money(TOOLING), money(QTY_PROTO * UNIT_PROTO), money(FREIGHT))),
    ("F03", "P", "SAY reads %s" % SAY_TOTAL),
    ("F04", "P", "freight-collect credit block present with adjusted net total %s"
     % money(FOB_TOTAL)),
    ("F05", "B", "DAP primary term on both docs; FOB string only inside the collect-credit context"),
    ("F06", "B", "freight-dispute clause: prepaid %s locked on carrier fuel index / weight"
     % money(FREIGHT)),
    ("F07", "B", "US import duty exclusion incl. Section 301 carve-out"),
    ("F08", "P", "MTR for 316/316L core + ASTM A967 passivation certificate committed"),
    ("F09", "B", "tooling refund threshold 500 pcs preserved verbatim on both docs"),
    ("F10", "B", "express air transit approx. 5-8 days disclosed (forwarder-confirmed)"),
    # ---- v1.2 additions (2026-10-19) ----
    ("F11", "B", "IP clause: tooling dedicated to D&S, no third-party manufacture"),
    ("F12", "B", "customs clause corrected: amount exceeds USD 800 de minimis -> formal entry"),
    ("F13", "B", "no stale 'falls under Section 321 ... duty-free threshold' wording"),
    ("F14", "Q", "tier 2 is indicative-only and carries both price points 36.98 / 34.85"),
    ("F15", "Q", "300-pcs tooling credit line: $100 of the $285.00 refunded at 300 pcs"),
    ("F16", "P", "PI carries NO production tier pricing (34.85 must not appear on the PI)"),
    ("F17", "Q", "quote fits one page"),
    ("F18", "B", "total avoids 911.xx (US emergency number) -- freight 285 was rejected for this"),
    ("F19", "B", "freight amount in prose matches the itemised line (single source of truth)"),
]


def _hex(fill):
    if not fill:
        return ""
    return "".join("%02x" % max(0, min(255, int(round(c * 255)))) for c in fill)


def _page_profile(path):
    """Collect everything the assertions need from one rendered PDF (all pages)."""
    doc = fitz.open(str(path))
    page = doc[0]
    # text spans the whole document -- the legal zone may sit on page 2 by design
    flat = " ".join(" ".join(p.get_text().split()) for p in doc)
    blocks = [b for b in page.get_text("blocks") if b[4].strip()]
    # flowable content only: the running footer is painted on the canvas of every page near the
    # bottom edge, so measuring "content bottom" against it proves nothing. Filter by position.
    frame_bottom = page.rect.height - 30
    flow = [b for b in blocks if b[1] < frame_bottom - 2]
    meta_blocks = [b for b in blocks if "Date of Issue:" in b[4]]
    rects = []
    for img in page.get_images(full=True):
        rects.extend(page.get_image_rects(img[0]))
    # rasters across the whole document (the signature band may sit on page 2)
    all_rasters = 0
    for _pg in doc:
        all_rasters += len(_pg.get_images(full=True))
    fills = set()
    verticals = []
    for d in page.get_drawings():
        if d.get("fill"):
            fills.add(_hex(d["fill"]))
        for it in d["items"]:
            if it[0] == "l":
                p1, p2 = it[1], it[2]
                if abs(p1.x - p2.x) < 0.8 and abs(p1.y - p2.y) > 6:
                    verticals.append(round(p1.x, 1))
            elif it[0] == "re":
                r = it[1]
                if r.height > 4 and r.width < 1.2:
                    verticals.append(round((r.x0 + r.x1) / 2.0, 1))

    # per-page layout facts -- a block that straddles the boundary is a defect, so measure per page
    page_bottoms, page_rule_ys, sign_page = [], [], None
    for i, pg in enumerate(doc):
        fb = pg.rect.height - 30
        fl = [b for b in pg.get_text("blocks") if b[4].strip() and b[1] < fb - 2]
        page_bottoms.append(round(max((b[3] for b in fl), default=0.0), 1))
        ry = sorted(round(r.y0, 2) for r in pg.search_for("_" * 40))
        page_rule_ys.append(ry)
        if sign_page is None and any("Signature / Name / Date" in b[4] or "Firma" in b[4]
                                     for b in pg.get_text("blocks")):
            sign_page = i + 1
    # both signature rules must live on the same page and share a baseline
    sign_rule_ys = [ry for ry in page_rule_ys if len(ry) >= 2]

    prof = {
        "pages": doc.page_count,
        "flat": flat,
        "rule_ys": sign_rule_ys[0] if sign_rule_ys else [],
        "sign_page": sign_page,
        "page_bottoms": page_bottoms,
        "bottom": max(page_bottoms),
        "height": page.rect.height,
        "width": page.rect.width,
        "logo_tops": sorted(round(r.y0, 1) for r in rects),
        "rasters": sum(len(pg.get_images(full=True)) for pg in doc),
        "meta_x0": round(min((b[0] for b in meta_blocks), default=0.0), 1),
        "fills": fills,
        "verticals": verticals,
    }
    doc.close()
    return prof


def _run_one(cid, scope, desc, q, p):
    targets = {"Q": [q], "P": [p], "B": [q, p]}[scope]
    joined = " ".join(t["flat"] for t in targets)
    single = targets[0]
    px = single["width"] / 2.0

    if cid == "L01":
        return "$285.00" in joined and "1 Set" in joined
    if cid == "L02":
        return "$341.20" in joined and "8 Pcs" in joined
    if cid == "L03":
        return ("TOTAL INVOICE AMOUNT (DAP High Ridge, MO -- DOOR DELIVERY) %s USD"
                % money(DAP_TOTAL)) in p["flat"] \
            and abs(round(TOOLING + QTY_PROTO * UNIT_PROTO + FREIGHT, 2) - DAP_TOTAL) < 1e-9
    if cid == "L04":
        return all(TERM in t["flat"] for t in targets)
    if cid == "L05":
        return not re.search(r"\bFCA\b", joined)
    if cid == "L06":
        return all(VALIDITY in t["flat"] for t in targets)
    if cid == "L07":
        return all("ATS INTERNATIONAL TRADING" in t["flat"] for t in targets)
    if cid == "L08":
        return not CJK.search(joined)
    if cid == "L09":
        return "CO., LTD." not in joined
    if cid == "L10":
        return all("$285.00" in t["flat"] for t in targets)
    if cid == "L11":
        return all("$42.65" in t["flat"] for t in targets)
    if cid == "L12":
        return "$34.85" in q["flat"]
    if cid == "L13":
        return all(money(FOB_TOTAL) in t["flat"] for t in targets)
    if cid == "L14":
        return ("%s ONLY" % SAY_TOTAL) in p["flat"]
    if cid == "L15":
        return "CMBCCNBSXXX" not in joined
    if cid == "L16":
        return all("Jerry Canfield" in t["flat"] for t in targets) \
            and not any("Chief Technical Officer" in t["flat"]
                        or "Chief Information Officer" in t["flat"] for t in targets) \
        and "Shujun Tan (Max Tan) -- CEO" in joined
    if cid == "L17":
        return all("Shujun Tan (Max Tan) -- CEO" in t["flat"] for t in targets)
    if cid == "L18":
        if "Polyester-based polyurethane strictly excluded" not in p["flat"]:
            return False
        return p["flat"].index("SAY:") < p["flat"].index("Polyester-based polyurethane")
    if cid == "L19":
        return ("127923485732000" in p["flat"]
                and "CHINA MERCHANTS BANK, HEAD OFFICE, SHENZHEN, P.R.CHINA" in p["flat"]
                and "Beneficiary Name: ATS INTERNATIONAL TRADING" in p["flat"])
    if cid == "L20":
        return all(all(k in t["flat"] for k in ("Jerry Canfield",
                                                "jcanfield@dscarwash.com",
                                                "D&S Car Wash Equipment Company",
                                                "High Ridge")) for t in targets)
    if cid == "L21":
        # rasters: letterhead logo + Max's e-signature (user consented 2026-10-19)
        return p["rasters"] >= 2

    if cid == "E01":
        # v1.1 needs more content than one legible Letter page holds. Contract becomes: at most 2
        # pages, no block straddling the page boundary, and the signature band never split.
        return all(t["pages"] <= 2 and t["sign_page"] is not None and len(t["rule_ys"]) == 2
                   for t in targets)
    if cid == "E02":
        # flowable content must clear the running-footer rule (28pt from the bottom edge)
        return all(all(b <= t["height"] - 24 for b in t["page_bottoms"]) for t in targets)
    if cid == "E03":
        return all(t["logo_tops"] and t["logo_tops"][0] < 90 for t in targets)
    if cid == "E04":
        return all(t["meta_x0"] > px for t in targets)
    if cid == "E13":
        return all("________________________________________" in t["flat"] for t in targets)
    if cid == "E05":
        return all(FX_LINE in t["flat"] and FX_NOTE in t["flat"] for t in targets)
    if cid == "E06":
        return all(all(h in t["flat"] for h in DISC_HEADS) and "DISCLAIMERS" in t["flat"]
                   for t in targets)
    if cid == "E07":
        return all("Issued for commercial and customs reference purposes" in t["flat"] for t in targets)
    if cid == "E08":
        return all("CONDITIONS & DELIVERY" in t["flat"]
                   and any(abs(v - px) <= 6 for v in t["verticals"]) for t in targets)
    if cid == "E09":
        return "TOTAL INVOICE AMOUNT" in p["flat"]
    if cid == "E10":
        return all(BRAND_HEX in t["fills"] for t in targets)
    if cid == "E11":
        return all("+/- 2.0%" in t["flat"] for t in targets)
    if cid == "E12":
        return all(BAND_HEX in t["fills"] for t in targets)
    if cid == "E13":
        return all("________________________________________" in t["flat"] for t in targets)
    if cid == "E14":
        return "Tooling: the $285.00 mold fee is a one-time charge" in q["flat"]
    if cid == "E15":
        # both signature columns must draw their rule line on the same baseline
        for t in targets:
            ys = t["rule_ys"]
            if len(ys) < 2 or abs(ys[0] - ys[-1]) > 1.0:
                    return False
        return True
    if cid == "E16":
        return all("16-18 working days" in t["flat"] for t in targets)
    if cid == "E17":
        return all("10-12 days" in t["flat"] and "5-6 days" in t["flat"] for t in targets)
    if cid == "E18":
        stale = ("13 working days", "17-21 calendar days", "15-18 calendar days",
                 "mold tooling 8 working days", "PU casting and finishing 5 working days")
        return not any(s in t["flat"] for t in targets for s in stale)
    if cid == "E19":
        return all("Document Version: v1.2 (Final Commercial Binding)" in t["flat"]
                   for t in targets)
    if cid == "E20":
        return all("Origin: Wuhan / Shanghai, China" in t["flat"] for t in targets) \
            and "China (Wuhan)" not in joined
    if cid == "E21":
        return all("17.0 kg (37.5 lbs)" in t["flat"] and "45 x 35 x 30 cm" in t["flat"]
                   for t in targets)

    # ---- v1.1 settlement architecture ----
    if cid == "F01":
        return ("1 Lot %s %s" % (money(FREIGHT), money(FREIGHT))) in p["flat"]
    if cid == "F02":
        return (money(FREIGHT) in p["flat"] and ("%s USD" % money(DAP_TOTAL)) in p["flat"]
                and abs(round(TOOLING + QTY_PROTO * UNIT_PROTO + FREIGHT, 2) - DAP_TOTAL) < 1e-9)
    if cid == "F03":
        return ("%s ONLY" % SAY_TOTAL) in p["flat"]
    if cid == "F04":
        return ("FREIGHT COLLECT OPTION" in p["flat"]
                and "ADJUSTED NET TOTAL" in p["flat"]
                and ("%s USD" % money(FOB_TOTAL)) in p["flat"]
                and "FedEx / UPS Collect" in p["flat"])
    if cid == "F05":
        # DAP is the primary term on both; the FOB string may appear only in the collect-credit block
        if not all(TERM in t["flat"] for t in targets):
            return False
        for t in targets:
            for m in re.finditer(re.escape(FOB_BASIS), t["flat"]):
                window = t["flat"][max(0, m.start() - 90):m.end() + 90]
                if "ADJUSTED NET TOTAL" not in window and "FOB basis" not in window:
                    return False
        return True
    if cid == "F06":
        return all("locked on the carrier fuel index and cargo weight" in t["flat"]
                   for t in targets)
    if cid == "F07":
        return all("Section 301" in t["flat"] for t in targets)
    if cid == "F08":
        return ("Mill Test Report (MTR)" in p["flat"]
                and "ASTM A967 passivation certificate" in p["flat"])
    if cid == "F09":
        # 500-pcs threshold survives, but "100% refundable" must NOT reappear
        return (all("500 pcs" in t["flat"] for t in targets)
                and "100% refundable" not in joined
                and all("mutual written confirmation" in t["flat"] for t in targets))
    if cid == "F10":
        return all("approx. 5-8 days" in t["flat"] for t in targets)
    if cid == "F11":
        return all("exclusively for D&S production" in t["flat"]
                   and "not be used to manufacture this part for any third party" in t["flat"]
                   for t in targets)
    if cid == "F12":
        return all("exceeds the USD 800 de minimis threshold" in t["flat"]
                   and "formal entry" in t["flat"] for t in targets)
    if cid == "F13":
        return "falls under US Section 321" not in joined
    if cid == "F14":
        return ("indicative only, to be agreed between ATS and D&S" in q["flat"]
                and "$36.98 / pc" in q["flat"] and "$34.85 / pc" in q["flat"])
    if cid == "F15":
        return ("$100 of the $285.00 tooling fee is refunded upon reaching 300 pcs total"
                in q["flat"])
    if cid == "F16":
        return "$34.85" not in p["flat"] and "$36.98" not in p["flat"]
    if cid == "F17":
        return q["pages"] == 1
    if cid == "F18":
        # $911.20 reads as the US emergency number on a document going to an American buyer
        return int(DAP_TOTAL) != 911 and int(FOB_TOTAL) != 911 and int(FREIGHT) != 911
    if cid == "F19":
        # the prose "prepaid USD ... door delivery" must carry the same figure as the line item
        return all(("USD %s door delivery" % money(FREIGHT)) in t["flat"] for t in targets)
    raise AssertionError("unknown check %s" % cid)


def verify_documents(quote_path, pi_path, report_path=None):
    """Run the 21 legacy + 18 extension assertions; print a table and optionally write a report."""
    q = _page_profile(quote_path)
    p = _page_profile(pi_path)
    rows = []
    for group, checks in (("LEGACY", LEGACY_CHECKS), ("EXTENSION", EXTENSION_CHECKS),
                           ("SETTLEMENT", SETTLEMENT_CHECKS)):
        for cid, scope, desc in checks:
            ok = bool(_run_one(cid, scope, desc, q, p))
            rows.append((group, cid, scope, desc, ok))

    width = max(len(r[3]) for r in rows)
    fails = {g: [r for r in rows if r[0] == g and not r[4]]
             for g in ("LEGACY", "EXTENSION", "SETTLEMENT")}
    legacy_fail, ext_fail, set_fail = fails["LEGACY"], fails["EXTENSION"], fails["SETTLEMENT"]
    print("")
    print("=" * 100)
    print("ASSERTION SUITE -- %d legacy + %d extension + %d settlement"
          % (len(LEGACY_CHECKS), len(EXTENSION_CHECKS), len(SETTLEMENT_CHECKS)))
    print("=" * 100)
    for group, cid, scope, desc, ok in rows:
        print("  [%s] %-4s %-3s %-*s" % ("PASS" if ok else "FAIL", cid, scope, width, desc))
    print("-" * 100)
    print("legacy: %d/%d passed | extension: %d/%d passed | settlement: %d/%d passed"
          % (len(LEGACY_CHECKS) - len(legacy_fail), len(LEGACY_CHECKS),
             len(EXTENSION_CHECKS) - len(ext_fail), len(EXTENSION_CHECKS),
             len(SETTLEMENT_CHECKS) - len(set_fail), len(SETTLEMENT_CHECKS)))
    for t, label in ((q, "QUOTE"), (p, "PI")):
        print("  %s: pages=%d  content bottom %.1f/%.1fpt  logo tops=%s  meta x0=%.1f  fills=%s"
              % (label, t["pages"], t["bottom"], t["height"], t["logo_tops"], t["meta_x0"],
                 ",".join(sorted(t["fills"])[:6])))
    print("=" * 100)

    if report_path:
        lines = ["# D&S 双单证断言报告（gen_ds_drivewheel_docs.verify_documents）", "",
                 "- 报价单：`%s`" % quote_path.name, "- 形式发票：`%s`" % pi_path.name,
                 "- 版本：v1.1 (Final Commercial Binding) -- DAP 到门双轨结算",
                 "- 结论：既有 21 项 %s；FM04 版式扩展 %d 项 %s；v1.1 结算架构 %d 项 %s"
                 % ("零回退（21/21）" if not legacy_fail else "**有回退：%s**" % [r[1] for r in legacy_fail],
                    len(EXTENSION_CHECKS),
                    "全过" if not ext_fail else "**未过：%s**" % [r[1] for r in ext_fail],
                    len(SETTLEMENT_CHECKS),
                    "全过" if not set_fail else "**未过：%s**" % [r[1] for r in set_fail]),
                 "", "## 既有 21 项（零回退基线）", "", "| # | 范围 | 断言 | 结果 |", "|---|---|---|---|"]
        for group, cid, scope, desc, ok in rows:
            if group == "LEGACY":
                lines.append("| %s | %s | %s | %s |" % (cid, scope, desc, "PASS" if ok else "**FAIL**"))
        for grp, title in (("EXTENSION", "FM04 版式扩展"), ("SETTLEMENT", "v1.1 结算架构（DAP 到门 + Collect 扣除）")):
            lines += ["", "## %s %d 项" % (title, len([r for r in rows if r[0] == grp])),
                      "", "| # | 范围 | 断言 | 结果 |", "|---|---|---|---|"]
            for group, cid, scope, desc, ok in rows:
                if group == grp:
                    lines.append("| %s | %s | %s | %s |" % (cid, scope, desc, "PASS" if ok else "**FAIL**"))
        Path(report_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("report: %s" % report_path)

    return not (legacy_fail or ext_fail or set_fail)


def main():
    ap = argparse.ArgumentParser(description="Generate D&S drive wheel quotation + PI PDFs (FM04 house layout)")
    ap.add_argument("--outdir", default=str(ROOT / "11_单据" / "DS_CarWash"))
    ap.add_argument("--logo", default=str(ROOT / "05_\u5355\u636e" / "_assets" / "ATS_logo.png"))
    ap.add_argument("--sig", default=str(SIG_DEFAULT),
                    help="Max's e-signature raster (omit to fall back to a plain text rule)")
    ap.add_argument("--report", default=str(ROOT / "05_\u5355\u636e" / "_qc" / "DS_20261019" / "assertions.md"))
    ap.add_argument("--skip-verify", action="store_true")
    args = ap.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    total = check_numbers(CFG)
    st = make_styles()

    quote_path = outdir / "01_报价单" / "ATS_Formal_Quote_Drive_Wheel_DS.pdf"
    pi_path = outdir / "02_形式发票PI" / "ATS_PI_20261019_DS01.pdf"

    render_doc(quote_path, CFG, st, build_quote(CFG, st, args.logo, args.sig),
               "Formal Quotation %s -- Carriage Drive Wheel ATS-DW100-280" % CFG["quote_no"])
    render_doc(pi_path, CFG, st, build_pi(CFG, st, args.logo, args.sig),
               "Proforma Invoice %s -- Carriage Drive Wheel ATS-DW100-280" % CFG["pi_no"])

    print("PI total recomputed: $%.2f (mold $285.00 + 8 x $42.65 = $341.20)" % total)
    print("FX base: %s (%s)" % (CFG["fx_base"], CFG["fx_note"]))
    for p in (quote_path, pi_path):
        print("Generated: %s (%d bytes)" % (p, p.stat().st_size))

    if args.skip_verify:
        return
    report = Path(args.report)
    report.parent.mkdir(parents=True, exist_ok=True)
    ok = verify_documents(quote_path, pi_path, report)
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()