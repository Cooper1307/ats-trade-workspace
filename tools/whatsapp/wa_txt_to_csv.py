#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wa_txt_to_csv.py —— 把 WhatsApp 官方「导出聊天」生成的 _chat.txt 批量解析成结构化 CSV。

背景：
    WhatsApp 官方导出是逐会话的纯文本（.txt），且：
      - 没有表头，行格式随手机系统/语言变化（Android 用 " - "，iOS 用 "[ ]"）
      - 消息跨行时，续行不带时间戳，会断成独立行
      - 媒体只留 "<Media omitted>" 或文件名，实体在另附的 zip 里
      - 每条消息行首常带方向控制符 U+200E，不剥掉会污染 sender 字段
    本脚本把这些脏活一次做完，输出可直接进 Excel / CRM 的 CSV。

用法：
    python wa_txt_to_csv.py <输入目录或 txt 文件> [-o 输出目录] [--split] [--date-order auto|dmy|mdy]

输入：
    1) 单个 .txt（即导出的 _chat.txt）
    2) 一个目录 —— 递归找出所有 *.txt，每个 txt 视为一个会话

输出（默认写到输入目录旁的 wa_export_csv/）：
    whatsapp_all_messages.csv   全部会话汇总，一条消息一行
    whatsapp_summary.csv        每会话统计（消息数 / 时间跨度 / 参与者 / 媒体数）
    --split 时额外输出 <会话名>.csv 分会话明细

列定义（all_messages / split）：
    chat, datetime, date, time, sender, is_system, text, has_media, media_type,
    media_ref, is_deleted, line_count, char_len

纯标准库实现，无第三方依赖。
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

LRM = "\u200e"  # WhatsApp 导出常见行首方向控制符
ZWSP = "\u200b"

TS_BRACKET = re.compile(
    r"^\[(?P<d>\d{1,4}[/.\-]\d{1,2}[/.\-]\d{1,4}),?\s+"
    r"(?P<t>\d{1,2}:\d{2}(?::\d{2})?(?:\s*[APap]\.?[Mm]\.?)?)\]\s*(?P<body>.*)$"
)
TS_DASH = re.compile(
    r"^(?P<d>\d{1,4}[/.\-]\d{1,2}[/.\-]\d{1,4}),?\s+"
    r"(?P<t>\d{1,2}:\d{2}(?::\d{2})?(?:\s*[APap]\.?[Mm]\.?)?)\s*-\s*(?P<body>.*)$"
)
SENDER = re.compile(r"^(?P<sender>.+?):\s(?P<text>.*)$", re.S)

MEDIA_RULES = [
    (r"<\s*media omitted\s*>", "media"),
    (r"<\s*媒体文件省略\s*>", "media"),
    (r"\bimage omitted\b", "image"),
    (r"\bvideo omitted\b", "video"),
    (r"\baudio omitted\b", "audio"),
    (r"\bdocument omitted\b", "document"),
    (r"\bsticker omitted\b", "sticker"),
    (r"\bGIF omitted\b", "gif"),
    (r"\bContact card omitted\b", "contact"),
    (r"\bLocation omitted\b", "location"),
    (r"\(file attached\)", "file"),
]
DELETED_RULES = [
    r"This message was deleted",
    r"You deleted this message",
    r"此消息已删除",
]
MEDIA_FILE = re.compile(
    r"([\w\-\u4e00-\u9fff]+\.(?:jpg|jpeg|png|webp|gif|mp4|3gp|mov|opus|ogg|mp3|m4a|aac|pdf|docx?|xlsx?|pptx?|zip|rar|dwg|dxf|step|stp))",
    re.I,
)

FIELDS = [
    "chat", "datetime", "date", "time", "sender", "is_system", "text",
    "has_media", "media_type", "media_ref", "is_deleted", "line_count", "char_len",
]


def clean(line: str) -> str:
    return line.replace(LRM, "").replace(ZWSP, "").strip("\r\n")


def resolve_date_order(parts: list[str], order: str) -> str:
    if len(parts[0]) == 4:
        return "ymd"
    if order in ("dmy", "mdy"):
        return order
    if int(parts[0]) > 12:
        return "dmy"
    if int(parts[1]) > 12:
        return "mdy"
    return "dmy"


