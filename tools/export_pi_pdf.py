# -*- coding: utf-8 -*-
"""
把 PI HTML 用 Chrome headless 导出为 A4 PDF，并做版式校验。

校验项：
- 页数必须为 1；
- LOGO 与签名图渲染尺寸；
- 左右两栏签字说明文字是否处于同一水平线（底端对齐）；
- 关键字段是否齐全，是否残留旧口径文字。

用法：
    python tools/export_pi_pdf.py [html_path] [pdf_path] [--profile=pi|pi_r1|pi_r2|pi_r2_es|fm02|fm03|fm04]
    （--profile 缺省为 pi；pi_r1 = 2026-10-14 踏板改价修订版 PI，pi_r2 / pi_r2_es = 2026-10-26 第二单 PI
      （含金额自洽硬断言），fm02 / fm03 / fm04 = 报价单；quote 为 fm02 旧别名）
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import fitz

ROOT = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

DEFAULT_HTML = ROOT / "05_单据" / "Ascender" / "01_形式发票PI" / "加价版_现行发送" / "PI-ATS-20261013-CO01-R1_Ascender_Ingenieria.html"
DEFAULT_PDF = ROOT / "05_单据" / "Ascender" / "01_形式发票PI" / "加价版_现行发送" / "PI-ATS-20261013-CO01-R1_Ascender_Ingenieria.pdf"

PI_MUST_HAVE = [
    "ATS INTERNATIONAL TRADING",
    "武汉艾特斯进出口贸易有限公司",
    "DAP CR 13 15 A 05, Barranquilla, Atlántico, Colombia",
    "Incoterms 2020",
    "13 Oct 2026",
    "PI-ATS-20261013-CO01",
    "N/A",
    "valid for 7 days from the date of issue",
    "Shujun Tan (Max Tan) -- CEO",
    "Website: www.atstrading.cn",
    "EIGHT HUNDRED THIRTEEN AND 50/100 ONLY",
    "MERCADO TERAN FABIAN ALBERTO",
    "Packaging & Weight Limit",
    "Total 2 separate parcels",
    "50.0 KG",
    "J619001A201B",
    "813.50",
    "Confirmed by Buyer",
    "not a tax invoice",
]
PI_MUST_NOT = ["AITESH", "Aitesh", "AITESI", "Aitesi", "55.25 + 98.25", "listed separately", "Company Seal",
               "251.50", "98.25", "DHL Express",
               # 2026-10-13 客户砍量改单（2 踏板 / $813.50）后新增的旧版残留哨兵
               "1,062.85", "380.00", "549.35", "Miami transit hub", "Package 3", "4 PCS", "Staggered"]

# --- 报价单档：ATS-CO-20261013-FM02 · 200 个扶梯小胶轮（6204-2RS） ---
QUOTE_FM02_MUST_HAVE = [
    "ATS INTERNATIONAL TRADING",
    "武汉艾特斯进出口贸易有限公司",
    "ATS-CO-20261013-FM02",
    "13 Oct 2026",
    "28 Oct 2026",
    "15 días calendario",
    "ASCENDER INGENIERIA & ELEVADORES SAS",
    "MERCADO TERAN FABIAN ALBERTO",
    "CR 13 15 A 05, Barranquilla, Atlántico, Colombia",
    "CP 080001",
    "DAP",
    "Incoterms 2020",
    "6204-2RS",
    "200 PCS",
    "2.25",
    "450",
    "232.85",
    "682.85",
    "SIX HUNDRED EIGHTY-TWO AND 85/100 ONLY",
    "Shujun Tan -- CEO",
    "cooper.c@atstrading.cn",
    "www.atstrading.cn",
    "no constituye factura electrónica de venta válida ante la DIAN",
    "Por el cliente / Por el comprador",
]
QUOTE_FM02_MUST_NOT = ["AITESH", "Aitesh", "AITESI", "Aitesi", "Company Seal", "DHL Express",
                       # 同客户其他单据的残留哨兵（金额 / 单号 / 货描）
                       "ATS-CO-20261009-FM01",
                       "251.50", "188.50", "1,002.85", "2,965.85", "3,245.85", "3,295.85", "1,062.85", "813.50",
                       "450.00",
                       "DAA20220", "PMSM", "Estátor", "Tianjin", "Beijing", "Opción A", "Opción B",
                       "VÍA AÉREA", "VÍA MARÍTIMA", "ISPM", "guacal", "FOB"]

# --- 报价单档：ATS-CO-20261013-FM03 · Makro / SJEC 海运大包 ---
QUOTE_FM03_MUST_HAVE = [
    "ATS INTERNATIONAL TRADING",
    "武汉艾特斯进出口贸易有限公司",
    "ATS-CO-20261013-FM03",
    "13 Oct 2026",
    "28 Oct 2026",
    "15 días calendario",
    "ASCENDER INGENIERIA & ELEVADORES SAS",
    "MERCADO TERAN FABIAN ALBERTO",
    "CR 13 15 A 05, Barranquilla, Atlántico, Colombia",
    "CP 080001",
    "FOB puertos principales de China",
    "CIF Puerto de Buenaventura (Pacífico, Colombia)",
    "CIF Puerto de Barranquilla (Caribe, Colombia)",
    "Incoterms 2020",
    "45.10 metros enteros",
    "80 × 37 mm",
    "1105#",
    "1128#",
    "58.5 cm (585 mm)",
    "17.5 cm (175 mm)",
    "715.85", "2,863.40",
    "38.25", "229.50",
    "26.85", "187.95",
    "118.25", "473",
    "SUBTOTAL FOB PUERTOS DE CHINA", "3,753.85",
    "4,236.85", "4,316.85",
    "780 KG", "1.80 CBM",
    "ISPM 15",
    "FOUR THOUSAND TWO HUNDRED THIRTY-SIX AND 85/100 ONLY",
    "Shujun Tan -- CEO",
    "cooper.c@atstrading.cn",
    "www.atstrading.cn",
    "no constituye factura electrónica de venta válida ante la DIAN",
    "Por el cliente / Por el comprador",
]
QUOTE_FM03_MUST_NOT = ["AITESH", "Aitesh", "AITESI", "Aitesi", "Company Seal", "DHL Express",
                       # 同客户其他单据的残留哨兵（单号 / 金额 / 货描 / 术语）
                       "ATS-CO-20261013-FM02", "ATS-CO-20261009-FM01",
                       "PI-ATS-20261013-CO01", "PI-ATS-20261005-CO01",
                       "682.85", "813.50", "1,002.85", "2,965.85", "3,245.85", "3,295.85",
                       "1,062.85", "251.50", "188.50", "450.00", "232.85", "473.00",
                       "6204-2RS", "2.25", "200 PCS", "Suministro de ruedas",
                       "DAA20220", "PMSM", "Estátor", "Tianjin", "Beijing",
                       "DAP", "DDP", "FCA", "vía Miami", "vía aérea", "flete aéreo",
                       "aduana ágil", "sin sobrecostos", "TOTAL A PAGAR (USD)",
                       "SIX HUNDRED EIGHTY-TWO", "CO., LTD.", "24 Oct"]

# --- 报价单档：ATS-CO-20261019-FM04 · 公立学校液压升降平台改造急修包（空运 DAP 到门）---
# v2.1（2026-10-19 修订）：v2.0 终审骨架 + 全合规去 0 再定价（51.65 / 194.28 / 422.55 / 616.83）
# + CFETS 汇率基准升 ±2.0% + conditions 栏 Base cambiaria 行 + 免责专区
QUOTE_FM04_MUST_HAVE = [
    "ATS INTERNATIONAL TRADING",
    "武汉艾特斯进出口贸易有限公司",
    "ATS-CO-20261019-FM04",
    "19 Oct 2026",
    "03 Nov 2026",
    "15 días calendario",
    "Tasa de cambio base",
    "Base cambiaria",
    "6.7208", "6.6912", "CFETS", "±2.0%",
    "v2.1",
    "ASCENDER INGENIERIA & ELEVADORES SAS",
    "MERCADO TERAN FABIAN ALBERTO",
    "CR 13 15 A 05, Barranquilla, Atlántico, Colombia",
    "CP 080001",
    "KD700-2T-4.0GB",
    "WEG CFW08",
    "13.5 KG",
    "45 × 35 × 30",
    "4-7 días hábiles",
    "DAP CR 13 15 A 05",
    "Incoterms® 2020",
    "1 SET", "3 SET", "1 LOT",
    "195.85", "58.25", "24.85", "74.55", "42.25", "51.65", "194.28",
    "422.55", "616.83",
    "SUBTOTAL HARDWARE (FOB)",
    "TOTAL A PAGAR (DAP USD)",
    "UNITED STATES DOLLARS SIX HUNDRED SIXTEEN AND 83/100 ONLY",
    "REFERENCIA CAMBIARIA",
    "NTC 5926-1",
    "Shujun Tan -- CEO",
    "NIT: 901318254-9",
    "cooper.c@atstrading.cn",
    "www.atstrading.cn",
    "no constituye factura electrónica de venta válida ante la DIAN",
    "de comercio exterior",
    "Por el cliente / Por el comprador",
]
QUOTE_FM04_MUST_NOT = ["AITESH", "Aitesh", "AITESI", "Aitesi", "Company Seal", "CO., LTD.",
                       "DHL Express",
                       # 同客户其他单据残留哨兵（单号 / 金额 / 货描 / 术语）
                       "ATS-CO-20261009-FM01", "ATS-CO-20261013-FM02", "ATS-CO-20261013-FM03",
                       "PI-ATS-20261013-CO01", "PI-ATS-20261005-CO01",
                       "682.85", "813.50", "1,160.00", "3,753.85", "4,236.85", "4,316.85",
                       "251.50", "188.50", "1,002.85", "2,965.85", "3,245.85", "3,295.85",
                       "1,062.85", "626.20", "285.00", "341.20", "6204-2RS", "ISPM",
                       "Pasamanos", "SJEC", "Makro", "Buenaventura",
                       # v1.0 / v2.0 历代旧值残留哨兵（历次改价后不得回潮）
                       "616.85", "422.70", "51.80", "194.15", "194.30",
                       "SIX HUNDRED SIXTEEN AND 85/100",
                       "618.85", "426.38", "25.85", "77.55", "52.48", "192.47",
                       "SIX HUNDRED EIGHTEEN", "±1.5%",
                       "TOTAL A PAGAR (USD)",
                       "3-5 días hábiles", "3 a 5 días hábiles", "garantizado",
                       "50 × 40 × 35", "WEG W22", "Almacén Central ATS", "Shenzhen / Wenzhou",
                       "Kit Eléctrico Elevador Escuela Distrital", "CONDICIONES TÉCNICAS Y LEGALES",
                       # 对内账本泄漏哨兵（采购底价 / 成本 / 毛利 / 内部安全汇率严禁出现在对外单据）
                       "1,545", "2,490", "230.94", "372.20", "244.65", "246.36", "246.65", "1,637",
                       "6.62", "1.28", "2,205", "3,385", "600.28", "18.57",
                       "￥", "¥", "毛利率", "底价"]

# --- PI 档：PI-ATS-20261013-CO01-R1（2026-10-14 修订：踏板改价 + 全新件 + 7-9 天备货） ---
PI_R1_MUST_HAVE = [
    "ATS INTERNATIONAL TRADING",
    "武汉艾特斯进出口贸易有限公司",
    "DAP CR 13 15 A 05, Barranquilla, Atlántico, Colombia",
    "Incoterms 2020",
    "14 Oct 2026",
    "29 Oct 2026",
    "PI-ATS-20261013-CO01-R1",
    "N/A",
    "15 días calendario",
    "valid for 15 calendar days from the date of issue",
    "Shujun Tan (Max Tan) -- CEO",
    "Website: www.atstrading.cn",
    "ONE THOUSAND ONE HUNDRED SIXTY AND 00/100 ONLY",
    "MERCADO TERAN FABIAN ALBERTO",
    "Tax ID (NIT): 901318254-9",
    "SUBTOTAL PRODUCTS / SUBTOTAL PRODUCTOS (USD)",
    "AIR FREIGHT / FLETE AÉREO (USD)",
    "55.25", "78.25", "268.25", "536.50", "490.00", "670.00", "1,160.00",
    "J619001A201B",
    "100% Nuevo de fábrica",
    "30° / 35°",
    "7-9 business days",
    "aduana ágil",
    "50 KG gross weight per parcel",
    "CONFIRMACIÓN TÉCNICA DE PELDAÑOS",
    "Confirmed by Buyer",
    "not a tax invoice",
]
PI_R1_MUST_NOT = ["AITESH", "Aitesh", "AITESI", "Aitesi", "Company Seal", "DHL Express", "CO., LTD.",
                  "813.50", "190.00", "95.00", "1,062.85", "380.00", "549.35", "251.50", "188.50",
                  "682.85", "3,753.85", "4,236.85", "4,316.85",
                  "EIGHT HUNDRED THIRTEEN",
                  "valid for 7 days from the date of issue",
                  "3-5 business days", "Miami transit hub", "Package 3", "4 PCS", "Staggered",
                  "6204-2RS", "Pasamanos", "Polea", "Suzhou / Shanghai", "Sea LCL", "Leg 1", "Leg 2",
                  "ATS-CO-20261013-FM02", "ATS-CO-20261013-FM03", "ATS-CO-20261009-FM01"]

# --- PI 档：PI-ATS-20261026-CO01-R2 第二单（2 块三菱梯级 J619001A201B / 阿里信保订单 #319535443001025958） ---
# 2026-10-28 修复记录：本档 PI 的 Subtotal / TOTAL 单元格曾丢失千分位首位数字（渲染成 ",798.00"），
# 与阿里信保订单 USD 1,798.00 不一致。故把「行项合计 = 总额」「总额两处渲染」「禁止缺首位金额」
# 「旧档金额零残留」固化为可复跑的硬断言，改价后必须复跑本档。
# 2026-10-28 v2：按新口径重构 —— 收入 1,807.07 = 420.00 + 1,288.49 + 98.58，
# 保险行拆明 22.58 保费 + 76.00 首单结转；同时锁定「用词简单、字数少」的改写成果（旧冗词不得回潮）。
PI_R2_LINE_ITEMS = ["210", "420", "1,288.49", "22.58", "76", "98.58"]
PI_R2_TOTAL = "1,807.07"
PI_R2_TOTAL_VALUE = 420 + 1288.49 + 98.58  # 行项合计必须等于总额，缺一项即断言失败
PI_R2_FORBIDDEN_AMOUNTS = [
    "1,798", "1,798.00", "89.51", "13.51",     # v1 旧口径（改价后不得回潮）
    "210.00", "420.00", "76.00",               # 装饰尾数回潮哨兵（用户 2026-10-28 规则）
    "813.50", "1,160.00", "490.00", "670.00", "1,395.00", "1,517.00", "1,598.00",
    "1,050.00", "55.25", "268.25", "536.50", "1,062.85", "190.00", "95.00",
    "3,688.50", "1,380.00", "6,087.60",
]
# 千分位组前缺首位数字（",807.07"）或内部成本金额泄漏（",688.50"）——同一形态，一次拦住
MALFORMED_AMOUNT_RE = re.compile(r"(?<!\d),\d{3}\.\d{2}")
# 金额允许整数（210）或两位小数（1,288.49），两者都要能识别
AMOUNT_TOKEN_RE = re.compile(r"\d[\d,]*(?:\.\d{2})?")
# 纯装饰尾数 .00（用户 2026-10-28：对外对内都不写）
TRAILING_ZERO_RE = re.compile(r"\d[\d,]*\.00(?!\d)")

PI_R2_COMMON_MUST_HAVE = [
    "ATS INTERNATIONAL TRADING",
    "武汉艾特斯进出口贸易有限公司",
    "PI-ATS-20261026-CO01-R2",
    "319535443001025958",
    "Incoterms 2020",
    "8431.31",
    "J619001A201B",
    "MERCADO TERAN FABIAN ALBERTO",
    "901318254-9",
    "Shujun Tan (Max Tan) -- CEO",
    "cooper.c@atstrading.cn",
    "www.atstrading.cn",
    "420",
    "1,288.49",
    "98.58",
    "1,807.07",
]
PI_R2_EN_MUST_HAVE = PI_R2_COMMON_MUST_HAVE + [
    "ONE THOUSAND EIGHT HUNDRED SEVEN AND 07/100 US DOLLARS",
    "DAP Barranquilla",
    "working days",
    "current technical scope",
]
PI_R2_ES_MUST_HAVE = PI_R2_COMMON_MUST_HAVE + [
    "UN MIL OCHOCIENTOS SIETE DÓLARES CON 07/100 USD",
    "DAP Barranquilla",
    "días hábiles",
    "alcance técnico actual",
]
PI_R2_MUST_NOT = [
    "AITESH", "Aitesh", "AITESI", "Aitesi", "CO., LTD.", "Company Seal", "DHL Express",
    # v1 旧金额（改价后不得回潮）
    "1,798.00", "89.51", "13.51",
    # 旧档金额 / 旧版式残留哨兵（历次改价后不得回潮）
    "813.50", "1,160.00", "490.00", "670.00", "1,395", "1,517", "1,598",
    "1,050.00", "55.25", "268.25", "536.50", "1,062.85", "190.00", "95.00",
    # 冗词 / 生僻词哨兵（2026-10-28 简化改写后不得回潮）
    "Consignee", "statutory", "fortified", "Dispatch Protocol", "demarcación",
    "guacales", "Pasarela", "Peldaño de aleación", "Expedidor",
    # 对内账本泄漏哨兵（采购底价 / 成本 / 毛利严禁出现在对外单证）
    "3,688.50", "1,380.00", "毛利率", "底价",
]

PROFILES = {
    "pi": (PI_MUST_HAVE, PI_MUST_NOT),
    "pi_r1": (PI_R1_MUST_HAVE, PI_R1_MUST_NOT),
    "pi_r2": (PI_R2_EN_MUST_HAVE, PI_R2_MUST_NOT),
    "pi_r2_es": (PI_R2_ES_MUST_HAVE, PI_R2_MUST_NOT),
    "fm02": (QUOTE_FM02_MUST_HAVE, QUOTE_FM02_MUST_NOT),
    "fm03": (QUOTE_FM03_MUST_HAVE, QUOTE_FM03_MUST_NOT),
    "fm04": (QUOTE_FM04_MUST_HAVE, QUOTE_FM04_MUST_NOT),
}
PROFILES["quote"] = PROFILES["fm02"]  # 兼容旧调用
DEFAULT_PROFILE = "pi"


def export(html: Path, pdf: Path) -> None:
    # 每次用全新临时 profile，避免 Chrome 磁盘缓存导致导出旧版 HTML
    profile = tempfile.mkdtemp(prefix="pi-chrome-")
    uri = html.resolve().as_uri()
    res = subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            "--disable-application-cache",
            "--disk-cache-size=1",
            f"--user-data-dir={profile}",
            f"--print-to-pdf={pdf.resolve()}",
            uri,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        raise RuntimeError(f"chrome export failed: {res.stderr[-500:]}")


def check(pdf: Path, html: Path | None = None, profile: str = DEFAULT_PROFILE) -> None:
    if html is not None:
        src = html.read_text(encoding="utf-8")
        if profile in ("pi_r2", "pi_r2_es"):
            # R2 档的签名图不是 alt="Authorized Signature" 写法，改用本档真实标记做探针
            probes = {
                "base64 logo+sign (>=2)": src.count("data:image/png;base64") >= 2,
                "css print zoom": "zoom: ." in src,
                "html sign-img wrapper": 'class="sign-img"' in src,
                "html tfoot total cell": f">{PI_R2_TOTAL}<" in src,
            }
        else:
            probes = {"sign img injected": 'alt="Authorized Signature"' in src}
            if profile == "pi":
                probes.update({
                    "css min-height:108px": "min-height: 108px" in src,
                    "css space-between": "justify-content: space-between" in src,
                    "html sign-space": 'class="sign-space"' in src,
                    "html sign-top": 'class="sign-top"' in src,
                    "brand CO., LTD.": "ATS INTERNATIONAL TRADING CO., LTD." in src,
                })
        print("  --- html probes ---")
        for k, v in probes.items():
            print(f"    {k}: {v}")

    doc = fitz.open(pdf)
    page = doc[0]
    print(f"pages: {doc.page_count}  (A4: {round(page.rect.width)}x{round(page.rect.height)})")

    for img in page.get_images(full=True):
        rect = page.get_image_rects(img[0])
        if rect:
            r = rect[0]
            print(f"  image {img[2]}x{img[3]} -> displayed {round(r.width,1)}x{round(r.height,1)} pt at y={round(r.y0,1)}")

    words = page.get_text("words")
    left = [w for w in words if w[4] == "Authorized"]
    right = [w for w in words if w[4] == "Signature,"]
    if left and right:
        ly, ry = left[0][3], right[0][3]
        print(f"  sign line y: left={round(ly,1)} right={round(ry,1)} -> aligned: {abs(ly-ry) < 1.0}")

    blocks = page.get_text("blocks")
    bottom = max((b[3] for b in blocks), default=0)
    print(f"  content bottom {round(bottom,1)}pt / page {round(page.rect.height,1)}pt"
          f" -> page fill {bottom / page.rect.height:.0%}")

    must_have, must_not = PROFILES[profile]
    flat = " ".join(page.get_text().split())
    missing = [k for k in must_have if k not in flat]
    dirty = [k for k in must_not if k in flat]
    print(f"  missing fields: {missing}")
    print(f"  residue: {dirty}")
    print(f"  size: {round(os.path.getsize(pdf)/1024)} KB")


def assert_pi_r2_amounts(pdf: Path, html: Path | None = None) -> None:
    """PI-R2 金额自洽硬断言。

    覆盖 2026-10-28 事故：PI 的 Subtotal / TOTAL 单元格丢失千分位首位数字（渲染成 ",798.00"），
    与阿里信保订单 #319535443001025958 的 USD 1,798.00 不一致。
    断言项：单页 / 行项金额齐全 / 总额两处渲染 / 行项合计 = 总额 / 无缺首位金额形态 / 无旧档与内部成本金额。
    """
    problems: list[str] = []

    doc = fitz.open(pdf)
    if doc.page_count != 1:
        problems.append(f"页数必须为 1，实际 {doc.page_count}")
    flat = " ".join(doc[0].get_text().split())

    tokens = set(AMOUNT_TOKEN_RE.findall(flat))
    for amt in PI_R2_LINE_ITEMS:
        if amt not in tokens:
            problems.append(f"PDF 缺少行项金额 {amt}")
    total_hits = flat.count(PI_R2_TOTAL)
    if total_hits < 2:
        problems.append(f"总额 {PI_R2_TOTAL} 应在 Subtotal 与 TOTAL 两处出现，实际 {total_hits} 次")
    declared = float(PI_R2_TOTAL.replace(",", ""))
    if abs(PI_R2_TOTAL_VALUE - declared) > 0.005:
        problems.append(f"行项合计 {PI_R2_TOTAL_VALUE:.2f} ≠ PI 总额 {PI_R2_TOTAL}")
    for bad in PI_R2_FORBIDDEN_AMOUNTS:
        if bad in tokens:
            problems.append(f"旧档或内部金额残留：{bad}")
    malformed = sorted(set(MALFORMED_AMOUNT_RE.findall(flat)))
    if malformed:
        problems.append(f"缺首位或内部成本金额形态：{malformed}")
    zeros = sorted(set(TRAILING_ZERO_RE.findall(flat)))
    if zeros:
        problems.append(f"装饰尾数 .00 回潮：{zeros}")

    if html is not None:
        src = html.read_text(encoding="utf-8")
        html_tokens = set(AMOUNT_TOKEN_RE.findall(src))
        for amt in PI_R2_LINE_ITEMS + [PI_R2_TOTAL]:
            if amt not in html_tokens:
                problems.append(f"HTML 缺少金额 {amt}")
        html_bad = sorted(set(MALFORMED_AMOUNT_RE.findall(src)))
        if html_bad:
            problems.append(f"HTML 缺首位或内部成本金额形态：{html_bad}")
        html_zeros = sorted(set(TRAILING_ZERO_RE.findall(src)))
        if html_zeros:
            # 免责/历史文案里引用旧价时可忽略，但当前 PI 不含旧价，命中即需人工看
            problems.append(f"HTML 装饰尾数 .00：{html_zeros}")

    print(f"  [pi_r2 断言] 行项合计 {PI_R2_TOTAL_VALUE:.2f} / 总额 {PI_R2_TOTAL} / "
          f"总额渲染 {total_hits} 处 / 页数 {doc.page_count}")
    if problems:
        for p in problems:
            print(f"  [pi_r2 断言失败] {p}")
        raise SystemExit(1)
    print("  [pi_r2 断言] PASS")


def main() -> None:
    argv = sys.argv[1:]
    profile = DEFAULT_PROFILE
    positional: list[str] = []
    for a in argv:
        if a.startswith("--profile="):
            profile = a.split("=", 1)[1]
        else:
            positional.append(a)
    if profile not in PROFILES:
        raise SystemExit(f"unknown profile: {profile} (available: {', '.join(PROFILES)})")
    html = Path(positional[0]) if len(positional) > 0 else DEFAULT_HTML
    pdf = Path(positional[1]) if len(positional) > 1 else DEFAULT_PDF
    export(html, pdf)
    check(pdf, html, profile)
    if profile in ("pi_r2", "pi_r2_es"):
        assert_pi_r2_amounts(pdf, html)


if __name__ == "__main__":
    main()
