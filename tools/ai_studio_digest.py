#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Google AI Studio 对话导出（JSON）检索工具。

用途
----
AI Studio 导出的 `.json` 结构固定为::

    {"runSettings": {...},
     "systemInstruction": {"text": ...},
     "chunkedPrompt": {"chunks": [{"text":..., "role":..., "tokenCount":..., "createTime":...}, ...]}}

单份导出常有数十万至上百万字符，直接读会爆上下文。本工具只做三件事：

* ``--list``   列出 chunk 索引（时间 / 角色 / 字符数 / 首行摘要），可按关键词过滤
* ``--show``   按索引输出指定 chunk 的完整原文（可多个）
* ``--grep``   在命中关键词的 chunk 内按行再筛，输出上下文

时间统一转换为北京时间（导出里的 createTime 是 UTC，形如 ``2026-10-19T03:00:23.020Z``）。

用法示例
--------
    python tools/ai_studio_digest.py <导出.json> --list --keyword jerry
    python tools/ai_studio_digest.py <导出.json> --show 12 15 31
    python tools/ai_studio_digest.py <导出.json> --grep 921 --keyword jerry
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone

BJT = timezone(timedelta(hours=8))


def load_chunks(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    chunks = data.get("chunkedPrompt", {}).get("chunks", [])
    for i, ch in enumerate(chunks):
        ch["_idx"] = i
    return chunks


def to_bjt(ts: str | None) -> str:
    if not ts:
        return "-------------------"
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return ts[:19]
    return dt.astimezone(BJT).strftime("%Y-%m-%d %H:%M:%S")


def head(text: str | None, n: int) -> str:
    if not text:
        return ""
    line = " ".join(text.split())
    return line[:n]


def cmd_list(chunks: list[dict], keyword: str | None, max_chars: int) -> None:
    kws = [k.lower() for k in keyword.split(",")] if keyword else []
    shown = 0
    for ch in chunks:
        text = ch.get("text") or ""
        if kws and not any(k in text.lower() for k in kws):
            continue
        shown += 1
        print(
            f"[{ch['_idx']:>3}] {to_bjt(ch.get('createTime'))} "
            f"{ch.get('role','?'):<5} {len(text):>6}c | {head(text, max_chars)}"
        )
    print(f"--- matched {shown} / {len(chunks)} chunks ---", file=sys.stderr)


def cmd_show(chunks: list[dict], idxs: list[int]) -> None:
    by_idx = {c["_idx"]: c for c in chunks}
    for i in idxs:
        ch = by_idx.get(i)
        if ch is None:
            print(f"[{i}] NOT FOUND", file=sys.stderr)
            continue
        print(f"\n===== [{i}] {to_bjt(ch.get('createTime'))} {ch.get('role')} =====")
        print(ch.get("text") or "")


def cmd_grep(chunks: list[dict], pattern: str, keyword: str | None, context: int) -> None:
    kws = [k.lower() for k in keyword.split(",")] if keyword else []
    for ch in chunks:
        text = ch.get("text") or ""
        if kws and not any(k in text.lower() for k in kws):
            continue
        lines = text.splitlines()
        hit = False
        for i, line in enumerate(lines):
            if pattern.lower() in line.lower():
                if not hit:
                    print(f"\n===== [{ch['_idx']}] {to_bjt(ch.get('createTime'))} {ch.get('role')} =====")
                    hit = True
                lo, hi = max(0, i - context), min(len(lines), i + context + 1)
                for j in range(lo, hi):
                    mark = ">>" if j == i else "  "
                    print(f"{mark} {lines[j][:400]}")


def main() -> None:
    ap = argparse.ArgumentParser(description="AI Studio 对话导出检索")
    ap.add_argument("json_path")
    ap.add_argument("--list", action="store_true", help="列 chunk 索引")
    ap.add_argument("--show", nargs="+", type=int, help="输出指定索引的完整原文")
    ap.add_argument("--grep", help="在命中关键词的 chunk 内按行筛")
    ap.add_argument("--keyword", help="逗号分隔的 chunk 级过滤词（不区分大小写）")
    ap.add_argument("--max-chars", type=int, default=110, help="--list 摘要长度")
    ap.add_argument("--context", type=int, default=1, help="--grep 上下文行数")
    args = ap.parse_args()

    chunks = load_chunks(args.json_path)
    if args.show:
        cmd_show(chunks, args.show)
    if args.grep:
        cmd_grep(chunks, args.grep, args.keyword, args.context)
    if args.list or (not args.show and not args.grep):
        cmd_list(chunks, args.keyword, args.max_chars)


if __name__ == "__main__":
    main()
