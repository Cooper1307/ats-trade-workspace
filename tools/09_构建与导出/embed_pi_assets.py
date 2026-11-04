# -*- coding: utf-8 -*-
"""
PI HTML 版式与资产注入器（幂等，可重复执行）。

负责三件事：
1. 官网/执照口径的公司名文本补丁；
2. 抬头 LOGO 与 Max 手写签名的 base64 内嵌（从 11_单据/_assets 读取）；
3. 签字栏 .sign 的 CSS 与 HTML 结构（左右两栏 flex 列布局、底端对齐、右栏等高签字占位）。

用法：
    python tools/09_构建与导出/embed_pi_assets.py [html_path]
"""
import base64
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
DEFAULT_HTML = ROOT / "11_单据" / "Ascender" / "01_形式发票PI" / "未加价版_切勿发送" / "首版样板_251.50_无踏板" / "PI-ATS-20261005-CO01_Ascender_Ingenieria.html"
LOGO = ROOT / r"11_单据\_assets\ATS_logo.png"
SIGN = ROOT / r"11_单据\_assets\ATS_signature.png"

# 公司英文名口径（2026-10-06 定案）：以「银行户名 / 阿里后台 / 历史模板」三方一致的
# `ATS INTERNATIONAL TRADING` 为准；自拟的英文拼音实体名（WUHAN AITESI...）无外部依据且与
# 银行户名冲突，已删除，抬头第二行只保留中文法定名。
TEXT_PATCHES = [
    (
        '<div class="brand">ATS INTERNATIONAL TRADING CO., LTD.</div>',
        '<div class="brand">ATS INTERNATIONAL TRADING</div>',
    ),
    (
        '<div class="brand-sub">WUHAN AITESI IMPORT &amp; EXPORT TRADE CO., LTD. · '
        '武汉艾特斯进出口贸易有限公司</div>',
        '<div class="brand-sub">武汉艾特斯进出口贸易有限公司</div>',
    ),
    (
        "Terms are subject to ATS International Trading Co., Ltd. standard commercial conditions.",
        "Terms are subject to ATS International Trading standard commercial conditions.",
    ),
    (
        "<strong>Beneficiary:</strong> ATS International Trading "
        "(Wuhan Aitesi Import &amp; Export Trade Co., Ltd.)<br>",
        "<strong>Beneficiary:</strong> ATS INTERNATIONAL TRADING (as per bank account name)<br>",
    ),
    (
        "        ATS INTERNATIONAL TRADING CO., LTD.<br>",
        "        ATS INTERNATIONAL TRADING<br>",
    ),
    # --- 2026-10-06 终审裁决落地 ---
    # 日期格式统一为 DD Mon YYYY（project_rules 商务英文标准第 7 条）
    ('<div class="val">05-Oct-2026</div>', '<div class="val">05 Oct 2026</div>'),
    # 2026-10-06 实发（北京时间 18:08 = 哥伦比亚同日清晨）→ 签发日改为 06 Oct 2026
    ('<div class="val">05 Oct 2026</div>', '<div class="val">06 Oct 2026</div>'),
    # PO / QO 规范写法
    ('<div class="val">- / None</div>', '<div class="val">N/A / N/A</div>'),
    # 补齐报价有效期
    (
        "<li>Country of Origin: China. Terms are subject to ATS International Trading "
        "standard commercial conditions.</li>",
        "<li>Country of Origin: China. Terms are subject to ATS International Trading "
        "standard commercial conditions.</li>\n"
        "      <li>This proforma invoice is valid for 7 days from the date of issue.</li>",
    ),
    # 签署人 = 签名人：签字栏列名与手写签名图必须同一人（Max / CEO）；禁止 Director 头衔
    ("Cooper Chen -- Technical Sales", "Shujun Tan (Max Tan) -- CEO"),
    ("Cooper Chen — Technical Sales Director", "Shujun Tan (Max Tan) -- CEO"),
    # 破折号统一为 --（对外英文规范）
    ("MERCADO TERAN FABIAN ALBERTO — Legal Representative", "MERCADO TERAN FABIAN ALBERTO -- Legal Representative"),
    (
        "Alibaba Trade Assurance Order — 100% advance payment.",
        "Alibaba Trade Assurance Order -- 100% advance payment.",
    ),
    ("Incoterms® 2020 · DAP Barranquilla · Page 1 of 1", "Incoterms® 2020 · DAP CR 13 15 A 05, Barranquilla · Page 1 of 1"),
    ("FSZ Series — 5-6 Stops Universal Controller", "FSZ Series -- 5-6 Stops Universal Controller"),
    (
        "<title>Proforma Invoice PI-ATS-20261005-CO01 — ASCENDER INGENIERIA &amp; ELEVADORES SAS</title>",
        "<title>Proforma Invoice PI-ATS-20261005-CO01 -- ASCENDER INGENIERIA &amp; ELEVADORES SAS</title>",
    ),
    # 加官网（提升单据正规度；注意官网公开着 Max/连董的联系方式，客户若主动查即可见）
    (
        "Tel / WhatsApp: +86 152 8265 1307 · Email: cooper.c@atstrading.cn",
        "Tel / WhatsApp: +86 152 8265 1307 · Email: cooper.c@atstrading.cn · "
        "Website: www.atstrading.cn",
    ),
    # 本单不盖公章 → 落款横线不写 "& Company Seal"
    (
        "Authorized Signature &amp; Company Seal / Firma y Sello",
        "Authorized Signature / Firma Autorizada",
    ),
    # 地址按营业执照住所逐字还原：执照为「B地块5号楼/单元9层2号」，不含编号 → 不臆造 Unit 5
    ("No. 2, 9th Floor, Unit 5, Building 5, Block B,", "Room 2, 9th Floor, Building 5, Block B,"),
    # 2026-10-06 中文英文润色（Max 审校意见，采纳项）
    ("- Terminals: Full pluggable green terminals included, no battery",
     "- Terminals: Complete pluggable screw terminal blocks included; battery-free."),
    ("standard export carton box package", "standard export carton packaging"),
    (
        "courier administrative handling fees are under Consignee's account per DHL regulation.",
        "courier administrative handling fees shall be for the Consignee's account "
        "in accordance with DHL regulations and local customs laws.",
    ),
    (
        "will be transmitted directly by ATS sales",
        "will be provided directly by ATS sales",
    ),
    # PRICE TERM 格子里 Incoterms 重复（标题已有），值里删括号
    (
        "DAP CR 13 15 A 05, Barranquilla, Atlántico, Colombia (Incoterms® 2020)</div>",
        "DAP CR 13 15 A 05, Barranquilla, Atlántico, Colombia</div>",
    ),
    # Currency 格里的 Origin 与 Remarks 8 重复，删掉
    ('      <div class="lbl" style="margin-top:5px;">Origin: China</div>\n', ""),
]

