# -*- coding: utf-8 -*-
"""
listing-ops-workflow · 国别差异定价矩阵生成器（E1.7 浮动 × E1.8 合规取数）

用法:
  python -X utf8 price_matrix.py --base "B59:85.48,78.25,72.48" "R122:98.65,92.48,85.25" \
      --tiers "A:1.16,B:1.11,C:1.06,D:1.00" --out matrix.md

  --base   每个 SKU 一项 "名称:T1,T2,T3"（全球基准价，逗号分隔三档）
  --tiers  梯队名:系数（逗号分隔；D:1.00 为全球基准）
  --out    输出 Markdown 表（缺省打印到 stdout）

规则依据 alibaba-listing-guard references/E_定价时效与物流.md:
  E1.2 整数个位∈{2,5,6,8} + 美分池; E1.3 文化分层(666/值级13/17/末位4/130-139与170-179段软拦);
  E1.8 步骤4 ±1.0% 护栏, 超护栏就近合规并标 †【人工放行】。
"""
import argparse

UNITS = {2, 5, 6, 8}
CENTS = [0.15, 0.18, 0.25, 0.28, 0.35, 0.42, 0.48, 0.65, 0.72, 0.85, 0.95]

def bad(p):
    ip = int(p)
    if ip % 10 not in UNITS: return "form"
    if round(p - ip, 2) not in CENTS: return "form"
    s = str(ip)
    if s.endswith("13") or s.endswith("17"): return "hard"
    if "666" in s: return "hard"
    if s.endswith("4") or s.endswith("44"): return "hard"
    if 130 <= ip <= 139 or 170 <= ip <= 179: return "soft"
    return None

def normalize(p):
    """±1% 护栏内找最近合规值；找不到则放宽到 ±3% 找最近合规值并标记人工放行。"""
    best_guard = best_soft = None
    for di in range(-40, 41):
        ip = int(p) + di
        if ip < 1: continue
        for c in CENTS:
            cand = ip + c
            dev = abs(cand - p) / p
            if dev > 0.03: continue
            b = bad(cand)
            if b: continue
            if dev <= 0.01 and (best_guard is None or dev < best_guard[0]):
                best_guard = (dev, cand, "")
            elif dev > 0.01 and (best_soft is None or dev < best_soft[0]):
                mark = "‡" if b == "soft" else "†"
                best_soft = (dev, cand, mark)
    if best_guard: return best_guard[1], best_guard[2]
    if best_soft: return best_soft[1], best_soft[2]
    return None, "?"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", nargs="+", required=True)
    ap.add_argument("--tiers", default="A:1.16,B:1.11,C:1.06,D:1.00")
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    base = {}
    for item in a.base:
        k, v = item.split(":")
        base[k] = [float(x) for x in v.split(",")]
    tiers = [(t.split(":")[0], float(t.split(":")[1])) for t in a.tiers.split(",")]

    lines = ["| SKU | 阶梯 | " + " | ".join(t for t, _ in tiers) + " |",
             "| --- | --- | " + " | ".join("---:" for _ in tiers) + " |"]
    labels = ["T1", "T2", "T3"]
    notes = []
    for sku, prices in base.items():
        for i, lab in enumerate(labels):
            row = ["| %s | %s |" % (sku, lab)]
            for tname, mult in tiers:
                raw = round(prices[i] * mult, 2)
                fin, mark = normalize(raw) if mult != 1.0 or True else (raw, "")
                if fin is None:
                    fin, mark = raw, "⚠"
                    notes.append("%s %s %s: 无法合规化, 保留理论值 %.2f" % (sku, lab, tname, raw))
                if abs(fin - raw) / raw > 0.001 or mark:
                    notes.append("%s %s %s: 理论 %.2f -> 定稿 %.2f %s" % (sku, lab, tname, raw, fin, mark))
                row.append(" %s%s |" % (("%0.2f" % fin), mark))
            lines.append("".join(row))
    table = "\n".join(lines)
    if notes:
        table += "\n\n**放行/偏差记录**：\n" + "\n".join("- " + n for n in notes)
    print(table)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(table + "\n")
        print("\n[out] 已写入:", a.out)

if __name__ == "__main__":
    main()
