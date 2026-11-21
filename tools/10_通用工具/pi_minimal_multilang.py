#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pi_minimal_multilang.py —— 极简形式发票（PI）三语 × 双格式生成器

用途：给单个客户出一张「EXW + 预付一部分」的极简 PI，同时产出
      Excel（.xlsx）与 PDF 两种载体，各支持 zh / en / it 三语。

设计要点：
  1) 数据与版式分离：改 CONFIG / LANG 即可换客户、换机型、换语言，不改渲染代码。
  2) 金额只为「分项 + 合计 + 预付/尾款」三行，且强制断言 预付+尾款 == 合计。
  3) 图片走真实资产：公司 logo、产品尺寸示意图（由 draw_dimension_drawing 生成），
     不引用任何第三方厂家图。
  4) 一页硬约束：PDF 渲染后断言最终 y 坐标未越过下边距。

用法：
  python -X utf8 tools/pi_minimal_multilang.py --out <目录>

依赖：reportlab / openpyxl / Pillow
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, Side
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

# ----------------------------------------------------------------------------
# 1. 客户 / 单据配置（换单只改这里）
# ----------------------------------------------------------------------------

CONFIG = {
    "pi_no": "PI-ATS-20261106-IT02",
    "issue_date": "06 Nov 2026",
    "valid_until": "21 Nov 2026",
    "currency": "USD",
    "trade_term": "EXW Fujian, China",
    "trade_term_note": "Incoterms\u00ae 2020",
    "hs_code": "8464.10.00 (EU 8464 10 00 00 / CN export 8464101000)",
    "hs_code_short": "8464.10.00",
    "model": "HLSQ-650",
    "qty": 1,
    "unit_price": 32613.63,
    "deposit_ratio": 0.5,
    "lead_time_days": "30-40",
    "make": "ATS INTERNATIONAL TRADING",
    "make_cn": "武汉艾特斯进出口贸易有限公司",
    "address": (
        "Room 2, 9th Floor, Building 5, Plot B, Shimao Shili Xinghe "
        "(Residential & Commercial Project), No.27 Zuoling Avenue, "
        "East Lake High-tech Development Zone, Wuhan City, Hubei Province, P.R.China"
    ),
    "contact": "Cooper Chen  |  +86 152 8265 1307  |  cooper.c@atstrading.cn",
    "web": "www.atstrading.cn",
    "buyer_attn": "Patrick Lallai",
    "buyer_company": "ART & STONE di Lallai Patrick",
    "buyer_address": "Saluzzo (CN), Piedmont, Italy",
    "buyer_phone": "+39 339 820 3898",
    "bank_name": "CHINA MERCHANTS BANK, HEAD OFFICE, SHENZHEN, P.R.CHINA",
    "bank_acct": "127923485732000",
    "bank_swift": "CMBCCNBSXXX",
    "signer": "Cooper Chen",
    "signer_title": "Technical Sales Director",
}

# 价格派生
CONFIG["amount"] = round(CONFIG["unit_price"] * CONFIG["qty"], 2)
CONFIG["deposit"] = round(CONFIG["amount"] * CONFIG["deposit_ratio"], 2)
CONFIG["balance"] = round(CONFIG["amount"] - CONFIG["deposit"], 2)

# ----------------------------------------------------------------------------
# 2. 三语词条
# ----------------------------------------------------------------------------

