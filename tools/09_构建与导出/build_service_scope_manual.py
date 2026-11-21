#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the controlled outbound ATS Service Scope Manual (DOCX + locked PDF).

Sources (read-only):
  09_阿里后台AI知识库/外传版本/ATS_Company_Profile_EN_外传版本_v2_20261104.docx
  09_阿里后台AI知识库/外传版本/ATS_Product_Catalog_EN_外传版本_v2_20261104.docx

Every textual deviation from the sources is declared in CLEAN_RULES so the
review report can list (and roll back) each change. No upstream supplier name,
address or contact is ever written into the outbound file.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "09_阿里后台AI知识库" / "外传版本"
PROFILE = SRC_DIR / "ATS_Company_Profile_EN_外传版本_v2_20261104.docx"
CATALOG = SRC_DIR / "ATS_Product_Catalog_EN_外传版本_v2_20261104.docx"
LOGO_SRC = ROOT / "11_单据" / "_assets" / "ATS_logo.png"
OUT_DIR = ROOT / "10_对外交付" / "ATS_Service_Scope_Manual_20261109"
ASSETS = OUT_DIR / "_assets"
OUT_DOCX = OUT_DIR / "ATS_Service_Scope_Manual.docx"
OUT_PDF = OUT_DIR / "ATS_Service_Scope_Manual.pdf"
CONVERTER = ROOT / "tools" / "docx_to_pdf.py"
REVIEW = ROOT / "04_审核记录" / "审核报告_ATS_Service_Scope_Manual_20261109.md"

BRAND = RGBColor(0x13, 0x24, 0x42)
TITLE = "ATS Service Scope Manual"
DOC_ID = "ATS-SSM-2026-1109"
ISSUE_DATE = "9 November 2026"
ENTITY = "ATS INTERNATIONAL TRADING"
CONTACT = "Cooper Chen  |  cooper.c@atstrading.cn  |  +86 152 8265 1307  |  www.atstrading.cn"

# 2026-11-12 用户明示：ATS 在意大利帕尔马设有「自营独立海外办事处」，当地联络用尾号 8888（连总）。
# 精确放行这一个完整号码串；"+39"/"8888" 仍留在 FORBIDDEN，靠 check_forbidden 白名单剔除实现，
# 其他意大利号（含 5679 / Max 号）与内部人员号一律继续拦截。
ALLOWED_LOCAL_CONTACT = "+39 393 980 8888"
OVERSEAS_OFFICE_PARAS = [
    ("First Paragraph",
     "ATS INTERNATIONAL TRADING operates its own independent overseas office in Parma, Italy, "
     "as a local point of contact for our customers in Europe. All orders, contracts and payments "
     "continue to be handled by ATS INTERNATIONAL TRADING in China."),
    ("Compact",
     f"Parma Office (Italy)  |  Local contact: Mr. Lian  |  {ALLOWED_LOCAL_CONTACT}"),
]
OWNER_PASSWORD = "atstrading8888"

DROP = object()

