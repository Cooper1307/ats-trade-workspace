#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
归档包盘点与去重（通用工具）

用途：对「聊天记录导出包 / 项目快照 zip 解压目录」做内容级盘点
  1. 按内容哈希去重（识别 (1)(2)(9) 之类重复副本）
  2. 按归一化文件名聚类（识别同一文件的多个不同内容版本）
  3. 输出 UTF-8 Markdown 报告，便于直接阅读

用法：
    python tools/zip_inventory.py <解压目录> [-o 报告路径] [--diff 工作区根]

示例：
    python tools/zip_inventory.py "00_Inbox/GoogleAIStudio_20261007" -o 00_Inbox/GoogleAIStudio_20261007/_inventory.md

差集模式（--diff）：额外与工作区做内容哈希比对，把归档包独有资产单列出来，
用于判断「这批历史资料里哪些是现役工作区还没有的增量知识」。
    python tools/zip_inventory.py "00_Inbox/GoogleAIStudio_20261007" --diff "."
"""
import argparse
import collections
import hashlib
import os
import re

# 明显与外贸业务无关的内容（网文/小说等），做差集时直接排除
IRRELEVANT_KEYWORDS = ("第", "集_原文", "原文合并版", "团宠", "下山记")


def norm_base(path):
    """归一化文件名：去扩展名前的 (n) 副本标记。"""
    b = os.path.basename(path)
    return re.sub(r"\(\d+\)", "", b)


def scan(root):
    files = []
    for dp, _, fn in os.walk(root):
        for f in fn:
            files.append(os.path.join(dp, f))
    return files


def build(files):
    by_hash = collections.defaultdict(list)
    for p in files:
        with open(p, "rb") as fh:
            by_hash[hashlib.md5(fh.read()).hexdigest()].append(p)

    by_name = collections.defaultdict(list)
    for _, paths in by_hash.items():
        by_name[norm_base(paths[0])].append(paths[0])
    return by_hash, by_name


def render(root, files, by_hash, by_name, diff_root=None):
    lines = []
    w = lines.append
    w(f"# 归档包盘点报告\n")
    w(f"- 根目录：`{root}`")
    w(f"- 文件总数：**{len(files)}**")
    w(f"- 内容去重后：**{len(by_hash)}**")
    w(f"- 归一化文件名后：**{len(by_name)}** 个逻辑文件\n")

    w("\n## 一、同名但内容不同的多版本（需人工定版）\n")
    multi = [(k, v) for k, v in by_name.items() if len(v) > 1]
    if not multi:
        w("_无_\n")
    for k, v in sorted(multi):
        w(f"### {k}  ({len(v)} 个版本)")
        for p in sorted(v, key=os.path.getsize, reverse=True):
            w(f"- `{os.path.basename(p)}`  {os.path.getsize(p)} B  mtime={_mtime(p)}")
        w("")

    w("\n## 二、唯一文件清单（按大小降序）\n")
    w("| 大小(B) | 副本数 | 文件名 |")
    w("|---:|---:|---|")
    rows = sorted(
        ((os.path.getsize(v[0]), len(v), norm_base(v[0])) for v in by_name.values()),
        key=lambda x: -x[0],
    )
    for sz, n, name in rows:
        w(f"| {sz} | {n} | `{name}` |")

    # 差集：与工作区比对
    if diff_root:
        w("\n\n## 三、差集：归档包独有（工作区无同内容文件）\n")
        ws = scan(diff_root)
        ws_hash = {}
        for p in ws:
            try:
                h = hashlib.md5(open(p, "rb").read()).hexdigest()
            except OSError:
                continue
            ws_hash.setdefault(h, p)

        rows2 = sorted(
            (
                (os.path.getsize(v[0]), len(v), norm_base(v[0]), v[0])
                for v in by_name.values()
            ),
            key=lambda x: -x[0],
        )
        w("| 大小(B) | 副本数 | 归档包文件名 |")
        w("|---:|---:|---|")
        n_only = 0
        for sz, n, name, path in rows2:
            h = hashlib.md5(open(path, "rb").read()).hexdigest()
            if h in ws_hash:
                continue
            tag = " _(疑似无关内容)_" if any(k in name for k in IRRELEVANT_KEYWORDS) else ""
            w(f"| {sz} | {n} | `{name}`{tag} |")
            n_only += 1
        w(f"\n_共 {n_only} 项为归档包独有内容_")
    return "\n".join(lines)


def _mtime(p):
    import datetime

    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument(
        "--diff",
        default=None,
        help="工作区根目录；给定则额外输出「归档包独有」差集",
    )
    a = ap.parse_args()

    files = scan(a.root)
    by_hash, by_name = build(files)
    md = render(a.root, files, by_hash, by_name, a.diff)

    out = a.out or os.path.join(a.root, "_inventory.md")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"OK -> {out}  ({len(files)} files, {len(by_hash)} unique)")


if __name__ == "__main__":
    main()