CSS_PATCHES = [
    (
        ".sign div { flex: 1; padding: 8px 14px 22px; border-right: 1px solid #ccc; font-size: 10px; }",
        ".sign > div { flex: 1; padding: 10px 14px 10px; border-right: 1px solid #ccc; font-size: 10px; "
        "display: flex; flex-direction: column; justify-content: space-between; min-height: 108px; }",
    ),
    (
        ".sign div:last-child { border-right: none; }",
        ".sign > div:last-child { border-right: none; }",
    ),
    (
        "  .sign-img img { height: 38px; width: auto; display: block; margin: 0 0 2px; }",
        "  .sign-img { height: 38px; display: flex; align-items: flex-end; margin-bottom: 2px; }\n"
        "  .sign-img img { height: 38px; width: auto; display: block; }\n"
        "  .sign-space { height: 38px; }",
    ),
    (
        "  .sign-img img { height: 46px; display: block; margin-bottom: 4px; }",
        "  .sign-img { height: 38px; display: flex; align-items: flex-end; margin-bottom: 2px; }\n"
        "  .sign-img img { height: 38px; width: auto; display: block; }\n"
        "  .sign-space { height: 38px; }",
    ),
    (
        "  .sign .line { margin-top: 6px; border-top: 1px solid #333; padding-top: 4px; font-size: 9px; color: #555; }",
        "  .sign .line { margin-top: 0; border-top: 1px solid #333; padding-top: 4px; font-size: 9px; color: #555; }",
    ),
    (
        "    .sign div { padding: 6px 12px 10px !important; }",
        "    .sign > div { min-height: 92px !important; padding: 6px 12px 6px !important; }",
    ),
    (
        "    .sign-img, .sign-space { height: 30px !important; }\n"
        "    .sign-img img { height: 30px !important; }",
        "    .sign-img, .sign-space { height: 30px !important; }\n"
        "    .sign-img img { height: 30px !important; }",
    ),
    # 放大打印字号、减少页底留白（0.82 字号偏小且页面下方大量空白；0.87 实测 1 页填充 93%）
    ("    body { padding: 0; max-width: none; zoom: .82; }",
     "    body { padding: 0; max-width: none; zoom: .87; }"),
    # 表头法定实体行视觉弱化（保留英文法定名，但不抢主品牌）
    ("  .brand-sub { font-size: 10px; color: #444; margin-top: 3px; }",
     "  .brand-sub { font-size: 9px; color: #666; margin-top: 3px; }"),
]

