# -*- coding: utf-8 -*-
"""Google AI Studio 导出 JSON 去噪抽取工具。

把 AI Studio 导出的对话 JSON（无扩展名的大文件）抽成纯文本 Markdown，
供后续蒸馏 / 交接胶囊使用。

用法
----
    python -X utf8 tools/aistudio_extract.py <文件或目录> [选项]

选项
----
    -o, --out DIR        输出目录（默认：<输入目录>/_extracted）
    --keep-thought       保留思维链（默认跳过 isThought=True）
    --summary-only       只打印统计，不写文件
    --max-chars N        单个文件正文上限，超出截断（默认不截断）

兼容结构
--------
    A. {"chunkedPrompt": {"chunks": [{"text","role","isThought","parts"}]}}   # AI Studio 网页导出
    B. {"contents": [{"role","parts":[{"text"}|{"inlineData"}]}]}            # Gemini API / REST 格式

行为
----
    - 跳过 isThought=True 的思维链片段
    - 内嵌 base64 媒体只留 [图片 mime 大小] 占位标记，不落盘
    - parts[] 是流式碎片，与 text 字段取较长者还原（AI Studio 的 text 即 parts 拼接结果）
    - 输出 UTF-8 Markdown，文件名 = 原文件名 + .md（补扩展名）
"""

import argparse
import json
import os
import re
import sys

MEDIA_KEYS = ("inlineData", "inline_data", "driveImage", "driveDocument", "fileData", "file_data")
UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def human(n):
    n = float(n)
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f}{u}" if u == "B" else f"{n:.1f}{u}"
        n /= 1024
    return f"{n:.1f}TB"


def safe_name(name):
    return UNSAFE.sub("_", name).strip().rstrip(".")


def find_chunks(d):
    """返回 (chunks, style)；找不到返回 (None, None)。"""
    if isinstance(d, dict):
        cp = d.get("chunkedPrompt")
        if isinstance(cp, dict) and isinstance(cp.get("chunks"), list):
            return cp["chunks"], "aistudio"
        if isinstance(d.get("chunks"), list):
            return d["chunks"], "chunks"
        if isinstance(d.get("contents"), list):
            return d["contents"], "api"
        for v in d.values():
            if isinstance(v, (dict, list)):
                c, s = find_chunks(v)
                if c:
                    return c, s
    elif isinstance(d, list):
        if d and isinstance(d[0], dict) and ("parts" in d[0] or "role" in d[0]):
            return d, "list"
    return None, None


def media_marker(obj):
    """从 inlineData / driveImage 之类对象里提取可读标记。"""
    if not isinstance(obj, dict):
        return "[媒体]"
    mime = obj.get("mimeType") or obj.get("mime_type") or obj.get("mime_type_") or ""
    if not mime and "driveImage" in obj:
        return "[图片 driveImage]"
    size = 0
    for k in ("data", "fileUri", "file_uri"):
        v = obj.get(k)
        if isinstance(v, str):
            size = max(size, len(v))
    tag = "图片" if mime.startswith("image/") else ("音频" if mime.startswith("audio/") else "媒体")
    return f"[{tag} {mime or '?'} {human(size)}]" if size else f"[{tag} {mime or '?'}]"


def extract_chunk(c):
    """把一条 chunk 还原为 (text, media_list, thought)。"""
    media, texts, thought = [], [], False
    if not isinstance(c, dict):
        return str(c), media, thought

    thought = bool(c.get("isThought") or c.get("is_thought"))

    for k in MEDIA_KEYS:
        if k in c:
            media.append(media_marker(c[k]))

    parts = c.get("parts")
    if isinstance(parts, list):
        for pt in parts:
            if isinstance(pt, dict):
                if pt.get("thought"):
                    thought = True
                if isinstance(pt.get("text"), str) and pt["text"]:
                    texts.append(pt["text"])
                    continue
                hit = False
                for k in MEDIA_KEYS:
                    if k in pt:
                        media.append(media_marker(pt[k]))
                        hit = True
                if not hit:
                    rest = {k: (str(v)[:80]) for k, v in pt.items() if k != "thoughtSignature"}
                    if rest:
                        texts.append("[非文本片段 " + json.dumps(rest, ensure_ascii=False)[:160] + "]")
            elif pt:
                texts.append(str(pt))

    joined = "".join(texts)
    direct = c.get("text") if isinstance(c.get("text"), str) else ""
    # AI Studio 的 text 字段即 parts 拼接结果；两者都有时取较长者，避免丢内容
    text = direct if len(direct) >= len(joined) else joined
    if direct and joined and direct.strip() != joined.strip():
        text = direct if len(direct) >= len(joined) else joined
    return text, media, thought


