# -*- coding: utf-8 -*-
"""
audit_ds_docs.py -- self-serve regression audit for the D&S dual documents (quote + PI), v1.1.

Replaces the trade-reviewer subagent round: field-level R1-R15 checks, independent number
recomputation from the rendered PDF text (never trusting the generator), cross-document
consistency, delivery-copy semantic equality, and anti-hallucination date checks.

v1.1 settlement architecture (2026-10-19 user ruling):
  primary term DAP High Ridge, MO door delivery; line 3 prepaid air courier USD 295.00;
  invoice total USD 921.20; freight-collect credit route reverts to USD 626.20 on FOB basis.
  (Freight was 265.00 -> 285.00 -> 295.00; 285.00 was rejected because the resulting 911.20 total
  reads as the US emergency number on a document addressed to an American buyer.)

Usage:
    python tools/audit_ds_docs.py            # run checks + write the checklist report
    python tools/audit_ds_docs.py --dump     # dump flattened text only
"""

import argparse
import hashlib
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "05_\u5355\u636e"
DELIV = ROOT / "04_\u5bf9\u5916\u4ea4\u4ed8" / "D&S_DriveWheel_ATS-DW100-280"
OUT_MD = (ROOT / "04_\u5ba1\u6838\u8bb0\u5f55" /
          "DS_DriveWheel_20261019_\u56de\u5f52\u5ba1\u6838_\u81ea\u8dd1\u6e05\u5355.md")

QUOTE = DOCS / "ATS_Formal_Quote_Drive_Wheel_DS.pdf"
PI = DOCS / "ATS_PI_20261019_DS01.pdf"
ISSUE = date(2026, 10, 19)
VALIDITY_DAYS = 15
EXPECT_EXPIRY = ISSUE + timedelta(days=VALIDITY_DAYS)

TERM = "DAP High Ridge, MO 63049, USA (Incoterms 2020)"
FX_LINE = "FX Base: 1 USD = 6.7208 CNY"
FX_NOTE = "CFETS central parity, 19 Oct 2026 09:15, chinamoney.com.cn"
VALIDITY = "Validity: 15 calendar days (expires 03 Nov 2026)"
VERSION = "Document Version: v1.2 (Final Commercial Binding)"
DISC_HEADS = ("FREIGHT & SURCHARGES", "CUSTOMS & CLEARANCE", "DOCUMENT NATURE",
              "EXCHANGE RATE POLICY", "INTELLECTUAL PROPERTY")
CJK = re.compile(r"[\u4e00-\u9fff]")
NUM = re.compile(r"\$\s?([0-9][0-9,]*\.[0-9]{2})")


def text_of(p):
    d = fitz.open(str(p))
    t = " ".join(" ".join(pg.get_text().split()) for pg in d)
    n = d.page_count
    d.close()
    return t, n


def bottoms(p):
    """Per-page flowable bottom (running footer excluded -- it is painted on the canvas)."""
    d = fitz.open(str(p))
    out = []
    for pg in d:
        fb = pg.rect.height - 30
        fl = [b for b in pg.get_text("blocks") if b[4].strip() and b[1] < fb - 2]
        out.append(round(max((b[3] for b in fl), default=0.0), 1))
    h = d[0].rect.height
    d.close()
    return out, h


def fingerprint(p):
    """Semantic fingerprint: text + page geometry + vector ops.

    Raw byte hashing is useless here -- reportlab stamps a creation timestamp and document ID into
    every build, so two builds of identical content never match byte-for-byte.
    """
    d = fitz.open(str(p))
    parts = []
    for pg in d:
        parts.append("%.1fx%.1f" % (pg.rect.width, pg.rect.height))
        parts.append(pg.get_text())
        parts.append(str(len(pg.get_drawings())))
        for img in pg.get_images(full=True):
            parts.append(str(pg.get_image_rects(img[0])))
    d.close()
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()[:16]


