#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""文件引用存在性体检工具（可复用）。

与 tools/refs_scan.py 互补，两者合起来才构成完整的引用体检：

- refs_scan.py  反向检测：改名后，谁还在引用「旧文件名」（需要 --map 改名映射 CSV）
- struct_audit.py 正向检测：文本里引用的素材文件，当前是否真的存在（不需要映射）

用法：
    python tools/struct_audit.py refs --root . \
        --scan 03_distilled --scan 06_Prompt --scan 00_Inbox \
        --out 04_审核记录/引用存在性体检_YYYYMMDD.md

    # 只扫描根目录的 md
    python tools/struct_audit.py refs --root . --depth 0 --out out.md

设计要点：
- 索引全工作区已有文件名（一次 walk），再对文本做匹配，O(文件数)；
- 只检测素材类扩展名，避免 js/html 互相引用造成海量噪音；
- 跳过改名日志、对照表与体检报告自身（它们天然含有旧名）；
- 命中 URL（http/file://）的匹配一律忽略；
- 同名文件分布在多目录时给出候选路径，由人定夺，脚本不自作主张。
"""
import argparse
import collections
import os
import re
import sys

TEXT_EXT = (
    ".md", ".txt", ".json", ".csv", ".html", ".htm",
    ".js", ".py", ".yaml", ".yml", ".ps1", ".xml",
)

# 只检测素材类扩展名：这类文件被引用却找不到，才是真的会对不上图/表
ASSET_EXT = (
    "jpg", "jpeg", "png", "webp", "gif", "avif", "bmp", "tif", "tiff",
    "pdf", "xlsx", "xls", "xlsm", "docx", "doc", "mp4", "mov", "svg",
)

SKIP_DIRS = {
    "node_modules", ".git", "_私密_勿入库", ".tmp_imgedit", "__pycache__",
    "AccioWork_MVP", "gemini_skills_upload",
}

# 天然含有旧文件名的文件（改名日志 / 对照表 / 体检报告自身），命中即忽略
SELF_SKIP_MARKERS = (
    "_apply_log", "文件名体检", "引用断链体检", "引用存在性体检",
    "map_images", "rollback", "改名对照表", "map_part", "map2_part",
)

REF_RE = re.compile(
    r"[\w\u4e00-\u9fff\-\(\)！!·]+\.(?:" + "|".join(ASSET_EXT) + r")",
    re.IGNORECASE,
)
URL_RE = re.compile(r"https?://|file:///")


def build_index(root):
    """建立 文件名(小写) -> [相对路径] 索引，并按扩展名建立后缀解析用的分组。"""
    idx = collections.defaultdict(list)
    by_ext = collections.defaultdict(list)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            idx[name.lower()].append(rel)
            ext = os.path.splitext(name)[1].lower().lstrip(".")
            if ext in ASSET_EXT:
                by_ext[ext].append((name.lower(), rel))
    return idx, by_ext


def resolve_short(name, by_ext):
    """业务文档常写简称（如 `截图01.jpg`），真实文件名带前缀。

    返回 (候选相对路径列表, 是否可解析)。找不到任何后缀匹配则视为真断链。
    """
    ext = os.path.splitext(name)[1].lower().lstrip(".")
    if ext not in by_ext:
        return [], False
    key = name.lower()
    hits = [rel for n, rel in by_ext[ext] if n.endswith(key)]
    return hits, bool(hits)


def iter_texts(root, scan_dirs, depth):
    """产出待扫描的文本文件相对路径。"""
    if depth == 0:
        for name in sorted(os.listdir(root)):
            full = os.path.join(root, name)
            if os.path.isfile(full) and name.lower().endswith(TEXT_EXT):
                yield name
        return

    targets = scan_dirs or ["."]
    seen = set()
    for t in targets:
        base = os.path.join(root, t)
        if os.path.isfile(base):
            rel = os.path.relpath(base, root).replace(os.sep, "/")
            if rel not in seen:
                seen.add(rel)
                yield rel
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for name in filenames:
                if not name.lower().endswith(TEXT_EXT):
                    continue
                rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
                if rel in seen:
                    continue
                seen.add(rel)
                yield rel


def is_self_ref(rel):
    tail = os.path.basename(rel)
    return any(m in tail for m in SELF_SKIP_MARKERS)


def scan(root, scan_dirs, depth):
    idx, by_ext = build_index(root)
    missing = []
    short = []
    ambiguous = []
    checked = 0
    for rel in iter_texts(root, scan_dirs, depth):
        if is_self_ref(rel):
            continue
        full = os.path.join(root, rel)
        try:
            with open(full, encoding="utf-8", errors="ignore") as fh:
                lines = fh.read().splitlines()
        except OSError:
            continue
        for lineno, line in enumerate(lines, 1):
            if URL_RE.search(line):
                # 整行含 URL 时，只跳过 URL 之后的匹配，粗略起见整行跳过
                continue
            for m in REF_RE.finditer(line):
                name = m.group(0)
                checked += 1
                key = name.lower()
                if key in idx:
                    if len({os.path.dirname(p) for p in idx[key]}) > 1:
                        ambiguous.append((rel, lineno, name, tuple(idx[key][:3])))
                else:
                    hits, ok = resolve_short(name, by_ext)
                    if ok:
                        short.append((rel, lineno, name, tuple(hits[:3])))
                    else:
                        missing.append((rel, lineno, name, line.strip()[:120]))
    return idx, missing, short, ambiguous, checked


def build_report(missing, short, ambiguous, checked, scan_dirs, depth):
    scope = "根目录单层" if depth == 0 else "、".join(scan_dirs or ["."])
    lines = [
        "# 文件引用存在性体检",
        "",
        "> 由 tools/struct_audit.py 自动生成。",
        "> 检测方式：扫描文本里出现的素材文件名，检查该文件名在当前工作区是否真实存在。",
        "> 与 `tools/refs_scan.py`（改名后谁还在引用旧名）互补。",
        "",
        "- 扫描范围：%s" % scope,
        "- 检查到的引用数：%d" % checked,
        "- **真断链（全工作区找不到任何对应文件）：%d 处**" % len(missing),
        "- 简称引用（写的是简称，能解析到真实文件，但无法唯一定位）：%d 处" % len(short),
        "- 同名分布在多目录（需按上下文确认）：%d 处" % len(ambiguous),
        "",
        "## 一、真断链：引用了但工作区里找不到（必须处理）",
        "",
        "| 引用文件 | 行号 | 引用的名字 | 该行原文（截断） |",
        "|---|---|---|---|",
    ]
    if missing:
        for rel, lineno, name, ctx in sorted(set(missing)):
            lines.append("| `%s` | %d | `%s` | %s |" % (rel, lineno, name, ctx.replace("|", "\\|")))
    else:
        lines.append("| — | — | 无 | — |")
    lines += [
        "",
        "## 二、简称引用（能解析到文件，但名字写得不完整）",
        "",
        "> 这类不是断链，但描述的是同一个痛点：文档里写的名字和文件真实名字对不上，",
        "> 靠人肉猜才能找图。整理时建议统一改成完整文件名。",
        "",
        "| 引用文件 | 行号 | 文档里写的简称 | 实际可能的完整文件 |",
        "|---|---|---|---|",
    ]
    if short:
        for rel, lineno, name, cands in sorted(set(short))[:300]:
            lines.append("| `%s` | %d | `%s` | %s |" % (rel, lineno, name,
                         " / ".join("`%s`" % c for c in cands)))
    else:
        lines.append("| — | — | 无 | — |")
    lines += ["", "## 三、同名分布在多目录（需人工定夺）", "",
              "| 引用文件 | 行号 | 引用的名字 | 候选路径（最多 3 个） |", "|---|---|---|---|"]
    if ambiguous:
        for rel, lineno, name, cands in sorted(set(ambiguous))[:200]:
            lines.append("| `%s` | %d | `%s` | %s |" % (rel, lineno, name,
                         " / ".join("`%s`" % c for c in cands)))
    else:
        lines.append("| — | — | 无 | — |")
    lines += ["", "---", "",
              "说明：改名日志、改名对照表与体检报告本身天然含有旧文件名，已自动跳过。"]
    return lines


def main():
    ap = argparse.ArgumentParser(description="文件引用存在性体检")
    ap.add_argument("cmd", choices=["refs"], help="子命令（当前仅 refs）")
    ap.add_argument("--root", default=".", help="工作区根目录")
    ap.add_argument("--scan", action="append", default=[],
                    help="要扫描的目录或文件，可重复；留空表示整个根目录")
    ap.add_argument("--depth", type=int, default=1,
                    help="0=只扫根目录单层文件；1=递归扫描 --scan 指定范围")
    ap.add_argument("--out", required=True, help="报告输出路径（.md）")
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        sys.exit("[err] 根目录不存在: %s" % root)

    _, missing, short, ambiguous, checked = scan(root, args.scan, args.depth)
    lines = build_report(missing, short, ambiguous, checked, args.scan, args.depth)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("[ok] 检查引用 %d 处，缺失 %d 处 -> %s" % (checked, len(missing), args.out))


if __name__ == "__main__":
    main()
