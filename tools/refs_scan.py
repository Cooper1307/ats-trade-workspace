#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量改名后的引用体检工具（可复用）。

输入：一次改名映射 CSV（relpath,newname）
输出：Markdown 报告 —— 哪些文件仍在引用旧文件名，按必须/建议/可不更新三档分组。

用法：
    python tools/refs_scan.py --map <map_csv> [--root <素材根目录>] [--out <报告.md>]

设计要点：
- 只看「文件名」是否出现在文本内容里，够用且不误伤；
- 同名文件分布在多个目录时会标「多候选」，由人按上下文定夺，脚本不自作主张；
- 三档分组用 USE_RULES 表驱动，新增规则只改表。
"""
import argparse
import collections
import csv
import os
import sys

TEXT_EXT = (
    ".md", ".txt", ".json", ".csv", ".html", ".htm",
    ".js", ".py", ".yaml", ".yml", ".ps1", ".xml",
)

SKIP_DIRS = {
    "node_modules", ".git", "Acciowork installation", ".tmp_imgedit",
    "_私密_勿入库", ".git",
}

# 按相对路径前缀判定档位（顺序敏感，长前缀在前）
PREFIX_RULES = [
    # 必须更新：蒸馏真源、主数据、上架核验表，以及素材内的说明 / 档案 / AI 规格书
    ("03_distilled/", "A"),
    ("00_Inbox/", "A"),
    ("01_原始素材/产品发布素材/", "A"),
    ("01_原始素材/", "A"),
    # 建议更新：Obsidian 工作区、变更日志
    (".obsidian/", "B"),
    (".codebuddy/CHANGELOG.md", "B"),
    # 可不更新：历史日志与临时产物
    (".codebuddy/memory/", "C"),
    (".tmp_imgedit/", "C"),
    ("_私密_勿入库/", "C"),
]
DEFAULT_BUCKET = "B"

TITLES = {
    "A": "必须更新（蒸馏真源 / 主数据 / 上架核验表 / 素材说明与 AI 规格书）",
    "B": "建议更新（Obsidian 工作区 / 变更日志 / 其余业务文件）",
    "C": "可不更新（历史日志与临时产物，保留旧名便于追溯）",
}
ORDER = ("A", "B", "C")


def load_map(path):
    byname = collections.defaultdict(list)
    with open(path, encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            old = os.path.basename(row["relpath"])
            byname[old].append((row["relpath"], row["newname"]))
    return byname


def bucket_of(relmap):
    tail = os.path.basename(relmap)
    if tail in ("map_images.csv", "rollback.csv", "引用更新清单.md"):
        return None  # 对照表自身，跳过
    for prefix, b in PREFIX_RULES:
        if relmap.startswith(prefix):
            return b
    return DEFAULT_BUCKET


def scan(root, byname, map_rel, aic_report_dir):
    res = collections.defaultdict(lambda: collections.defaultdict(list))
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames
            if d not in SKIP_DIRS and not (d.endswith("_files") or d.endswith(".files"))
        ]
        parts = {p for p in dirpath.replace(root, "").strip(os.sep).split(os.sep)}
        if parts & SKIP_DIRS:
            continue
        for name in filenames:
            if not name.lower().endswith(TEXT_EXT):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if rel.startswith(aic_report_dir):
                continue
            try:
                text = open(full, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for old, rows in byname.items():
                if old in text:
                    res[full][old] = rows
    return res


def build_report(res, root):
    buckets = collections.defaultdict(list)
    for full, pairs in res.items():
        relkey = os.path.relpath(full, root).replace(os.sep, "/")
        b = bucket_of(relkey)
        if not b:
            continue
        rel = relkey if relkey.startswith(".") else "./" + relkey
        buckets[b].append((rel, pairs))

    lines = [
        "# 图片改名后的引用更新清单",
        "",
        "> 由 tools/refs_scan.py 自动生成。A 类必须更新（否则查证会对不上图），"
        "B 类建议更新，C 类是历史记录或临时产物，保持原样有助于追溯。",
        "",
    ]
    total = 0
    for b in ORDER:
        items = sorted(buckets.get(b, []))
        if not items:
            continue
        lines += ["## " + TITLES[b], "", "| 引用文件 | 旧文件名 | 新文件名 | 备注 |", "|---|---|---|---|"]
        for rel, pairs in items:
            for old, rows in sorted(pairs.items()):
                news = sorted({r[1] for r in rows})
                total += 1
                if len(news) == 1:
                    lines.append("| `%s` | `%s` | `%s` | |" % (rel, old, news[0]))
                else:
                    lines.append(
                        "| `%s` | `%s` | 多候选：%s | 同名分布在多目录，需按上下文确认 |"
                        % (rel, old, " / ".join("`%s`" % n for n in news))
                    )
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("共 %d 处引用需处理；其中多候选需人工定夺。" % total)
    return lines, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", required=True, help="改名映射 CSV，含 relpath / newname 两列")
    ap.add_argument("--root", default=".", help="扫描根目录，默认当前目录")
    ap.add_argument("--out", required=True, help="报告输出路径（.md）")
    args = ap.parse_args()

    if not os.path.exists(args.map):
        sys.exit("[err] 映射文件不存在: %s" % args.map)
    byname = load_map(args.map)
    report_dir = os.path.dirname(os.path.relpath(args.map, args.root)).replace(os.sep, "/")
    res = scan(args.root, byname, args.map, report_dir)
    lines, total = build_report(res, args.root)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("[ok] 引用命中 %d 处 -> %s" % (total, args.out))


if __name__ == "__main__":
    main()