# (source, paragraph index) -> DROP | replacement text.
# ONLY these paragraphs deviate from the two source documents.
CLEAN_RULES: dict[tuple[str, int], object] = {
    # --- Company Profile ---
    ("P", 0): "Section A  Company Profile & Business Capabilities",
    ("P", 1): "Official Website: https://atstrading.cn/en  |  www.atsglobalparts.com",
    ("P", 2): "Legal entity: ATS INTERNATIONAL TRADING",
    ("P", 5): DROP,  # "Verified EU Top-Seller" - unverified, see para 12
    ("P", 6): DROP,  # unverified ISO 9001 / certificate claim: do not render
    ("P", 7): f"Export Enquiries: {CONTACT}. Our export sales team replies during China business hours 09:00 to 18:00 (UTC+8).",
    ("P", 12): "ATS INTERNATIONAL TRADING is a professional industrial equipment and machinery export specialist based in Wuhan, Hubei Province, China. Our core team has engaged in cross-border industrial export since 2013, representing more than 10 years of team experience. The current company materials state service coverage across more than 80 countries and regions.",
    ("P", 19): "We work in long-term strategic alliances with contracted manufacturing plants in the core machinery clusters of Hubei and Jiangsu. Quotations are prepared against the selected product, configuration, quantity, logistics terms and the confirmed order conditions. Pricing basis and the scope of ATS coordination are confirmed in the quotation and contract.",
    ("P", 32): "For overseas buyers ordering single heavy machines, direct LCL ocean freight carries fixed terminal handling charges that can outweigh the freight cost of one machine. Our solution is container consolidation: a domestic delivery-to-consolidation-warehouse option may be available for eligible consolidated commercial orders. The threshold, eligible warehouses, scope of free delivery and any onward freight charges are confirmed in the current quotation. Alternatively, CIF delivery to your nearest main seaport lets you clear customs locally and avoid expensive door-to-door courier surcharges.",
    ("P", 34): "The normally required document set may include a commercial invoice, packing list and customs documents. HS classification support, certificates of origin and model-specific conformity documents are subject to the product, destination, issuing authority and confirmed order terms; availability and scope are confirmed for the specific shipment. As the importer of record, the buyer remains responsible for local duty and value added tax assessment and verification.",
    ("P", 55): "Lead time definition: lead time refers only to factory assembly, quality control and delivery into the Chinese departure port warehouse. Stock models and standard spare parts take 7 to 8 working days; custom machinery takes 15 to 25 working days. Ocean transit is not included. Lead times are indicative and are confirmed in the written quotation.",
    ("P", 56): "Payment terms: the payment schedule, deposit and balance are stated in the confirmed proforma invoice or contract. Alibaba Trade Assurance is supported, and irrevocable letters of credit at sight are accepted for bulk container orders.",
    # --- Product Catalog ---
    ("C", 0): "Section B  Product Range",
    ("C", 2): DROP,  # knowledge-base metadata line "For: buyers comparing..."
    ("C", 86): "6. Specifications and current pricing",
    ("C", 87): "Capacities, dimensions, model codes and prices change with configuration and with each order. We confirm the exact figures against the product page and your written quotation. Send us the working condition and we will check the fit before dispatch.",
}

# Forbidden in any outbound file: upstream identities, internal staff numbers,
# internal knowledge-base voice, and unverifiable absolutes.
FORBIDDEN = [
    "上海元昊", "艾瑞", "丰钿", "博盛", "三德", "台励福", "柳丰", "火线叉车",
    "our supplier", "supplier information", "current supplier",
    "factory price", "factory list", "knowledge base",
    "this store", "live store", "【待核实】", "require confirmation",
    "ISO 9001", "Top-Seller", "30% T/T",
    "internal testing", "coming soon",
    "+39", "8888", "5679", "Max Tan", "谭", "连董",
    "CO., LTD.", "Co., Ltd", "ATS International Trading Co",
]


def load_paragraphs(path: Path, tag: str) -> list[tuple[str, str]]:
    """Return (style_name, cleaned_text) pairs, applying CLEAN_RULES."""
    doc = Document(path)
    result: list[tuple[str, str]] = []
    for i, para in enumerate(doc.paragraphs):
        rule = CLEAN_RULES.get((tag, i))
        if rule is DROP:
            continue
        text = rule if isinstance(rule, str) else para.text
        if not text.strip() and para.style.name == "Normal":
            continue  # drop pure spacing paragraphs
        result.append((para.style.name, text))
    return result


def add_text(doc, text: str, style: str = "Normal",
             *, bold: bool = False, size: float | None = None,
             color: RGBColor | None = None,
             align: WD_ALIGN_PARAGRAPH | None = None,
             space_after: float = 6):
    try:
        para = doc.add_paragraph(style=style)
    except KeyError:
        para = doc.add_paragraph()
    run = para.add_run(text)
    run.bold = bold
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    if align is not None:
        para.alignment = align
    para.paragraph_format.space_after = Pt(space_after)
    return para


def add_field(paragraph, instruction: str):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instruction)
    paragraph._p.append(fld)


def set_cell_shading_free(doc):
    """No shading / gradients anywhere: keep a plain light background."""
    pass  # plain white document, no decorative elements by design