def parse_datetime(dstr: str, tstr: str, order: str):
    parts = re.split(r"[/.\-]", dstr)
    if len(parts) != 3:
        return None
    if len(parts[0]) == 4:
        y, mo, da = parts[0], parts[1], parts[2]
    else:
        raw_y = parts[2]
        y = ("20" + raw_y) if len(raw_y) == 2 else raw_y
        if resolve_date_order(parts, order) == "dmy":
            da, mo = parts[0], parts[1]
        else:
            mo, da = parts[0], parts[1]

    t = tstr.strip().replace(".", "").upper()
    t = re.sub(r"\s+", " ", t)
    for fmt in ("%H:%M:%S", "%H:%M", "%I:%M:%S %p", "%I:%M %p"):
        try:
            tt = datetime.strptime(t, fmt)
            break
        except ValueError:
            continue
    else:
        return None
    try:
        return datetime(int(y), int(mo), int(da), tt.hour, tt.minute, tt.second)
    except ValueError:
        return None


def detect_media(text: str) -> tuple[bool, str, str]:
    for pat, kind in MEDIA_RULES:
        if re.search(pat, text, re.I):
            m = MEDIA_FILE.search(text)
            return True, kind, (m.group(1) if m else "")
    m = MEDIA_FILE.search(text)
    if m:
        return True, "file", m.group(1)
    return False, "", ""


def detect_deleted(text: str) -> bool:
    return any(re.search(p, text, re.I) for p in DELETED_RULES)