LANG: dict[str, dict[str, str]] = {
    "en": {
        "title": "PROFORMA INVOICE",
        "subtitle": "Offer for stone bridge saw",
        "seller": "SELLER",
        "buyer": "BUYER",
        "pi_no": "PI No.",
        "issue_date": "Date of Issue",
        "valid_until": "Valid Until",
        "currency": "Currency",
        "trade_term": "Trade Terms",
        "hs_code": "HS Code (indicative)",
        "item": "Item",
        "desc": "Description of Goods",
        "qty": "Qty",
        "unit_price": "Unit Price",
        "amount": "Amount",
        "goods": "Stone bridge saw, monoblock type, hydraulic tilting table",
        "goods_sub": "Complete machine, 380V/50Hz, with 650 mm blade guard and laser guide",
        "total": "TOTAL EXW",
        "pay_title": "PAYMENT SCHEDULE",
        "deposit": "Deposit (50%) - to start production",
        "balance": "Balance (50%) - before shipment",
        "specs_title": "TECHNICAL SPECIFICATIONS",
        "specs": [
            ("Model", "HLSQ-650"),
            ("Type", "Monoblock bridge saw, no concrete foundation"),
            ("Max. blade diameter", "650 mm"),
            ("Working table", "3300 \u00d7 2000 mm"),
            ("Table tilting", "0-85\u00b0 hydraulic"),
            ("Max. cutting size", "3300 \u00d7 2000 \u00d7 100 mm"),
            ("Overall dimensions", "5750 \u00d7 3600 \u00d7 3400 mm"),
            ("Power supply", "380 V / 50 Hz / 3 phase"),
        ],
        "remarks_title": "REMARKS",
        "remarks": [
            "Price basis: EXW Fujian, China (Incoterms\u00ae 2020). Freight, insurance, export clearance and destination charges are for Buyer's account.",
            "Lead time: {lead} days after receipt of the deposit.",
            "Packing: seaworthy export packing, suitable for container shipment.",
            "Validity: 15 days from the date of issue.",
            "HS code: EU TARIC 8464 10 00 00 (sawing machines for working stone); China export code 8464101000 (circular saw for stone). Indicative only - final classification rests with the customs of destination.",
        ],
        "bank_title": "BENEFICIARY",
        "beneficiary": "Beneficiary",
        "bank": "Bank",
        "account": "Account No. (USD)",
        "swift": "SWIFT Code",
        "sign_seller": "Confirmed by ATS",
        "sign_buyer": "Confirmed by Buyer",
        "page_foot": "Page 1 / 1",
    },
    "it": {
        "title": "FATTURA PROFORMA",
        "subtitle": "Offerta per tagliatrice a ponte per pietra",
        "seller": "VENDITORE",
        "buyer": "ACQUIRENTE",
        "pi_no": "N. PI",
        "issue_date": "Data di emissione",
        "valid_until": "Valido fino al",
        "currency": "Valuta",
        "trade_term": "Resa",
        "hs_code": "Codice HS (indicativo)",
        "item": "N.",
        "desc": "Descrizione della merce",
        "qty": "Q.t\u00e0",
        "unit_price": "Prezzo unitario",
        "amount": "Importo",
        "goods": "Tagliatrice a ponte per pietra, tipo monoblocco, banco ribaltabile idraulico",
        "goods_sub": "Macchina completa, 380V/50Hz, con protezione disco 650 mm e laser di allineamento",
        "total": "TOTALE EXW",
        "pay_title": "PIANO DI PAGAMENTO",
        "deposit": "Acconto (50%) - per avviare la produzione",
        "balance": "Saldo (50%) - prima della spedizione",
        "specs_title": "SPECIFICHE TECNICHE",
        "specs": [
            ("Modello", "HLSQ-650"),
            ("Tipo", "Tagliatrice a ponte monoblocco, senza fondazione in cemento"),
            ("Diametro max disco", "650 mm"),
            ("Banco di lavoro", "3300 \u00d7 2000 mm"),
            ("Inclinazione banco", "0-85\u00b0 idraulica"),
            ("Dimensioni max di taglio", "3300 \u00d7 2000 \u00d7 100 mm"),
            ("Ingombro", "5750 \u00d7 3600 \u00d7 3400 mm"),
            ("Alimentazione", "380 V / 50 Hz / trifase"),
        ],
        "remarks_title": "NOTE",
        "remarks": [
            "Prezzo base: EXW Fujian, Cina (Incoterms\u00ae 2020). Trasporto, assicurazione, sdoganamento all'esportazione e spese a destino sono a carico dell'Acquirente.",
            "Tempi di consegna: {lead} giorni dal ricevimento dell'acconto.",
            "Imballo: imballo marittimo idoneo al trasporto in container.",
            "Validit\u00e0: 15 giorni dalla data di emissione.",
            "Codice HS: EU TARIC 8464 10 00 00 (macchine per segare la pietra); codice export cinese 8464101000. Solo indicativo: la classificazione definitiva spetta alla dogana di destinazione.",
        ],
        "bank_title": "BENEFICIARIO",
        "beneficiary": "Beneficiario",
        "bank": "Banca",
        "account": "Conto n. (USD)",
        "swift": "Codice SWIFT",
        "sign_seller": "Confermato da ATS",
        "sign_buyer": "Confermato dall'Acquirente",
        "page_foot": "Pagina 1 / 1",
    },
    "zh": {
        "title": "\u5f62\u5f0f\u53d1\u7968",
        "subtitle": "PROFORMA INVOICE",
        "seller": "\u5356\u65b9",
        "buyer": "\u4e70\u65b9",
        "pi_no": "\u53d1\u7968\u53f7",
        "issue_date": "\u5f00\u7968\u65e5\u671f",
        "valid_until": "\u6709\u6548\u671f\u81f3",
        "currency": "\u5e01\u79cd",
        "trade_term": "\u8d38\u6613\u672f\u8bed",
        "hs_code": "HS \u7f16\u7801\uff08\u53c2\u8003\uff09",
        "item": "\u5e8f\u53f7",
        "desc": "\u8d27\u7269\u63cf\u8ff0",
        "qty": "\u6570\u91cf",
        "unit_price": "\u5355\u4ef7",
        "amount": "\u91d1\u989d",
        "goods": "\u77f3\u6750\u6865\u5f0f\u5207\u5272\u673a\uff0c\u4e00\u4f53\u5f0f\uff0c\u6db2\u538b\u7ffb\u8f6c\u5de5\u4f5c\u53f0",
        "goods_sub": "\u6574\u673a\uff0c380V/50Hz\uff0c\u542b 650 mm \u952f\u7247\u62a4\u7f69\u4e0e\u6fc0\u5149\u5bf9\u7ebf",
        "total": "EXW \u5408\u8ba1",
        "pay_title": "\u4ed8\u6b3e\u8ba1\u5212",
        "deposit": "\u9884\u4ed8\u6b3e\uff0850%\uff09\u2014\u2014\u542f\u52a8\u751f\u4ea7",
        "balance": "\u5c3e\u6b3e\uff0850%\uff09\u2014\u2014\u53d1\u8fd0\u524d\u652f\u4ed8",
        "specs_title": "\u6280\u672f\u53c2\u6570",
        "specs": [
            ("\u578b\u53f7", "HLSQ-650"),
            ("\u7c7b\u578b", "\u4e00\u4f53\u5f0f\u6865\u5f0f\u5207\u5272\u673a\uff0c\u65e0\u9700\u6df7\u51dd\u571f\u57fa\u7840"),
            ("\u6700\u5927\u952f\u7247\u76f4\u5f84", "650 mm"),
            ("\u5de5\u4f5c\u53f0\u9762", "3300 \u00d7 2000 mm"),
            ("\u53f0\u9762\u7ffb\u8f6c", "0-85\u00b0 \u6db2\u538b"),
            ("\u6700\u5927\u5207\u5272\u5c3a\u5bf8", "3300 \u00d7 2000 \u00d7 100 mm"),
            ("\u5916\u5f62\u5c3a\u5bf8", "5750 \u00d7 3600 \u00d7 3400 mm"),
            ("\u7535\u6e90", "380 V / 50 Hz / \u4e09\u76f8"),
        ],
        "remarks_title": "\u5907\u6ce8",
        "remarks": [
            "\u4ef7\u683c\u6761\u6b3e\uff1aEXW \u4e2d\u56fd\u798f\u5efa\uff08Incoterms\u00ae 2020\uff09\u3002\u8fd0\u8f93\u3001\u4fdd\u9669\u3001\u51fa\u53e3\u62a5\u5173\u53ca\u76ee\u7684\u5730\u8d39\u7528\u7531\u4e70\u65b9\u627f\u62c5\u3002",
            "\u4ea4\u671f\uff1a\u6536\u5230\u9884\u4ed8\u6b3e\u540e {lead} \u5929\u3002",
            "\u5305\u88c5\uff1a\u9002\u5408\u96c6\u88c5\u7bb1\u8fd0\u8f93\u7684\u51fa\u53e3\u5305\u88c5\u3002",
            "\u6709\u6548\u671f\uff1a\u81ea\u5f00\u7968\u65e5\u8d77 15 \u5929\u3002",
            "HS \u7f16\u7801\uff1a\u6b27\u76df TARIC 8464 10 00 00\uff08\u77f3\u6750\u952f\u5e8a\uff09\uff1b\u4e2d\u56fd\u51fa\u53e3 8464101000\uff08\u5706\u76d8\u952f\uff09\u3002\u4ec5\u4f9b\u53c2\u8003\uff0c\u6700\u7ec8\u5f52\u7c7b\u4ee5\u76ee\u7684\u5730\u6d77\u5173\u4e3a\u51c6\u3002",
        ],
        "bank_title": "\u6536\u6b3e\u4fe1\u606f",
        "beneficiary": "\u6536\u6b3e\u4eba",
        "bank": "\u5f00\u6237\u884c",
        "account": "\u8d26\u53f7\uff08USD\uff09",
        "swift": "SWIFT \u4ee3\u7801",
        "sign_seller": "\u5356\u65b9\u786e\u8ba4",
        "sign_buyer": "\u4e70\u65b9\u786e\u8ba4",
        "page_foot": "\u7b2c 1 \u9875 / \u5171 1 \u9875",
    },
}