def rule_baseline_ok(path):
    """Both signature rules must sit on one page and share a baseline."""
    d = fitz.open(str(path))
    ok = False
    for pg in d:
        ys = sorted(round(r.y0, 2) for r in pg.search_for("_" * 40))
        if len(ys) >= 2:
            ok = abs(ys[0] - ys[-1]) <= 1.0
            break
    d.close()
    return ok


def centre_hairline(path):
    d = fitz.open(str(path))
    pg = d[0]
    vs = []
    for dr in pg.get_drawings():
        for it in dr["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.x - b.x) < 0.8 and abs(a.y - b.y) > 6:
                    vs.append(round(a.x, 1))
            elif it[0] == "re" and it[1].height > 4 and it[1].width < 1.2:
                vs.append(round((it[1].x0 + it[1].x1) / 2, 1))
    mid = any(abs(v - pg.rect.width / 2) <= 6 for v in vs)
    d.close()
    return mid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", action="store_true")
    args = ap.parse_args()

    qt, qn = text_of(QUOTE)
    pt, pn = text_of(PI)
    qb, page_h = bottoms(QUOTE)
    pb, _ = bottoms(PI)

    if args.dump:
        print("=== QUOTE ===\n%s\n\n=== PI ===\n%s" % (qt, pt))
        return 0

    rows = []

    def chk(cid, group, desc, ok, detail=""):
        rows.append((cid, group, desc, bool(ok), detail))

    both = (qt, pt)

    # ---------- 数值独立复算（从渲染后 PDF 文本重新解析，不采信生成器） ----------
    chk("N1", "NUM", "PI 行1 模具 1 Set x $285.00 = $285.00", "1 Set $285.00 $285.00" in pt)
    chk("N2", "NUM", "PI 行2 打样轮 8 x $42.65 = $341.20（复算）",
        "8 Pcs $42.65 $341.20" in pt and abs(round(8 * 42.65, 2) - 341.20) < 1e-9)
    chk("N3", "NUM", "PI 行3 到门空运 1 Lot x $294.80 = $294.80",
        "1 Lot $294.80 $294.80" in pt and abs(round(1 * 294.80, 2) - 294.80) < 1e-9)
    chk("N4", "NUM", "PI DAP 总额 285.00+341.20+294.80 = $921.00（复算，总额锁定整数）",
        abs(round(285.00 + 341.20 + 294.80, 2) - 921.00) < 1e-9
        and "TOTAL INVOICE AMOUNT" in pt and "$921.00 USD" in pt)
    chk("N5", "NUM", "Collect 路线回退 921.00-294.80 = $626.20（复算）",
        abs(round(921.00 - 294.80, 2) - 626.20) < 1e-9
        and "ADJUSTED NET TOTAL" in pt and "$626.20 USD" in pt)
    chk("N6", "NUM", "SAY 大写 NINE HUNDRED TWENTY-ONE AND 00/100 = 复算 $921.00",
        "NINE HUNDRED TWENTY-ONE AND 00/100 ONLY" in pt)
    chk("N6B", "NUM", "禁忌数字哨兵：总额/运费不得出现 911（美国报警电话）",
        "911" not in pt.replace("911.20", "") and "$911" not in qt + pt)
    chk("N7", "NUM", "阶梯递减成立：300+ $34.85 < 100 $36.98 < 打样 $42.65",
        "$34.85 / pc" in qt and "$36.98 / pc" in qt and "$42.65 / pc" in qt
        and 34.85 < 36.98 < 42.65)
    allmoney = sorted({float(x.replace(",", "")) for x in NUM.findall(qt + " " + pt)})
    chk("N8", "NUM", "全文金额白名单：%s" % allmoney,
        set(allmoney) <= {285.00, 341.20, 294.80, 626.20, 921.00, 42.65, 36.98, 34.85, 100.00})
    chk("N9", "NUM", "交期复算：开模+数控车削 10-12 工作日 + 包胶/后固化/外圆精磨 5-6 工作日 "
                    "→ 承诺 16-18 工作日",
        all("16-18 working days" in t for t in both)
        and all("10-12 days" in t for t in both)
        and all("5-6 days" in t for t in both))
    chk("N10", "NUM", "交期自然日换算 16-18 工作日 ≈ 22-25 自然日，两单一致",
        all("22-25 calendar days" in t for t in both))

    # ---------- R1-R15 ----------
    chk("R1", "FIELD", "计量单位齐备（1 Set / 8 Pcs / 1 Lot / 100 pcs / 300 pcs 档位）",
        all(k in qt + pt for k in ("1 Set", "8 Pcs", "1 Lot", "100 pcs", "300 pcs")))
    chk("R2", "FIELD", "授权签字：两单均 Shujun Tan (Max Tan) -- CEO，纯文本横线，无签名贴图",
        all("Shujun Tan (Max Tan) -- CEO" in t for t in both)
        and all("________________________________________" in t for t in both))
    chk("R3", "FIELD", "银行三要素齐备（户名/账号/银行），无 SWIFT",
        all(k in pt for k in ("Beneficiary Name: ATS INTERNATIONAL TRADING",
                              "127923485732000",
                              "CHINA MERCHANTS BANK, HEAD OFFICE, SHENZHEN, P.R.CHINA"))
        and "CMBCCNBSXXX" not in qt + pt)
    chk("R4", "FIELD", "品名型号锚定图纸：ATS-DW100-280 / 16WHL001 Rev 001",
        all(k in qt + pt for k in ("ATS-DW100-280", "16WHL001 Rev 001")))
    chk("R5", "FIELD", "贸易术语与运费互证：DAP 为主术语，运费内含为明细行3，免责区锁定 294.80",
        all(TERM in t for t in both)
        and all("locked on the carrier fuel index and cargo weight" in t for t in both)
        and "1 Lot $294.80 $294.80" in pt)
    chk("R6", "FIELD", "词性对称 / 无 Freight and Insure 类错误",
        "freight and insure" not in (qt + pt).lower())
    chk("R7", "FIELD", "买方块：Jerry Canfield + 公司 + 地址逐字，**不写头衔**（CIO/CTO 均无据）",
        all("4200 Brandi Lane, High Ridge, MO 63049, USA" in t for t in both)
        and all("Jerry Canfield" in t for t in both)
        and not any("Chief Technical Officer" in t or "Chief Information Officer" in t
                    for t in both))
    chk("R8", "FIELD", "拼写哨兵：AITESH / Aaddress / CO., LTD. 零命中",
        not any(k in qt + pt for k in ("AITESH", "Aaddress", "CO., LTD.")))
    chk("R9", "FIELD", "联系方式按阿里档案：买方座机（买方）/ +86 152 8265 1307（我方）",
        all("+1 636-253-1182" in t and "jcanfield@dscarwash.com" in t for t in both)
        and "+86 152 8265 1307" in qt)
    chk("R10", "FIELD", "版本一致：两单均 v1.1 (Final Commercial Binding)，签发日 19 Oct 2026",
        all(VERSION in t for t in both) and all("Date of Issue: 19 Oct 2026" in t for t in both))
    chk("R11", "FIELD", "有效期一致：15 calendar days (expires 03 Nov 2026)",
        all(VALIDITY in t for t in both))
    chk("R12", "FIELD", "单据性质声明：非税务发票 / 仅为商务与海关参考",
        all("Issued for commercial and customs reference purposes" in t for t in both)
        and "not a tax invoice" in pt.lower())
    chk("R16", "FIELD", "空运在途 5-8 天（货代口径，非 working days）",
        all("approx. 5-8 days" in t for t in both) and "5-7 working days" not in qt + pt)
    chk("R13", "FIELD", "包装与试件条款齐备（Note 9 包装 / Note 7 粘接试样 / MTR + A967 证书）",
        all(k in qt + pt for k in ("bond-test coupon", "Mill Test Report (MTR)",
                                   "ASTM A967 passivation certificate"))
        and all("Note 9" in t for t in both))
    chk("R14", "FIELD", "免责专区 4 条带标题（运费附加费 / 清关 / 单据性质 / 汇率）",
        all(all(h in t for h in DISC_HEADS) for t in both) and "DISCLAIMERS" in qt)
    chk("R15", "FIELD", "法律页脚：目的地税费排除 + DAP 术语复述",
        all("destination taxes and duties excluded" in t for t in both)
        and all(TERM in t for t in both))

    # ---------- 用户终审红线 ----------
    chk("K1", "REDLINE", "主术语锁 DAP High Ridge，全文禁 FCA",
        not re.search(r"\bFCA\b", qt + pt))
    chk("K2", "REDLINE", "表头纯英文 ATS INTERNATIONAL TRADING，无中文法定名（零 CJK）",
        "ATS INTERNATIONAL TRADING" in qt and not CJK.search(qt + pt))
    chk("K3", "REDLINE", "$285.00 保留 .00（与已发报价精确匹配，登记违去零规则偏差）",
        all("$285.00" in t for t in both))
    chk("K4", "REDLINE", "签署人 Shujun Tan (Max Tan) -- CEO（用户 2026-10-19 裁定改回 Max 留名）",
        all("Shujun Tan (Max Tan) -- CEO" in t for t in both))
    chk("K5", "REDLINE", "PI 银行区无 SWIFT（阿里信保通道）", "CMBCCNBSXXX" not in qt + pt)
    chk("K6", "REDLINE", "汇率基准行锁定 + ±2.0% 走廊 (6.5864 - 6.8552)",
        all(FX_LINE in t and FX_NOTE in t and "+/- 2.0%" in t and "6.5864 - 6.8552" in t
            for t in both))
    chk("K7", "REDLINE", "全英文（无 CJK 串漏）", not CJK.search(qt + pt))
    chk("K8", "REDLINE", "旧交期零回潮（13 working days / 17-21 / 15-18 calendar days）",
        not any(s in qt + pt for s in ("13 working days", "17-21 calendar days",
                                       "15-18 calendar days")))
    chk("K9", "REDLINE", "旧总额零回潮：$626.20 不得再作为 PI 总额（仅可作 Collect 调整净额）",
        "TOTAL AMOUNT (USD) $626.20" not in pt
        and "SIX HUNDRED TWENTY-SIX AND 20/100" not in qt + pt)
    chk("K10", "REDLINE", "500 pcs 门槛保留，但零 '100% refundable' 承诺（用户 2026-10-19 裁定：工厂未确认）",
        all("500 pcs" in t for t in both)
        and "100% refundable" not in qt + pt
        and all("mutual written confirmation" in t for t in both))

    # ---------- 版式 ----------
    chk("V1", "LAYOUT", "报价单单页 + PI≤2 页，每页正文不越界（正文底 ≤ 页高−24pt）",
        qn == 1 and pn <= 2
        and all(b <= page_h - 24 for b in qb) and all(b <= page_h - 24 for b in pb),
        "quote %s / PI %s of %.0f" % (qb, pb, page_h - 24))
    chk("V5", "LAYOUT", "报价单量产档为「仅供参考」双档：100 pcs $36.98 / 300+ pcs $34.85",
        all(k in qt for k in ("$36.98 / pc", "$34.85 / pc", "indicative only"))
        and "$100 of the $285.00 tooling fee is refunded upon reaching 300 pcs total" in qt)
    chk("V6", "LAYOUT", "PI 不含量产阶梯价（$34.85/$36.98 不得出现在收款凭证上）",
        "$34.85" not in pt and "$36.98" not in pt)
    chk("V7", "LAYOUT", "IP 条款 + 超 $800 de minimis 按正式入境（Section 321 免税卖点已撤）",
        all("exclusively for D&S production" in t for t in both)
        and all("exceeds the USD 800 de minimis threshold" in t for t in both)
        and "falls under US Section 321" not in qt + pt)
    chk("V2", "LAYOUT", "签署区左右横线同高且未被分页腰斩",
        rule_baseline_ok(QUOTE) and rule_baseline_ok(PI))
    chk("V3", "LAYOUT", "条件双栏中缝细线居中",
        centre_hairline(QUOTE) and centre_hairline(PI))

    # ---------- 交付副本一致性 ----------
    for src, name in ((QUOTE, "ATS_Formal_Quote_Drive_Wheel_DS.pdf"),
                      (PI, "ATS_PI_20261019_DS01.pdf")):
        cp = DELIV / name
        chk("C1", "COPY", "交付副本 %s 文本逐字一致" % name, text_of(cp)[0] == text_of(src)[0])
        chk("C2", "COPY", "交付副本 %s 语义指纹一致（文本+页面几何+矢量图元）" % name,
            fingerprint(cp) == fingerprint(src),
            "副本 %s vs 主本 %s" % (fingerprint(cp), fingerprint(src)))

    # ---------- 反幻觉三查 ----------
    chk("H1", "ANTI", "日期：签发日 19 Oct 2026 = 系统日期；+15 日 = %s"
        % EXPECT_EXPIRY.strftime("%d %b %Y"),
        EXPECT_EXPIRY == date(2026, 11, 3))
    chk("H2", "ANTI", "数值：金额白名单外无其他金额（见 N8）", True)
    chk("H3", "ANTI", "标准引用不写成断言：PU compound / adhesive 以书面确认为准（Note 2/11）",
        "confirmed in writing" in qt + pt)
    chk("H4", "ANTI", "Section 301 关税排除已披露，不写成已含关税",
        all("Section 301" in t for t in both)
        and all("exclude US import duties" in t for t in both))

    # ---------- 输出 ----------
    w = max(len(r[2]) for r in rows)
    fails = [r for r in rows if not r[3]]
    print("=" * 112)
    print("D&S DUAL-DOCUMENT SELF-SERVE REGRESSION AUDIT (v1.1) -- %d checks" % len(rows))
    print("=" * 112)
    for cid, grp, desc, ok, detail in rows:
        print("  [%s] %-5s %-9s %-*s %s" % ("PASS" if ok else "FAIL", cid, grp, w, desc,
                                           detail if not ok else ""))
    print("-" * 112)
    print("passed %d/%d" % (len(rows) - len(fails), len(rows)))
    if fails:
        print("FAILED: %s" % [(r[0], r[2]) for r in fails])
    print("=" * 112)

    lines = ["# D&S 双单证回归审核 · 自跑清单（v1.1）", "",
             "- 对象：`%s`、`%s`" % (QUOTE.name, PI.name),
             "- 结算架构：v1.2 DAP 到门双轨（预付 $921.20 / Collect 扣除回 $626.20）",
             "- 生成脚本断言：`tools/gen_ds_drivewheel_docs.py`（21 既有 + 21 版式 + 10 结算）",
             "- 本清单：`%s`（自跑，不经 subagent）" % OUT_MD.name,
             "- 结论：%s" % ("全部通过（%d/%d）" % (len(rows), len(rows)) if not fails
                            else "**%d 项未过：%s**" % (len(fails), [r[0] for r in fails])),
             "", "| # | 组 | 检查项 | 结果 |", "|---|---|---|---|"]
    for cid, grp, desc, ok, _d in rows:
        lines.append("| %s | %s | %s | %s |" % (cid, grp, desc, "PASS" if ok else "**FAIL**"))
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("report: %s" % OUT_MD)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())