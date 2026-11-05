#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
product_identity_card.py — 从浏览器保存的阿里国际站商品页 HTML 抽取「产品身份卡」

用法：
    python product_identity_card.py --html "<保存的商品页.html>" [--out card.md] [--json]

设计原则（刻意的）：
    本脚本只做「抽取 + 证据摘录」，不做判断、不猜缺失值。
    抽不到的字段一律输出「未识别」，由人工回去看页面。
    任何"我来推断一下"的行为都会重演 2026-10-29 的事故。

退出码：0 成功；2 文件不可读
"""
import argparse
import json
import re
import sys
from pathlib import Path

LABELS = [
    # 买家端英文标签
    "Lift Drive", "Actuation", "Rated load", "Max. lift Capacity",
    "Max. Working height", "Minimum height", "Table Top Size", "Net weight",
    "Countertop length", "Countertop width",
    # 卖家后台中文标签（阿里国际站商品编辑页）
    "提升驱动", "驱动方式", "额定载重", "最大举升", "最大工作高度",
    "最低高度", "台面尺寸", "净重", "油泵",
]

DRIVE_KEYS = ["Manual Hydraulic", "Electric Hydraulic"]

PRICE_PATTERNS = [
    ("1-4 pcs", r"1\s*[~\-–]\s*4[^0-9$]{0,12}(?:US\s*\$|US\$|\$)?\s*([\d,]+\.\d{2})"),
    ("5-19 pcs", r"5\s*[~\-–]\s*19[^0-9$]{0,12}(?:US\s*\$|US\$|\$)?\s*([\d,]+\.\d{2})"),
    ("20+ pcs", r"[≥>=]{1,2}\s*20[^0-9$]{0,12}(?:US\s*\$|US\$|\$)?\s*([\d,]+\.\d{2})"),
]


def strip_tags(html):
    txt = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
    txt = re.sub(r"<style[\s\S]*?</style>", " ", txt, flags=re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = txt.replace("&nbsp;", " ").replace("&amp;", "&")
    return re.sub(r"\s+", " ", txt)


def snippet(txt, label, width=110, limit=2):
    out = []
    for m in re.finditer(re.escape(label), txt, flags=re.I):
        seg = txt[m.start(): m.start() + width]
        seg = re.sub(r"\s+", " ", seg).strip()
        if seg not in out:
            out.append(seg)
        if len(out) >= limit:
            break
    return out


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser()
    ap.add_argument("--html", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    p = Path(a.html)
    if not p.exists():
        print("文件不存在: %s" % p, file=sys.stderr)
        return 2
    raw = p.read_text(encoding="utf-8", errors="ignore")
    txt = strip_tags(raw)

    card = {"source": p.name, "drive": {}, "labels": {}, "prices": {}, "title": ""}

    m = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)', raw, re.I)
    if m:
        card["title"] = m.group(1).strip()

    for k in DRIVE_KEYS:
        card["drive"][k] = len(re.findall(re.escape(k), txt, flags=re.I))

    for lb in LABELS:
        card["labels"][lb] = snippet(txt, lb)

    for name, pat in PRICE_PATTERNS:
        mm = re.search(pat, txt)
        card["prices"][name] = mm.group(1) if mm else ""

    if a.json:
        out = json.dumps(card, ensure_ascii=False, indent=2)
    else:
        L = []
        L.append("# 产品身份卡（脚本抽取，需人工复核）\n")
        L.append("- 来源文件：`%s`" % card["source"])
        if card["title"]:
            L.append("- og:title：%s" % card["title"])

        man = card["drive"].get("Manual Hydraulic", 0)
        ele = card["drive"].get("Electric Hydraulic", 0)
        if man or ele:
            verdict = "手动 Manual" if man > ele else ("电动 Electric" if ele > man else "两者都出现，需人工判断")
            L.append("- **驱动方式关键词计数**：Manual Hydraulic %d 次 / Electric Hydraulic %d 次 → 倾向 **%s**"
                     % (man, ele, verdict))
        else:
            L.append("- **驱动方式**：未识别，必须人工看图")

        L.append("\n## 属性证据摘录\n")
        for lb in LABELS:
            segs = card["labels"][lb]
            if segs:
                L.append("- `%s`" % lb)
                for s in segs:
                    L.append("    - …%s" % s)
            else:
                L.append("- `%s`：未识别" % lb)

        L.append("\n## 阶梯价（页面展示）\n")
        for name in ("1-4 pcs", "5-19 pcs", "20+ pcs"):
            v = card["prices"].get(name) or "未识别"
            L.append("- %s：%s" % (name, v))

        L.append("\n## 必须人工确认的四件事\n")
        L.append("1. 产品图：几次剪叉？有没有手摇泵？有没有电池仓？")
        L.append("2. 属性栏 `Lift Drive / Actuation` 到底写的是哪个？")
        L.append("3. 商品页参数与工厂表：台面、最低高度、净重，逐项对了吗？")
        L.append("4. 页面价 ÷ 你的报价 = 几倍？超过 1.2 倍就要先自查。")
        out = "\n".join(L)

    if a.out:
        Path(a.out).write_text(out, encoding="utf-8")
        print("已写入 %s" % a.out)
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