NAVY = HexColor("#132442")
GREY = HexColor("#666666")
LINE = HexColor("#C9D1DC")
BG = HexColor("#F4F6FA")


# ----------------------------------------------------------------------------
# 3. 产品尺寸示意图（无第三方图，纯矢量绘制）
# ----------------------------------------------------------------------------

def draw_dimension_drawing(out_png: Path) -> Path:
    w, h = 900, 600
    img = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(img)
    font_path = "C:/Windows/Fonts/msyh.ttc"
    f_num = ImageFont.truetype(font_path, 26)
    f_small = ImageFont.truetype(font_path, 22)
    ink = (19, 36, 66)
    dim = (120, 135, 160)

    # 地面
    d.line([(60, 470), (840, 470)], fill=(190, 198, 210), width=3)

    # 一体式底座
    d.rectangle([120, 430, 780, 470], outline=ink, width=4)

    # 工作台（右侧微倾，示意翻转）
    d.polygon([(150, 430), (560, 430), (600, 400), (190, 400)], outline=ink, width=4)
    # 台面斜向箭头
    d.line([(640, 415), (700, 350)], fill=ink, width=3)
    d.polygon([(700, 350), (688, 362), (706, 366)], fill=ink)

    # 立柱 + 横梁（龙门）
    d.rectangle([150, 250, 190, 400], outline=ink, width=4)
    d.rectangle([710, 250, 750, 400], outline=ink, width=4)
    d.rectangle([150, 215, 750, 255], outline=ink, width=4)

    # 切割头
    d.rectangle([420, 255, 500, 330], outline=ink, width=4)
    d.ellipse([440, 330, 490, 380], outline=ink, width=4)

    # 长度尺寸线 5750
    y = 520
    d.line([(120, 480), (120, y)], fill=dim, width=2)
    d.line([(780, 480), (780, y)], fill=dim, width=2)
    d.line([(120, y), (780, y)], fill=dim, width=2)
    d.polygon([(120, y), (138, y - 7), (138, y + 7)], fill=dim)
    d.polygon([(780, y), (762, y - 7), (762, y + 7)], fill=dim)
    d.text((400, y + 10), "5750 mm", font=f_num, fill=ink)

    # 高度尺寸线 3400
    x = 830
    d.line([(760, 215), (x, 215)], fill=dim, width=2)
    d.line([(760, 470), (x, 470)], fill=dim, width=2)
    d.line([(x, 215), (x, 470)], fill=dim, width=2)
    d.polygon([(x, 215), (x - 7, 233), (x + 7, 233)], fill=dim)
    d.polygon([(x, 470), (x - 7, 452), (x + 7, 452)], fill=dim)
    d.text((x - 96, 330), "3400", font=f_num, fill=ink)
    d.text((x - 96, 358), "mm", font=f_num, fill=ink)

    # 宽度标注（俯视提示）
    d.text((250, 500), "W 3600 mm (depth)", font=f_small, fill=ink)

    # 说明
    d.text((70, 560), "HLSQ-650  \u00b7  monoblock  \u00b7  dimension drawing (not to scale)",
           font=f_small, fill=(110, 120, 140))

    img.save(out_png, dpi=(200, 200))

    # 自动裁掉四周空白，让机器在 PI 里占满格位
    from PIL import ImageChops

    bg = Image.new("RGB", img.size, "white")
    bbox = ImageChops.difference(img, bg).getbbox()
    if bbox:
        pad = 12
        box = (
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(img.width, bbox[2] + pad),
            min(img.height, bbox[3] + pad),
        )
        img.crop(box).save(out_png, dpi=(200, 200))
    return out_png


