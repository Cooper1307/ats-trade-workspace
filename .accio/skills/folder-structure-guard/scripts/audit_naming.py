#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""folder-structure-guard · 目录结构与命名体检（只读，不改任何文件）

配套技能：.codebuddy/skills/folder-structure-guard/SKILL.md
规则来源：AGENTS.md §六（命名与目录规范 v1.0）

检查项
  R1 禁字符：空格  ()（） []【】 ：: 、，, ；; / # % & + emoji __
  R2 顶层目录缺日期 token（YYYYMMDD 或 YYYY年M月D日）→ 存量记 LEGACY
  R3 临时前缀：_tmp_ / _probe / _test / tmp_
  R4 重复标记：(1) (2) / 副本 / 最终 / 定稿 / final / new / 最新
  R5 无扩展名文件
  R6 文件名主干 > 60 字符
  R7 目录层级 > 6
  R8 单目录直接文件 > 20（AGENTS 硬上限 50，整理目标 20）
  R9 缺 00_索引.md（排除 _files / _历史 / 素材 / 图片 / .git / node_modules）

用法
  python -X utf8 audit_naming.py --root 00_Inbox
  python -X utf8 audit_naming.py --root . --out 04_审核记录/naming_audit.md
  python -X utf8 audit_naming.py --root 00_Inbox --level P1   # 只看 P1
  python -X utf8 audit_naming.py --root 00_Inbox --json

退出码：0 无 P0/P1；1 存在 P0/P1（可直接用于门禁）
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

SKIP_DIR_NAMES = {
    ".git", "node_modules", "__pycache__", ".tmp_imgedit",
    ".codebuddy", ".accio", "AccioWork_MVP",
}
SKIP_DIR_SUFFIX = ("_files",)
IDX_SKIP_HINT = ("_文件", "_素材", "素材", "图片", "快照", "产出", "_历史", "_临时", "node_modules")

BAD_CHARS = set(' （）()【】[]：:、，,；;/#%&+*?<>|"\'')
BAD_SEQ = "__"
TMP_RE = re.compile(r"^(_tmp_|_probe|_test|tmp_|_scratch)", re.I)
DUP_RE = re.compile(r"(\(\d+\)|副本|最终|定稿|\bfinal\b|\bnew\b|最新)", re.I)
DATE_TOKEN = re.compile(r"(19|20)\d{6}")
CN_DATE = re.compile(r"(19|20)\d{2}年\d{1,2}月\d{1,2}日")
EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]"
)


def level_of(rule):
    return {"R1": "P0", "R2": "P1", "R3": "P1", "R4": "P1",
            "R5": "P1", "R6": "P2", "R7": "P2", "R8": "P2", "R9": "P2"}[rule]


def add(issues, rule, path, note):
    issues.append({"rule": rule, "level": level_of(rule),
                   "path": path, "note": note})


def check_name(issues, path, name, is_dir, top=False):
    stem, ext = os.path.splitext(name)
    if any(c in BAD_CHARS for c in name) or EMOJI_RE.search(name) or BAD_SEQ in name:
        hits = [c for c in name if c in BAD_CHARS]
        add(issues, "R1", path, "禁字符：" + " ".join(sorted(set(hits)))[:20])
    if TMP_RE.search(name):
        add(issues, "R3", path, "临时前缀")
    if DUP_RE.search(name):
        add(issues, "R4", path, "重复/版本词")
    if not is_dir:
        if not ext:
            add(issues, "R5", path, "无扩展名")
        if len(stem) > 60:
            add(issues, "R6", path, f"主干 {len(stem)} 字符 > 60")
    if is_dir and top:
        if not (DATE_TOKEN.search(name) or CN_DATE.search(name)):
            add(issues, "R2", path, "顶层目录缺日期 token")


def walk(root, max_level=None, need_date_top=True):
    """need_date_top=False 时（root 自身已带日期，如批次目录），子目录不再要求日期 token。"""
    issues = []
    stats = {"dirs": 0, "files": 0, "dir_no_index": 0}
    root = os.path.abspath(root)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_DIR_NAMES
                       and not d.endswith(SKIP_DIR_SUFFIX)
                       and not d.startswith(".")]
        rel = os.path.relpath(dirpath, root)
        depth = 0 if rel == "." else rel.count(os.sep) + 1
        stats["dirs"] += len(dirnames)
        if max_level is None and depth > 6:
            add(issues, "R7", dirpath, f"层级 {depth} > 6")
        if len(filenames) > 20:
            add(issues, "R8", dirpath, f"直接文件 {len(filenames)} > 20")
        # 索引检查
        base = os.path.basename(dirpath)
        if depth >= 1 and not any(h in base for h in IDX_SKIP_HINT) \
                and "00_索引.md" not in filenames and not filenames == []:
            stats["dir_no_index"] += 1
            if len(filenames) >= 3:
                add(issues, "R9", dirpath, f"{len(filenames)} 件无 00_索引.md")
        for d in dirnames:
            full = os.path.join(dirpath, d)
            check_name(issues, full, d, True, top=(depth == 0 and need_date_top))
        for f in filenames:
            stats["files"] += 1
            check_name(issues, os.path.join(dirpath, f), f, False)
    return issues, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out")
    ap.add_argument("--level", choices=["P0", "P1", "P2"])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root_base = os.path.basename(os.path.abspath(args.root))
    need_date_top = not (DATE_TOKEN.search(root_base) or CN_DATE.search(root_base))
    issues, stats = walk(args.root, need_date_top=need_date_top)
    if args.level:
        issues = [i for i in issues if i["level"] == args.level]

    counts = {}
    for i in issues:
        counts[i["rule"]] = counts.get(i["rule"], 0) + 1
    by_level = {}
    for i in issues:
        by_level[i["level"]] = by_level.get(i["level"], 0) + 1

    if args.json:
        print(json.dumps({"root": os.path.abspath(args.root), "stats": stats,
                          "by_rule": counts, "by_level": by_level,
                          "issues": issues}, ensure_ascii=False, indent=2))
    else:
        lines = [f"根: {os.path.abspath(args.root)}",
                 f"目录 {stats['dirs']} / 文件 {stats['files']} / 无索引目录 {stats['dir_no_index']}",
                 f"命中 {len(issues)} 条  P0={by_level.get('P0',0)} P1={by_level.get('P1',0)} P2={by_level.get('P2',0)}",
                 "按规则：" + "  ".join(f"{k}={v}" for k, v in sorted(counts.items())),
                 ""]
        for i in sorted(issues, key=lambda x: (x["level"], x["rule"])):
            rel = os.path.relpath(i["path"], os.path.abspath(args.root))
            lines.append(f"[{i['level']}][{i['rule']}] {rel} — {i['note']}")
        text = "\n".join(lines)
        print(text)
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(text + "\n")

    return 1 if (by_level.get("P0") or by_level.get("P1")) else 0


if __name__ == "__main__":
    sys.exit(main())
