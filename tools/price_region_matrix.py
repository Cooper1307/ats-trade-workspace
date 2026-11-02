# -*- coding: utf-8 -*-
"""区域国别定价矩阵生成器（ATS 外贸·极端风险模型 + 当地可接受价锚定）。

思路：
  1) 底线价 = 落地成本 / ((1-目标净利) × (1-扣减率))       —— 守 30% 净利
  2) 目标价 = 底线价 × 1.20（当地可接受区间的落点）       —— 涨价但可谈
  3) 标价   = 目标价（公开标价不虚高，保转化）
  4) 让步台阶：标价 → 阶梯价（≥10 件 −6%）→ 底线价
  5) 可接受性校验：标价 ≤ 当地零售天花板 × 0.70（有锚点才校验）

用法：
  python -X utf8 tools/price_region_matrix.py
  python -X utf8 tools/price_region_matrix.py --json
  python -X utf8 tools/price_region_matrix.py --fx 6.7 --target 0.30 --reserve 0.05
"""
import argparse
import json
import math
import sys

# 采购成本（CNY）来源：11_单据/Ascender/05_阿里订单汇总记录_表单存档_CO01_20261028.md
PRODUCTS = [
    {"code": "FSZ",   "cny": 260.0, "pack_usd": 2.00, "note": "货梯/传菜梯板（智翔工控）"},
    {"code": "EC500", "cny": 480.0, "pack_usd": 2.00, "note": "别墅/客梯板（山东临沂）"},
]

# 当地零售天花板（USD/件，买家在当地买同类板的价格）——无来源一律 None（不校验）
CEILINGS = {
    "FSZ":   {"CO": 120.0},        # 哥伦比亚：Fabián 聊天原话 "casi 120 usd sin envíos"（C 级）
    "EC500": {},
}

TIER_STEP = 0.20     # 目标价 = 底线 × (1+0.20)
LADDER_STEP = 0.06   # 阶梯价 = 标价 × (1-0.06)


def pool_up(p: float) -> float:
    """向上取整到 E1 尾数池（整数 + .15）。"""
    return math.ceil(p) + 0.15


def pool_near(p: float) -> float:
    """就近取池（四舍五入到整数 + .15），用于阶梯价，向下取整避免倒挂。"""
    return math.floor(p) + 0.15


def margin(price: float, cost: float, deduct: float) -> float:
    net = price * (1 - deduct)
    return (net - cost) / net


def build(args):
    deduct = args.fee + args.reserve + args.fxrisk
    rows = []
    for p in PRODUCTS:
        cost = p["cny"] / args.fx + p["pack_usd"]
        floor = pool_up(cost / ((1 - args.target) * (1 - deduct)))
        target = pool_up(floor * (1 + TIER_STEP))
        ladder = pool_near(target * (1 - LADDER_STEP))
        ceilings = CEILINGS.get(p["code"], {})
        checks = {}
        for mkt, c in ceilings.items():
            checks[mkt] = {
                "ceiling_usd": c,
                "list_vs_ceiling_pct": round(target / c * 100, 1),
                "acceptable": target <= c * args.ceiling_ratio,
            }
        rows.append({
            "code": p["code"],
            "cost_usd": round(cost, 2),
            "floor_usd": round(floor, 2),
            "target_usd": round(target, 2),
            "ladder_usd": round(ladder, 2),
            "margins": {
                "floor": round(margin(floor, cost, deduct) * 100, 1),
                "target": round(margin(target, cost, deduct) * 100, 1),
                "ladder": round(margin(ladder, cost, deduct) * 100, 1),
            },
            "ceiling_check": checks,
            "note": p["note"],
        })
    return deduct, rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fx", type=float, default=6.6)
    ap.add_argument("--fee", type=float, default=0.03)
    ap.add_argument("--reserve", type=float, default=0.05)
    ap.add_argument("--fxrisk", type=float, default=0.03)
    ap.add_argument("--target", type=float, default=0.30)
    ap.add_argument("--ceiling-ratio", type=float, default=0.70,
                    help="标价不得超过当地零售天花板的这个比例")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    deduct, rows = build(args)
    if args.json:
        print(json.dumps({"deduct_pct": deduct * 100, "rows": rows}, ensure_ascii=False, indent=2))
        return 0

    print("扣减率 %.0f%%（平台 %.0f%% + 备付 %.0f%% + 汇损 %.0f%%）｜目标净利 %.0f%%"
          % (deduct * 100, args.fee * 100, args.reserve * 100, args.fxrisk * 100, args.target * 100))
    print("")
    print("%-6s %10s %10s %10s %10s   %s" % ("产品", "底价", "标价(目标)", "阶梯价", "净利率", "当地可接受性"))
    for r in rows:
        m = r["margins"]
        chk = "；".join("%s 标价=零售%.0f%% %s" % (k, v["list_vs_ceiling_pct"],
                                                  "✅" if v["acceptable"] else "⚠超")
                       for k, v in r["ceiling_check"].items()) or "无锚点[待核]"
        print("%-6s %10.2f %10.2f %10.2f %6.1f/%.1f/%.1f%%   %s" % (
            r["code"], r["floor_usd"], r["target_usd"], r["ladder_usd"],
            m["floor"], m["target"], m["ladder"], chk))
    return 0


if __name__ == "__main__":
    sys.exit(main())