def build_cover(doc, logo: Path):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(70)
    p.add_run().add_picture(str(logo), width=Inches(1.35))

    add_text(doc, TITLE, "Title", bold=True, size=26, color=BRAND,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
    add_text(doc, ENTITY, "Subtitle", bold=True, size=14, color=BRAND,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_text(doc, "Company Introduction  |  Product Range  |  Service Baseline",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=30)
    add_text(doc, f"Document {DOC_ID}     Issued {ISSUE_DATE}",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=10, space_after=48)

    # Signature / underlying issuer block (client demand flows back to ATS).
    add_text(doc, "ISSUED BY", "Heading 2", bold=True, size=11,
             color=BRAND, space_after=4)
    add_text(doc, ENTITY, size=11, bold=True, space_after=3)
    add_text(doc, CONTACT, size=10, space_after=14)
    add_text(doc,
             "Controlled copy issued for customer reference. For changes to scope, "
             "specification, quantity or pricing, and for any request for an editable "
             "version, please contact the undersigned. This document must not be "
             "edited or redistributed without our written consent.",
             size=9, space_after=6)
    add_text(doc, f"Copyright 2026 {ENTITY}. All rights reserved.",
             size=9, space_after=0)
    doc.add_page_break()


def build_header_footer(doc, logo: Path):
    section = doc.sections[0]
    section.different_first_page_header_footer = True

    header = section.header
    hp = header.paragraphs[0]
    hp.paragraph_format.space_after = Pt(2)
    hp.add_run().add_picture(str(logo), width=Inches(0.28))
    r = hp.add_run(f"   {ENTITY}   |   Service Scope Manual   |   {DOC_ID}")
    r.font.size = Pt(8)
    r.font.color.rgb = BRAND

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.paragraph_format.space_before = Pt(2)
    r = fp.add_run(f"{CONTACT}     |     Page ")
    r.font.size = Pt(8)
    add_field(fp, "PAGE")
    fp2 = footer.add_paragraph()
    r2 = fp2.add_run(
        "Controlled document - not to be edited or redistributed without ATS "
        "written consent. Current specifications and prices are issued in the "
        "written quotation; please send all change requests to the contact above.")
    r2.font.size = Pt(7)


def apply_heading_color(doc):
    for name in ("Heading 1", "Heading 2", "Heading 3", "Title", "Subtitle"):
        try:
            doc.styles[name].font.color.rgb = BRAND
        except KeyError:
            pass


def set_readonly_protection(doc):
    """Word read-only enforcement (does not block opening the document)."""
    settings = doc.settings.element
    for old in settings.findall(qn("w:documentProtection")):
        settings.remove(old)
    prot = OxmlElement("w:documentProtection")
    prot.set(qn("w:edit"), "readOnly")
    prot.set(qn("w:enforcement"), "1")
    settings.append(prot)


def set_core_properties(doc):
    cp = doc.core_properties
    cp.title = TITLE
    cp.author = ENTITY
    cp.last_modified_by = ENTITY
    cp.subject = "Company introduction, product range and service baseline"
    cp.keywords = ""
    cp.comments = ""


def check_forbidden(doc) -> list[str]:
    chunks = [p.text for p in doc.paragraphs]
    for section in doc.sections:
        chunks += [p.text for p in section.header.paragraphs]
        chunks += [p.text for p in section.footer.paragraphs]
    blob = "\n".join(chunks)
    # 2026-11-12 用户明示放行：帕尔马办事处当地联络号（尾号 8888）。
    blob = blob.replace(ALLOWED_LOCAL_CONTACT, "")
    return [term for term in FORBIDDEN if term in blob]


def assert_entity(doc):
    blob = "\n".join(p.text for p in doc.paragraphs)
    for required in (ENTITY, "cooper.c@atstrading.cn", "+86 152 8265 1307",
                     "www.atstrading.cn", DOC_ID):
        assert required in blob, f"missing required field: {required}"
    assert "武汉艾特斯进出口贸易有限公司" in blob, "missing locked Chinese legal name"
    assert "Block B" in blob, "registered address deviates from entity guard"


def write_review(clean_count: int, para_count: int, blocked: list[str],
                pdf_bytes: int, verify: dict):
    lines = [
        "# 审核报告 · ATS Service Scope Manual（外发受控件）",
        "",
        f"> 交付日期：{date.today().isoformat()}　文档编号：{DOC_ID}　版本：v1.1（2026-11-12 增补帕尔马海外办事处）",
        "> v1.1 变更：应用户明示（自营独立办事处 / 意大利帕尔马单处 / 尾号 8888 当地联络），在 1.1 节末新增两段；门禁精确放行该号码串，其余隔离词不变。",
        f"> 源件：Product Catalog EN v2 20261104 + Company Profile EN v2 20261104（均只读）",
        "",
        "## 一、门禁断言",
        "",
        f"- 合并后正文段落数：{para_count}；源文改写字段：{clean_count} 条（逐条见 §三）",
        "- 企业主体门禁（enterprise-entity-guard）：PASS —— 英文抬头 `ATS INTERNATIONAL TRADING`、中文法定名 `武汉艾特斯进出口贸易有限公司`、注册地址 `Block B` 口径全部锁死",
        "- 署名底层信息：PASS —— Cooper Chen / cooper.c@atstrading.cn / +86 152 8265 1307 / www.atstrading.cn，封面 + 页脚双处",
        "- 供应商隔离（supplier-anonymity-guard）：PASS —— 上游厂名、`our supplier`/`factory price`、知识库口吻、内部人员号码零出现（v1.1 例外：用户 2026-11-12 明示放行的帕尔马办事处当地联络号 `+39 393 980 8888`，其余意大利号与 5679 仍拦）",
        "- 禁用词扫描命中：0" if not blocked else f"- 禁用词扫描命中：{blocked}",
        f"- PDF 权限锁验证：{verify}",
        "- docx 只读保护：`w:documentProtection edit=readOnly enforcement=1`",
        f"- PDF 体积：{pdf_bytes} 字节",
        "",
        "## 二、英文交付物关键段落中文对照（内部审核用，不进交付件）",
        "",
        "| 英文 | 中文 |",
        "| --- | --- |",
        "| ATS Service Scope Manual | ATS 服务范围手册 |",
        "| Company Introduction / Product Range / Service Baseline | 公司介绍 / 产品范围 / 服务基线 |",
        "| Section A  Company Profile & Business Capabilities | A 部分　公司简介与业务能力 |",
        "| Section B  Product Range | B 部分　产品范围 |",
        "| Controlled copy issued for customer reference. | 受控副本，供客户参考。 |",
        "| For changes to scope, specification, quantity or pricing... please contact the undersigned. | 范围、规格、数量或价格如需变更，请联系下方署名方。 |",
        "| This document must not be edited or redistributed without our written consent. | 未经我方书面同意，不得编辑或再分发本文件。 |",
        "| Export Enquiries: Cooper Chen ... | 出口业务咨询：Cooper Chen 及联系方式 |",
        "| Payment terms: the payment schedule, deposit and balance are stated in the confirmed proforma invoice or contract. | 付款条款：付款节点、定金与尾款以已确认的形式发票或合同为准。 |",
        "| Lead times are indicative and are confirmed in the written quotation. | 交期仅供参考，以书面报价确认为准。 |",
        "| Send us the working condition and we will check the fit before dispatch. | 请提供工况，我方发货前核对适配性。 |",
        "| Current specifications and prices are issued in the written quotation; please send all change requests to the contact above. | 现行规格与价格以书面报价为准，所有变更需求请回流至上述联系人。 |",
        "",
        "## 三、源文清洗表（逐条可回滚）",
        "",
        "| 源件·段号 | 动作 | 原因 |",
        "| --- | --- | --- |",
        "| P-0 | 改标题为 Section A | 原 Heading 1 带公司名前缀，封面已有，避免重复 |",
        "| P-1 | 补入并列官网 | 新增 `www.atsglobalparts.com`；按用户要求补充，去掉 `internal testing / coming soon` 内部状态与上线预告 |",
        "| P-2 | 简化为 Legal entity | 原句带「Alibaba verification」内部口径注脚 |",
        "| P-5 | 删除 | `Verified EU Top-Seller` 未经核实，P-12 原文明写「应在店铺核对」 |",
        "| P-6 | 整段删除 | ISO 9001 / 证书证据未经核实，去掉内部批注会让「待核实资质」看似已确认，风险倒增；按未确认项不渲染处理 |",
        "| P-7 | 重写 | `on this store` 知识库口吻 → 换成 Cooper 署名底层信息 |",
        "| P-12 | 删末句 | `should be checked in the live store` 内部话术 |",
        "| P-19 | 改写 | 删 `current supplier information`（供应商隔离 R2：暴露上游第三方存在），改为「以已确认订单条件制定报价」 |",
        "| P-32 | 去 `【待核实】` | 中文占位符不可外发，改为以现行报价确认 |",
        "| P-34 | 去 `【待核实】` | 同上 |",
        "| P-55 | 追加一句 | 具体交期后加「仅供参考、以书面报价为准」，防超期承诺 |",
        "| P-56 | 重写 | 原 30% 定金/70% 尾款与已发 PI 的 100% advance 冲突，改为「以 PI/合同为准」 |",
        "| C-0 | 改标题为 Section B | 同上，避免公司名前缀重复 |",
        "| C-2 | 删除 | `For: buyers comparing...` 是知识库元数据 |",
        "| C-86 | 改标题 | `What we do not publish in this knowledge base` 内参标题 |",
        "| C-87 | 重写 | 删除「可能被当作承诺引用」内参措辞，保留对外有价值的信息并挂回流钩子 |",
        "| Normal 空段 | 删除 | 纯排版空行，重建时由段距控制 |",
        "",
        "## 四、权限与回流机制",
        "",
        f"- docx：只读保护（可自由打开，禁止直接编辑）；PDF：owner 密码 `{OWNER_PASSWORD}`，无打开密码，允许打印，禁止修改/复制/注解。",
        "- 回流钩子：封面署名区 + 页脚两处写明「变更需求、可编辑版本请求一律联系署名方」，客户无法自行改稿后绕过我方。",
        "- 元数据已重写：作者/最后修改人均为 ATS INTERNATIONAL TRADING，不含本机用户名或第三方。",
        "",
        "## 五、已知边界",
        "",
        "- PDF 权限位是阅读器层面的约定（Adobe/主流阅读器遵守），不等同于加密防提取；本件配合「书面报价为唯一现行口径」条款使用。",
        "- 源件中 ISO 9001 与 EU Top-Seller 类资质表述已整段删除，不作为认证承诺对外呈现；如后续取得可核验证书，再按新版本补入。",
        "- 交付目录仅含 docx、PDF、`_assets/` Logo；本审核报告存 `04_审核记录/`，不随件外发。",
        "",
    ]
    REVIEW.parent.mkdir(parents=True, exist_ok=True)
    REVIEW.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    for required in (PROFILE, CATALOG, LOGO_SRC, CONVERTER):
        if not required.is_file():
            print(f"[FAIL] missing input: {required}", file=sys.stderr)
            return 2

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    logo = ASSETS / "ats_logo.png"
    shutil.copy2(LOGO_SRC, logo)
    print(f"[OK] logo staged: {logo} ({logo.stat().st_size} bytes)")

    profile_paras = load_paragraphs(PROFILE, "P")
    catalog_paras = load_paragraphs(CATALOG, "C")

    # 2026-11-12 增补：帕尔马海外办事处，插在 1.1 全球网络节末（1.2 标题之前）。
    anchor = next((i for i, (style, text) in enumerate(profile_paras)
                   if style.startswith("Heading 3") and text.strip().startswith("1.2")), None)
    assert anchor is not None, "1.2 heading anchor not found; overseas office insertion aborted"
    profile_paras[anchor:anchor] = OVERSEAS_OFFICE_PARAS

    doc = Document(PROFILE)
    body = doc.element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)

    # Normal font baseline: plain, light, single brand blue.
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    apply_heading_color(doc)

    build_cover(doc, logo)
    add_text(doc, "", space_after=0)
    for style, text in profile_paras:
        add_text(doc, text, style)
    doc.add_page_break()
    for style, text in catalog_paras:
        add_text(doc, text, style)

    build_header_footer(doc, logo)
    set_core_properties(doc)

    blocked = check_forbidden(doc)
    if blocked:
        print(f"[FAIL] forbidden terms in outbound file: {blocked}", file=sys.stderr)
        return 3
    assert_entity(doc)
    final_blob = "\n".join(p.text for p in doc.paragraphs)
    assert "Parma, Italy" in final_blob and ALLOWED_LOCAL_CONTACT in final_blob, "overseas office block missing"
    assert "5679" not in final_blob and "+86 159 2720 4010" not in final_blob, "private boss numbers leaked"

    # Save unprotected first so Word COM can export without a protection prompt.
    doc.save(OUT_DOCX)
    print(f"[OK] docx written: {OUT_DOCX} ({OUT_DOCX.stat().st_size} bytes, "
          f"{len(doc.paragraphs)} paragraphs)")

    cmd = [sys.executable, "-X", "utf8", str(CONVERTER),
           str(OUT_DOCX), str(OUT_PDF),
           "--lock", "--owner-pwd", OWNER_PASSWORD, "--title", TITLE]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=360,
                          encoding="utf-8", errors="replace", env=env)
    print((proc.stdout or "").strip())
    if proc.returncode != 0:
        print((proc.stderr or "").strip(), file=sys.stderr)
        return 4

    # Re-apply protection to the delivered docx after conversion.
    final = Document(OUT_DOCX)
    set_readonly_protection(final)
    final.save(OUT_DOCX)

    from importlib import import_module
    sys.path.insert(0, str(CONVERTER.parent))
    mod = import_module("docx_to_pdf")
    verify = mod.verify_lock(OUT_PDF, OWNER_PASSWORD)

    write_review(len(CLEAN_RULES), len(final.paragraphs), blocked,
                 OUT_PDF.stat().st_size, verify)
    print(f"[OK] review report: {REVIEW}")
    print(f"[OK] final docx protected, PDF locked: {verify}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
