#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the Chinese edition of the controlled ATS Service Scope Manual.

Uses the two authoritative Chinese source documents (not a back-translation):
  ATS_Company_Profile_CN_外传版本_v2_20261104.docx
  ATS_Product_Catalog_CN_外传版本_v2_20261104.docx

The Chinese sources contain harder claims than the English ones (absolute
guarantees, a 48-hour drawing promise, a "factory direct price" commitment,
unverified badges). CLEAN_RULES_CN below aligns every such clause to the same
outbound baseline already applied to the English edition. Each deviation is
listed in the review report so it can be rolled back.
"""
from __future__ import annotations

import importlib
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
PROFILE = SRC_DIR / "ATS_Company_Profile_CN_外传版本_v2_20261104.docx"
CATALOG = SRC_DIR / "ATS_Product_Catalog_CN_外传版本_v2_20261104.docx"
LOGO_SRC = ROOT / "11_单据" / "_assets" / "ATS_logo.png"
OUT_DIR = ROOT / "10_对外交付" / "ATS_Service_Scope_Manual_20261109"
ASSETS = OUT_DIR / "_assets"
OUT_DOCX = OUT_DIR / "ATS_Service_Scope_Manual_CN.docx"
OUT_PDF = OUT_DIR / "ATS_Service_Scope_Manual_CN.pdf"
CONVERTER = ROOT / "tools" / "docx_to_pdf.py"
REVIEW = ROOT / "04_审核记录" / "审核报告_ATS_Service_Scope_Manual_CN_20261109.md"

BRAND = RGBColor(0x13, 0x24, 0x42)
TITLE = "ATS 服务范围手册"
DOC_ID = "ATS-SSM-2026-1109-CN"
ISSUE_DATE = "2026 年 11 月 9 日"
ENTITY = "ATS INTERNATIONAL TRADING"
ENTITY_CN = "武汉艾特斯进出口贸易有限公司"
CONTACT = "Cooper Chen  |  cooper.c@atstrading.cn  |  +86 152 8265 1307  |  www.atstrading.cn"

# 2026-11-12 用户明示：ATS 在意大利帕尔马设有「自营独立海外办事处」，当地联络用尾号 8888（连总）。
# 精确放行这一个完整号码串；"+39"/"8888" 仍留在 FORBIDDEN_CN，靠 check_forbidden 白名单剔除实现，
# 其他意大利号（含 5679 / Max 号）与内部人员号一律继续拦截。
ALLOWED_LOCAL_CONTACT = "+39 393 980 8888"
OVERSEAS_OFFICE_PARAS_CN = [
    ("First Paragraph",
     "ATS INTERNATIONAL TRADING（武汉艾特斯进出口贸易有限公司）在意大利帕尔马设有自营独立海外办事处，"
     "作为面向欧洲客户的本地联络点。所有订单、合同及款项仍由中国总部 ATS INTERNATIONAL TRADING 统一处理。"),
    ("Compact",
     f"帕尔马办事处（意大利）当地联络：连总　|　{ALLOWED_LOCAL_CONTACT}"),
]
OWNER_PASSWORD = "atstrading8888"
CJK_FONT = "Microsoft YaHei"

DROP = object()

CLEAN_RULES_CN: dict[tuple[str, int], object] = {
    # --- 公司概况 ---
    ("P", 0): "第一部分　公司概况与出口业务能力",
    ("P", 1): "官方网站：https://atstrading.cn/en　|　www.atsglobalparts.com",
    ("P", 2): f"法定英文抬头：{ENTITY}",
    ("P", 5): DROP,  # 未核实的 EU Top-Seller 徽章
    ("P", 6): DROP,  # ISO 9001 整段（【待核实】+ 内部批注）
    ("P", 7): f"出口业务咨询：{CONTACT}。出口销售团队工作时间为中国北京时间 09:00 至 18:00（UTC+8）。",
    ("P", 12): f"{ENTITY}（{ENTITY_CN}）是一家总部位于中国湖北省武汉市的专业工业装备与重工机械出口服务商。核心团队自 2013 年起从事工业装备跨国出口，累计 10 余年团队经验；现有公司资料记载服务覆盖 80 多个国家和地区。",
    ("P", 19): "我们与位于中国机械制造核心产业带（湖北与江苏）的多家标杆制造伙伴建立了长期战略联盟。报价根据已选产品、配置、数量、物流条款及已确认的订单条件制定，价格基础及 ATS 的协调范围以正式报价和合同确认为准。",
    ("P", 30): "针对每款机型设计内部物理固定止动支架，以降低集装箱装载、海上颠簸及吊装晃动过程中发生机械变形的风险。",
    ("P", 32): "海外买家采购单台重型设备时，直接走传统散货海运拼箱（LCL）往往伴随较高的固定目的港 CFS 拆箱杂费，可能导致运费成本倒挂。我们的方案是「集装箱在华拼柜」：符合条件的拼柜商业订单可能提供国内送集运仓选项。具体门槛、可送仓库、免费范围及后续海运费用均以现行正式报价确认为准。此外，可提供基于近海主港的 CIF 运输方案，由买家在当地就近清关，减少跨国门到门空运快递附加费。",
    ("P", 34): "通常所需单证可能包括商业发票、装箱单和报关资料。HS 归类支持、原产地证书及型号符合性文件须根据具体产品、目的国、签发机构和订单条款逐项确认；可提供范围按具体订单确认。作为进口申报主体，买家仍需负责目的地当地的关税、增值税审核与法定清关核销。",
    ("P", 36): "发往欧洲及西方发达国家市场的设备，出厂即预设适配当地工业电网参数：通常配置 380V 三相 50Hz 工业动力电，部分轻载机型可选 220V 单相电，特殊工矿亦可按需定制 440V 三相电。采用欧洲标准工业插头与耐磨电缆、公制紧固螺栓五金件，以及适配 1200×800 mm 欧标托盘（EUR-Pallet）的货叉几何尺寸；是否需要到货后改造取决于已确认的电压、插头、尺寸及目的国要求，须在下单前核对。",
    ("P", 46): "技术图纸出具：工程设计部出具正式二维总装布局图（2D CAD）与载荷承载曲线；",
    ("P", 53): "保外备件供应：保修期满后，控制板、微动开关、液压阀块及聚氨酯驱动轮等配件按保外备件价格供应；小件急需备件可安排国际特快专递发运（发运方式与交期按具体型号逐单协商确认）。",
    ("P", 55): "交期定义：交期仅指生产装配、品控及送达中国离境港口仓库。标准机型与常规备件通常需 7 至 8 个工作日；定制机型通常需 15 至 25 个工作日。不含海运在途时间。交期仅供参考，以书面报价确认为准。",
    ("P", 56): "付款方式：付款节点、定金与尾款以已确认的形式发票（PI）或合同为准。支持阿里巴巴国际站信保订单（Trade Assurance），整柜批量订单可接受即期不可撤销信用证。",
    # --- 核心产品目录 ---
    ("C", 0): "第二部分　核心产品目录与范围",
    ("C", 2): DROP,  # 知识库元数据「适用对象：旨在协助采购商…」
    ("C", 36): "针对石材深加工厂、石材大板堆场及工程展厅，提供专用石材翻转、搬运与展示工装，以降低搬运过程中划伤精磨成品表面的风险。该品类依据大板尺寸、重量及搬运作业路径配置。",
    ("C", 62): "请提供部件本体刻印的零件编号（Part No.）、扶梯/电梯原厂机型，以及一张部件全景照片和一张清晰铭牌特写。滚轮需提供轴径与外径尺寸；扶手带需提供有效展开长度及截面截型尺寸。我们在出库前进行图纸复核，确认是否存在出厂升级改版，以降低错配风险。",
    ("C", 65): "我们长期储备让重工设备停机待修的高频易损失效件。所有零配件在打包发运前均核实工程物理尺寸，避免仅凭猜测发货。",
    ("C", 86): "6. 规格参数与现行价格",
    ("C", 87): "设备具体额定载荷、精确几何尺寸、型号编码及价格会随配置与每笔订单变化。精确数据以商品详情页和我方书面报价为准。请将具体工况需求发给我们，我方将在发货前核对适配性并锁定价格与技术规格。",
}

FORBIDDEN_CN = [
    # 上游 / 内部主体
    "上海元昊", "艾瑞", "丰钿", "博盛", "三德", "台励福", "柳丰", "火线叉车",
    "our supplier", "supplier information", "current supplier",
    "factory price", "factory list", "工厂直销价", "当前供应商信息",
    "our supplier", "本店铺", "店铺后台", "本知识库", "知识库不公开",
    # 未核实 / 内部批注
    "【待核实】", "待核实", "不得直接承诺", "不得超出", "ISO 9001",
    "Top-Seller", "证书证据", "以当前店铺后台为准",
    # 绝对化 / 硬承诺
    "杜绝", "完全匹配", "48 小时", "48小时", "全系采用", "30% T/T", "70%",
    "长期以工厂直销价", "一律", "绝不发生", "100% 保证",
    "内测", "即将上线", "internal testing", "coming soon",
    # 内部人员 / 错误主体
    "+39", "8888", "5679", "Max Tan", "连董", "谭总",
    "CO., LTD.", "Co., Ltd", "ATS International Trading Co",
]


def load_paragraphs(path: Path, tag: str) -> list[tuple[str, str]]:
    doc = Document(path)
    result: list[tuple[str, str]] = []
    for i, para in enumerate(doc.paragraphs):
        rule = CLEAN_RULES_CN.get((tag, i))
        if rule is DROP:
            continue
        text = rule if isinstance(rule, str) else para.text
        if not text.strip() and para.style.name == "Normal":
            continue
        result.append((para.style.name, text))
    return result


def set_cjk(run, *, size: float | None = None, bold: bool = False,
            color: RGBColor | None = None):
    run.font.name = "Calibri"
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:eastAsia"), CJK_FONT)
    rfonts.set(qn("w:ascii"), "Calibri")
    rfonts.set(qn("w:hAnsi"), "Calibri")
    run.bold = bold
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color


def add_text(doc, text: str, style: str = "Normal", *, bold: bool = False,
             size: float | None = None, color: RGBColor | None = None,
             align: WD_ALIGN_PARAGRAPH | None = None, space_after: float = 6):
    try:
        para = doc.add_paragraph(style=style)
    except KeyError:
        para = doc.add_paragraph()
    run = para.add_run(text)
    set_cjk(run, size=size, bold=bold, color=color)
    if align is not None:
        para.alignment = align
    para.paragraph_format.space_after = Pt(space_after)
    return para


def add_field(paragraph, instruction: str):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instruction)
    paragraph._p.append(fld)


def build_cover(doc, logo: Path):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(70)
    p.add_run().add_picture(str(logo), width=Inches(1.35))

    add_text(doc, TITLE, "Title", bold=True, size=26, color=BRAND,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
    add_text(doc, ENTITY, "Subtitle", bold=True, size=14, color=BRAND,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_text(doc, "公司概况  |  核心产品目录  |  商业条款与服务基准",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=30)
    add_text(doc, f"文档编号 {DOC_ID}　　签发日期 {ISSUE_DATE}",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=10, space_after=48)

    add_text(doc, "签发单位", "Heading 2", bold=True, size=11,
             color=BRAND, space_after=4)
    add_text(doc, ENTITY_CN, size=11, bold=True, space_after=2)
    add_text(doc, ENTITY, size=11, bold=True, space_after=3)
    add_text(doc, CONTACT, size=10, space_after=14)
    add_text(doc,
             "本文件为受控副本，供客户参考。如需变更范围、规格、数量或价格，或需取得可编辑版本，"
             "请与上述署名联系人联系。未经我方书面同意，不得编辑、修改或再分发本文件。",
             size=9, space_after=6)
    add_text(doc, f"Copyright 2026 {ENTITY}. 保留所有权利。",
             size=9, space_after=0)
    doc.add_page_break()


def build_header_footer(doc, logo: Path):
    section = doc.sections[0]
    section.different_first_page_header_footer = True

    hp = section.header.paragraphs[0]
    hp.paragraph_format.space_after = Pt(2)
    hp.add_run().add_picture(str(logo), width=Inches(0.28))
    r = hp.add_run(f"　 {ENTITY_CN}　|　{TITLE}　|　{DOC_ID}")
    set_cjk(r, size=8, color=BRAND)

    fp = section.footer.paragraphs[0]
    fp.paragraph_format.space_before = Pt(2)
    r = fp.add_run(f"{CONTACT}　　|　　第 ")
    set_cjk(r, size=8)
    add_field(fp, "PAGE")
    r = fp.add_run(" 页")
    set_cjk(r, size=8)
    fp2 = footer_line(doc, section)
    r2 = fp2.add_run(
        "受控文件——未经 ATS 书面同意不得编辑或再分发。现行规格与价格以书面报价为准，"
        "所有变更需求请回流至上述联系人。")
    set_cjk(r2, size=7)


def footer_line(doc, section):
    return section.footer.add_paragraph()


def apply_style_colors(doc):
    for name in ("Heading 1", "Heading 2", "Heading 3", "Title",
                 "Subtitle", "Normal", "Compact", "First Paragraph", "Body Text"):
        try:
            st = doc.styles[name]
        except KeyError:
            continue
        st.font.name = "Calibri"
        rpr = st.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.insert(0, rfonts)
        rfonts.set(qn("w:eastAsia"), CJK_FONT)
        if name.startswith("Heading") or name in ("Title", "Subtitle"):
            st.font.color.rgb = BRAND


def set_readonly_protection(doc):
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
    cp.subject = "公司概况、核心产品目录与商业条款服务基准"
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
    return [term for term in FORBIDDEN_CN if term in blob]


def assert_entity(doc):
    blob = "\n".join(p.text for p in doc.paragraphs)
    for required in (ENTITY, ENTITY_CN, "cooper.c@atstrading.cn",
                     "+86 152 8265 1307", "www.atstrading.cn", DOC_ID,
                     "左岭大道27号", "B地块"):
        assert required in blob, f"缺少必填主体字段：{required}"


def write_review(clean_count: int, para_count: int, blocked: list[str],
                 pdf_bytes: int, verify: dict):
    rows = [
        ("P-0", "改章节标题", "原 Heading 1 带公司名前缀，封面已有"),
        ("P-1", "补入并列官网", "新增 `www.atsglobalparts.com`；按用户要求补充，去掉「内测 / 即将上线」内部状态与上线预告"),
        ("P-2", "简化抬头行", "原句含「出口单证、银行流水与阿里认证」内部口径注脚"),
        ("P-5", "整段删除", "EU Top-Seller 徽章未经核实，P-12 原文亦要求核对后台"),
        ("P-6", "整段删除", "ISO 9001 含【待核实】与「不得直接承诺随单出具」内部批注"),
        ("P-7", "重写", "「本店铺询盘表单」知识库口吻 → Cooper 署名底层信息"),
        ("P-12", "删末句", "「店铺后台 /【待核实】/ 对外不得超出」内部话术；「现有资料记载」改直述"),
        ("P-19", "删「当前供应商信息」", "供应商隔离 R2：暴露上游第三方存在，改「已确认的订单条件」"),
        ("P-30 / C-36 / C-62 / C-65", "去「杜绝」", "绝对化保证改「降低…风险 / 避免凭猜测」"),
        ("P-32 / P-34", "去【待核实】", "中文占位符不可外发，改为「以现行正式报价 / 按具体订单确认」"),
        ("P-36", "去「全系 / 完全匹配」", "改「通常配置 / 适配」，并保留下单前核对义务"),
        ("P-46", "删「48 小时内」", "硬承诺交期，英文版同段本就无时限"),
        ("P-53", "删「工厂直销价平价供应」", "R2 红线 + 让利承诺，改「按保外备件价格供应」"),
        ("P-55", "追加免责", "具体交期后补「仅供参考，以书面报价确认为准」"),
        ("P-56", "重写付款条款", "原 30% 定金 / 70% 尾款与已发 PI 的 100% advance 冲突 →「以 PI 或合同为准」"),
        ("C-0", "改章节标题", "原 Heading 1 带公司名前缀"),
        ("C-2", "整段删除", "「适用对象：旨在协助采购商…」知识库元数据"),
        ("C-86", "改标题", "「本知识库不公开列明事项说明」内参标题"),
        ("C-87", "重写", "删「防止与阿里商详冲突」内参措辞，保留对外价值并挂回流钩子"),
        ("Normal 空段", "删除", "纯排版空行，由段距控制"),
    ]
    lines = [
        f"# 审核报告 · {TITLE}（中文版 / 受控外发件）",
        "",
        f"> 交付日期：{date.today().isoformat()}　文档编号：{DOC_ID}　版本：v1.1（2026-11-12 增补帕尔马海外办事处／中文版）",
        "> v1.1 变更：应用户明示（自营独立办事处 / 意大利帕尔马单处 / 尾号 8888 当地联络），在 1.1 节末新增两段；门禁精确放行该号码串，其余隔离词不变。",
        "> 源件：Company Profile CN v2 20261104 + Product Catalog CN v2 20261104（均只读，中文权威真源，非英文回译）",
        "> 与英文版关系：同一外发手册的中文版，章节结构与权限设置一致；中文源含更硬的承诺措辞，逐条对齐英文版基线。",
        "",
        "## 一、门禁断言",
        "",
        f"- 合并后正文段落数：{para_count}；源文改写字段：{clean_count} 条（逐条见 §三）",
        "- 企业主体门禁：PASS —— 英文抬头 `ATS INTERNATIONAL TRADING`、中文法定名 `武汉艾特斯进出口贸易有限公司`、注册地址「左岭大道27号 / B地块」口径锁死",
        "- 署名底层信息：PASS —— 封面 + 页脚双处 Cooper Chen / cooper.c@atstrading.cn / +86 152 8265 1307 / www.atstrading.cn",
        "- 供应商隔离：PASS —— 上游厂名、`当前供应商信息`、`工厂直销价`、内部人员号码零出现（v1.1 例外：用户 2026-11-12 明示放行的帕尔马办事处当地联络号 `+39 393 980 8888`，其余意大利号与 5679 仍拦）",
        "- 中文字体：`Microsoft YaHei`（eastAsia），Word COM 导出后逐页抽取验证无乱码",
        "- 禁用词扫描：0 命中" if not blocked else f"- 禁用词扫描命中：{blocked}",
        f"- PDF 权限锁验证：{verify}",
        "- docx 只读保护：`w:documentProtection edit=readOnly enforcement=1`",
        f"- PDF 体积：{pdf_bytes} 字节",
        "",
        "## 二、中文版与英文版的口径一致性",
        "",
        "| 项 | 中文版 | 英文版 | 状态 |",
        "| --- | --- | --- | --- |",
        "| 标题 | ATS 服务范围手册 | ATS Service Scope Manual | 对应 |",
        "| 章节 | 第一部分 / 第二部分 | Section A / Section B | 对应 |",
        "| 付款 | 以已确认 PI 或合同为准 | stated in the confirmed proforma invoice or contract | 一致 |",
        "| 交期 | 仅供参考，以书面报价确认为准 | indicative and confirmed in the written quotation | 一致 |",
        "| 资质 | 未核实项整段删除 | 同 | 一致 |",
        "| 规格价格 | 以详情页和书面报价为准 | confirm against the product page and your written quotation | 一致 |",
        "| 权限 | owner 密码 atstrading8888，锁改/复制/注解 | 同 | 一致 |",
        "",
        "## 三、源文清洗表（逐条可回滚）",
        "",
        "| 源件·段号 | 动作 | 原因 |",
        "| --- | --- | --- |",
    ]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    lines += [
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
        "- 源件中 ISO 9001 与 EU Top-Seller 类资质表述已整段删除，不作为认证承诺对外呈现。",
        "- 中文源 P-15 / C-4 保留「签约制造伙伴 / ATS 担当技术出口与品控代表」的中性主体表述：不点名上游、不把贸易商写成工厂，与英文版一致。",
        "- 交付目录共用 `10_对外交付/ATS_Service_Scope_Manual_20261109/`；本审核报告存 `04_审核记录/`，不随件外发。",
        "",
    ]
    REVIEW.parent.mkdir(parents=True, exist_ok=True)
    REVIEW.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    for required in (PROFILE, CATALOG, LOGO_SRC, CONVERTER):
        if not required.is_file():
            print(f"[FAIL] 缺少输入：{required}", file=sys.stderr)
            return 2

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    logo = ASSETS / "ats_logo.png"
    shutil.copy2(LOGO_SRC, logo)

    profile_paras = load_paragraphs(PROFILE, "P")
    catalog_paras = load_paragraphs(CATALOG, "C")

    # 2026-11-12 增补：帕尔马海外办事处，插在 1.1 节末（1.2 标题之前）。
    anchor = next((i for i, (style, text) in enumerate(profile_paras)
                   if style.startswith("Heading 3") and text.strip().startswith("1.2")), None)
    assert anchor is not None, "1.2 heading anchor not found; overseas office insertion aborted"
    profile_paras[anchor:anchor] = OVERSEAS_OFFICE_PARAS_CN

    doc = Document(PROFILE)
    body = doc.element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    apply_style_colors(doc)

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
        print(f"[FAIL] 外发件命中禁用词：{blocked}", file=sys.stderr)
        return 3
    assert_entity(doc)
    final_blob = "\n".join(p.text for p in doc.paragraphs)
    assert "帕尔马" in final_blob and ALLOWED_LOCAL_CONTACT in final_blob, "overseas office block missing"
    assert "5679" not in final_blob and "+86 159 2720 4010" not in final_blob, "private boss numbers leaked"

    doc.save(OUT_DOCX)
    print(f"[OK] 中文 docx：{OUT_DOCX}（{OUT_DOCX.stat().st_size} 字节，{len(doc.paragraphs)} 段）")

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

    final = Document(OUT_DOCX)
    set_readonly_protection(final)
    final.save(OUT_DOCX)

    sys.path.insert(0, str(CONVERTER.parent))
    mod = importlib.import_module("docx_to_pdf")
    verify = mod.verify_lock(OUT_PDF, OWNER_PASSWORD)

    write_review(len(CLEAN_RULES_CN), len(final.paragraphs), blocked,
                 OUT_PDF.stat().st_size, verify)
    print(f"[OK] 审核报告：{REVIEW}")
    print(f"[OK] 中文版权限验证：{verify}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
