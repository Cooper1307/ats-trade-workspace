# -*- coding: utf-8 -*-
"""生成对外版 PI PDF（印度 Prashant / SWE120 刹车）— HTML → Edge headless → A4 单页。

版面基准：《PI-ATS-20261026-CO01-R2_EN_英文版PI.pdf》样本逐区对齐：
  logo(41x41pt 左上) / 品牌名+中文+官方地址+联系 / 右侧元信息列 / 品牌蓝条 #1F3864 /
  居中标题 / BUYER-SELLER 双栏 / 蓝底白字条目表头带 / TOTAL IN WORDS+右侧合计 /
  TERMS 编号条款 / PAYMENT+银行信息 / 双栏签署区(Max CEO+签名图) / 页脚点串。
语言：英文（印度买家）；颜色沿用样本 #1F3864 / #999999。
断言：单页、双图(logo+签名)、关键文本在位。
"""
import os
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "_assets"
LOGO = ASSETS / "ATS_logo.png"
SIG = ASSETS / "ATS_signature.png"
HTML_OUT = HERE / "PI-ATS-20261109-IN01_EN_英文版PI.html"
PDF_OUT = HERE / "PI-ATS-20261109-IN01_EN_英文版PI.pdf"
QC = HERE / "_qc"
PNG_OUT = QC / "pdf_final_p1.png"

