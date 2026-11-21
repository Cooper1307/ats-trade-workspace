# -*- coding: utf-8 -*-
"""阿里国际站在架商品标题合规审计。

用途：对在架标题清单做七类筛查——竞品/他人商标词、极限词、虚假认证、质保承诺、
拼写错误、重复标题、与主营无关品类，并按品类归类，为生成《商品信息知识库》提供原料。
原则：
  1. 只筛查与报告，不改写原标题（是否改写、如何改写交人工裁决）；
  2. 黑名单外置且分级，商标词区分「直接使用」与「兼容性表述」两种风险等级；
  3. 不写死路径，全部走 argv 参数，可复用于任何标题清单。
用法：
  python tools/audit_product_titles.py --src implementation/kb_product_titles_raw_20261015.md \
      --out implementation/kb_titles_audit_20261015
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

# ── 竞品 / 他人商标词（分级：direct=直接用作标题主体；compat=兼容性表述） ──────────
BRANDS = {
    "HELI(合力)": r"\bHELI\b",
    "HANGCHA(杭叉)": r"\bHANGCHA\b",
    "LINDE(林德)": r"\bLINDE\b",
    "EP(永恒)": r"\bEP\b",
    "NOBLELIFT/NOBLIFT(诺力)": r"\bNOBL(?:E)?LIFT\b",
    "ZHONGLI(中力)": r"\bZHONGLI\b",
    "CURTIS": r"\bCURTIS\b",
    "CHILWEE/CHAOWEI(超威)": r"\b(?:CHILWEE|CHAOWEI)\b",
    "SUPERWAY": r"\bSUPERWAY\b",
    "KUBOTA(久保田)": r"\bKUBOTA\b",
    "MITSUBISHI(三菱)": r"\bMITSUBISHI\b",
    "TOYOTA(丰田)": r"\bTOYOTA\b",
    "TCM": r"\bTCM\b",
    "LIUGONG(柳工)": r"\bLIUGONG\b",
    "LONKING(龙工)": r"\bLONKING\b",
    "KOMATSU(小松)": r"\bKOMATSU\b",
    "NICHIYU/NICHIRYU(日野)": r"\bNICHI[RY]YU\b",
    "HYSTER(海斯特)": r"\bHYSTER\b",
    "HANCHI/HANZHI(汉驰)": r"\bHAN(?:CHI|ZHI)\b",
    "NISSAN": r"\bNISSAN\b",
    "BYD(比亚迪)": r"\bBYD\b",
    "SHIMADZU(岛津)": r"\bSHIMADZU\b",
    "XGMA(徐工)": r"\bXGMA\b",
    "ZEBRA(斑马)": r"\bZEBRA\b",
    "BENTLY NEVADA(本特利)": r"\bBENTLY\s+NEVADA\b",
}
COMPAT_QUALIFIER = re.compile(
    r"\b(?:fits?|fit\s+for|suitable\s+for|compatible\s+with|for)\b", re.I)

# ── 极限词与虚假认证（阿里违规高发） ───────────────────────────────────────────
BANNED_WORDS = {
    "极限词": r"\b(?:low\s+price|best\s+price|cheapest|lowest\s+price|best\s+selling|top\s+rated|no\.?\s*1|100%\s+(?:safe|quality)|amazing|perfect\s+quality)\b",
    "虚假认证": r"\b(?:CE\s+(?:Certified|Approved|Factory\s+Direct|ISO\s+Certified)|ISO\s+Certified|EC\s+Certificate\s+Approved)\b",
    "质保承诺": r"\b\d+\s*year\s+warranty\b|\bwarranty\b",
    "风险促销词": r"\b(?:hot\s+sale|best\s+quality|high\s+quality|wholesale|new)\b",
}
# ── 拼写与语言问题 ─────────────────────────────────────────────────────────────
TYPOS = {
    "Litium": r"\bLitium\b",
    "muletto/transpallet(意大利语堆砌)": r"\b(?:muletto|transpallet)\b",
    "Capatity/Pallete": r"\b(?:Capatity|Pallete)\b",
    "美式单位缺inch": r"\b\d+(?:\.\d+)?\s+[WDLH]\b(?![a-z])",
}

# ── 与主营无关品类（按主品类判定，非零星提及） ───────────────────────────────────
OFF_LINES = {
    "割草机/ATV 轮胎": r"\b(?:lawn\s*mower|turf|ATV|zero[\s-]turn|riding\s*mower)\b",
    "条码打印机/办公设备": r"\b(?:barcode\s+printer|thermal\s+transfer|resin\s+ribbon|RFID\s+desktop)\b",
    "振动传感器/仪表": r"\b(?:vibration\s+sensor|accelerometer|Bently\s+Nevada)\b",
    "发动机/农机配件": r"\b(?:Kubota\s+(?:Starter|V\d)|tractor\s+engine|V\d\s+engine)\b",
    "石材加工设备": r"\b(?:marble|granite|stone\s+slab)\b",
}

# ── 品类归类（生成产品目录用，按优先级从上到下） ───────────────────────────────
CATEGORIES = [
    ("仓储货架系统", r"\b(?:rack|shelving|racking|shelf|angle\s+iron|shelves)\b"),
    ("剪叉式升降台/液压升降车", r"\bscissor\b|\blift\s+table\b|\blift\s+trolley\b|\btranspallet\b"),
    ("导轨货梯/垂直升降", r"\b(?:freight\s+elevator|cargo\s+lift|guide\s+rail\s+(?:lift|elevator))\b"),
    ("高空作业平台", r"\baerial\s+work\s+platform\b|\bman\s+lift\b"),
    ("手动搬运车/手动堆高车", r"\b(?:pallet\s+truck|pallet\s+jack|hand\s+pallet|manual\s+stacker)\b"),
    ("电动搬运车/堆高车", r"\b(?:electric\s+(?:pallet|stacker)|walkie|stacker|electric\s+truck)\b"),
    ("平衡重式叉车", r"\b(?:counterbalance|rider|stand[\s-]on|reach\s+truck|reach\s+forklift)\b"),
    ("电动牵引车", r"\b(?:tow\s+tractor|tugger|towing\s+truck)\b"),
    ("起重吊装/玻璃吸盘/油桶", r"\b(?:crane|hoist|hook|vacuum|lifter|drum)\b"),
    ("平台车/手推车/搬运车", r"\b(?:dolly|trolley|hand\s+truck|platform\s+cart)\b"),
    ("配件-电池与充电", r"\b(?:battery|charger)\b"),
    ("配件-电机与控制器", r"\b(?:motor|controller|contactor|sensor|encoder|ignition\s+switch)\b"),
    ("配件-液压件", r"\b(?:gear\s+pump|hydraulic|valve|cylinder|orbitrol)\b"),
    ("配件-机械传动", r"\b(?:bearing|joint\s+bearing|gearbox|sprocket|plain\s+bearing)\b"),
    ("配件-车体结构件", r"\b(?:fork|wheel|brake|steering|handle|tire|tyre|rim)\b"),
    ("配件-电气与照明", r"\b(?:switch|light|beacon|cable|harness)\b"),
]


def load_titles(path):
    """读取清单，跳过表头与空行，返回 (原始标题列表, 表头)。"""
    raw = open(path, "rb").read().decode("utf-8", errors="replace")
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    if not lines:
        sys.exit("[FAIL] 清单为空：%s" % path)
    header = lines[0]
    return lines[1:], header


def normalize(title):
    """归一化用于查重：去标点、压缩空格、统一大小写与常见等价写法。"""
    t = title.lower()
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def audit(titles):
    findings, brands_hit, cats = [], Counter(), Counter()
    compat_count = defaultdict(int)
    dup_map = defaultdict(list)
    clean_by_cat = defaultdict(list)

    for idx, t in enumerate(titles, 1):
        issues = {}
        # 商标词
        hit_brands = [b for b, pat in BRANDS.items() if re.search(pat, t, re.I)]
        if hit_brands:
            issues["商标词"] = hit_brands
            for b in hit_brands:
                brands_hit[b] += 1
                if COMPAT_QUALIFIER.search(t):
                    compat_count[b] += 1
        # 极限词 / 虚假认证 / 质保 / 风险促销词
        for label, pat in BANNED_WORDS.items():
            m = re.findall(pat, t, re.I)
            if m:
                issues[label] = sorted(set(x if isinstance(x, str) else x[0] for x in m))
        # 拼写与语言
        typo_hits = [k for k, pat in TYPOS.items() if re.search(pat, t, re.I)]
        if typo_hits:
            issues["拼写与语言"] = typo_hits
        # 无关品类
        off = [k for k, pat in OFF_LINES.items() if re.search(pat, t, re.I)]
        if off:
            issues["无关品类"] = off
        # 品类
        cat = next((c for c, pat in CATEGORIES if re.search(pat, t, re.I)), "待人工归类")
        cats[cat] += 1
        dup_map[normalize(t)].append(idx)

        blocking = any(k in issues for k in ("商标词", "极限词", "虚假认证", "无关品类"))
        if not blocking:
            clean_by_cat[cat].append({"row": idx, "title": t})
        findings.append({"row": idx, "title": t, "category": cat,
                         "blocking": blocking, "issues": issues})

    dups = {k: v for k, v in dup_map.items() if len(v) > 1}
    return findings, brands_hit, compat_count, cats, dups, clean_by_cat


def write_reports(out, header, findings, brands_hit, compat_count, cats, dups, clean_by_cat):
    base = os.path.splitext(out)[0]
    payload = {"_meta": {"source": out + ".source", "header_line": header,
                         "total_titles": len(findings),
                         "blocking_titles": sum(1 for f in findings if f["blocking"]),
                         "clean_titles": sum(len(v) for v in clean_by_cat.values())},
               "brand_hits": dict(brands_hit),
               "brand_compat_qualified": dict(compat_count),
               "category_distribution": dict(cats.most_common()),
               "duplicate_groups": {k: v for k, v in list(dups.items())[:50]},
               "duplicate_group_count": len(dups),
               "findings": findings}
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)

    lines = ["# 在架商品标题合规审计报告", "",
             "- 源清单：%s" % out + ".source",
             "- 表头行：%s" % header,
             "- 标题总数：**%d**" % len(findings),
             "- 存在阻断项的标题：**%d**" % sum(1 for f in findings if f["blocking"]),
             "- 无阻断项标题：**%d**" % sum(len(v) for v in clean_by_cat.values()),
             "- 重复标题组：**%d**" % len(dups), "",
             "## 一、竞品商标词命中（按品牌）", "",
             "| 品牌商标 | 命中条数 | 其中带兼容性表述 |", "| :--- | ---: | ---: |"]
    for b, c in brands_hit.most_common():
        lines.append("| %s | %d | %d |" % (b, c, compat_count.get(b, 0)))
    lines += ["", "## 二、品类分布（生成产品目录用）", "", "| 品类 | 条数 |", "| :--- | ---: |"]
    for c, n in cats.most_common():
        lines.append("| %s | %d |" % (c, n))
    lines += ["", "## 三、重复标题组（前 30 组）", ""]
    for i, (k, rows) in enumerate(list(dups.items())[:30], 1):
        lines.append("%d. 第 %s 行内容重复（归一化后完全一致）" % (i, "、".join(map(str, rows))))
    lines += ["", "## 四、各类问题命中统计", "", "| 问题类型 | 命中条数 |", "| :--- | ---: |"]
    for label in list(BANNED_WORDS) + ["拼写与语言", "无关品类", "商标词"]:
        n = sum(1 for f in findings if label in f["issues"])
        lines.append("| %s | %d |" % (label, n))
    lines += ["", "## 五、无阻断项标题按品类抽样（可作为产品目录语料）", ""]
    for cat, items in clean_by_cat.items():
        lines.append("### %s（%d 条）" % (cat, len(items)))
        for it in items[:6]:
            lines.append("- %s" % it["title"])
        lines.append("")
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return base


def main():
    a = sys.argv[1:]
    get = lambda k, d: a[a.index(k) + 1] if k in a else d  # noqa: E731
    default_src = "09_阿里后台AI知识库/03_数据与核对/kb_product_titles_raw_20261015.md" if os.path.exists("09_阿里后台AI知识库/03_数据与核对/kb_product_titles_raw_20261015.md") else "implementation/kb_product_titles_raw_20261015.md"
    default_out = "09_阿里后台AI知识库/kb_titles_audit_20261015" if os.path.exists("09_阿里后台AI知识库") else "implementation/kb_titles_audit_20261015"
    src = get("--src", default_src)
    out = get("--out", default_out)

    titles, header = load_titles(src)
    findings, brands_hit, compat_count, cats, dups, clean_by_cat = audit(titles)
    base = write_reports(out, header, findings, brands_hit, compat_count, cats, dups, clean_by_cat)

    print("[OK] 标题总数 %d｜阻断项 %d｜重复组 %d"
          % (len(findings), sum(1 for f in findings if f["blocking"]), len(dups)))
    print("[OK] 商标词品牌数 %d｜问题类型命中 %d"
          % (len(brands_hit),
             sum(1 for f in findings if any(k in f["issues"] for k in
                 ("商标词", "极限词", "虚假认证", "质保承诺", "无关品类")))))
    print("[OK] 报告：%s.md / %s.json" % (base, base))


if __name__ == "__main__":
    main()