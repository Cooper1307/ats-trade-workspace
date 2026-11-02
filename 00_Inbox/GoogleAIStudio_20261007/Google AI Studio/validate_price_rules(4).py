#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
alibaba-listing-guard / 定价规则自检与存量扫描

覆盖规则来源：references/E_定价时效与物流.md
  - E1.2 数字形态与精算感铁律（整数尾数集合 / 美分池 / 带 0 小数）
  - E1.3 跨国文化数字红线（L1 全串硬拦 / L2 尾数硬拦 / L3 全串软拦 / L4 大额豁免）
  - E1.8 无 0 尾数自动化取数算法（四步 + 1.0% 幅度护栏）

用法:
  python validate_price_rules.py --selftest
  python validate_price_rules.py --scan <csv> [--out <md>]

退出码: 0 = 自检全部通过; 1 = 自检存在失败项; 2 = 参数或文件错误

判读口径（与 E_定价时效与物流.md 对齐）:
  HARD = 硬拦，必须改值；SOFT = 软拦，提示改写但可人工放行；FORM = 形态不符（尾数/美分池）。
  形态检查与形态检查的"整数尾数"项独立计分：美分精算价仍须满足整数个位属 {2,5,6,8}
  （依据 E1.8 步骤 1，其约束先于步骤 2 生效）。
