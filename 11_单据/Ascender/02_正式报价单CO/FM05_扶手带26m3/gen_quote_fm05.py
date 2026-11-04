# -*- coding: utf-8 -*-
"""ATS-CO-20261103-FM05 · 2 条 26.30m 扶手带（DAP 分两票到门）报价单生成 + 断言。

唯一真源：本文件顶部参数区。改价只改参数，HTML/PDF 全部派生。
版式：从 FM03 报价单抽取 CSS 与 logo / 签名 base64，保证与历史件一致（不改风格）。
渲染：Chrome headless --print-to-pdf（与 tools/export_pi_pdf.py 同路线）。

用法：
    python gen_quote_fm05.py
    python gen_quote_fm05.py --html-only
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
ROOT = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
FM03 = (ROOT / "11_单据" / "Ascender" / "02_正式报价单CO" / "FM03_Makro扶手带链条"
        / "ATS-CO-20261013-FM03_Ascender_Makro_SJEC.html")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

OUT_HTML = HERE / "ATS-CO-20261103-FM05_Ascender_Handrail_26m3.html"
OUT_PDF = HERE / "ATS-CO-20261103-FM05_Ascender_Handrail_26m3.pdf"

# ========================= 唯一真源：改价只改这里 =========================
QUOTE_NO = "ATS-CO-20261103-FM05"
ISSUE_DATE = "03 Nov 2026"
VALID_DAYS = 15
DUE_DATE = "18 Nov 2026"

RAIL_QTY = 2
RAIL_UNIT = 988          # USD / 条，含工艺与包装，不含运费
RAIL_LEN = "26.30"
FREIGHT_QTY = 1
FREIGHT_UNIT = 620       # USD，FedEx + DHL 两票合计（封顶值）

# 成本侧（只进断言与内部核算，不进对客文件）
FX_USD_CNY = 6.6          # 按用户口径固定 6.6（人民币升值，取保守值）
COST_CNY_PER_M = 145.0    # 厂方：含 13% 专票、含税运
COST_CNY = COST_CNY_PER_M * float(RAIL_LEN) * RAIL_QTY
COST_USD = COST_CNY / FX_USD_CNY

RAIL_TOTAL = RAIL_QTY * RAIL_UNIT
FREIGHT_TOTAL = FREIGHT_QTY * FREIGHT_UNIT
TOTAL = RAIL_TOTAL + FREIGHT_TOTAL

SAY = "UNITED STATES DOLLARS TWO THOUSAND FIVE HUNDRED NINETY-SIX ONLY"
TABOO = {911, 666, 1313}
FORBIDDEN = ["Semperit", "SEMPERIT", "森佩理特", "李良", "Miya", "新达", "Suzhou", "factory price"]
# =======================================================================


def money(n):
    return f"{n:,}"


def extract_shell():
    """从 FM03 抽 CSS 与两个 base64 图（logo / CEO 签名）。"""
    src = FM03.read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    imgs = re.findall(r'src="(data:image/png;base64,[^"]+)"', src)
    if len(imgs) < 2:
        raise SystemExit(f"FM03 内嵌图只有 {len(imgs)} 个，需要 logo + 签名两个")
    return style, imgs[0], imgs[1]


BODY = """<div class="doc">

  <header class="hd">
    <div class="hd-left">
      <div class="hd-logo"><img src="{logo}" alt="ATS International Trading"></div>
      <div>
        <div class="brand">ATS INTERNATIONAL TRADING</div>
        <div class="brand-sub">武汉艾特斯进出口贸易有限公司</div>
        <div class="brand-sn">
          Room 2, 9th Floor, Building 5, Block B, Residential and Commercial Project (Shimao Shili Xinghe),
          27 Zuoling Avenue, Donghu New Technology Development Zone, Wuhan, Hubei, China<br>
          Cooper Chen -- Technical Sales Director · Tel / WhatsApp: +86 152 8265 1307<br>
          Email: cooper.c@atstrading.cn · Website: www.atstrading.cn
        </div>
      </div>
    </div>
    <div class="hd-right">
      <b>Cotización No.</b> {quote_no}<br>
      <b>Fecha de emisión</b> {issue}<br>
      <b>Moneda</b> USD (Dólares estadounidenses)<br>
      <b>Validez</b> {days} días calendario<br>
      <b>Vence</b> {due}
    </div>
  </header>

  <div class="ttl">
    <h1>COTIZACIÓN FORMAL</h1>
    <h2>PROFORMA INVOICE</h2>
  </div>
  <div class="ref">Referencia: 2 bandas de pasamanos de {rail_len} m -- cerradas y vulcanizadas en fábrica -- entrega DAP Barranquilla en dos envíos aéreos separados</div>

  <div class="cols">
    <div>
      <h3>Cliente / Bill To</h3>
      <p>
        <b>ASCENDER INGENIERIA &amp; ELEVADORES SAS</b><br>
        NIT 901318254-9 · Usuario aduanero 22 / 23<br>
        Attn. MERCADO TERAN FABIAN ALBERTO (C.C. 1051819150)<br>
        CR 13 15 A 05, Barranquilla, Atlántico, Colombia · CP 080001<br>
        Tel / WhatsApp: +57 302 250 3578 · +57 323 289 8631<br>
        Email: ascenderingenieriaelevadores@gmail.com
      </p>
    </div>
    <div>
      <h3>Condiciones generales y embarque</h3>
      <p>
        <b>Origen:</b> Shanghai, China.<br>
        <b>Términos:</b> DAP CR 13 15 A 05, Barranquilla (Incoterms 2020).<br>
        <b>Modo:</b> aéreo, <b>2 envíos separados y simultáneos</b> (FedEx + DHL), 1 rollo por guía.<br>
        <b>Peso:</b> aprox. 40 KG por guía, por debajo del límite de 50 KG indicado.<br>
        <b>Preparación:</b> 5-7 días hábiles, cerrado y vulcanizado en fábrica.<br>
        <b>Tránsito:</b> 4-6 días hábiles por guía, sujeto a la aduana colombiana.<br>
        <b>Pago:</b> 100% anticipado mediante orden segura de Alibaba Trade Assurance.
      </p>
    </div>
  </div>

  <table class="grid">
    <thead>
      <tr>
        <th style="width:7%">Ítem</th>
        <th>Descripción / Especificación</th>
        <th class="r" style="width:8%">Cant.</th>
        <th class="r" style="width:13%">Precio unit. USD</th>
        <th class="r" style="width:12%">Total USD</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="opt">1</td>
        <td>
          <b>Banda de pasamanos de caucho negro de alta resistencia.</b>
          <span class="sub">Longitud: {rail_len} metros por unidad (valor nominal; se confirma en milímetros contra la banda retirada antes de producir).</span>
          <span class="sub">Perfil: 76 × 28 mm (ancho exterior 76 · alto 28 · ancho interior 60 · cavidad 38 · labio 10 mm) -- referencia de fábrica a validar con el plano final.</span>
          <span class="sub">Acabado: <b>cerrada y vulcanizada en fábrica, anillo continuo sin fin, lista para montar</b>.</span>
          <span class="sub">Refuerzo: cable de acero interior multicapa.</span>
        </td>
        <td class="r">{rail_qty} PCS</td>
        <td class="r">{rail_unit}</td>
        <td class="r">{rail_total}</td>
      </tr>
      <tr>
        <td class="opt">2</td>
        <td>
          <b>Flete aéreo DAP puerta a puerta -- 2 envíos separados.</b>
          <span class="sub">Un rollo por guía (FedEx + DHL), despachados al mismo tiempo.</span>
          <span class="sub">Cada guía por debajo de 50 KG de peso facturable.</span>
          <span class="sub">Incluye despacho de exportación. No incluye aranceles ni IVA de importación en Colombia.</span>
        </td>
        <td class="r">{freight_qty} LOT</td>
        <td class="r">{freight_unit}</td>
        <td class="r">{freight_total}</td>
      </tr>
    </tbody>
    <tfoot>
      <tr>
        <td colspan="4" class="r" style="font-weight:700;color:#132442;">TOTAL A PAGAR (DAP USD)</td>
        <td class="r" style="font-weight:700;color:#132442;">{total}</td>
      </tr>
    </tfoot>
  </table>

  <div class="totalbar">
    <span>VALOR TOTAL DAP BARRANQUILLA -- 2 ENVÍOS SEPARADOS</span>
    <span class="rng">USD {total}</span>
  </div>
  <div class="say"><b>SAY:</b> {say}.</div>

  <div class="notes">
    <h4>Condiciones técnicas y legales</h4>
    <ol>
      <li><b>MEDIDAS Y PERFIL:</b> Se cotiza sobre {rail_len} m nominales. Al ir cerrada y vulcanizada, la medida real suele venir impresa por dentro de la banda retirada en milímetros (por ejemplo 26.28 m o 26.34 m); se confirma antes de cortar para que ajuste exacto en el tensor. El perfil de 76 × 28 mm es la referencia de fábrica y se valida contra el plano final antes de producir.</li>
      <li><b>DOS GUÍAS SEPARADAS:</b> Por instrucción del comprador la carga sale en dos guías aéreas distintas y simultáneas, para mantener cada envío por debajo de 50 KG. ATS no puede garantizar que ambas lleguen el mismo día: cada una depende del transportista y de la aduana colombiana.</li>
      <li><b>ALCANCE DAP:</b> El precio DAP cubre el transporte hasta la dirección indicada. <b>No incluye</b> aranceles, IVA de importación ni gastos de nacionalización de la DIAN, que paga el comprador al recibir.</li>
      <li><b>VALIDEZ Y FLETE:</b> Oferta válida {days} días calendario (vence el {due}). El valor del flete está calculado sobre el peso estimado de cada rollo; si el transportista lo confirma distinto, se informa antes de reservar y nunca se despacha sin confirmación escrita del comprador.</li>
      <li><b>INSTALACIÓN:</b> La banda se entrega cerrada y lista para montar. El empalme no se realiza en sitio; si el comprador prefiere abrirla para instalar, es bajo su responsabilidad y con equipo de vulcanización propio.</li>
    </ol>
  </div>

  <div class="pay">
    <h4>Pago / Beneficiario</h4>
    <p>
      <b>Canal de pago:</b> Orden oficial segura de Alibaba Trade Assurance -- 100% anticipado.<br>
      <b>Medio de pago:</b> Tarjeta de crédito (Visa / Mastercard) o transferencia bancaria en línea.<br>
      El enlace de pago seguro oficial será proporcionado directamente por ATS (cooper.c@atstrading.cn). La carga inicia preparación tras la acreditación del pago.
    </p>
  </div>

  <div class="sign">
    <div>
      <div class="sign-top">
        <b>Por ATS</b><br>
        ATS INTERNATIONAL TRADING<br>
        Shujun Tan -- CEO<br>
        <span class="sign-img"><img src="{sign}" alt="Authorized Signature"></span>
      </div>
      <div class="line">Firma autorizada / Authorized Signature</div>
    </div>
    <div>
      <div class="sign-top">
        <b>Por el cliente / Por el comprador</b><br>
        ASCENDER INGENIERIA &amp; ELEVADORES SAS<br>
        Nombre: ______________________________<br>
        NIT: ______________________________
      </div>
      <div class="line">Firma, nombre y fecha / Signature, name and date</div>
    </div>
  </div>

  <footer>
    Este documento es una cotización formal (proforma invoice) y no constituye factura electrónica de venta válida ante la DIAN, ni título valor, ni comprobante fiscal.
    Los valores indicados no incluyen impuestos locales de destino salvo indicación expresa.
  </footer>