# ----------------------------------------------------------------------------
# 4. PDF 渲染
# ----------------------------------------------------------------------------

def _font(lang: str) -> str:
    return "MSYH" if lang == "zh" else "Helvetica"


def _bold(lang: str) -> str:
    return "MSYH-B" if lang == "zh" else "Helvetica-Bold"


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("MSYH", "C:/Windows/Fonts/msyh.ttc", subfontIndex=0))
    pdfmetrics.registerFont(TTFont("MSYH-B", "C:/Windows/Fonts/msyhbd.ttc", subfontIndex=0))


def _wrap(text: str, font: str, size: float, max_w: float) -> list[str]:
    words = text.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if pdfmetrics.stringWidth(trial, font, size) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def render_pdf(lang: str, out_pdf: Path, logo: Path, draw_png: Path) -> float:
    t = LANG[lang]
    fn, fb = _font(lang), _bold(lang)
    pw, ph = A4
    M = 34.0
    c = canvas.Canvas(str(out_pdf), pagesize=A4)
    c.setTitle(f"{t['title']} {CONFIG['pi_no']}")
    c.setAuthor(CONFIG["make"])

    y = ph - M

    # --- 页眉
    c.drawImage(str(logo), M, y - 46, width=46, height=46, mask="auto")
    tx = M + 56
    c.setFillColor(NAVY)
    c.setFont(fb, 13)
    c.drawString(tx, y - 12, CONFIG["make"])
    c.setFont(fn, 8.5)
    c.setFillColor(GREY)
    if lang == "zh":
        c.drawString(tx, y - 25, CONFIG["make_cn"])
    c.setFont(fn, 7.2)
    addr_lines = _wrap(CONFIG["address"], fn, 7.2, pw - tx - M - 6)
    yy = y - (37 if lang == "zh" else 25)
    for ln in addr_lines:
        c.drawString(tx, yy, ln)
        yy -= 9
    c.drawString(tx, yy - 1, CONFIG["contact"])
    c.drawString(tx, yy - 10, CONFIG["web"])

    y = yy - 20
    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(M, y, pw - M, y)

    # --- 标题
    y -= 22
    c.setFillColor(NAVY)
    c.setFont(fb, 17)
    c.drawCentredString(pw / 2, y, t["title"])
    y -= 13
    c.setFillColor(GREY)
    c.setFont(fn, 8.6)
    c.drawCentredString(pw / 2, y, f"{t['subtitle']}  \u00b7  {CONFIG['model']}")

    # --- 三栏：卖方 | 买方 | 单据元信息（互不重叠）
    y -= 16
    box_top = y
    gap = 10
    w_meta = 150.0
    w_col = (pw - 2 * M - gap * 2 - w_meta) / 2
    x_seller = M
    x_buyer = M + w_col + gap
    x_meta = pw - M - w_meta
    col_w = w_col  # 兼容签名区旧引用

    c.setFillColor(GREY)
    c.setFont(fb, 7.5)
    c.drawString(x_seller, box_top, t["seller"])
    c.drawString(x_buyer, box_top, t["buyer"])

    sy = box_top - 12
    c.setFillColor(NAVY)
    c.setFont(fb, 8.4)
    c.drawString(x_seller, sy, CONFIG["make"])
    c.setFont(fn, 7.8)
    if lang == "zh":
        sy -= 10
        c.drawString(x_seller, sy, CONFIG["make_cn"])
    sy -= 10
    c.drawString(x_seller, sy, "Wuhan, Hubei, P.R.China")

    by = box_top - 12
    c.setFont(fb, 8.4)
    c.drawString(x_buyer, by, CONFIG["buyer_attn"])
    c.setFont(fn, 7.8)
    for ln in (CONFIG["buyer_company"], CONFIG["buyer_address"], CONFIG["buyer_phone"]):
        by -= 10
        c.drawString(x_buyer, by, ln)

    meta = [
        (t["pi_no"], CONFIG["pi_no"]),
        (t["issue_date"], CONFIG["issue_date"]),
        (t["valid_until"], CONFIG["valid_until"]),
    ]
    my = box_top - 12
    for k, v in meta:
        c.setFont(fn, 7.6)
        c.setFillColor(GREY)
        c.drawString(x_meta, my, k)
        c.setFillColor(NAVY)
        c.setFont(fb, 7.8)
        c.drawString(x_meta + 58, my, v)
        my -= 12

    y = min(sy, by, my) - 12

    # --- 贸易条款条
    c.setFillColor(BG)
    c.rect(M, y - 18, pw - 2 * M, 18, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.setFont(fn, 8.0)
    line = (
        f"{t['trade_term']}: {CONFIG['trade_term']} ({CONFIG['trade_term_note']})"
        f"      {t['currency']}: {CONFIG['currency']}"
        f"      {t['hs_code']}: {CONFIG['hs_code_short']}"
    )
    c.drawString(M + 5, y - 12, line)
    y -= 34

    # --- 货物表
    cols = [("item", 22), ("desc", 258), ("qty", 40), ("unit_price", 100), ("amount", 100)]
    x = M
    c.setFillColor(NAVY)
    c.setFont(fb, 7.6)
    for key, wd in cols:
        c.drawString(x + 3, y, t[key])
        x += wd
    y -= 5
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.9)
    c.line(M, y, pw - M, y)
    y -= 12

    c.setFont(fn, 7.6)
    c.setFillColor(HexColor("#222222"))
    c.drawString(M + 3, y, "1")
    for k, ln in enumerate(_wrap(t["goods"], fn, 7.6, 250)):
        c.drawString(M + 25, y - k * 9, ln)
    c.drawString(M + 280, y, str(CONFIG["qty"]))
    c.drawString(M + 322, y, f"{CONFIG['currency']} {CONFIG['unit_price']:,.2f}")
    c.drawString(M + 422, y, f"{CONFIG['currency']} {CONFIG['amount']:,.2f}")
    y -= 9 * max(1, len(_wrap(t["goods"], fn, 7.6, 250)))
    c.setFillColor(GREY)
    c.setFont(fn, 6.9)
    c.drawString(M + 25, y, t["goods_sub"])
    y -= 4
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(M, y, pw - M, y)

    # --- 合计
    y -= 15
    c.setFillColor(BG)
    c.rect(pw - M - 250, y - 5, 250, 16, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.setFont(fb, 9.4)
    c.drawString(pw - M - 244, y, t["total"])
    c.drawRightString(pw - M - 4, y, f"{CONFIG['currency']} {CONFIG['amount']:,.2f}")

    # --- 大写金额（右对齐，自动缩到不溢出）
    y -= 12
    c.setFillColor(GREY)
    say = "SAY: US DOLLARS THIRTY-TWO THOUSAND SIX HUNDRED THIRTEEN AND CENTS SIXTY-THREE ONLY"
    size = 6.9
    while pdfmetrics.stringWidth(say, fn, size) > 250 and size > 4.6:
        size -= 0.1
    c.setFont(fn, size)
    c.drawRightString(pw - M - 4, y, say)

    # --- 付款计划
    y -= 28
    c.setFont(fb, 7.6)
    c.drawString(M, y, t["pay_title"])
    y -= 13
    c.setFont(fn, 7.4)
    c.setFillColor(HexColor("#222222"))
    for label, val in (
        (t["deposit"], CONFIG["deposit"]),
        (t["balance"], CONFIG["balance"]),
    ):
        c.drawString(M + 4, y, label)
        c.drawRightString(pw - M - 4, y, f"{CONFIG['currency']} {val:,.2f}")
        y -= 15

    # --- 技术参数（左）+ 尺寸示意图（右）
    y -= 10
    c.setFillColor(NAVY)
    c.setFont(fb, 7.6)
    c.drawString(M, y, t["specs_title"])
    y -= 4
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(M, y, pw - M, y)

    specs = t["specs"]
    gw = 300.0
    spec_top = y
    for i, (k, v) in enumerate(specs):
        yy = y - 17.2 * (i + 1)
        c.setFillColor(GREY)
        c.setFont(fn, 7.2)
        c.drawString(M + 3, yy, k)
        c.setFillColor(HexColor("#222222"))
        c.setFont(fn, 7.2)
        c.drawString(M + 92, yy, v)

    # 图片严格限制在参数块高度内，避免上溢压到付款行；按真实宽高比缩放
    from PIL import Image as _PILImage

    with _PILImage.open(draw_png) as _im:
        ratio = _im.width / _im.height
    block_h = 17.2 * len(specs) - 6
    img_w_max = pw - M - (M + gw + 12)
    img_h = block_h
    img_w = img_h * ratio
    if img_w > img_w_max:
        img_w = img_w_max
        img_h = img_w / ratio
    c.drawImage(
        str(draw_png),
        M + gw + 12,
        spec_top - 12 - img_h,
        width=img_w,
        height=img_h,
        mask="auto",
    )
    y = spec_top - 17.2 * len(specs) - 12

    # --- 备注
    y -= 18
    c.setFillColor(NAVY)
    c.setFont(fb, 7.6)
    c.drawString(M, y, t["remarks_title"])
    y -= 12
    c.setFillColor(HexColor("#333333"))
    c.setFont(fn, 6.9)
    for i, rm in enumerate(t["remarks"], 1):
        rm = rm.replace("{lead}", CONFIG["lead_time_days"])
        for k, ln in enumerate(_wrap(f"{i}. {rm}", fn, 6.9, pw - 2 * M - 4)):
            c.drawString(M + 3 + (8 if k else 0), y, ln)
            y -= 12.4

    # --- 银行 + 签署
    y -= 14
    c.setFillColor(NAVY)
    c.setFont(fb, 7.6)
    c.drawString(M, y, t["bank_title"])
    y -= 12
    c.setFont(fn, 7.0)
    c.setFillColor(HexColor("#333333"))
    for k, v in (
        (t["beneficiary"], CONFIG["make"]),
        (t["bank"], CONFIG["bank_name"]),
        (t["account"], CONFIG["bank_acct"]),
        (t["swift"], CONFIG["bank_swift"]),
    ):
        c.setFillColor(GREY)
        c.drawString(M + 3, y, k)
        c.setFillColor(HexColor("#333333"))
        c.drawString(M + 78, y, v)
        y -= 11.5

    y -= 30
    c.setFillColor(GREY)
    c.setFont(fn, 6.8)
    c.drawString(M + 3, y - 6, t["sign_seller"])
    c.drawString(x_buyer + 3, y - 6, t["sign_buyer"])
    for xx, who, title in (
        (M, CONFIG["signer"], CONFIG["signer_title"]),
        (x_buyer, "", ""),
    ):
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        c.line(xx + 3, y + 26, xx + 150, y + 26)
        c.setFillColor(NAVY)
        c.setFont(fb, 8)
        c.drawString(xx + 3, y + 14, who)
        if title:
            c.setFillColor(GREY)
            c.setFont(fn, 6.8)
            c.drawString(xx + 3, y + 4, title)

    c.setFillColor(GREY)
    c.setFont(fn, 6.5)
    c.drawRightString(pw - M, 18, t["page_foot"])
    c.showPage()
    c.save()
    return y


# ----------------------------------------------------------------------------
# 5. Excel 渲染
# ----------------------------------------------------------------------------

def render_xlsx(lang: str, out_xlsx: Path, logo: Path, draw_png: Path) -> None:
    t = LANG[lang]
    wb = Workbook()
    ws = wb.active
    ws.title = {"zh": "\u5f62\u5f0f\u53d1\u7968", "en": "Proforma Invoice", "it": "Fattura Proforma"}[lang]
    ws.sheet_view.showGridLines = False

    widths = {"A": 4, "B": 16, "C": 16, "D": 12, "E": 12}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v
    # 利用 B..E 拼版，D/E 再窄化
    for col in ("B", "C"):
        ws.column_dimensions[col].width = 22
    ws.column_dimensions["D"].width = 16
    ws.column_dimensions["E"].width = 18

    thin = Side(style="thin", color="C9D1DC")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    navy = "132442"
    grey = "666666"

    r = 1
    ws.merge_cells(f"B{r}:E{r}")
    cell = ws[f"B{r}"]
    cell.value = CONFIG["make"]
    cell.font = Font(name="Arial", size=16, bold=True, color=navy)
    ws.row_dimensions[r].height = 22

    r += 1
    ws.merge_cells(f"B{r}:E{r}")
    ws[f"B{r}"].value = CONFIG["make_cn"] if lang == "zh" else CONFIG["make_cn"]
    ws[f"B{r}"].font = Font(name="Microsoft YaHei", size=10, color=grey)

    r += 1
    ws.merge_cells(f"B{r}:E{r}")
    ws[f"B{r}"].value = CONFIG["address"]
    ws[f"B{r}"].font = Font(name="Arial", size=8, color=grey)
    ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 30

    r += 1
    ws.merge_cells(f"B{r}:E{r}")
    ws[f"B{r}"].value = CONFIG["contact"] + "   |   " + CONFIG["web"]
    ws[f"B{r}"].font = Font(name="Arial", size=8, color=grey)

    r += 1
    ws.merge_cells(f"B{r}:E{r}")
    ws[f"B{r}"].value = t["title"] + "   |   " + CONFIG["pi_no"]
    ws[f"B{r}"].font = Font(name="Arial", size=13, bold=True, color=navy)
    ws[f"B{r}"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[r].height = 20

    # 元信息
    meta = [
        (t["pi_no"], CONFIG["pi_no"]),
        (t["issue_date"], CONFIG["issue_date"]),
        (t["valid_until"], CONFIG["valid_until"]),
        (t["currency"], CONFIG["currency"]),
        (t["trade_term"], CONFIG["trade_term"]),
        (t["hs_code"], CONFIG["hs_code"]),
    ]
    for k, v in meta:
        r += 1
        ws[f"B{r}"].value = k
        ws[f"B{r}"].font = Font(name="Arial", size=9, color=grey)
        ws[f"C{r}"].value = v
        ws[f"C{r}"].font = Font(name="Arial", size=9, bold=True, color=navy)
        ws.merge_cells(f"C{r}:E{r}")

    # 卖方 / 买方
    r += 2
    ws[f"B{r}"].value = t["seller"]
    ws[f"D{r}"].value = t["buyer"]
    for col in ("B", "D"):
        ws[f"{col}{r}"].font = Font(name="Arial", size=9, bold=True, color=navy)

    seller_lines = [CONFIG["make"], CONFIG["make_cn"], "Wuhan, Hubei, P.R.China"]
    buyer_lines = [
        CONFIG["buyer_attn"],
        CONFIG["buyer_company"],
        CONFIG["buyer_address"],
        "Tel / WhatsApp: " + CONFIG["buyer_phone"],
    ]
    for i in range(max(len(seller_lines), len(buyer_lines))):
        r += 1
        if i < len(seller_lines):
            ws.merge_cells(f"B{r}:C{r}")
            ws[f"B{r}"].value = seller_lines[i]
            ws[f"B{r}"].font = Font(name="Microsoft YaHei", size=8)
            ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        if i < len(buyer_lines):
            ws.merge_cells(f"D{r}:E{r}")
            ws[f"D{r}"].value = buyer_lines[i]
            ws[f"D{r}"].font = Font(name="Arial", size=8)
            ws[f"D{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 26 if i < 2 else 14

    # 货物表
    r += 2
    heads = [t["item"], t["desc"], t["qty"], t["unit_price"], t["amount"]]
    for i, h in enumerate(heads):
        cell = ws.cell(row=r, column=2 + i, value=h)
        cell.font = Font(name="Arial", size=9, bold=True, color="FFFFFF")
        cell.fill = openpyxl.styles.PatternFill("solid", fgColor=navy)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = box
    ws.row_dimensions[r].height = 16

    r += 1
    row_vals = [
        "1",
        t["goods"] + "\n" + t["goods_sub"],
        CONFIG["qty"],
        f"{CONFIG['currency']} {CONFIG['unit_price']:,.2f}",
        f"{CONFIG['currency']} {CONFIG['amount']:,.2f}",
    ]
    for i, v in enumerate(row_vals):
        cell = ws.cell(row=r, column=2 + i, value=v)
        cell.font = Font(name="Microsoft YaHei", size=8)
        cell.alignment = Alignment(wrap_text=True, vertical="center",
                                   horizontal="center" if i in (0, 2) else "left")
        cell.border = box
    ws.row_dimensions[r].height = 46

    # 合计
    r += 1
    ws.merge_cells(f"B{r}:D{r}")
    ws[f"B{r}"].value = t["total"]
    ws[f"B{r}"].font = Font(name="Arial", size=10, bold=True, color=navy)
    ws[f"B{r}"].alignment = Alignment(horizontal="right")
    ws[f"E{r}"].value = f"{CONFIG['currency']} {CONFIG['amount']:,.2f}"
    ws[f"E{r}"].font = Font(name="Arial", size=10, bold=True, color=navy)
    ws[f"E{r}"].alignment = Alignment(horizontal="right")

    # 付款计划
    r += 2
    ws.merge_cells(f"B{r}:E{r}")
    ws[f"B{r}"].value = t["pay_title"]
    ws[f"B{r}"].font = Font(name="Arial", size=9, bold=True, color=navy)
    for label, val in ((t["deposit"], CONFIG["deposit"]), (t["balance"], CONFIG["balance"])):
        r += 1
        ws.merge_cells(f"B{r}:D{r}")
        ws[f"B{r}"].value = label
        ws[f"B{r}"].font = Font(name="Arial", size=9)
        ws[f"E{r}"].value = f"{CONFIG['currency']} {val:,.2f}"
        ws[f"E{r}"].font = Font(name="Arial", size=9)
        ws[f"E{r}"].alignment = Alignment(horizontal="right")

    # 技术参数
    r += 2
    ws.merge_cells(f"B{r}:E{r}")
    ws[f"B{r}"].value = t["specs_title"]
    ws[f"B{r}"].font = Font(name="Arial", size=9, bold=True, color=navy)
    for k, v in t["specs"]:
        r += 1
        ws[f"B{r}"].value = k
        ws[f"B{r}"].font = Font(name="Microsoft YaHei", size=8, color=grey)
        ws.merge_cells(f"C{r}:E{r}")
        ws[f"C{r}"].value = v
        ws[f"C{r}"].font = Font(name="Microsoft YaHei", size=8)

    # 备注
    r += 2
    ws.merge_cells(f"B{r}:E{r}")
    ws[f"B{r}"].value = t["remarks_title"]
    ws[f"B{r}"].font = Font(name="Arial", size=9, bold=True, color=navy)
    for i, rm in enumerate(t["remarks"], 1):
        r += 1
        ws.merge_cells(f"B{r}:E{r}")
        ws[f"B{r}"].value = f"{i}. " + rm.replace("{lead}", CONFIG["lead_time_days"])
        ws[f"B{r}"].font = Font(name="Microsoft YaHei", size=8)
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 22

    # 银行
    r += 2
    ws.merge_cells(f"B{r}:E{r}")
    ws[f"B{r}"].value = t["bank_title"]
    ws[f"B{r}"].font = Font(name="Arial", size=9, bold=True, color=navy)
    for k, v in (
        (t["beneficiary"], CONFIG["make"]),
        (t["bank"], CONFIG["bank_name"]),
        (t["account"], CONFIG["bank_acct"]),
        (t["swift"], CONFIG["bank_swift"]),
    ):
        r += 1
        ws[f"B{r}"].value = k
        ws[f"B{r}"].font = Font(name="Arial", size=8, color=grey)
        ws.merge_cells(f"C{r}:E{r}")
        ws[f"C{r}"].value = v
        ws[f"C{r}"].font = Font(name="Arial", size=8)

    # 签署
    r += 3
    ws[f"B{r}"].value = t["sign_seller"]
    ws[f"D{r}"].value = t["sign_buyer"]
    for col in ("B", "D"):
        ws[f"{col}{r}"].font = Font(name="Arial", size=9, bold=True, color=navy)
    r += 2
    ws[f"B{r}"].value = CONFIG["signer"]
    ws[f"B{r}"].font = Font(name="Arial", size=9)
    ws[f"B{r}"].border = Border(bottom=thin)
    ws[f"D{r}"].border = Border(bottom=thin)
    r += 1
    ws[f"B{r}"].value = CONFIG["signer_title"]
    ws[f"B{r}"].font = Font(name="Arial", size=8, color=grey)

    # 图片：logo 放 A1 区，尺寸图放货物表右侧下方
    img_logo = XLImage(str(logo))
    img_logo.width, img_logo.height = 58, 58
    ws.add_image(img_logo, "A1")
    img_d = XLImage(str(draw_png))
    img_d.width, img_d.height = 300, 200
    ws.add_image(img_d, f"B{r + 3}")

    ws.print_area = f"A1:E{r + 18}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(out_xlsx)


# ----------------------------------------------------------------------------
# 6. main
# ----------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="输出目录")
    ap.add_argument("--logo", default="11_单据/_assets/ATS_logo.png")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    assets = out / "_assets"
    assets.mkdir(exist_ok=True)

    logo = Path(args.logo)
    if not logo.exists():
        raise SystemExit(f"logo 缺失：{logo}")
    draw_png = draw_dimension_drawing(assets / "HLSQ650_dimension_drawing.png")

    register_fonts()
    stem = f"{CONFIG['pi_no']}_{CONFIG['model']}_EXW"
    made = []
    for lang in ("zh", "en", "it"):
        pdf = out / f"{stem}_{lang}.pdf"
        xlsx = out / f"{stem}_{lang}.xlsx"
        end_y = render_pdf(lang, pdf, logo, draw_png)
        render_xlsx(lang, xlsx, logo, draw_png)
        made.append((lang, pdf, xlsx, end_y))

    # 断言
    print(f"PI {CONFIG['pi_no']}  |  {CONFIG['model']}  |  {CONFIG['currency']} {CONFIG['amount']:,.2f}")
    assert round(CONFIG["deposit"] + CONFIG["balance"], 2) == CONFIG["amount"], "预付+尾款 必须等于合计"
    print(f"  deposit {CONFIG['deposit']:,.2f} + balance {CONFIG['balance']:,.2f} = {CONFIG['amount']:,.2f}  OK")
    for lang, pdf, xlsx, end_y in made:
        assert pdf.exists() and pdf.stat().st_size > 3000, f"{pdf} 生成失败"
        assert xlsx.exists() and xlsx.stat().st_size > 5000, f"{xlsx} 生成失败"
        print(f"  [{lang}] pdf {pdf.stat().st_size:,} B  xlsx {xlsx.stat().st_size:,} B  end_y={end_y:.1f}")
        assert end_y > 30, f"[{lang}] 版式溢出：end_y={end_y:.1f} 越过下边距"


if __name__ == "__main__":
    import openpyxl.styles  # noqa: F401  (PatternFill 走这里)

    main()