"""

from __future__ import annotations

import argparse
import csv
import os
import re
import sys

INT_TAIL_OK = {"2", "5", "6", "8"}
CENT_POOL = {"15", "18", "25", "28", "35", "42", "48", "65", "72", "85", "95"}

# 尾数锁 {2,5,6,8} 的生效下限（2026-09-29 口径细化）：
#   E1.2 的概算价反例均为 2~3 位工业价（$150 / $120 / $200 / $250），尾数锁针对的是
#   「整数带 0 的概算口吻」。对 < $10 的单价，其「尾数」由美分承担——美分池 11 个值的
#   末位天然属 {2,5,6,8}（.15/.18/.25/.28/.35/.42/.48/.65/.72/.85/.95）。
#   若对个位整数（$7.99 的 7、$0.17 的 0、$1.41 的 1）也套尾数锁，会产出 $8.15 / $2.15
#   一类偏差数十倍的荒谬值，故按下限 INT_TAIL_MIN 生效。
#   ⚠️ 该口径为细化项，待用户确认；确认前一切「已合规」判定以本文件为准。
INT_TAIL_MIN = 10

# 形态检查代码
F_INT_TAIL = "整数个位不在 {2,5,6,8}"
F_CENT_ZERO = "带 0 小数（禁用 .00/.10/.20/.50 等）"
F_CENT_OUT = "美分不在精算池内"
F_CENT_99 = "电商式 .99 尾数"
F_CENT_LEN = "小数位不足两位"


def split_price(raw):
    """把价格字面量拆成 (整数部分字符串, 小数部分字符串或 None)。支持带 $ 与千分位逗号。"""
    if raw is None:
        raise ValueError("价格为空")
    s = str(raw).strip()
    if not s:
        raise ValueError("价格为空")
    s = s.replace("$", "").replace("USD", "").replace(" ", "").replace(",", "")
    if not re.fullmatch(r"\d+(\.\d+)?", s):
        raise ValueError(f"非法价格字面量: {raw!r}")
    if "." in s:
        int_part, dec_part = s.split(".", 1)
    else:
        int_part, dec_part = s, None
    return (int_part.lstrip("0") or "0"), dec_part


def thousands_groups(int_str):
    """整数部分按千分位分组，从左到右返回，如 1308 -> ['1','308']。"""
    s = int_str
    out = []
    while s:
        out.insert(0, s[-3:])
        s = s[:-3]
    return out


def check_form(int_str, dec_part):
    """E1.2 数字形态检查。返回 issue 列表。"""
    issues = []
    if int(int_str) >= INT_TAIL_MIN and int_str[-1] not in INT_TAIL_OK:
        issues.append(F_INT_TAIL)
    if dec_part is None or dec_part == "":
        return issues
    if len(dec_part) < 2:
        issues.append(F_CENT_LEN)
        dec_part = dec_part.ljust(2, "0")
    if dec_part.endswith("0"):
        issues.append(F_CENT_ZERO)
    if dec_part == "99":
        issues.append(F_CENT_99)
    elif dec_part not in CENT_POOL:
        issues.append(F_CENT_OUT)
    return issues


def check_culture(int_str, dec_part):
    """E1.3 分层扫描。返回 [(层, 规则, 级别, 明细)]。"""
    hits = []
    digits = int_str + (dec_part or "")

    if "666" in digits:
        hits.append(("L1", "666", "HARD", "魔鬼之数"))

    big = len(int_str) >= 5  # 整数部分 >= 5 位（>= $10,000）走 L4 豁免
    groups = thousands_groups(int_str)

    if big:
        if int_str[-2:] in ("13", "17"):
            hits.append(("L4", "13/17 落末两位", "HARD", int_str[-2:]))
        else:
            for g in groups:
                if g in ("13", "17") or g[:2] in ("13", "17") or (
                    len(g) >= 2 and g[-2:] in ("13", "17")
                ):
                    hits.append(("L4", "13/17 落高位", "SOFT", g))
                    break
        if int_str[-1] == "4":
            hits.append(("L4", "末位 4", "SOFT", int_str[-1]))
        elif int_str[-2:] == "44":
            hits.append(("L4", "末两位 44", "SOFT", int_str[-2:]))
    else:
        last_group = groups[-1] if groups else int_str
        for g in groups:
            if g in ("13", "17"):
                hits.append(("L2", "13/17 整组", "HARD", g))
                continue
            if len(g) >= 2 and g[-2:] in ("13", "17"):
                hits.append(("L2", "13/17 末两位", "HARD", g))
                continue
            if len(g) == 3 and g[:2] in ("13", "17"):
                # 2026-09-29 修正：3 位组前缀命中由硬拦降为软拦。
                # 依据：130~139 / 170~179 的数值读法为 "one hundred thirty-five"，
                # 语读不含 thirteen / seventeen，不构成值级文化禁忌；
                # 仅因数字串可见 "13"/"17" 前缀而提示改写，可人工放行。
                hits.append(("L2", "13x/17x 段前缀", "SOFT", g))
                continue
        # 4 只拦数值个位与个十位，不拦千分位高组的中间位
        if last_group[-1] == "4":
            hits.append(("L2", "末位 4", "HARD", last_group[-1]))
        elif len(last_group) >= 2 and last_group[-2:] == "44":
            hits.append(("L2", "末两位 44", "HARD", last_group[-2:]))
        if dec_part:
            if dec_part in ("13", "17"):
                hits.append(("L2", "美分 13/17", "HARD", dec_part))
            elif dec_part == "44" or dec_part[-1] == "4":
                hits.append(("L2", "美分末位 4", "HARD", dec_part))

    if "69" in digits or "420" in digits:
        hits.append(("L3", "69 / 420", "SOFT", "低俗梗"))

    return hits


def verdict(raw):
    int_str, dec_part = split_price(raw)
    form = check_form(int_str, dec_part)
    culture = check_culture(int_str, dec_part)
    hard = [h for h in culture if h[2] == "HARD"]
    soft = [h for h in culture if h[2] == "SOFT"]
    if hard:
        level = "HARD"
    elif soft and form:
        level = "SOFT+FORM"
    elif soft:
        level = "SOFT"
    elif form:
        level = "FORM"
    else:
        level = "PASS"
    return {
        "raw": str(raw),
        "int_part": int_str,
        "dec_part": dec_part or "",
        "form": form,
        "culture": culture,
        "hard": hard,
        "soft": soft,
        "level": level,
    }


# ---------------------------------------------------------------- E1.8 算法


def adjust_price(p):
    """E1.8 四步取数：输入理论值 p（float），输出候选价与偏差率。

    步骤 1 整数位规范：个位 0/1/9 -> 8 或 2；个位 3/4 -> 5 或 2；个位 7 -> 6 或 8
    步骤 2 小数位规范：匹配最近的池内美分，消灭 .00
    步骤 3 文化扫描：命中则个位 +1 / -1 破除后重跑
    步骤 4 幅度护栏：偏差率 > 1.0% 判为不合格，需回 E1.5 复算
    """
    int_part = int(p)
    dec = round(p - int_part, 4)

    # 步骤 1：枚举个位属 {2,5,6,8} 的邻近整数，按偏差升序。
    # 例 240 -> 242 / 238（对齐 E1.8 原文示例「240/241 → 242 或 238」）；
    # 247（个位 7 严禁）-> 248 / 246（落在 6 或 8）；243 -> 242 / 245。
    candidates = []
    for delta in range(0, 15):
        for cand in (int_part - delta, int_part + delta):
            if cand > 0 and cand % 10 in (2, 5, 6, 8):
                candidates.append(cand)
    candidates = sorted(set(candidates), key=lambda v: (abs(v - int_part), v))

    cent_candidates = sorted(CENT_POOL, key=lambda c: abs(float("0." + c) - dec))
    best = None
    for cand_int in candidates:
        for cand_cent in cent_candidates:
            price = float(f"{cand_int}.{cand_cent}")
            dev = abs(price - p) / p if p else 0.0
            v = verdict(f"{cand_int}.{cand_cent}")
            if v["hard"] or v["soft"]:
                continue
            if best is None or dev < best[1]:
                best = (price, dev, cand_int, cand_cent)
    if best is None:
        return None
    price, dev, cand_int, cand_cent = best
    return {
        "input": p,
        "price": price,
        "deviation": dev,
        "within_guard": dev <= 0.01,
        "text": f"${cand_int}.{cand_cent}",
    }


# ---------------------------------------------------------------- 自检


def selftest():
    rows = []
    failed = []

    def case(label, raw, expect_level):
        v = verdict(raw)
        ok = v["level"] == expect_level
        rows.append((label, v["raw"], v["level"], expect_level, "OK" if ok else "FAIL"))
        if not ok:
            failed.append((label, raw, v["level"], expect_level))
        return v

    anchors = ["248", "235", "232", "268", "278", "248.65", "232.48", "278.35", "268.15"]
    for a in anchors:
        case("锚点", a, "PASS")

    for c in sorted(CENT_POOL):
        case("美分池", f"248.{c}", "PASS")

    for p in ["215", "218", "248.42", "248.28", "248.48"]:
        case("正例", p, "PASS")

    case("反例", "150", "FORM")
    case("反例", "120", "FORM")
    case("反例", "213", "HARD")
    case("反例", "217", "HARD")
    case("反例", "244", "HARD")
    case("反例", "666", "HARD")
    case("反例", "1308.69", "SOFT+FORM")
    case("旧稿替代值", "132", "SOFT")
    case("旧稿替代值", "138", "SOFT")
    case("新稿替代值", "128", "PASS")
    case("新稿替代值", "145", "PASS")
    case("在架整机价", "64499.89", "FORM")
    case("旧稿建议值未过形态", "64499.85", "FORM")
    case("大额豁免", "13502", "SOFT")
    case("跨组不误判", "1308", "PASS")

    # 值级误报回归（2026-09-29 修正项）
    for p in ["1135.89", "4179.89", "1179.89"]:
        v = verdict(p)
        if v["hard"]:
            failed.append(("L2 误报回归", p, v["level"], "SOFT"))
        rows.append(("L2 误报回归", p, v["level"], "非 HARD", "OK" if not v["hard"] else "FAIL"))
    # 值级真命中回归：613.91 的 613 组末两位为 13
    case("值级真命中", "613.91", "HARD")
    # 千分位高组的 4 不得误判为末位 4
    v = verdict("4179.89")
    ok = not any(h[1].startswith("末位 4") for h in v["hard"])
    rows.append(("高组 4 不误判", "4179.89", v["level"], "无「末位 4」命中", "OK" if ok else "FAIL"))
    if not ok:
        failed.append(("高组 4 不误判", "4179.89", "误判末位 4", "-"))

    algo = [adjust_price(x) for x in (248.137, 235.63, 268.04, 128.9, 130.0, 240.0)]

    # 回归：个位 0 的整数须落在同十位邻近的合法尾数（240 -> 238/242，不得顶到 248）
    a240 = adjust_price(240.0)
    ok240 = a240 is not None and int(a240["price"]) in (238, 242)
    rows.append(("E1.8 个位 0 取数", "240", str(a240 and a240["text"]), "238 或 242", "OK" if ok240 else "FAIL"))
    if not ok240:
        failed.append(("E1.8 个位 0 取数", "240", str(a240 and a240["text"]), "238 或 242"))

    # 回归：130~139 段转软拦后应位移到 128 段，不得落在 13x
    a130 = adjust_price(130.0)
    ok130 = a130 is not None and int(a130["price"]) // 10 == 12
    rows.append(("E1.8 13x 段位移", "130", str(a130 and a130["text"]), "128 段", "OK" if ok130 else "FAIL"))
    if not ok130:
        failed.append(("E1.8 13x 段位移", "130", str(a130 and a130["text"]), "128 段"))

    # 回归：取数结果必须同时过形态与文化，且落在 1.0% 护栏内
    bad_algo = [a for a in algo if a is None or not a["within_guard"]]
    rows.append(("E1.8 护栏", "算法样例", "超护栏 %d 项" % len(bad_algo), "0 项", "OK" if not bad_algo else "FAIL"))
    if bad_algo:
        failed.append(("E1.8 护栏", "算法样例", "超护栏", "0 项"))

    return rows, failed, algo


# ---------------------------------------------------------------- 存量扫描


def scan_csv(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        products = [r for r in reader if (r.get("product_id") or "").strip()]
    items = []
    for r in products:
        for field in ("price_min", "price_max"):
            raw = (r.get(field) or "").strip()
            if not raw:
                continue
            v = verdict(raw)
            v["product_id"] = r.get("product_id", "").strip()
            v["field"] = field
            v["title"] = (r.get("title") or "").strip()
            items.append(v)
    return products, items


def summarize(items):
    n = len(items)
    hard = [i for i in items if i["level"] == "HARD"]
    soft = [i for i in items if i["level"].startswith("SOFT")]
    form_only = [i for i in items if i["level"] == "FORM"]
    passed = [i for i in items if i["level"] == "PASS"]
    form_any = [i for i in items if i["form"]]
    culture_any = [i for i in items if i["culture"]]
    return {
        "n": n,
        "hard": hard,
        "soft": soft,
        "form_only": form_only,
        "pass": passed,
        "form_any": form_any,
        "culture_any": culture_any,
    }


def render_markdown(products, items, csv_name):
    s = summarize(items)
    lines = []
    lines.append("# 定价规则存量体检（E1.2 形态 + E1.3 文化红线）")
    lines.append("")
    lines.append(
        "> 本文件由 `scripts/validate_price_rules.py --scan` 自动生成，可复跑覆盖；"
        "分级处置结论见 `references/E_定价时效与物流.md` 的 E1.10。"
    )
    lines.append("")
    lines.append(f"- 数据源：`{csv_name}`（{len(products)} 条商品，{s['n']} 个价格点）")
    lines.append("- 判定口径：HARD = 硬拦必须改值；SOFT = 软拦提示改写可人工放行；FORM = 形态不符（尾数/美分池）")
    lines.append("")
    lines.append("## 一、总览")
    lines.append("")
    lines.append("| 判定 | 价格点数 | 占比 |")
    lines.append("| :--- | ---: | ---: |")
    for label, key in (
        ("完全合规 PASS", "pass"),
        ("纯形态不符 FORM", "form_only"),
        ("软拦（含 L3 与 13x/17x 段前缀）", "soft"),
        ("硬拦 HARD", "hard"),
    ):
        cnt = len(s[key])
        lines.append(f"| {label} | {cnt} | {cnt / s['n'] * 100:.1f}% |")
    lines.append("")
    lines.append(
        f"- 含形态问题的价格点：**{len(s['form_any'])}** · 含文化命中的价格点：**{len(s['culture_any'])}**"
    )
    lines.append("")

    reason_count = {}
    for i in items:
        for f in i["form"]:
            reason_count[("形态", f)] = reason_count.get(("形态", f), 0) + 1
        for h in i["culture"]:
            reason_count[("文化", f"{h[0]} {h[1]}")] = reason_count.get(("文化", f"{h[0]} {h[1]}"), 0) + 1
    lines.append("### 原因分布")
    lines.append("")
    lines.append("| 类别 | 原因 | 命中次数 |")
    lines.append("| :--- | :--- | ---: |")
    for (cat, reason), cnt in sorted(reason_count.items(), key=lambda kv: -kv[1]):
        lines.append(f"| {cat} | {reason} | {cnt} |")
    lines.append("")

    lines.append("## 二、文化红线命中明细")
    lines.append("")
    if not s["culture_any"]:
        lines.append("无命中。")
    else:
        lines.append("| 商品ID | 字段 | 价格 | 级别 | 命中 |")
        lines.append("| :--- | :--- | ---: | :--- | :--- |")
        for i in s["culture_any"]:
            detail = "；".join(f"{h[0]} {h[1]}({h[2]}) {h[3]}" for h in i["culture"])
            lines.append(f"| {i['product_id']} | {i['field']} | ${i['raw']} | {i['level']} | {detail} |")
    lines.append("")

    lines.append("## 三、全量价格点逐条判定")
    lines.append("")
    lines.append("| 商品ID | 字段 | 价格 | 判定 | 形态问题 | 文化命中 |")
    lines.append("| :--- | :--- | ---: | :--- | :--- | :--- |")
    for i in items:
        lines.append(
            "| {} | {} | ${} | {} | {} | {} |".format(
                i["product_id"],
                i["field"],
                i["raw"],
                i["level"],
                "；".join(i["form"]) or "-",
                "；".join(f"{h[0]} {h[1]}({h[2]})" for h in i["culture"]) or "-",
            )
        )
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- main


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="alibaba-listing-guard 定价规则自检与存量扫描")
    ap.add_argument("--selftest", action="store_true", help="跑规则自检")
    ap.add_argument("--scan", metavar="CSV", help="扫描商品列表 CSV")
    ap.add_argument("--out", metavar="MD", help="存量扫描报告输出路径")
    args = ap.parse_args(argv)

    if not args.selftest and not args.scan:
        ap.print_help()
        return 2

    if args.selftest:
        rows, failed, algo = selftest()
        print("[selftest] cases=%d failed=%d" % (len(rows), len(failed)))
        for r in rows:
            if r[4] == "FAIL":
                print("  FAIL %s %s got=%s want=%s" % (r[0], r[1], r[2], r[3]))
        print("[selftest] E1.8 algorithm samples:")
        for a in algo:
            if a is None:
                print("  <no candidate>")
            else:
                print(
                    "  P=%.3f -> %s dev=%.4f%% within_guard=%s"
                    % (a["input"], a["text"], a["deviation"] * 100, a["within_guard"])
                )

    if args.scan:
        if not os.path.isfile(args.scan):
            print("[scan] 文件不存在: %s" % args.scan)
            return 2
        products, items = scan_csv(args.scan)
        s = summarize(items)
        print(
            "[scan] products=%d points=%d PASS=%d FORM=%d SOFT=%d HARD=%d"
            % (
                len(products),
                s["n"],
                len(s["pass"]),
                len(s["form_only"]),
                len(s["soft"]),
                len(s["hard"]),
            )
        )
        print(
            "[scan] form_any=%d culture_any=%d" % (len(s["form_any"]), len(s["culture_any"]))
        )
        if args.out:
            md = render_markdown(products, items, os.path.basename(args.scan))
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(md)
            print("[scan] 报告已写入: %s" % args.out)

    if args.selftest and failed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