</div>"""


def build_html():
    style, logo, sign = extract_shell()
    params = dict(
        logo=logo, sign=sign, quote_no=QUOTE_NO, issue=ISSUE_DATE,
        days=VALID_DAYS, due=DUE_DATE, rail_len=RAIL_LEN, fx=FX_USD_CNY,
        rail_qty=RAIL_QTY, rail_unit=money(RAIL_UNIT), rail_total=money(RAIL_TOTAL),
        freight_qty=FREIGHT_QTY, freight_unit=money(FREIGHT_UNIT),
        freight_total=money(FREIGHT_TOTAL), total=money(TOTAL), say=SAY,
    )
    body = BODY.format(**params)
    return (
        '<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
        f"<title>Cotización Formal {QUOTE_NO} · ASCENDER INGENIERIA &amp; ELEVADORES SAS</title>\n"
        f"<style>{style}</style>\n</head>\n<body>\n{body}\n</body>\n</html>\n"
    )


def to_pdf():
    if not Path(CHROME).exists():
        raise SystemExit(f"找不到 Chrome：{CHROME}")
    subprocess.run([
        CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
        "--no-sandbox", "--disable-dev-shm-usage",
        f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri(),
    ], check=True, timeout=180)


def audit():
    errs, warns = [], []

    if RAIL_QTY * RAIL_UNIT + FREIGHT_TOTAL != TOTAL:
        errs.append(f"明细合计不等于总额：{RAIL_QTY}×{RAIL_UNIT}+{FREIGHT_TOTAL}≠{TOTAL}")
    if TOTAL in TABOO:
        errs.append(f"总额 {TOTAL} 命中禁忌数字")
    for n in (RAIL_UNIT, RAIL_TOTAL, FREIGHT_UNIT, TOTAL):
        if n in TABOO:
            errs.append(f"金额 {n} 命中禁忌数字")

    html = OUT_HTML.read_text(encoding="utf-8")
    for kw in FORBIDDEN:
        if kw.lower() in html.lower():
            errs.append(f"HTML 出现上游厂名/底价词：{kw}")
    if ".00" in html.replace("0.00", ""):
        warns.append("HTML 中出现 .00 装饰尾，需人工确认是否为实小数")

    doc = fitz.open(OUT_PDF)
    if doc.page_count != 1:
        errs.append(f"PDF 页数 = {doc.page_count}，要求 1 页")
    txt = "".join(p.get_text() for p in doc)

    must = [
        "ATS INTERNATIONAL TRADING", "武汉艾特斯进出口贸易有限公司", QUOTE_NO,
        ISSUE_DATE, DUE_DATE, "ASCENDER INGENIERIA & ELEVADORES SAS",
        "MERCADO TERAN FABIAN ALBERTO", "CR 13 15 A 05, Barranquilla, Atlántico, Colombia",
        "Incoterms 2020", "DAP", RAIL_LEN, "76 × 28", "cerrada y vulcanizada",
        "FedEx", "DHL", "50 KG", money(RAIL_UNIT), money(RAIL_TOTAL),
        money(FREIGHT_UNIT), money(TOTAL), SAY,
        "Shujun Tan -- CEO", "cooper.c@atstrading.cn", "www.atstrading.cn",
        "no constituye factura electrónica de venta válida ante la DIAN",
        "Por el cliente / Por el comprador",
    ]
    for m in must:
        if m not in txt:
            errs.append(f"PDF 缺关键字段：{m}")
    for kw in FORBIDDEN:
        if kw.lower() in txt.lower():
            errs.append(f"PDF 出现上游厂名/底价词：{kw}")
    if re.search(r"(?<![\d,]),\d{3}\.\d{2}", txt):
        errs.append("PDF 出现疑似丢首位的金额片段")
    if ".00" in txt:
        warns.append("PDF 出现 .00 装饰尾")
    if "916" in txt or "2466" in txt:
        warns.append("PDF 残留旧试算值")

    print("\n=== 生成结果 ===")
    print(f"HTML : {OUT_HTML}")
    print(f"PDF  : {OUT_PDF}  ({doc.page_count} 页, {OUT_PDF.stat().st_size:,} bytes)")
    print(f"合计 : USD {money(TOTAL)} = {RAIL_QTY}×{money(RAIL_UNIT)} + {money(FREIGHT_TOTAL)}")
    print("\n=== 内部核算（不进对客文件）===")
    print(f"汇率  : USD/CNY {FX_USD_CNY}（用户口径固定值）")
    print(f"厂价  : CNY {COST_CNY_PER_M}/m × {RAIL_LEN}m × {RAIL_QTY} = CNY {money(int(COST_CNY))}")
    print(f"折美元: ${COST_USD:,.2f}")
    print(f"总成本: ${COST_USD + FREIGHT_TOTAL:,.2f}（含运费 ${FREIGHT_TOTAL}）")
    gp = TOTAL - (COST_USD + FREIGHT_TOTAL)
    print(f"毛利  : ${gp:,.2f}  ({gp / TOTAL * 100:.1f}%)")
    print(f"封顶后若运费升至 $720：毛利 ${TOTAL - (COST_USD + 720):,.2f} "
          f"({(TOTAL - (COST_USD + 720)) / TOTAL * 100:.1f}%)")

    for w in warns:
        print(f"[WARN] {w}")
    if errs:
        print("\n=== 断言失败 ===")
        for e in errs:
            print(f"[ERR] {e}")
        return 1
    print("\n断言：全部通过（金额自洽 / 1 页 / 关键字段齐 / 无厂名 / 无禁忌数字）")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html-only", action="store_true")
    a = ap.parse_args()

    OUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"已生成 HTML：{OUT_HTML}")
    if a.html_only:
        return 0
    to_pdf()
    return audit()


if __name__ == "__main__":
    sys.exit(main())