def read_text(path: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def chat_name_of(path: Path) -> str:
    if path.stem.lower() in ("_chat", "chat", "whatsapp chat"):
        name = path.parent.name
    else:
        name = path.stem
    return re.sub(r"^WhatsApp Chat with\s*", "", name).strip() or path.parent.name


def infer_date_order(lines: list[str]) -> tuple[str, bool]:
    """按整份文件推断日/月顺序，避免同一文件内混用两种解释。

    返回 (order, ambiguous)。ambiguous=True 表示整份文件的日期都落在
    01~12 区间，无法从数值上判定，此时按默认 dmy 处理，调用方应提示用户核对。
    """
    dmy_ev = mdy_ev = False
    for line in lines:
        s = clean(line)
        m = TS_BRACKET.match(s) or TS_DASH.match(s)
        if not m:
            continue
        parts = re.split(r"[/.\-]", m.group("d"))
        if len(parts) != 3 or len(parts[0]) == 4:
            continue
        try:
            a, b = int(parts[0]), int(parts[1])
        except ValueError:
            continue
        if a > 12:
            dmy_ev = True
        if b > 12:
            mdy_ev = True

    if dmy_ev and not mdy_ev:
        return "dmy", False
    if mdy_ev and not dmy_ev:
        return "mdy", False
    return "dmy", True


def parse_file(path: Path, date_order: str) -> tuple[list[dict], str, bool]:
    chat = chat_name_of(path)
    raw = read_text(path).splitlines()

    if date_order == "auto":
        order, ambiguous = infer_date_order(raw)
    else:
        order, ambiguous = date_order, False

    rows: list[dict] = []
    cur = None

    def flush():
        if cur is not None:
            text = cur["text"]
            has_media, mtype, mref = detect_media(text)
            cur["has_media"] = "Y" if has_media else "N"
            cur["media_type"] = mtype
            cur["media_ref"] = mref
            cur["is_deleted"] = "Y" if detect_deleted(text) else "N"
            cur["line_count"] = len(text.splitlines()) if text else 0
            cur["char_len"] = len(text)
            rows.append(cur)

    for line in raw:
        s = clean(line)
        if not s:
            continue

        m = TS_BRACKET.match(s) or TS_DASH.match(s)
        if m:
            dt = parse_datetime(m.group("d"), m.group("t"), order)
            body = m.group("body").strip()
            sm = SENDER.match(body)
            if sm:
                sender = sm.group("sender").strip()
                text = sm.group("text")
                is_system = "N"
            else:
                sender = ""
                text = body
                is_system = "Y"
            flush()
            cur = {
                "chat": chat,
                "datetime": dt.isoformat(sep=" ") if dt else "",
                "date": dt.strftime("%Y-%m-%d") if dt else "",
                "time": dt.strftime("%H:%M:%S") if dt else "",
                "sender": sender,
                "is_system": is_system,
                "text": text,
            }
        else:
            if cur is None:
                cur = {
                    "chat": chat, "datetime": "", "date": "", "time": "",
                    "sender": "", "is_system": "Y", "text": s,
                }
            else:
                cur["text"] = (cur["text"] + "\n" + s) if cur["text"] else s

    flush()
    return rows, order, ambiguous


def collect_inputs(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    files = sorted(
        p for p in target.rglob("*")
        if p.suffix.lower() == ".txt" and p.is_file() and not p.name.startswith(".")
    )
    return files


def build_summary(rows: list[dict]) -> list[dict]:
    by_chat: dict[str, list[dict]] = {}
    for r in rows:
        by_chat.setdefault(r["chat"], []).append(r)

    out = []
    for chat, items in sorted(by_chat.items()):
        dts = [i["datetime"] for i in items if i["datetime"]]
        senders = Counter(i["sender"] for i in items if i["sender"] and i["is_system"] == "N")
        out.append({
            "chat": chat,
            "messages": len(items),
            "human_messages": sum(1 for i in items if i["is_system"] == "N"),
            "system_messages": sum(1 for i in items if i["is_system"] == "Y"),
            "participants": len(senders),
            "top_senders": "; ".join(f"{s}({c})" for s, c in senders.most_common(3)),
            "with_media": sum(1 for i in items if i["has_media"] == "Y"),
            "deleted": sum(1 for i in items if i["is_deleted"] == "Y"),
            "first_time": min(dts) if dts else "",
            "last_time": max(dts) if dts else "",
        })
    return out


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def safe_name(name: str) -> str:
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip() or "unnamed"


def main() -> int:
    ap = argparse.ArgumentParser(description="WhatsApp 导出 txt → 结构化 CSV")
    ap.add_argument("input", help="输入目录或 _chat.txt 文件")
    ap.add_argument("-o", "--out", default="", help="输出目录（默认 <输入>/wa_export_csv）")
    ap.add_argument("--split", action="store_true", help="额外输出分会话 CSV")
    ap.add_argument("--date-order", default="auto", choices=["auto", "dmy", "mdy"],
                    help="日期顺序；auto 时按数值推断，默认 dmy")
    args = ap.parse_args()

    target = Path(args.input).expanduser().resolve()
    if not target.exists():
        print(f"[错误] 路径不存在：{target}", file=sys.stderr)
        return 2

    files = collect_inputs(target)
    if not files:
        print(f"[错误] 未找到 .txt 文件：{target}", file=sys.stderr)
        return 2

    out_dir = Path(args.out).expanduser().resolve() if args.out else (
        (target if target.is_dir() else target.parent) / "wa_export_csv"
    )

    all_rows: list[dict] = []
    for f in files:
        rows, order, ambiguous = parse_file(f, args.date_order)
        all_rows.extend(rows)
        flag = "  [需核对] 全部日期均在 01-12，已按 %s 解析" % order if ambiguous else ""
        print(f"  解析 {f.parent.name if f.stem.startswith('_chat') else f.name:<40}"
              f" → {len(rows):>6} 条  日期序={order}{flag}")

    all_rows.sort(key=lambda r: (r["chat"], r["datetime"]))

    write_csv(out_dir / "whatsapp_all_messages.csv", all_rows, FIELDS)
    summary = build_summary(all_rows)
    write_csv(out_dir / "whatsapp_summary.csv", summary,
              list(summary[0].keys()) if summary else ["chat"])

    if args.split:
        for chat in sorted({r["chat"] for r in all_rows}):
            sub = [r for r in all_rows if r["chat"] == chat]
            write_csv(out_dir / "by_chat" / f"{safe_name(chat)}.csv", sub, FIELDS)

    print(f"\n会话数 {len(summary)} / 消息总数 {len(all_rows)}")
    print(f"输出目录：{out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
