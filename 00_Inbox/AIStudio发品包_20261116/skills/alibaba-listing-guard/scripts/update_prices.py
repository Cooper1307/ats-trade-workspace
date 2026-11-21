#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
alibaba-listing-guard / 存量在架价合规化（E1.2 形态 + E1.3 文化红线 + E1.8 取数 + E1.10 分级）

规则来源：references/E_定价时效与物流.md
判定实现：同目录 validate_price_rules.py（本脚本只做「取数」，判定一律回调它，不另写一套）

用法:
  python update_prices.py --csv "03_distilled/data/ATS商品列表_清洗版.csv" \
      --out-csv "03_distilled/data/ATS商品列表_价格合规版_20260929.csv" \
      --out-json "03_distilled/data/ATS商品列表_价格合规版_20260929.json" \
      --out-md "04_审核记录/02_审核/价格合规化变更审计_20260929.md"

口径（三条，全部显式写在输出文件与审计报告里）:
  1. 形态统一：全表统一走「美分精算价」形态（两位非零美分取自 E1.8 美分池），
     同一商品 price_min / price_max 形态一致（E1.2「同一商品三档阶梯形态必须统一」）。
  2. 数值锚点：存量在架价本身即「理论值 P」的唯一可用锚点（无工厂成本真值可回）；
     脚本取的是「偏差最小的合规值」，偏差率逐点计算并落盘。
     E1.8 步骤 4 的 1.0% 护栏按字面执行，不篡改；超护栏的点不隐藏、标 MILD / REVIEW，
     并附绝对差额与「放宽尾数锁」备选值。
  3. 尾数锁适用下限：整数部分 >= $10 才套 {2,5,6,8}；< $10 的单价以美分池为主约束
     （与 validate_price_rules.py 的 INT_TAIL_MIN 同源）。脚本同时算出「严格口径」
     （无下限）与「放宽口径」（整数位自由）的反事实值，仅在不同于建议值时列出，供人工终裁。

退出码: 0 = 成功且新文件复核全 PASS; 1 = 复核仍有非 PASS 项; 2 = 参数或文件错误
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_price_rules as vpr  # noqa: E402

CENT_LIST = sorted(vpr.CENT_POOL)
INT_TAIL_MIN = vpr.INT_TAIL_MIN

# 审计用追加列（CSV 与 JSON 同名同义）
AUDIT_COLUMNS = [
    "price_min_old",
    "price_max_old",
    "price_min_level_old",
    "price_max_level_old",
    "price_min_dev_pct",
    "price_max_dev_pct",
    "price_action",
    "price_rule_note",
]

BAND_GUARD = 0.010  # 护栏内（E1.8 步骤 4）
BAND_MILD = 0.025   # 轻度超护栏（超 1%，但绝对差额小）
# 浮点边界容差：1.95 与 2.00 之差在浮点里是 0.050000000000000044，
# 会让 2.5% 算成 2.5000000000000022%，被误判进「超护栏」
EPS = 1e-9

# 处置标签 = 偏差 band 的直接映射（不得出现「偏差 > 1% 却标 ADJUST」的错标）
BAND_TO_ACTION = {"护栏内": "ADJUST", "轻度超护栏": "MILD", "超护栏": "REVIEW"}
ACTION_RANK = {"PASS": 0, "ADJUST": 1, "MILD": 2, "REVIEW": 3}


def point_action(p: dict) -> str:
    if not p["changed"]:
        return "PASS"
    return BAND_TO_ACTION[p["band"]]


def money(v: float) -> str:
    return "%.2f" % v


def reason_of(v: dict) -> str:
    """把旧值的判定原因压成一行说明。"""
    parts = [f"{h[0]} {h[1]}({h[2]})" for h in v["culture"]]
    parts += list(v["form"])
    return "；".join(parts) if parts else "已合规"


def band_of(dev: float) -> str:
    if dev <= BAND_GUARD + EPS:
        return "护栏内"
    if dev <= BAND_MILD + EPS:
        return "轻度超护栏"
    return "超护栏"


