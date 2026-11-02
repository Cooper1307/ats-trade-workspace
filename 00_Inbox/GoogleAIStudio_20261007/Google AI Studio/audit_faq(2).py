#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
alibaba-listing-guard / FAQ 撰写与审计门禁（F1 / F2 / F3 / F5）

规则来源：references/F_FAQ撰写与审计规则.md
分级口径：HARD = 必须改（确定性违规）；WARN = 需人工确认后放行。
          语义类问题（答非所问、事实无依据）脚本判不了，由 F5.1 人工项兜底。

用法:
  python audit_faq.py --faq "04_审核记录/xxx_FAQ.md" [--category battery] [--out report.md]
  python audit_faq.py --selftest

FAQ 文件格式（Q/A 后可用全角或半角冒号，值可跨行续写）:
  Q1: What does ATS International Trading do and where are you based?
  A1: ...
  Q2: ...

退出码: 0 = 无 HARD；1 = 存在 HARD；2 = 参数或文件错误
"""

from __future__ import annotations

import argparse
import os
import re
import sys

EXPECT_N = 8
Q_MAX, A_MAX = 150, 500
Q_BAND, A_BAND = (40, 80), (200, 350)
A_THIN = 40          # 低于此值直接 HARD（内容过薄，等同占位）
A_WARN_THIN = 120    # 40~120 之间警告

# 中文与全角字符（含 CJK 标点、全角形式、日文假名）
CJK_RE = re.compile(r"[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef\ufe30-\ufe4f]")

# F2 红线 2：干瘪自证回答
BLAND_RE = re.compile(
    r"^\s*(we\s+are|we\s*'\s*re|our\s+company\s+is)\s+(a\s+|an\s+)?"
    r"(trading|trade|trading\s+and\s+export)\s*"
    r"(company|firm|corporation|co\.?|enterprise)?\s*[.!,]?\s*$",
    re.IGNORECASE,
)

# F2 红线 3：无依据承诺词（WARN，需人工确认是否有书面依据）
PROMISE_WORDS = [
    "warranty", "guarantee", "guaranteed", "lifetime", "free replacement",
    "refund", "compensation", "indemnif", "money back", "100%",
]

# 交期 / 价格迹象（WARN：FAQ 不承载价格与交期承诺，见 F2 红线 3）
PRICE_RE = re.compile(r"\$\s?\d|\bUS\s?\$|\bdiscount\b|\bMOQ\s+of\b", re.IGNORECASE)
LEADTIME_RE = re.compile(r"\b\d+\s*(-|to\s+)?\s*\d*\s*(business\s+)?days?\b", re.IGNORECASE)

# F2 红线 1：跨类目残留（本 skill 全部类目均非食品级）
FOODGRADE_RE = re.compile(r"food[\s-]?grade|sanitary|hygienic|pharmaceutical", re.IGNORECASE)
SUS_RE = re.compile(r"stainless", re.IGNORECASE)
SSNUM_RE = re.compile(r"\b(304|316|316L)\b")

# 类目词表（起始版，可扩充；非本类目命中 → WARN 人工确认是否为残留）
CATEGORY_TERMS = {
    "battery": ["agm", "vrla", "gel battery", "lead acid", "lifepo4", "lithium",
                "6v", "12v", "24v", "36v", "48v", "72v", "dod", "un38.3", "charger"],
    "machine": ["guide rail", "scissor", "stacker", "chain hoist", "freight elevator",
                "lift table", "crane", "hydraulic", "mast", "mezzanine"],
    "pallet": ["racking", "grid pallet", "nine feet", "mesh container", "roll container",
               "caster", "hand trolley", "hdpe", "1200x1000"],
    "spare": ["drive shaft", "joystick", "control lever", "propeller shaft", "h05h3"],
}


def parse_faq(text: str):
    """解析 Q/A 条目，支持半角/全角冒号与跨行续写。"""
    items = {}
    cur = None
    for raw in text.splitlines():
        line = raw.rstrip()
        m = re.match(r"^\s*(?:\*\*)?([QA])[\s]*(\d{1,2})(?:\*\*)?\s*[:：]\s*(.*)$", line)
        if m:
            kind, idx, body = m.group(1).upper(), int(m.group(2)), m.group(3).strip()
            items.setdefault(idx, {})
            items[idx][kind] = body
            cur = (idx, kind)
            continue
        if cur is not None and line.strip() and not line.strip().startswith((">", "|", "#")):
            items[cur[0]][cur[1]] = (items[cur[0]][cur[1]] + " " + line.strip()).strip()
    return items


def audit(text: str, category: str | None = None):
    hard, warn, rows = [], [], []
    items = parse_faq(text)

    # ---- F1 条数 ----
    n = len(items)
    if n != EXPECT_N:
        hard.append(f"F1 条数 = {n}，应为 {EXPECT_N}（8/8 满额）")

    for idx in range(1, EXPECT_N + 1):
        item = items.get(idx)
        if not item or "Q" not in item or "A" not in item:
            hard.append(f"F1 Q{idx} 缺失（Q 或 A 未填写）")
            continue
        q, a = item["Q"], item["A"]
        lq, la = len(q), len(a)
        rows.append((idx, lq, la))

        # ---- F1 长度 ----
        if lq > Q_MAX:
            hard.append(f"F1 Q{idx} 长度 {lq} > {Q_MAX}")
        elif not (Q_BAND[0] <= lq <= Q_BAND[1]):
            warn.append(f"F1 Q{idx} 长度 {lq} 不在建议带 {Q_BAND[0]}~{Q_BAND[1]}")
        if la > A_MAX:
            hard.append(f"F1 A{idx} 长度 {la} > {A_MAX}")
        elif la < A_THIN:
            hard.append(f"F1 A{idx} 长度 {la} < {A_THIN}（内容过薄，等同占位）")
        elif la < A_WARN_THIN:
            warn.append(f"F1 A{idx} 长度 {la} 偏薄（建议 {A_BAND[0]}~{A_BAND[1]}）")
        elif not (A_BAND[0] <= la <= A_BAND[1]):
            warn.append(f"F1 A{idx} 长度 {la} 不在建议带 {A_BAND[0]}~{A_BAND[1]}")

        # ---- F2 红线 2：干瘪回答 ----
        if BLAND_RE.match(a):
            hard.append(f"F2 红线2 A{idx} 为干瘪自证回答（人设崩塌）")

        # ---- F2 红线 1：跨类目残留（食品级零容忍）----
        for field, val in (("Q", q), ("A", a)):
            if FOODGRADE_RE.search(val):
                hard.append(f"F2 红线1 {field}{idx} 命中食品级/卫生级残留词")
            m_ss = SUS_RE.search(val)
            if m_ss:
                m_num = SSNUM_RE.search(val)
                if m_num and abs(m_num.start() - m_ss.start()) <= 40:
                    hard.append(f"F2 红线1 {field}{idx} 命中「stainless + {m_num.group(1)}」残留组合")
                else:
                    warn.append(f"F2 红线1 {field}{idx} 出现 stainless，确认是否本类目真实材质")
            elif SSNUM_RE.search(val):
                warn.append(f"F2 红线1 {field}{idx} 出现 {SSNUM_RE.search(val).group(1)}，确认非食品级残留")

            # ---- F2 红线 3：承诺词 / 价格 / 交期 ----
            low = val.lower()
            for w in PROMISE_WORDS:
                if w in low:
                    warn.append(f"F2 红线3 {field}{idx} 命中承诺词「{w}」，须有书面依据")
            if PRICE_RE.search(val):
                warn.append(f"F2 红线3 {field}{idx} 出现价格/折扣字样（FAQ 不承载价格，归 E 与交易信息区）")
            if LEADTIME_RE.search(val):
                warn.append(f"F2 红线3 {field}{idx} 出现天数表达，确认非交期承诺")

            # ---- 语言 ----
            hit = CJK_RE.search(val)
            if hit:
                hard.append(f"F1 语言 {field}{idx} 出现中文/全角字符「{hit.group(0)}」")

        # ---- F3 跨类目词 ----
        if category:
            others = [c for c in CATEGORY_TERMS if c != category]
            low_all = (q + " " + a).lower()
            for c in others:
                for term in CATEGORY_TERMS[c]:
                    if term in low_all:
                        warn.append(f"F3 Q{idx}/A{idx} 命中非本类目（{c}）词「{term}」，确认是否残留")
                        break

    # ---- 主体名与属地 ----
    flat = text.lower()
    if "ats international trading" not in flat:
        hard.append("F5 未出现主体全称 ATS International Trading")
    if "hubei" not in flat:
        hard.append("F5 未出现属地 Hubei")

    return items, rows, hard, warn


def render(rows, hard, warn, faq_path, category):
    L = ["# FAQ 门禁审计报告（F 规则）", ""]
    L.append("> 由 `scripts/audit_faq.py` 生成，可复跑覆盖；规则见 `references/F_FAQ撰写与审计规则.md`。")
    L.append("")
    L.append(f"- 文件：`{os.path.basename(faq_path)}`" if faq_path else "- 文件：`<selftest>`")
    L.append(f"- 类目：`{category or '未指定'}`")
    L.append(f"- HARD：**{len(hard)}** · WARN：**{len(warn)}**")
    L.append("")
    L.append("## 一、逐条字符数实测（上限 Q 150 / A 500）")
    L.append("")
    L.append("| 坑位 | Q 字符数 | Q/150 | A 字符数 | A/500 |")
    L.append("| :---: | ---: | :--- | ---: | :--- |")
    for idx, lq, la in rows:
        L.append(f"| Q{idx} | {lq} | {lq}/150 | {la} | {la}/500 |")
    L.append("")
    L.append("## 二、HARD（必须改）")
    L.append("")
    L += [f"- {x}" for x in hard] or ["无。"]
    L.append("")
    L.append("## 三、WARN（人工确认后放行）")
    L.append("")
    L += [f"- {x}" for x in warn] or ["无。"]
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------- 自检

def _fill(prefix, length, hold="engineered"):
    """合成定长英文测试文本（仅用于自检结构判定，非 ATS 真实文案，不得复用）。"""
    s = prefix + " "
    while len(s) < length:
        s += hold + " "
    return s.strip()


QS = [
    "What does ATS International Trading do and where are you based?",
    "How do you work with factories and control product quality?",
    "Do you support custom requirements and export documentation?",
    "Which technical route should I choose for my working condition?",
    "Which machines and applications is this product compatible with?",
    "Can several units be combined into a larger system?",
    "How can I extend the service life of this product?",
    "How is the product packed and shipped, and which documents are needed?",
]

A1_DEFAULT = "A1 ATS International Trading is based in Hubei and serves overseas buyers."


def build(n=8, a1=None):
    """合成 n 条结构性合规的 FAQ 骨架。"""
    parts = []
    for i in range(1, n + 1):
        if i == 1:
            prefix = a1 or A1_DEFAULT
        else:
            prefix = "A%d The answer states the delivered role, scope and working steps." % i
        parts.append("Q%d: %s\nA%d: %s" % (i, QS[i - 1], i, _fill(prefix, 250)))
    return "\n".join(parts) + "\n"


def selftest():
    ok = build()
    cases = [
        ("合规样例", ok, 0, 0),
        ("条数不足 7 条", build(7), None, None),
        ("Q 超 150", ok.replace("Q1: " + QS[0], "Q1: " + _fill("Why", 160)), None, None),
        ("干瘪回答", re.sub(r"^A2: .*$", "A2: We are a trading company.", ok, flags=re.M), None, None),
        ("中文/全角字符", ok.replace("quality?", "quality？", 1), None, None),
        ("食品级残留",
         build(8, a1="A1 ATS International Trading is based in Hubei. We supply 304 stainless "
                     "steel food grade sanitary parts."),
         None, None),
        ("缺主体名与属地",
         ok.replace("ATS International Trading", "our company").replace("Hubei", "somewhere"),
         None, None),
    ]

    failed = []
    for name, text, want_hard, want_warn in cases:
        _, _, hard, warn = audit(text, category=None)
        ok_case = True
        if want_hard is not None and len(hard) != want_hard:
            ok_case = False
            failed.append((name, "expected HARD=%s got=%d" % (want_hard, len(hard))))
        if want_hard is None and not hard:
            ok_case = False
            failed.append((name, "expected 至少 1 条 HARD，实得 0"))
        if want_warn is not None and len(warn) != want_warn:
            ok_case = False
            failed.append((name, "expected WARN=%s got=%d" % (want_warn, len(warn))))
        print("  [case] %-14s HARD=%d WARN=%d %s"
              % (name, len(hard), len(warn), "OK" if ok_case else "FAIL"))
    for name, msg in failed:
        print("  FAIL %s: %s" % (name, msg))
    return cases, failed


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="FAQ 撰写与审计门禁")
    ap.add_argument("--faq", metavar="FILE", help="FAQ 文本文件（Q1:/A1: 格式）")
    ap.add_argument("--category", choices=sorted(CATEGORY_TERMS), help="本商品类目，用于跨类目残留检查")
    ap.add_argument("--out", metavar="MD", help="审计报告输出路径")
    ap.add_argument("--selftest", action="store_true", help="跑门禁自检")
    args = ap.parse_args(argv)

    if args.selftest:
        cases, failed = selftest()
        print("[selftest] cases=%d failed=%d" % (len(cases), len(failed)))
        return 1 if failed else 0

    if not args.faq:
        ap.print_help()
        return 2
    if not os.path.isfile(args.faq):
        print("[faq] 文件不存在: %s" % args.faq)
        return 2

    with open(args.faq, "r", encoding="utf-8-sig") as fh:
        text = fh.read()

    items, rows, hard, warn = audit(text, category=args.category)
    print("[faq] entries=%d HARD=%d WARN=%d" % (len(items), len(hard), len(warn)))
    for x in hard:
        print("  HARD %s" % x)
    for x in warn:
        print("  WARN %s" % x)
    if args.out:
        md = render(rows, hard, warn, args.faq, args.category)
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(md)
        print("[faq] 报告已写入: %s" % args.out)
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main())