SIGN_HTML_NEW = """  <div class="sign">
    <div>
      <div class="sign-top">
        <strong>Confirmed by ATS</strong><br>
        ATS INTERNATIONAL TRADING CO., LTD.<br>
        Cooper Chen — Technical Sales Director
      </div>
      <div class="sign-img"><img src="__ATS_SIGN_B64__" alt="Authorized Signature"></div>
      <div class="line">Authorized Signature &amp; Company Seal / Firma y Sello</div>
    </div>
    <div>
      <div class="sign-top">
        <strong>Confirmed by Buyer</strong><br>
        ASCENDER INGENIERIA &amp; ELEVADORES SAS<br>
        MERCADO TERAN FABIAN ALBERTO — Legal Representative
      </div>
      <div class="sign-space"></div>
      <div class="line">Signature, Name &amp; Date / Firma, Nombre y Fecha</div>
    </div>
  </div>"""

SIGN_BLOCK_RE = re.compile(r'  <div class="sign">\n.*?\n  </div>', re.S)


def data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def main() -> None:
    html_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_HTML
    html = html_path.read_text(encoding="utf-8")

    for old, new in TEXT_PATCHES:
        if new in html:
            continue
        if old in html:
            html = html.replace(old, new)
        else:
            print("WARN: text anchor not found:", old[:60])

    for old, new in CSS_PATCHES:
        if new in html or old not in html:
            continue
        html = html.replace(old, new)

    if 'class="sign-space"' not in html:
        html, n = SIGN_BLOCK_RE.subn(lambda m: SIGN_HTML_NEW, html, count=1)
        print("sign block rebuilt:", n)

    html, n_logo = re.subn(
        r'(<div class="hd-logo"><img src=")[^"]*(" alt="ATS International Trading">)',
        lambda m: m.group(1) + data_uri(LOGO) + m.group(2),
        html,
    )
    html, n_sign = re.subn(
        r'(<div class="sign-img"><img src=")[^"]*(" alt="Authorized Signature">)',
        lambda m: m.group(1) + data_uri(SIGN) + m.group(2),
        html,
    )
    html_path.write_text(html, encoding="utf-8")
    print(f"logo: {n_logo}, signature: {n_sign}, bytes: {len(html.encode('utf-8'))}")


if __name__ == "__main__":
    main()