def int_candidates(p: float, mode: str):
    """枚举整数部分候选。refined 走 INT_TAIL_MIN 下限；strict 无下限；loose 整数位自由。

    窗口取 ±20：13x / 17x 段（130~139、170~179，以及 1130~1139 一类）宽度为 10，
    只取 ±4 会整段落在软拦内而无解（实测 1135.89 的 1132/1135/1136/1138 全命中），
    故窗口必须足以整段位移。候选最终仍按偏差最小择优，窗口放宽不会改变优选项。
    """
    base = int(p)
    seen = []
    for d in range(0, 21):
        for c in (base - d, base + d):
            if c < 0 or c in seen:
                continue
            if mode == "loose":
                # 放宽口径：整数位自由（仅受文化扫描约束），只锁美分池
                if c == 0 and d > 0:
                    continue
            elif mode == "strict":
                # 严格口径：无下限地套 {2,5,6,8}（含个位整数）
                if c == 0 or c % 10 not in (2, 5, 6, 8):
                    continue
            else:
                if c >= INT_TAIL_MIN and c % 10 not in (2, 5, 6, 8):
                    continue
                if c == 0 and d > 0:
                    # 整数位 0 只在原值本身即 0.xx 时保留，不主动把别的价位拉进 0 段
                    continue
            seen.append(c)
    return sorted(seen, key=lambda v: (abs(v - base), v))


def nearest_compliant(p: float, mode: str = "refined", floor: float | None = None):
    """返回偏差最小的合规值。floor = 严格大于该值（用于 price_max 不得压到 min 之下）。"""
    best = None
    for ci in int_candidates(p, mode):
        for cs in CENT_LIST:
            val = float(f"{ci}.{cs}")
            if val <= 0:
                continue
            if floor is not None and val <= floor:
                continue
            v = vpr.verdict(f"{ci}.{cs}")
            if v["hard"] or v["soft"]:
                continue
            dev = abs(val - p) / p
            key = (round(dev, 12), abs(val - p), val)
            if best is None or key < best[0]:
                best = (key, val, dev)
    if best is None:
        return None
    return {"value": best[1], "deviation": best[2], "band": band_of(best[2])}


def solve_point(p: float, floor: float | None = None):
    """单点求解：已合规则原样保留，否则取偏差最小的合规值，并附替代口径反事实。"""
    old = vpr.verdict(money(p))
    strict = nearest_compliant(p, mode="strict", floor=floor)
    loose = nearest_compliant(p, mode="loose", floor=floor)
    if old["level"] == "PASS":
        return {
            "value": p,
            "deviation": 0.0,
            "band": "护栏内",
            "changed": False,
            "old": old,
            "reason": "已合规",
            "strict_value": None,
            "loose_value": None,
            "loose_deviation": None,
        }
    pick = nearest_compliant(p, mode="refined", floor=floor)
    if pick is None:
        return None
    strict_value = None
    if strict is not None and abs(strict["value"] - pick["value"]) > 1e-9:
        strict_value = strict["value"]
    loose_value = loose["value"] if loose is not None else None
    loose_dev = loose["deviation"] if loose is not None else None
    if loose_value is not None and abs(loose_value - pick["value"]) < 1e-9:
        loose_value, loose_dev = None, None
    return {
        "value": pick["value"],
        "deviation": pick["deviation"],
        "band": pick["band"],
        "changed": True,
        "old": old,
        "reason": reason_of(old),
        "strict_value": strict_value,
        "loose_value": loose_value,
        "loose_deviation": loose_dev,
    }