def render(chunks, keep_thought, src_name, meta):
    out = [f"# {src_name} — 去噪全文\n"]
    if meta:
        out.append("> " + " | ".join(meta) + "\n")
    stat = {"user": 0, "model": 0, "thought": 0, "media": 0, "chars": 0, "kept": 0}
    for i, c in enumerate(chunks):
        role = "?"
        if isinstance(c, dict):
            role = (c.get("role") or "?").lower()
        text, media, thought = extract_chunk(c)
        if thought:
            stat["thought"] += 1
        if role.startswith("user"):
            stat["user"] += 1
        elif role.startswith("model") or role.startswith("assistant"):
            stat["model"] += 1
        stat["media"] += len(media)
        if thought and not keep_thought:
            stat["chars"] += len(text)
            out.append(f"\n---\n\n### [{i:04d}] {role.upper()} · 思维链（已跳过 {len(text)} 字）\n")
            continue
        if not text.strip() and not media:
            continue
        stat["kept"] += 1
        stat["chars"] += len(text)
        head = f"\n---\n\n### [{i:04d}] {role.upper()}"
        if thought:
            head += " · 思维链"
        out.append(head + "\n")
        for m in media:
            out.append(f"`{m}`\n")
        out.append("\n" + text.strip() + "\n")
    return "".join(out), stat


def process(path, args, out_dir):
    size = os.path.getsize(path)
    name = os.path.basename(path)
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            d = json.load(fh)
    except Exception as e:
        print(f"[FAIL] {name}: {e}")
        return None

    chunks, style = find_chunks(d)
    if not chunks:
        print(f"[FAIL] {name}: 未找到 chunks/contents")
        return None

    meta = [f"来源 {name}", f"体积 {human(size)}", f"结构 {style}", f"条目 {len(chunks)}"]
    if isinstance(d, dict) and isinstance(d.get("runSettings"), dict):
        rs = d["runSettings"]
        meta.append(f"模型 {rs.get('model', '?')}")
    body, stat = render(chunks, args.keep_thought, name, meta)

    print(f"[OK] {name}  {human(size)}  chunks={len(chunks)}  "
          f"user={stat['user']} model={stat['model']} thought={stat['thought']} "
          f"media={stat['media']} 正文={stat['chars']:,}字")

    if args.summary_only:
        return stat

    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, safe_name(name) + ".md")
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(body)
    print(f"     -> {dst}  ({human(os.path.getsize(dst))})")
    return stat


def main():
    ap = argparse.ArgumentParser(description="Google AI Studio 导出 JSON 去噪抽取")
    ap.add_argument("path", help="文件或目录")
    ap.add_argument("-o", "--out", default=None, help="输出目录")
    ap.add_argument("--keep-thought", action="store_true", help="保留思维链")
    ap.add_argument("--summary-only", action="store_true", help="只统计不写文件")
    args = ap.parse_args()

    p = os.path.abspath(args.path)
    if os.path.isfile(p):
        files = [p]
        base = os.path.dirname(p)
    else:
        base = p
        files = [os.path.join(p, f) for f in sorted(os.listdir(p))
                 if os.path.isfile(os.path.join(p, f))]
    if not files:
        print("没有可处理的文件")
        return

    out_dir = args.out or os.path.join(base, "_extracted")
    print(f"输入 {len(files)} 个文件 -> 输出目录 {out_dir}\n")
    tot = {"chars": 0, "kept": 0}
    for f in files:
        s = process(f, args, out_dir)
        if s:
            tot["chars"] += s["chars"]
            tot["kept"] += s["kept"]
    print(f"\n合计：{len(files)} 个文件，有效正文 {tot['chars']:,} 字")


if __name__ == "__main__":
    main()