OFFICIAL_ADDR = ("Room 2, 9th Floor, Building 5, Plot B, Shimao Shili Xinghe "
                 "(Residential & Commercial Project), No.27 Zuoling Avenue, "
                 "East Lake High-tech Development Zone, Wuhan City, Hubei Province, P.R.China")

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @page {{ size: A4; margin: 0; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  html, body {{ margin: 0; padding: 0; font-family: Arial, Helvetica, sans-serif; color: #111; }}
  .page {{ width: 210mm; height: 297mm; padding: 26pt 24pt 18pt; display: flex; flex-direction: column; }}

  /* ---- 头部 ---- */
  .hd {{ display: flex; justify-content: space-between; gap: 14pt; }}
  .hd-left {{ display: flex; gap: 10pt; }}
  .hd-left img.logo {{ width: 41pt; height: 41pt; object-fit: contain; }}
  .brand {{ font-size: 15pt; font-weight: 700; color: #1F3864; letter-spacing: .3pt; }}
  .brand-cn {{ font-size: 9pt; color: #333; margin-top: 2pt; }}
  .addr {{ font-size: 7.5pt; color: #444; line-height: 1.45; margin-top: 5pt; max-width: 330pt; }}
  .contact {{ font-size: 7.5pt; color: #444; margin-top: 3pt; }}
  .hd-right {{ text-align: right; min-width: 150pt; }}
  .meta {{ margin-bottom: 6pt; }}
  .meta .k {{ font-size: 6.5pt; font-weight: 700; color: #8A8F98; letter-spacing: .6pt; }}
  .meta .v {{ font-size: 9pt; font-weight: 700; color: #111; margin-top: 1.5pt; }}
  .meta .v.small {{ font-size: 7.5pt; font-weight: 700; }}

  .bar {{ height: 1.1pt; background: #1F3864; margin: 10pt 0 0; }}
  .title {{ text-align: center; font-size: 13.5pt; font-weight: 700; letter-spacing: 2.5pt; margin: 12pt 0 0; }}
  .rule {{ height: .9pt; background: #999999; margin: 10pt 0 0; }}

  /* ---- BUYER / SELLER ---- */
  .party {{ display: flex; gap: 30pt; margin-top: 9pt; }}
  .party .col {{ flex: 1; }}
  .lab {{ font-size: 7pt; font-weight: 700; color: #8A8F98; letter-spacing: .8pt; margin-bottom: 3pt; }}
  .party .row {{ font-size: 8.5pt; line-height: 1.5; }}

  /* ---- 条目表 ---- */
  table.items {{ width: 100%; border-collapse: collapse; margin-top: 12pt; }}
  table.items th {{ background: #1F3864; color: #fff; font-size: 7.5pt; font-weight: 700;
                    text-align: left; padding: 6pt 6pt; letter-spacing: .3pt; }}
  table.items th.c {{ text-align: center; }}
  table.items td {{ font-size: 8pt; padding: 8pt 6pt; vertical-align: top; }}
  .item-name {{ font-size: 9.5pt; font-weight: 700; }}
  .spec {{ font-size: 7.5pt; color: #333; line-height: 1.55; margin-top: 4pt; }}
  .amt {{ font-weight: 700; color: #1F3864; text-align: center; font-size: 8.5pt; }}
  .rule2 {{ height: .9pt; background: #999999; margin-top: 0; }}

  /* ---- 合计 ---- */
  .totals {{ display: flex; justify-content: space-between; margin-top: 12pt; }}
  .words {{ max-width: 300pt; }}
  .words .v {{ font-size: 8.5pt; font-weight: 700; margin-top: 3pt; }}
  .sums {{ text-align: right; min-width: 170pt; }}
  .sums .row {{ display: flex; justify-content: flex-end; gap: 8pt; margin-top: 3pt; }}
  .sums .k {{ font-size: 7.5pt; color: #555; font-weight: 700; }}
  .sums .v {{ font-size: 9pt; font-weight: 700; min-width: 64pt; }}
  .sums .total .v {{ font-size: 11pt; color: #1F3864; }}

  /* ---- 条款 / 付款 ---- */
  .sec {{ margin-top: 12pt; }}
  .sec h3 {{ font-size: 8.5pt; font-weight: 700; color: #1F3864; letter-spacing: .8pt; margin: 0 0 3pt; }}
  .sec ol {{ margin: 0; padding-left: 12pt; }}
  .sec li {{ font-size: 7.8pt; line-height: 1.55; color: #222; }}
  .bank {{ margin-top: 5pt; }}
  .bank .row {{ display: flex; font-size: 7.8pt; line-height: 1.5; }}
  .bank .row .k {{ width: 110pt; font-weight: 700; color: #8A8F98; font-size: 7pt; letter-spacing: .5pt; padding-top: 1pt; }}
  .bank .row .v {{ flex: 1; }}

  /* ---- 签署区 ---- */
  .sig {{ display: flex; gap: 40pt; margin-top: 14pt; }}
  .sig .col {{ flex: 1; }}
  .sig .who {{ font-size: 8.5pt; font-weight: 700; margin-top: 2pt; }}
  .sig .name {{ font-size: 8pt; color: #333; margin-top: 2pt; }}
  .sig img.stamp {{ width: 56pt; height: 27pt; object-fit: contain; margin-top: 8pt; }}
  .sig .lab2 {{ font-size: 7pt; color: #8A8F98; font-weight: 700; letter-spacing: .5pt; margin-top: 6pt; }}
  .sigline {{ height: 1pt; background: #bbb; width: 150pt; margin-top: 26pt; }}

  footer {{ margin-top: auto; text-align: center; font-size: 7pt; color: #8A8F98; padding-top: 10pt; }}
</style>
</head>
<body>
<div class="page">

  <div class="hd">
    <div class="hd-left">
      <img class="logo" src="{LOGO.as_uri()}">
      <div>
        <div class="brand">ATS INTERNATIONAL TRADING</div>
        <div class="brand-cn">武汉艾特斯进出口贸易有限公司</div>
        <div class="addr">{OFFICIAL_ADDR}</div>
        <div class="contact">Tel / WhatsApp: +86 152 8265 1307 &nbsp;·&nbsp; Email: cooper.c@atstrading.cn &nbsp;·&nbsp; Web: www.atstrading.cn</div>
      </div>
    </div>
    <div class="hd-right">
      <div class="meta"><div class="k">PI NO.</div><div class="v">PI-ATS-20261109-IN01</div></div>
      <div class="meta"><div class="k">DATE OF ISSUE</div><div class="v">09 Nov 2026</div></div>
      <div class="meta"><div class="k">VALIDITY</div><div class="v small">To be stated upon price confirmation</div></div>
      <div class="meta"><div class="k">PRICE TERM</div><div class="v small">Delivered to Buyer's Forwarder<br>Warehouse in China (Incoterms 2020)</div></div>
    </div>
  </div>

  <div class="bar"></div>
  <div class="title">PROFORMA INVOICE</div>
  <div class="rule"></div>

  <div class="party">
    <div class="col">
      <div class="lab">BUYER</div>
      <div class="row">Mr. Prashant Phadatare<br>Indus Belting And Industrial Equipments<br>Raigad, Maharashtra, India<br>
        <span style="color:#666">Full delivery address &amp; consignee: to be provided by buyer</span></div>
    </div>
    <div class="col">
      <div class="lab">SELLER</div>
      <div class="row">ATS INTERNATIONAL TRADING<br>武汉艾特斯进出口贸易有限公司<br>
        <span style="color:#666">Contact: Cooper Chen · Tel / WhatsApp: +86 152 8265 1307<br>Email: cooper.c@atstrading.cn</span></div>
    </div>
  </div>

  <table class="items">
    <tr>
      <th style="width:5%">NO.</th>
      <th style="width:55%">PRODUCT DESCRIPTION &amp; TECHNICAL SPECIFICATIONS</th>
      <th style="width:10%">HS CODE</th>
      <th class="c" style="width:7%">QTY</th>
      <th class="c" style="width:11.5%">UNIT PRICE (USD)</th>
      <th class="c" style="width:11.5%">TOTAL (USD)</th>
    </tr>
    <tr>
      <td>01</td>
      <td>
        <div class="item-name">Electromagnetic fail-safe holding brake (travel brake) — complete assembly</div>
        <div class="spec">
          Applicable model: Toyota / BT Staxio SWE120 (buyer confirmed). OEM part No. reference: <b>7535891</b>
          (supersedes / compatible with 7524283).<br>
          Voltage: DC 24 V; 2-pin waterproof connector (per buyer's photos). Torque / power / coil resistance: per OEM
          specification, to be confirmed against nameplate sample. Neutral white-box aftermarket, no OEM logo (IP-safe).
        </div>
      </td>
      <td>8505.90<br><span style="color:#666;font-size:7pt">(subject to destination customs)</span></td>
      <td style="text-align:center">1</td>
      <td class="amt">PENDING</td>
      <td class="amt">PENDING</td>
    </tr>
  </table>
  <div class="rule2"></div>

  <div class="totals">
    <div class="words">
      <div class="lab">TOTAL AMOUNT IN WORDS</div>
      <div class="v">[PENDING — to be stated upon price confirmation]</div>
    </div>
    <div class="sums">
      <div class="row"><div class="k">Subtotal:</div><div class="v">PENDING</div></div>
      <div class="row total"><div class="k">TOTAL (USD):</div><div class="v">PENDING</div></div>
    </div>
  </div>

  <div class="sec">
    <h3>TERMS</h3>
    <ol>
      <li>Delivery: goods to be handed over at Buyer's designated forwarder warehouse in China (Incoterms 2020). Import clearance, duties and taxes in India are on Buyer's account.</li>
      <li>Part number: OEM ref. 7535891 (supersedes / compatible with 7524283); interchange to be verified against nameplate sample before dispatch.</li>
      <li>Packing: one neutral white-box export carton, no OEM logos; suitable for air / courier shipment.</li>
      <li>Lead time: to be confirmed upon order lock. Prices are subject to final confirmation at the time of order.</li>
    </ol>
  </div>

  <div class="sec">
    <h3>PAYMENT</h3>
    <div>100% advance via Alibaba Trade Assurance (card, T/T, Apple Pay, etc.). Dispatch after payment.</div>
  </div>

  <div class="sig">
    <div class="col">
      <div class="lab">CONFIRMED BY ATS</div>
      <div class="who">ATS INTERNATIONAL TRADING</div>
      <div class="name">Shujun Tan (Max Tan) — CEO</div>
      <img class="stamp" src="{SIG.as_uri()}">
      <div class="lab2">AUTHORIZED SIGNATURE</div>
    </div>
    <div class="col">
      <div class="lab">CONFIRMED BY BUYER</div>
      <div class="who">INDUS BELTING AND INDUSTRIAL EQUIPMENTS</div>
      <div class="name">Mr. Prashant Phadatare</div>
      <div class="sigline"></div>
      <div class="lab2">SIGNATURE, NAME &amp; DATE</div>
    </div>
  </div>

  <footer>ATS INTERNATIONAL TRADING · Wuhan, Hubei, China · www.atstrading.cn · Email: cooper.c@atstrading.cn · 2026-11-09</footer>

</div>
</body>
</html>
"""

def find_edge():
    cands = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("msedge"),
        shutil.which("chrome"),
    ]
    for c in cands:
        if c and os.path.exists(c):
            return c
    raise SystemExit("未找到 Edge/Chrome，无法 headless 打印 PDF")

HTML_OUT.write_text(HTML, encoding="utf-8")
edge = find_edge()
subprocess.run(
    [edge, "--headless", "--disable-gpu", "--no-pdf-header-footer",
     f"--print-to-pdf={PDF_OUT}", HTML_OUT.as_uri()],
    check=True, capture_output=True, timeout=90)

import fitz
d = fitz.open(PDF_OUT)
assert len(d) == 1, f"页数 {len(d)} != 1"
p = d[0]
r = p.rect
assert abs(r.width - 595.3) < 3 and abs(r.height - 841.9) < 3, f"页面尺寸异常 {r}"
n_img = len(p.get_images(full=True))
assert n_img == 2, f"图片数 {n_img} != 2（logo+签名）"
text = p.get_text()
text_nospace = text.replace(" ", "").replace("\u00a0", "")
probes = ["PI-ATS-20261109-IN01", "PROFORMA INVOICE", "7535891", "PENDING",
          "Shujun Tan (Max Tan)", "Alibaba Trade Assurance", "Apple Pay", "www.atstrading.cn", "AUTHORIZED SIGNATURE",
          "Plot B", "supersedes / compatible with 7524283"]
missing = [x for x in probes if x not in text and x.replace(" ", "") not in text_nospace]
assert not missing, f"缺文本探针: {missing}"

QC.mkdir(exist_ok=True)
p.get_pixmap(dpi=110).save(PNG_OUT)
print("PDF OK:", PDF_OUT.name, f"{os.path.getsize(PDF_OUT)} bytes | page {round(r.width)}x{round(r.height)}pt | images={n_img}")
print("PNG 目检:", PNG_OUT)
print("ALL PROBES PASS:", len(probes), "项")