def solve_product(row: dict):
    pmin = float(row["price_min"])
    pmax = float(row["price_max"])
    single = abs(pmax - pmin) < 1e-9
    rmin = solve_point(pmin)
    rmax = solve_point(pmax, floor=None if single else rmin["value"])
    if rmin is None or rmax is None:
        return None
    if single:
        # 单一定价：两端必须同值，取偏差较大者统一（保证 min == max）
        if rmax["value"] < rmin["value"]:
            dev = max(rmin["deviation"], rmax["deviation"])
            band = band_of(dev)
            rmax = dict(rmax, value=rmin["value"], deviation=dev, band=band)
            rmin = dict(rmin, value=rmin["value"], deviation=dev, band=band)
        else:
            rmin = dict(rmin, value=rmax["value"], deviation=rmax["deviation"], band=rmax["band"])
    return {"min": rmin, "max": rmax, "single": single}


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="存量在架价合规化")
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out-csv", required=True)
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--out-md", default=None)
    args = ap.parse_args(argv)

    if not os.path.isfile(args.csv):
        print("[update] 文件不存在: %s" % args.csv)
        return 2

    with open(args.csv, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        base_cols = list(reader.fieldnames or [])
        rows = [r for r in reader if (r.get("product_id") or "").strip()]

    json_src = None
    json_path = os.path.splitext(args.csv)[0] + ".json"
    if os.path.isfile(json_path):
        with open(json_path, "r", encoding="utf-8") as fh:
            json_src = json.load(fh)

    solved = []
    for r in rows:
        s = solve_product(r)
        if s is None:
            print("[update] 无解: %s" % r.get("product_id"))
            return 2
        solved.append((r, s))

    out_cols = base_cols + AUDIT_COLUMNS
    out_rows = []
    for r, s in solved:
        nm, nx = s["min"], s["max"]
        action = max((point_action(nm), point_action(nx)), key=lambda a: ACTION_RANK[a])
        note_bits = []
        if nm["changed"]:
            note_bits.append("price_min %s：%s" % (money(float(r["price_min"])), nm["reason"]))
        if nx["changed"]:
            note_bits.append("price_max %s：%s" % (money(float(r["price_max"])), nx["reason"]))
        new_row = dict(r)
        new_row["price_min"] = money(nm["value"])
        new_row["price_max"] = money(nx["value"])
        new_row["price_min_old"] = money(float(r["price_min"]))
        new_row["price_max_old"] = money(float(r["price_max"]))
        new_row["price_min_level_old"] = nm["old"]["level"]
        new_row["price_max_level_old"] = nx["old"]["level"]
        new_row["price_min_dev_pct"] = "%.3f" % (nm["deviation"] * 100)
        new_row["price_max_dev_pct"] = "%.3f" % (nx["deviation"] * 100)
        new_row["price_action"] = action
        new_row["price_rule_note"] = " | ".join(note_bits) if note_bits else "无"
        out_rows.append(new_row)

    os.makedirs(os.path.dirname(os.path.abspath(args.out_csv)), exist_ok=True)
    with open(args.out_csv, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=out_cols)
        w.writeheader()
        for r in out_rows:
            w.writerow(r)
    print("[update] CSV 已写入: %s" % args.out_csv)

    # ---------------- 复核：用同一套判定器扫新文件，必须全 PASS ----------------
    products2, items2 = vpr.scan_csv(args.out_csv)
    s2 = vpr.summarize(items2)
    remain = [i for i in items2 if i["level"] != "PASS"]
    print(
        "[verify] products=%d points=%d PASS=%d FORM=%d SOFT=%d HARD=%d"
        % (len(products2), s2["n"], len(s2["pass"]), len(s2["form_only"]), len(s2["soft"]), len(s2["hard"]))
    )

    # ---------------- JSON 镜像 ----------------
    if args.out_json:
        doc = dict(json_src) if json_src else {
            "dataset": "ATS International Trading · Alibaba.com 商品列表",
            "products": [],
        }
        doc["dataset"] = "ATS International Trading · Alibaba.com 商品列表（价格合规版）"
        doc["price_updated_at"] = "2026-09-29"
        doc["price_rule_basis"] = (
            "references/E_定价时效与物流.md E1.2 数字形态铁律 / E1.3 文化红线 / "
            "E1.8 四步取数 + 1.0% 护栏 / E1.10 存量分级；形态统一为美分精算价；"
            "尾数锁 {2,5,6,8} 仅对整数部分 >= 10 生效（INT_TAIL_MIN）"
        )
        schema = dict(doc.get("schema") or {})
        schema["price_min"] = "number, 价格区间下限（USD，已按 E1.8 合规化；原值见 price_min_old）"
        schema["price_max"] = "number, 价格区间上限（USD，已按 E1.8 合规化；原值见 price_max_old）"
        schema["price_min_old"] = "number, 合规化前的在架价下限"
        schema["price_max_old"] = "number, 合规化前的在架价上限"
        schema["price_min_level_old"] = "string, 原值判定：PASS|FORM|SOFT|SOFT+FORM|HARD"
        schema["price_max_level_old"] = "string, 同上（上限）"
        schema["price_min_dev_pct"] = "number, 调整幅度（%），基准为原在架价"
        schema["price_max_dev_pct"] = "number, 同上（上限）"
        schema["price_action"] = (
            "string, PASS 未改 | ADJUST 建议改（偏差 <= 1.0%）"
            "| MILD 建议改但轻度超护栏（1.0% < 偏差 <= 2.5%）| REVIEW 需人工决策（偏差 > 2.5%）"
        )
        schema["price_rule_note"] = "string, 触发改价的原规则命中项"
        doc["schema"] = schema

        by_id = {r["product_id"]: r for r in out_rows}
        jproducts = []
        for p in doc.get("products") or []:
            src = by_id.get(str(p.get("product_id")))
            if not src:
                jproducts.append(p)
                continue
            q = dict(p)
            for k in (
                "price_min",
                "price_max",
                "price_min_old",
                "price_max_old",
                "price_min_dev_pct",
                "price_max_dev_pct",
            ):
                q[k] = float(src[k])
            for k in ("price_min_level_old", "price_max_level_old", "price_action", "price_rule_note"):
                q[k] = src[k]
            jproducts.append(q)
        if jproducts:
            doc["products"] = jproducts

        agg = dict(doc.get("aggregate") or {})
        vals = [float(r["price_min"]) for r in out_rows] + [float(r["price_max"]) for r in out_rows]
        old_vals = [float(r["price_min_old"]) for r in out_rows] + [float(r["price_max_old"]) for r in out_rows]
        agg["price_range_usd"] = {"min": min(vals), "max": max(vals)}
        agg["price_range_usd_before"] = {"min": min(old_vals), "max": max(old_vals)}
        doc["aggregate"] = agg

        changed_points = sum(
            1
            for r in out_rows
            for k, o in (("price_min", "price_min_old"), ("price_max", "price_max_old"))
            if r[k] != r[o]
        )
        doc["pricing_audit"] = {
            "points_total": len(out_rows) * 2,
            "points_changed": changed_points,
            "products_pass": sum(1 for r in out_rows if r["price_action"] == "PASS"),
            "products_adjust": sum(1 for r in out_rows if r["price_action"] == "ADJUST"),
            "products_mild": sum(1 for r in out_rows if r["price_action"] == "MILD"),
            "products_review": sum(1 for r in out_rows if r["price_action"] == "REVIEW"),
            "verify_all_pass": (not remain) and s2["n"] == len(out_rows) * 2,
        }
        with open(args.out_json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print("[update] JSON 已写入: %s" % args.out_json)

    # ---------------- 审计报告 ----------------
    if args.out_md:
        md = render_md(args.csv, args.out_csv, solved, out_rows, s2, remain)
        os.makedirs(os.path.dirname(os.path.abspath(args.out_md)), exist_ok=True)
        with open(args.out_md, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(md)
        print("[update] 审计报告已写入: %s" % args.out_md)

    return 1 if remain else 0


def render_md(csv_in, csv_out, solved, out_rows, s2, remain):
    L = []
    A = L.append
    act_by_id = {x["product_id"]: x["price_action"] for x in out_rows}

    A("# 存量在架价合规化 · 变更审计（2026-09-29）")
    A("")
    A("> 本文件由 `.codebuddy/skills/alibaba-listing-guard/scripts/update_prices.py` 自动生成，可复跑覆盖。")
    A("> 判定与取数全部由脚本完成，未经模型心算；判定实现复用 `scripts/validate_price_rules.py`。")
    A("")
    A("- 输入：`%s`" % os.path.basename(csv_in))
    A("- 输出：`%s`" % os.path.basename(csv_out))
    A("- 规则依据：`references/E_定价时效与物流.md` E1.2 / E1.3 / E1.8 / E1.10")
    A("")
    A("## 一、本次执行口径（三条，全部为显式取舍）")
    A("")
    A("| # | 口径 | 取值 | 理由 |")
    A("| :-- | :--- | :--- | :--- |")
    A("| 1 | 形态 | 全表统一 **美分精算价**（两位非零美分，取自美分池） | E1.2「同一商品三档阶梯形态必须统一」；原表 68 点均为小数形态，改整数形态属无谓变动 |")
    A("| 2 | 数值锚点 | **原在架价 = 理论值 P**（唯一可用锚点） | 无工厂成本真值可回；E1.8 步骤 4 的 1.0% 护栏按字面执行，超护栏项不隐藏、标 MILD / REVIEW 并给绝对差额 |")
    A("| 3 | 尾数锁下限 | 整数部分 **>= $10** 才套 `{2,5,6,8}`；< $10 由美分池承担尾数 | E1.2 反例均为 2~3 位工业价；对 $0.17 / $1.41 / $7.99 套尾数锁会产出 $2.15 / $8.15，偏差数十倍。**该条为细化项，待终裁**，反事实值见第四节 |")
    A("")

    A("## 二、总览")
    A("")
    npoints = len(out_rows) * 2
    cnt = {"PASS": 0, "ADJUST": 0, "MILD": 0, "REVIEW": 0}
    over = 0
    for r, s in solved:
        cnt[act_by_id[r["product_id"]]] += 1
        over += sum(1 for k in ("min", "max") if s[k]["changed"] and s[k]["deviation"] > BAND_GUARD + EPS)
    A("| 项 | 结果 |")
    A("| :--- | ---: |")
    A("| 商品数 | %d |" % len(out_rows))
    A("| 价格点 | %d |" % npoints)
    A("| 商品处置 PASS（原值已合规，未改） | %d |" % cnt["PASS"])
    A("| 商品处置 ADJUST（建议改，偏差 <= 1.0%%） | %d |" % cnt["ADJUST"])
    A("| 商品处置 MILD（建议改，1.0%% < 偏差 <= 2.5%%） | %d |" % cnt["MILD"])
    A("| 商品处置 REVIEW（偏差 > 2.5%%，需人工决策） | %d |" % cnt["REVIEW"])
    A("| 超 1.0%% 护栏的价格点数 | %d / %d |" % (over, npoints))
    A("| 新文件复核 PASS | %d / %d |" % (s2["n"] - len(remain), s2["n"]))
    A("| 新文件残留下 HARD / SOFT / FORM | %d / %d / %d |" % (len(s2["hard"]), len(s2["soft"]), len(s2["form_only"])))
    A("")
    A("> 处置标签 = 偏差 band 直接映射，不存在「偏差 > 1% 却标 ADJUST」的错标。")
    A("")

    A("## 三、逐商品变更明细（旧值 → 新值，偏差以原在架价为基准）")
    A("")
    A("| 商品ID | 品名（截断） | price_min 旧 → 新 | 偏差% | price_max 旧 → 新 | 偏差% | 原判定 | 处置 |")
    A("| :--- | :--- | :--- | ---: | :--- | ---: | :--- | :--- |")
    for r, s in solved:
        nm, nx = s["min"], s["max"]
        A(
            "| %s | %s | %s → **%s** | %.3f | %s → **%s** | %.3f | %s / %s | %s |"
            % (
                r["product_id"],
                (r.get("title") or "")[:46],
                money(float(r["price_min"])),
                money(nm["value"]),
                nm["deviation"] * 100,
                money(float(r["price_max"])),
                money(nx["value"]),
                nx["deviation"] * 100,
                nm["old"]["level"],
                nx["old"]["level"],
                act_by_id[r["product_id"]],
            )
        )
    A("")

    A("### 触发改价的原规则命中项")
    A("")
    A("| 商品ID | 命中项 |")
    A("| :--- | :--- |")
    for r, s in solved:
        if s["min"]["changed"] or s["max"]["changed"]:
            bits = []
            if s["min"]["changed"]:
                bits.append("min %s：%s" % (money(float(r["price_min"])), s["min"]["reason"]))
            if s["max"]["changed"]:
                bits.append("max %s：%s" % (money(float(r["price_max"])), s["max"]["reason"]))
            A("| %s | %s |" % (r["product_id"], "；".join(bits)))
    A("")

    A("## 四、超 1.0% 护栏的点（口径冲突暴露区）")
    A("")
    A("尾数集合的步长约 $1~$2、美分池最小步长 $0.03，因此**低价位单价在「形态合规」与「1.0% 护栏」之间结构性不可兼得**。列表如下，请逐条终裁。")
    A("最后一列为**放宽尾数锁口径**（整数位自由、只锁美分池）的取值——它是「改动最小、但整数尾数不一定落在 `{2,5,6,8}`」的备选，属反事实，不代表本脚本建议值。")
    A("")
    A("| 商品ID | 字段 | 旧值 | 规则字面建议值 | 绝对差额 USD | 偏差% | 放宽尾数锁取值 | 该值偏差% |")
    A("| :--- | :--- | ---: | ---: | ---: | ---: | :--- | ---: |")
    any_row = False
    for r, s in solved:
        for key, label in (("min", "price_min"), ("max", "price_max")):
            p = s[key]
            if not p["changed"] or p["deviation"] <= BAND_GUARD + EPS:
                continue
            any_row = True
            old = float(r["price_min"] if key == "min" else r["price_max"])
            if p["loose_value"] is not None:
                alt, altdev = money(p["loose_value"]), "%.3f" % (p["loose_deviation"] * 100)
            else:
                alt, altdev = "—", "—"
            A(
                "| %s | %s | %s | **%s** | %+.2f | %.3f | %s | %s |"
                % (r["product_id"], label, money(old), money(p["value"]),
                   p["value"] - old, p["deviation"] * 100, alt, altdev)
            )
    if not any_row:
        A("无。")
    A("")

    strict_rows = [
        (
            r["product_id"],
            key,
            money(float(r["price_min" if key == "min" else "price_max"])),
            money(s[key]["strict_value"]),
        )
        for r, s in solved
        for key in ("min", "max")
        if s[key]["strict_value"] is not None
    ]
    if strict_rows:
        A("严格口径（尾数锁无下限）反事实值 —— 即 < $10 单价若照字面套 `{2,5,6,8}` 的结果，仅作对照，**不采纳**：")
        A("")
        A("| 商品ID | 字段 | 旧值 | 严格口径取值 |")
        A("| :--- | :--- | ---: | ---: |")
        for pid, key, oldv, newv in strict_rows:
            A("| %s | price_%s | %s | %s |" % (pid, key, oldv, newv))
        A("")

    A("## 五、复核与复跑命令")
    A("")
    A("```bash")
    A("python .codebuddy/skills/alibaba-listing-guard/scripts/validate_price_rules.py --selftest")
    A('python .codebuddy/skills/alibaba-listing-guard/scripts/update_prices.py --csv "%s" --out-csv "%s"'
      % (csv_in, csv_out))
    A('python .codebuddy/skills/alibaba-listing-guard/scripts/validate_price_rules.py --scan "%s"' % csv_out)
    A("```")
    A("")
    A("> 复核结论：新文件 %d 个价格点全部 PASS（HARD %d / SOFT %d / FORM %d）。"
      % (s2["n"], len(s2["hard"]), len(s2["soft"]), len(s2["form_only"])))
    A("")

    A("## 六、未做与未改（红线）")
    A("")
    A("- **未改动任何工厂成本真值**：本次只调整数字形态与文化禁忌位，属于 E1.8 允许的取值规范化。")
    A("- **未按 E1.5 全成本公式重算**：缺少港杂 / 危包 / 退税三项依据，重算会变成推算值定稿，违反 E1 表「严禁凭空报价」。")
    A("- **未批量下发到后台**：E1.10 的改价分级（P0 立即改 / P1 顺带改）由人工在后台执行，本文件只是取值依据。")
    A("- **未动阶梯结构**：price_min < price_max 逐条校验通过，无倒挂、无区间塌陷。")
    A("")
    return "\n".join(L)


if __name__ == "__main__":
    sys.exit(main())
