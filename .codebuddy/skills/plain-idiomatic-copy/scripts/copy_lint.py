# -*- coding: utf-8 -*-
"""copy_lint.py —— 对外文案「简明地道」体检（只读，不改任何文件）。

配套技能：.codebuddy/skills/plain-idiomatic-copy/SKILL.md

检查项
  1. 体量：词数 / 字符数 / 句均词长（对单页 A4 单证给出预算提示）
  2. 超长句：英文 > 25 词、西语 > 30 词、中文 > 45 字
  3. 禁用词：生僻词与翻译腔（EN / ES / 中文三套）
  3b. 尾数 .00：纯装饰性零尾（420.00 → 420），用户 2026-10-28 硬规则
  4. 绝对化词：guarantee / unconditional / risk-free / unlimited / lifetime 等
  5. 术语混用：DAP / FOB / CIF / DDP / FCA 同文件混写
  6. 双语混排：外语件里出现整段中文（可用 --allow-bilingual 放行，双语对照件常用）

用法
  python copy_lint.py <文件...> [--lang auto|en|es|zh] [--budget pi|mail|none]
                      [--scope customer|internal] [--allow-bilingual] [--json] [--warn-only]
  python copy_lint.py --dir "<目录>" --glob "PI-*.pdf" --lang en --budget pi
  python copy_lint.py "<邮件草稿.md>" --scope internal --allow-bilingual --budget mail

支持 .pdf（PyMuPDF）/ .html / .htm / .md / .txt
退出码：0 = 通过（可含 WARN）；1 = 有 FAIL（禁用词或超长句命中）
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

# ---------------------------------------------------------------- 词表
BANNED_EN = [
    "consignee", "statutory", "pursuant to", "hereinafter", "whereas", "thereof",
    "in witness whereof", "fortified", "dispatch protocol", "utilize", "commence",
    "terminate", "prior to", "in the event that", "as per", "kindly",
    "robust", "seamless", "leverage", "state-of-the-art", "best-in-class",
    "cutting-edge", "delve",
]
BANNED_ES = [
    "consignatario", "en virtud de", "por medio de la presente", "a los efectos de",
    "previo a", "a fin de", "de cara a", "con el objetivo de", "asimismo",
    "cabe destacar", "es importante señalar", "demarcación", "guacales",
    "pasarela", "peldaño de aleación", "robusto", "sinergia",
]
BANNED_ZH = [
    "特此", "兹", "鉴于", "为荷", "敬请", "赋能", "闭环", "抓手", "生态位",
    "全方位", "一站式", "极致", "倾力打造", "深度融合",
]
ABSOLUTE_WORDS = [
    "guaranteed", "guarantee", "unconditional", "risk-free", "risk free",
    "unlimited", "lifetime", "no obligation", "fully compatible", "zero defect",
    "garantizado", "incondicional", "sin riesgo", "ilimitado",
]
TERMS = ["DAP", "FOB", "CIF", "DDP", "FCA", "EXW"]
# 纯装饰尾数 .00（用户 2026-10-28 硬规则：对外对内交流都不写）
TRAILING_ZERO_RE = re.compile(r"\d[\d,]*\.00(?!\d)")
BUDGETS = {"pi": 520, "mail": 700, "none": None}   # 词数上限（英文/西语）
SENT_LIMIT = {"en": 25, "es": 30, "zh": 45}        # 单句上限

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
TAG_RE = re.compile(r"<[^>]+>")
SCRIPT_RE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)
TAG_ANY_RE = re.compile(r"<[^>]+>")


def read_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise SystemExit("需要 PyMuPDF：python -m pip install pymupdf")
        doc = fitz.open(path)
        return "\n".join(p.get_text() for p in doc)
    raw = open(path, encoding="utf-8", errors="replace").read()
    if ext in (".html", ".htm"):
        raw = SCRIPT_RE.sub(" ", raw)
        raw = re.sub(r"<br\s*/?>|</(p|div|li|tr|h[1-6])>", "\n", raw, flags=re.I)
        raw = TAG_ANY_RE.sub(" ", raw)
        raw = raw.replace("&amp;", "&").replace("&nbsp;", " ").replace("&lt;", "<").replace("&gt;", ">")
    if raw.startswith("---"):           # 去掉 markdown frontmatter
        parts = raw.split("---", 2)
        if len(parts) == 3:
            raw = parts[2]
    return raw


EN_MARKERS = [" the ", " of ", " and ", " to ", " for ", " with ", " this ", " that ",
              " our ", " your ", " is ", " are ", " will ", " shall ", " from "]
ES_MARKERS = [" el ", " la ", " los ", " las ", " de ", " del ", " para ", " con ",
              " por ", " que ", " su ", " sus ", " y ", " es ", " se ", " en el "]


def detect_lang(text: str) -> str:
    """打分式判定语言：避免被 'de' 这类跨语言虚词带偏。"""
    cjk = len(CJK_RE.findall(text))
    latin = len(re.findall(r"[A-Za-zÀ-ÿ]", text))
    if cjk and cjk > latin * 0.2:
        return "zh"
    low = " " + re.sub(r"\s+", " ", text).lower() + " "
    en = sum(low.count(m) for m in EN_MARKERS)
    es = sum(low.count(m) for m in ES_MARKERS) + len(re.findall(r"[ñáéíóú¿¡]", low)) * 2
    return "es" if es > en * 1.2 else "en"


def split_sentences(text: str, soft_breaks: bool = False) -> list[str]:
    """切句。

    soft_breaks=True（HTML/MD/TXT 源文件）：换行也是边界——HTML 的块级标签已被换成换行，
        不能再被空白归一化吞掉，否则整页会并成一句。
    soft_breaks=False（PDF 成品）：PDF 的换行是版式残留，先空白归一化，只按句末标点切。
    """
    out: list[str] = []
    chunks = re.split(r"\n+", text) if soft_breaks else [text]
    for chunk in chunks:
        flat = re.sub(r"\s+", " ", chunk).strip()
        if not flat:
            continue
        out += [p.strip() for p in re.split(r"(?<=[.!?。！？])\s*", flat) if len(p.strip()) > 2]
    return out


def looks_like_prose(s: str) -> bool:
    """过滤地址/表格行/标签块等版式碎片，只对真正的散文句判长句。"""
    tokens = re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'’\-]*", s)
    if len(tokens) < 8:
        return False
    alpha = "".join(tokens)
    if len(alpha) < len(s) * 0.6:            # 数字/符号占比高 → 表格行
        return False
    upper = sum(1 for ch in alpha if ch.isupper())
    if upper / max(1, len(alpha)) > 0.5:     # 全大写 → 标题/标签块，不是散文
        return False
    # 地址/联系信息块（版式残留，不是句子）
    if re.search(r"\b(Room|Floor|Building|Block|Avenue|Street|Road|Zone|Tel|Email|Web|NIT|P\.?O\.? Box)\b", s):
        return False
    return True


def word_count(s: str) -> int:
    return len(re.findall(r"[A-Za-zÀ-ÿ0-9][A-Za-zÀ-ÿ0-9'’\-]*", s))


def lint(path: str, lang: str, budget: str, allow_bilingual: bool, scope: str = "customer") -> dict:
    text = read_text(path)
    is_pdf = path.lower().endswith(".pdf")
    detected = detect_lang(text) if lang == "auto" else lang
    sentences = split_sentences(text, soft_breaks=not is_pdf)
    issues: list[dict] = []

    if detected == "zh":
        total = len(CJK_RE.findall(text)) + word_count(text)
        unit = "字/词"
    else:
        total = word_count(text)
        unit = "词"

    # 1. 体量
    cap = BUDGETS.get(budget)
    if cap and detected in ("en", "es") and total > cap:
        issues.append({"level": "WARN", "kind": "体量", "detail": f"{total} {unit} 超预算 {cap}"})

    # 2. 超长句（PDF 成品只有版式文本，降级为 WARN 并过滤地址/表格碎片；HTML/MD 源文件按 FAIL）
    level = "WARN" if is_pdf else "FAIL"
    limit = SENT_LIMIT.get(detected, 30)
    longs = []
    for s in sentences:
        if detected != "zh" and not looks_like_prose(s):
            continue
        # 中文句长按「中文字数 + 英文词数」计，避免把地址里的拉丁字母逐字算成一堆字
        n = word_count(s) if detected != "zh" else len(CJK_RE.findall(s)) + word_count(s)
        if n > limit:
            longs.append((n, s[:90]))
    for n, s in sorted(longs, reverse=True)[:5]:
        issues.append({"level": level, "kind": "超长句", "detail": f"{n} > {limit}：{s}…"})

    # 3. 禁用词
    low = text.lower()
    banned = []
    for w in BANNED_EN + BANNED_ES:
        if re.search(r"(?<![a-zà-ÿ])" + re.escape(w) + r"(?![a-zà-ÿ])", low):
            banned.append(w)
    for w in BANNED_ZH:
        if w in text:
            banned.append(w)
    banned_level = "FAIL" if scope == "customer" else "WARN"
    for w in sorted(set(banned)):
        issues.append({"level": banned_level, "kind": "禁用词", "detail": w})

    # 3b. 装饰性尾数 .00（用户 2026-10-28 硬规则）
    zeros = sorted(set(TRAILING_ZERO_RE.findall(text)))
    if zeros:
        issues.append({"level": "FAIL" if scope == "customer" else "WARN",
                       "kind": "尾数.00", "detail": " / ".join(zeros[:8])})

    # 4. 绝对化词
    for w in ABSOLUTE_WORDS:
        if re.search(r"(?<![a-zà-ÿ])" + re.escape(w) + r"(?![a-zà-ÿ])", low):
            issues.append({"level": "WARN", "kind": "绝对化词", "detail": w})

    # 5. 术语混用
    used = {t for t in TERMS if re.search(r"(?<![A-Za-z])" + t + r"(?![A-Za-z])", text)}
    if len(used) > 1:
        issues.append({"level": "FAIL" if scope == "customer" else "WARN",
                       "kind": "术语混用", "detail": " / ".join(sorted(used))})

    # 6. 双语混排
    if not allow_bilingual and detected in ("en", "es"):
        cjk = len(CJK_RE.findall(text))
        if cjk > max(10, len(text) * 0.06):
            issues.append({"level": "WARN", "kind": "双语混排",
                           "detail": f"外语件含 {cjk} 个中文字符；双语对照件请加 --allow-bilingual"})

    avg = round(total / len(sentences), 1) if sentences else 0
    return {
        "file": os.path.basename(path),
        "lang": detected,
        "words": total,
        "unit": unit,
        "sentences": len(sentences),
        "avg_sentence": avg,
        "issues": issues,
    }


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="对外文案简明地道体检")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--dir")
    ap.add_argument("--glob", default="*")
    ap.add_argument("--lang", default="auto", choices=["auto", "en", "es", "zh"])
    ap.add_argument("--budget", default="none", choices=list(BUDGETS))
    ap.add_argument("--scope", default="customer", choices=["customer", "internal"],
                    help="customer=对客成品（禁用词 FAIL）；internal=内部审阅件（禁用词降为 WARN）")
    ap.add_argument("--allow-bilingual", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--warn-only", action="store_true")
    args = ap.parse_args()

    targets = list(args.files)
    if args.dir:
        targets += [p for p in glob.glob(os.path.join(args.dir, args.glob)) if os.path.isfile(p)]
    if not targets:
        raise SystemExit("没有可检查的文件：给路径，或用 --dir + --glob")

    reports = [lint(p, args.lang, args.budget, args.allow_bilingual, args.scope) for p in targets]
    fails = sum(1 for r in reports for i in r["issues"] if i["level"] == "FAIL")
    warns = sum(1 for r in reports for i in r["issues"] if i["level"] == "WARN")

    if args.json:
        print(json.dumps({"reports": reports, "fail": fails, "warn": warns}, ensure_ascii=False, indent=2))
    else:
        for r in reports:
            print(f"== {r['file']}  [{r['lang']}]  {r['words']} {r['unit']} / {r['sentences']} 句 / "
                  f"句均 {r['avg_sentence']} 词")
            if not r["issues"]:
                print("   PASS  无超长句、无禁用词、术语一致")
            for i in r["issues"]:
                print(f"   {i['level']:<4} [{i['kind']}] {i['detail']}")
        print("-" * 68)
        print(f"合计 {len(reports)} 个文件：FAIL {fails} / WARN {warns}")
        if fails:
            print("提示：禁用词与超长句必须改掉；WARN 需人工判定（绝对化词/体量/双语混排）。")

    if args.warn_only:
        return 0
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
