#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wa_archive.py —— WhatsApp 导出包归档器（去重指纹 / 逐行无损抽取 / 附件清单 / PDF 判型）

wa_txt_to_csv.py 解决的是「txt → CSV 结构化」；本脚本解决它不做的四件事：

  1) 内容指纹：zip 文件流式 MD5 + 内部 txt 的 SHA-256 / 原始行数 / 消息条数 /
     首末条时间 / 末条发送者。判据只认内容哈希与末条时间，**不按文件名和体积判**。
  2) 逐行无损分块：块 = 一条消息（时间戳行 + 其后所有无时间戳的续行）。
     每块保留 raw_ts（原样时间戳串）与 lines（正文原始行，仅剥 LRM/ZWSP）。
  3) 按日期分节渲染 Markdown。时间戳逐字保留，不做时区换算、不改 12/24 时制。
     因为 render 是构造性的（块 → md），所以 verify 能反解析回块做逐行比对。
  4) PDF 首页判型（PI / 报价单 / 图纸 / 表单 / 税号文件）。文件名命中税号类
     关键词的**只登记不抽正文**（客户个人信息红线）。

解析层复用 wa_txt_to_csv 的正则与 clean()，不另造一套。

用法：
  python tools/whatsapp/wa_archive.py inspect     --src <zip|txt> [...]
  python tools/whatsapp/wa_archive.py scan        --src <zip|txt> [...] -o <报告.md>
  python tools/whatsapp/wa_archive.py extract     --src <zip|txt> --title "标题" --out <x.md> [--assert-lines N]
  python tools/whatsapp/wa_archive.py verify      --src <zip|txt> --md <x.md>
  python tools/whatsapp/wa_archive.py attachments --src <zip> [...] -o <清单.md> [--probe-pdf]
  python tools/whatsapp/wa_archive.py all         --root <工作目录> [--date 20261029]

退出码：0 全通过；1 有断言 FAIL（FAIL 会打印差异定位）。
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from wa_txt_to_csv import (  # noqa: E402
    MEDIA_RULES,
    SENDER,
    TS_BRACKET,
    TS_DASH,
    clean,
    parse_datetime,
)

# ---------------------------------------------------------------- 常量

# 附件文件名匹配：原脚本 [\w\-]+ 会把 "K700 drive .pdf" 截成 "drive .pdf"，
# 这里放宽到允许空格与点，但要求首字符非空白、非路径分隔符。
MEDIA_FILE_LOOSE = re.compile(
    r"(?P<name>(?:[^\s:/\\][^:/\n]{0,150}?)\.(?:jpe?g|png|webp|gif|mp4|3gp|mov|"
    r"opus|ogg|mp3|m4a|aac|pdf|docx?|xlsx?|pptx?|zip|rar|dwg|dxf|step|stp|vcf))\b",
    re.I,
)

# 客户个人信息类文件名：只登记，不抽正文
PII_RE = re.compile(r"\bRUT\b|\bNIT\b|C[EÉ]DULA|CEDULA|IDENTIFICACI[OÓ]N|PASAPORTE", re.I)

# 乱码哨兵：命中即说明解码出错
MOJIBAKE_RE = re.compile(r"Ã[\x80-\xbf]|Â[\x80-\xbf]|â€|ï¿½|\ufffd")
# 西语正字符哨兵：必须存在，否则说明被错误转码
ES_CHAR_RE = re.compile(r"[ñáéíóú¿¡ÑÁÉÍÓÚüÜ]")

DECOR_RE = re.compile(r"^\*\*\[(?P<ts>.*?)\] (?P<who>.*):\*\*$")
DATE_H2_RE = re.compile(r"^## (?:\d{4}-\d{2}-\d{2}|未知日期)$")

ATTACH_EXTS = {
    ".jpg", ".jpeg", ".png", ".webp", ".gif", ".mp4", ".3gp", ".mov",
    ".opus", ".ogg", ".mp3", ".m4a", ".aac", ".pdf", ".doc", ".docx",
    ".xls", ".xlsx", ".ppt", ".pptx", ".zip", ".rar", ".dwg", ".dxf",
    ".step", ".stp", ".vcf",
}

OWNER_HINT = re.compile(r"cooper|ats\b|max|谭|shujun", re.I)


def out(s: str = "") -> None:
    print(s)


def fail(msg: str) -> None:
    print(f"  [FAIL] {msg}")


def ok(msg: str) -> None:
    print(f"  [ OK ] {msg}")


# ---------------------------------------------------------------- 数据结构


@dataclass
class Block:
    raw_ts: str                 # 原样时间戳串（含日期与时间，中间的逗号/空格也原样）
    dt: datetime | None
    sender: str
    is_system: bool
    lines: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(self.lines)


@dataclass
class Source:
    path: Path
    kind: str                   # zip | txt
    member: str                 # zip 内成员名；txt 为空
    size: int
    text: str
    file_md5: str               # zip 或 txt 文件本身
    txt_sha256: str             # 聊天文本内容的哈希（跨容器可比）
    raw_lines: int
    msg_count: int
    first_ts: str
    last_ts: str
    last_sender: str
    last_head: str
    zip_entities: int = 0       # zip 内附件实体个数（txt 源为 0）
    blocks: list[Block] = field(default_factory=list)

    @property
    def label(self) -> str:
        return f"{self.path.name}" + (f"::{self.member}" if self.member else "")


# ---------------------------------------------------------------- 读取


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def decode_bytes(b: bytes) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode("utf-8", errors="replace")


def find_chat_member(zf: zipfile.ZipFile) -> zipfile.ZipInfo | None:
    cands = [
        i for i in zf.infolist()
        if not i.is_dir()
        and i.filename.lower().endswith(".txt")
        and "__MACOSX" not in i.filename
        and not Path(i.filename).name.startswith(".")
    ]
    if not cands:
        return None
    return max(cands, key=lambda i: i.file_size)


def load_source(path: Path, date_order: str = "auto") -> Source | None:
    path = path.expanduser().resolve()
    zip_entities = 0
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as zf:
            info = find_chat_member(zf)
            if info is None:
                print(f"  [跳过] {path.name}：zip 内无聊天 txt")
                return None
            raw = zf.read(info)
            member = info.filename
            zip_entities = len(zip_members(zf))
    elif path.suffix.lower() == ".txt":
        raw = path.read_bytes()
        member = ""
    else:
        print(f"  [跳过] {path.name}：不是 zip/txt")
        return None

    text = decode_bytes(raw)
    blocks = parse_blocks(text, date_order)
    human = [b for b in blocks if b.raw_ts and not b.is_system]
    timed = [b for b in blocks if b.dt is not None]

    first_ts = timed[0].raw_ts if timed else ""
    last = timed[-1] if timed else None

    return Source(
        path=path,
        kind=path.suffix.lower().lstrip("."),
        member=member,
        size=path.stat().st_size,
        text=text,
        file_md5=md5_file(path),
        txt_sha256=hashlib.sha256(raw).hexdigest(),
        raw_lines=len(text.splitlines()),
        msg_count=len(blocks),
        first_ts=first_ts,
        last_ts=last.raw_ts if last else "",
        last_sender=last.sender if last else "",
        last_head=(last.text.splitlines()[0][:90] if last and last.lines else ""),
        zip_entities=zip_entities,
        blocks=blocks,
    )


# ---------------------------------------------------------------- 解析


def parse_blocks(txt: str, date_order: str = "auto") -> list[Block]:
    """按「时间戳行 → 其后无时间戳续行」切块。正文只剥 LRM/ZWSP，不改字。"""
    order = date_order
    if order == "auto":
        order = infer_order(txt)

    blocks: list[Block] = []
    cur: Block | None = None

    def push(b: Block) -> None:
        # 只规范化尾部空行（块内中段空行原样保留，消息里的分段不能丢）
        while b.lines and not b.lines[-1].strip():
            b.lines.pop()
        blocks.append(b)

    for raw in txt.splitlines():
        s = clean(raw)
        if not s:
            if cur is not None:
                cur.lines.append("")
            continue

        m = TS_BRACKET.match(s) or TS_DASH.match(s)
        if m:
            if cur is not None:
                push(cur)
            raw_ts = s[m.start("d"):m.end("t")]
            dt = parse_datetime(m.group("d"), m.group("t"), order)
            body = m.group("body").strip()
            sm = SENDER.match(body)
            if sm:
                sender = sm.group("sender").strip()
                text = sm.group("text")
                is_system = False
            else:
                sender = ""
                text = body
                is_system = True
            cur = Block(raw_ts=raw_ts, dt=dt, sender=sender,
                        is_system=is_system, lines=[text] if text else [])
        else:
            if cur is None:
                # 文件头有裸行（极少见）：当作无时间戳的系统块，不丢弃
                cur = Block(raw_ts="", dt=None, sender="", is_system=True, lines=[s])
            else:
                cur.lines.append(s)

    if cur is not None:
        push(cur)
    return blocks


def infer_order(txt: str) -> str:
    """整份文件推断日/月顺序：哪一侧出现过 >12 就定死，否则默认 dmy。"""
    dmy = mdy = False
    for line in txt.splitlines():
        m = TS_BRACKET.match(clean(line)) or TS_DASH.match(clean(line))
        if not m:
            continue
        parts = re.split(r"[/.\-]", m.group("d"))
        if len(parts) != 3 or len(parts[0]) == 4:
            continue
        try:
            a, b = int(parts[0]), int(parts[1])
        except ValueError:
            continue
        dmy = dmy or a > 12
        mdy = mdy or b > 12
    if dmy and not mdy:
        return "dmy"
    if mdy and not dmy:
        return "mdy"
    return "dmy"


# ---------------------------------------------------------------- 渲染


def render_md(src: Source, title: str, extra_meta: list[str] | None = None) -> str:
    lines: list[str] = [f"# {title}", ""]
    meta = [
        f"来源：`{src.path.name}`" + (f" → `{src.member}`" if src.member else ""),
        f"源文件：{src.size:,} B / 原始 {src.raw_lines:,} 行 / {src.msg_count:,} 条消息",
        f"文本 SHA-256：`{src.txt_sha256[:32]}…`",
        f"首条 {src.first_ts or '—'} ／ 末条 {src.last_ts or '—'}（{src.last_sender or '—'}）",
        "时区：时间戳为手机本地时间（中国 UTC+8），原始值逐字保留，未做任何换算。",
        "内部使用 · 含客户个人信息 · 原文零改写（仅剥零宽控制符）",
    ]
    if extra_meta:
        meta.extend(extra_meta)
    lines.extend(f"> {m}" for m in meta)
    lines.append("")

    cur_date = None
    for b in src.blocks:
        d = b.dt.strftime("%Y-%m-%d") if b.dt else "未知日期"
        if d != cur_date:
            lines.append("")
            lines.append(f"## {d}")
            lines.append("")
            cur_date = d
        who = b.sender or "（系统）"
        lines.append(f"**[{b.raw_ts}] {who}:**")
        lines.extend(b.lines)

    return "\n".join(lines).rstrip() + "\n"


def unrender_md(md: str) -> list[tuple[str, str, list[str]]]:
    """反解析：返回 [(raw_ts, sender, lines), ...]，用于逐行无损校验。"""
    got: list[tuple[str, str, list[str]]] = []
    cur_ts = cur_who = None
    cur_lines: list[str] = []

    def flush() -> None:
        nonlocal cur_ts, cur_who, cur_lines
        if cur_ts is not None:
            while cur_lines and not cur_lines[-1].strip():
                cur_lines.pop()
            got.append((cur_ts, cur_who or "", cur_lines))
        cur_ts, cur_who, cur_lines = None, None, []

    for line in md.splitlines():
        m = DECOR_RE.match(line)
        if m:
            flush()
            cur_ts, cur_who = m.group("ts"), m.group("who")
            continue
        if DATE_H2_RE.match(line):
            flush()
            continue
        if cur_ts is None:
            continue          # 头部元信息（# 标题 / > 引言行）与节间空行
        cur_lines.append(line)
    flush()
    return got


# ---------------------------------------------------------------- 附件


def media_names(text: str) -> list[str]:
    """导出里附件行形如 `IMG-xxx.jpg (文件附件)` / `K700 drive .pdf (file attached)`。"""
    names = [m.group("name") for m in MEDIA_FILE_LOOSE.finditer(text)]
    if names:
        return names
    # 认了是媒体但原文本没带文件名（<媒体文件省略> 等）
    if any(re.search(p, text, re.I) for p, _ in MEDIA_RULES):
        return ["<未给出文件名>"]
    return []


def collect_attach_refs(src: Source) -> list[dict]:
    """从消息块里抽出被引用的附件，带时间戳与方向。"""
    rows = []
    for b in src.blocks:
        if not b.lines:
            continue
        head = b.lines[0]
        for name in media_names(head):
            rows.append({
                "src": src,
                "name": name,
                "raw_ts": b.raw_ts,
                "dt": b.dt,
                "sender": b.sender,
                "dir": "我方发出" if OWNER_HINT.search(b.sender or "") else "客户发来",
                "line": head[:120],
            })
    return rows


def zip_members(zf: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    return [
        i for i in zf.infolist()
        if not i.is_dir()
        and "__MACOSX" not in i.filename
        and not Path(i.filename).name.startswith(".")
        and Path(i.filename).suffix.lower() != ".txt"
    ]


# ---------------------------------------------------------------- PDF 判型

def guess_kind(head: str, name: str) -> str:
    # 我方单证首页是公司抬头，正文关键词在 240 字外，故文件名优先级更高
    fn = Path(name).name.upper()
    if re.match(r"^PI[-_ ]", fn) or "PROFORMA" in fn:
        return "形式发票 PI"
    if re.match(r"^ATS-CO-", fn):
        return "报价单（ATS-CO 系列）"
    h = f"{head}\n{name}".upper()
    if "PROFORMA" in h or re.search(r"\bPI[-_ ]", h):
        return "形式发票 PI"
    if "COMMERCIAL INVOICE" in h or "FACTURA" in h:
        return "商业发票 / 发票"
    if "QUOTATION" in h or "QUOTE" in h or "COTIZACI" in h or "OFFER" in h:
        return "报价单"
    if "PACKING LIST" in h:
        return "装箱单"
    if "BILL OF LADING" in h:
        return "提单"
    if re.search(r"\bRUT\b", h):
        return "税号文件"
    if "FORMATO" in h or "FORMAT" in h:
        return "表单 / 填写模板"
    if re.search(r"\bDRAWING\b|\bPLANO\b|图纸|DIMENSION|MEDIDAS", h):
        return "图纸 / 尺寸资料"
    if "CERTIFICATE" in h or "CERTIFICADO" in h:
        return "证书"
    return "待人工判断"


def probe_pdf(data: bytes, name: str) -> tuple[str, str]:
    if PII_RE.search(name):
        return "个人信息受限件（未抽正文）", "文件名命中税号/证件关键词，按红线只登记不解包"
    try:
        import fitz  # PyMuPDF
    except ImportError:
        return "未判型（缺 PyMuPDF）", "未安装 fitz，跳过"
    try:
        doc = fitz.open(stream=data, filetype="pdf")
        try:
            if doc.page_count == 0:
                return "空 PDF", ""
            text = (doc.load_page(0).get_text() or "").strip()
        finally:
            doc.close()
    except Exception as exc:  # noqa: BLE001
        return "无法解析", f"{type(exc).__name__}: {exc}"[:100]
    if not text:
        return "扫描件 / 无文本层", "首页无可提取文字，需人工目视"
    head = re.sub(r"\s+", " ", text)[:110]
    return guess_kind(head, name), head


# ---------------------------------------------------------------- 报告


def fmt_local(dt: datetime | None, offset_hours: float | None) -> str:
    if dt is None or offset_hours is None:
        return "—"
    return (dt + timedelta(hours=offset_hours)).strftime("%Y-%m-%d %H:%M")


def render_scan_report(sources: list[Source], offset: float | None) -> str:
    L: list[str] = ["# WhatsApp 导出包去重比对", ""]
    L.append("> 判定口径：只认内容哈希与末条时间，不按文件名、不按体积。")
    L.append("> 时区：时间戳原值为手机本地时间（中国 UTC+8）。")
    L.append("")
    L.append("## 一、指纹表")
    L.append("")
    hdr = "| 文件 | 容器 | 字节 | MD5（前 12） | 文本 SHA-256（前 12） | 原始行数 | 消息数 | 首条 | 末条 | 末条发送者 |"
    sep = "|---|---|---:|---|---|---:|---:|---|---|---|"
    L.append(hdr)
    L.append(sep)
    for s in sources:
        L.append(
            f"| `{s.path.name}`{('<br>' + s.member) if s.member else ''} | {s.kind} | {s.size:,} | "
            f"`{s.file_md5[:12]}` | `{s.txt_sha256[:12]}` | {s.raw_lines:,} | {s.msg_count:,} | "
            f"{s.first_ts or '—'} | {s.last_ts or '—'} | {s.last_sender or '—'} |"
        )
    L.append("")

    L.append("## 二、两两比对结论")
    L.append("")
    L.append("| A | B | 容器是否相同 | 文本是否相同 | 末条时间差 | 结论 |")
    L.append("|---|---|---|---|---|---|")
    for i in range(len(sources)):
        for j in range(i + 1, len(sources)):
            a, b = sources[i], sources[j]
            same_file = a.file_md5 == b.file_md5
            same_text = a.txt_sha256 == b.txt_sha256
            if same_file:
                verdict = "**完全相同**（同一份导出）"
            elif same_text:
                verdict = "**文本完全相同**：容器/打包方式不同，聊天内容一致"
            else:
                dt_a, dt_b = a.blocks, b.blocks
                last_a = next((x.dt for x in reversed(dt_a) if x.dt), None)
                last_b = next((x.dt for x in reversed(dt_b) if x.dt), None)
                if last_a and last_b:
                    gap = abs((last_a - last_b).total_seconds()) / 3600
                    newer = "A" if last_a > last_b else "B"
                    verdict = f"**不同时点导出**（{newer} 较新，差 {gap:.1f} 小时 / {abs(a.raw_lines - b.raw_lines):,} 行）"
                else:
                    verdict = "**不同时点导出**（末条时间无法解析）"
            L.append(f"| `{a.path.name}` | `{b.path.name}` | {'是' if same_file else '否'} | "
                     f"{'是' if same_text else '否'} | — | {verdict} |")
    L.append("")

    if offset is not None:
        L.append("## 三、当地时间换算（附加列，不替换原值）")
        L.append("")
        L.append(f"偏移 {offset:+.0f} 小时；仅用于判断对方作息，任何对外文件仍用原始时间戳。")
        L.append("")
        L.append("| 文件 | 首条（本地） | 末条（本地） |")
        L.append("|---|---|---|")
        for s in sources:
            f = next((x.dt for x in s.blocks if x.dt), None)
            la = next((x.dt for x in reversed(s.blocks) if x.dt), None)
            L.append(f"| `{s.path.name}` | {fmt_local(f, offset)} | {fmt_local(la, offset)} |")
        L.append("")

    L.append("## 四、结论（真源判定）")
    L.append("")
    groups: dict[str, list[Source]] = {}
    for s in sources:
        key = "群聊" if re.search(r"proyectos\s*colombia", s.path.name, re.I) else "私聊"
        groups.setdefault(key, []).append(s)
    for key, items in groups.items():
        items.sort(key=lambda x: (x.last_ts or "", x.raw_lines), reverse=True)
        top = items[0]
        L.append(f"- **{key}真源**：`{top.path.name}`" + (f"（内 `{top.member}`）" if top.member else "")
                 + f"，{top.raw_lines:,} 行，末条 {top.last_ts}")
        for other in items[1:]:
            reason = "文本哈希相同" if other.txt_sha256 == top.txt_sha256 else f"末条更早（{other.last_ts}）"
            L.append(f"  - 旧件/重复件：`{other.path.name}` → {reason}")
    L.append("")
    return "\n".join(L)


def render_attach_report(rows: list[dict], srcs: list[Source], pdf_notes: dict[str, tuple[str, str]],
                         offset: float | None) -> str:
    L: list[str] = ["# 附件清单", ""]
    L.append("> 内部使用 · 含客户个人信息，不得外发。")
    L.append("> 附件行取自聊天原文，文件名逐字保留（含空格与非常规写法）。")
    L.append("")
    L.append("## 一、统计")
    L.append("")
    L.append("| 会话 | 引用附件行 | 我方发出 | 客户发来 | zip 内实体 |")
    L.append("|---|---:|---:|---:|---:|")
    for s in srcs:
        mine = sum(1 for r in rows if r["src"] is s and r["dir"] == "我方发出")
        theirs = sum(1 for r in rows if r["src"] is s and r["dir"] == "客户发来")
        L.append(f"| {s.path.name} | {mine + theirs} | {mine} | {theirs} | {s.zip_entities} |")
    L.append("")

    L.append("## 二、明细")
    L.append("")
    L.append("| # | 时间戳（原文） | 所在地 | 方向 | 发送者 | 文件名 | 类型 | 备注 |")
    L.append("|---:|---|---|---|---|---|---|---|")
    for i, r in enumerate(rows, 1):
        ext = Path(r["name"]).suffix.lower().lstrip(".")
        note = ""
        if ext == "pdf" and r["name"] in pdf_notes:
            kind, summary = pdf_notes[r["name"]]
            note = f"{kind}：{summary}" if summary and kind != "个人信息受限件（未抽正文）" else kind
        L.append(f"| {i} | {r['raw_ts'] or '—'} | {fmt_local(r['dt'], offset)} | {r['dir']} | "
                 f"{r['sender'] or '—'} | `{r['name']}` | {ext} | {note} |")
    L.append("")

    L.append("## 三、PDF 判型")
    L.append("")
    if not pdf_notes:
        L.append("_本次未抽 PDF 首页（未加 --probe-pdf）_")
    else:
        L.append("| 文件名 | 判型 | 摘要（首页前 240 字） |")
        L.append("|---|---|---|")
        for name, (kind, summary) in pdf_notes.items():
            L.append(f"| `{name}` | **{kind}** | {summary or '—'} |")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------- 校验

FAILS: list[str] = []


def check(cond: bool, label: str, detail: str = "") -> bool:
    msg = label + (f" —— {detail}" if detail else "")
    if cond:
        ok(msg)
        return True
    FAILS.append(msg)
    fail(msg)
    return False


def assert_clean(text: str, label: str) -> None:
    hits = MOJIBAKE_RE.findall(text)
    check(not hits, f"{label}：无乱码（Ã/Â/â€/\\ufffd）",
          f"命中 {len(hits)} 处，样本 {hits[:5]}" if hits else "")
    es = ES_CHAR_RE.findall(text)
    check(bool(es), f"{label}：西语变音字符存在", f"ñ/á/é/í/ó/ú/¿/¡ 共 {len(es)} 处")


def verify_roundtrip(src: Source, md_text: str, banner: str) -> None:
    got = unrender_md(md_text)
    exp = src.blocks
    check(len(got) == len(exp), f"{banner}：消息块数一致", f"md={len(got)} 源={len(exp)}")
    if len(got) != len(exp):
        return

    sent = body = 0
    for i, ((ts, who, lines), b) in enumerate(zip(got, exp, strict=True), 1):
        want_who = b.sender or "（系统）"
        if ts != b.raw_ts or who != want_who or lines != b.lines:
            fail(f"{banner}：第 {i} 块不一致")
            if ts != b.raw_ts:
                fail(f"  时间戳 md={ts!r} 源={b.raw_ts!r}")
            if who != want_who:
                fail(f"  发送者 md={who!r} 源={want_who!r}")
            if lines != b.lines:
                fail(f"  正文 md={len(lines)} 行 源={len(b.lines)} 行")
                for k in range(max(len(lines), len(b.lines))):
                    a = lines[k] if k < len(lines) else "<缺行>"
                    c = b.lines[k] if k < len(b.lines) else "<缺行>"
                    if a != c:
                        fail(f"    第 {k + 1} 行 md={a!r} 源={c!r}")
                        break
            FAILS.append(f"{banner}：第 {i} 块不一致")
            return
        sent += 1
        body += len(lines)

    check(True, f"{banner}：逐块逐行无损", f"{sent:,} 块 / {body:,} 正文行")
    # 块内中段空行原样保留，只规范化文件末尾的空行 → 正文行 + 尾部空行 应恰好等于源行数
    all_lines = src.text.splitlines()
    tail = 0
    for line in reversed(all_lines):
        if clean(line):
            break
        tail += 1
    inner_blank = sum(1 for line in all_lines if not clean(line)) - tail
    check(body + tail == src.raw_lines, f"{banner}：源行全部承载（行数对得上）",
          f"正文 {body:,} 行（含块内空行 {inner_blank}）+ 尾部空行 {tail} = 源 {src.raw_lines:,} 行")


# ---------------------------------------------------------------- 子命令


def cmd_inspect(args) -> int:
    for p in args.src:
        src = load_source(Path(p))
        if src is None:
            continue
        out("=" * 78)
        out(f"{src.path}")
        out(f"  成员    : {src.member or '（自身）'}")
        out(f"  字节    : {src.size:,}   MD5 {src.file_md5}")
        out(f"  文本 sha: {src.txt_sha256}")
        out(f"  原始行  : {src.raw_lines:,}   消息 {src.msg_count:,}")
        out(f"  首条    : {src.first_ts}")
        out(f"  末条    : {src.last_ts}   发送者 {src.last_sender}")
        out(f"  末条正文: {src.last_head}")
        out("  --- 前 4 条 ---")
        for b in src.blocks[:4]:
            out(f"  [{b.raw_ts}] {b.sender or '(系统)'}: " +
                (b.text[:120].replace("\n", " ⏎ ") if b.lines else "<空>"))
        out("  --- 末 3 条 ---")
        for b in src.blocks[-3:]:
            out(f"  [{b.raw_ts}] {b.sender or '(系统)'}: " +
                (b.text[:120].replace("\n", " ⏎ ") if b.lines else "<空>"))
    return 0


def cmd_scan(args) -> int:
    srcs = []
    for p in args.src:
        s = load_source(Path(p))
        if s is not None:
            srcs.append(s)
    if not srcs:
        out("[错误] 没有可用输入")
        return 2
    md = render_scan_report(srcs, args.local_offset)
    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(md, encoding="utf-8")
        out(f"OK -> {args.out}")
    else:
        out(md)
    return 0


def cmd_extract(args) -> int:
    src = load_source(Path(args.src))
    if src is None:
        return 2
    md = render_md(src, args.title, args.meta or None)
    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(md, encoding="utf-8")
    out(f"写出 {outp}  ({len(md):,} 字符)")

    out("校验：")
    if args.assert_lines:
        check(src.raw_lines == args.assert_lines, "源行数符合预期基线",
              f"实测 {src.raw_lines:,} vs 期望 {args.assert_lines:,}")
    verify_roundtrip(src, md, "md")
    assert_clean(md, "md")
    check(not MOJIBAKE_RE.search(src.text), "源文本本身无乱码")
    return 0


def cmd_verify(args) -> int:
    src = load_source(Path(args.src))
    if src is None:
        return 2
    md = Path(args.md).read_text(encoding="utf-8")
    verify_roundtrip(src, md, "md")
    assert_clean(md, "md")
    return 0


def probe_pdfs_in_zip(path: Path) -> dict[str, tuple[str, str]]:
    notes: dict[str, tuple[str, str]] = {}
    with zipfile.ZipFile(path) as zf:
        for i in zf.infolist():
            if i.is_dir() or Path(i.filename).suffix.lower() != ".pdf":
                continue
            name = Path(i.filename).name
            if name in notes:
                continue
            try:
                data = zf.read(i)
            except Exception as exc:  # noqa: BLE001
                notes[name] = ("读取失败", f"{type(exc).__name__}")
                continue
            notes[name] = probe_pdf(data, name)
    return notes


def cmd_attachments(args) -> int:
    srcs = [s for s in (load_source(Path(p)) for p in args.src) if s]
    rows: list[dict] = []
    for s in srcs:
        rows.extend(collect_attach_refs(s))
    rows.sort(key=lambda r: (r["raw_ts"] or "", r["name"]))

    pdf_notes: dict[str, tuple[str, str]] = {}
    if args.probe_pdf:
        for s in srcs:
            if s.kind == "zip":
                pdf_notes.update(probe_pdfs_in_zip(s.path))

    md = render_attach_report(rows, srcs, pdf_notes, args.local_offset)
    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(md, encoding="utf-8")
        out(f"OK -> {args.out}  ({len(rows)} 条引用行)")
    else:
        out(md)

    mine = sum(1 for r in rows if r["dir"] == "我方发出")
    their = len(rows) - mine
    out(f"附件引用行 {len(rows)}（我方 {mine} / 客户 {their}）"
        f" / PDF 判型 {len(pdf_notes)}")
    return 0


# ---------------------------------------------------------------- 语气统计

EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF\u2B00-\u2BFF\u2122\u00a9]"
)
MONEY_RE = re.compile(r"(?:[$]|USD|usd)\s?\d[\d.,]*|\d[\d.,]*\s?(?:USD|usd)")
COMMIT_RE = re.compile(
    r"garant[ií]a|entrega|d[ií]as?\b|flete|plazo|anticipo|saldo|descuento|total|llega|pago",
    re.I,
)
STOP = set(
    "el la los las un una unos unas de del al a en y o u que es son fue ser estar "
    "está esta este esto eso esos esas mi me te se le lo su sus tu tus por con para "
    "sin sobre entre cuando como más mas muy ya pero sí si no ni también tambien todo "
    "toda todos todas hay ha he has había nos les lo ese eso aqui acá".split()
)


def cmd_stats(args) -> int:
    src = load_source(Path(args.src))
    if src is None:
        return 2
    mine = [b for b in src.blocks if b.sender and OWNER_HINT.search(b.sender)]
    theirs = [b for b in src.blocks if b.sender and not OWNER_HINT.search(b.sender)]

    L: list[str] = [f"# 语气指纹定量统计 · `{src.path.name}`", ""]
    L.append("> 只统计非系统、带发送者的消息；时间跨度为源文件全量。")
    L.append("")
    L.append("| 口径 | 条数 | 平均词数 | ≤5 词占比 | 首字母小写 | 无句末标点 | emoji 数 | 含 ñ/重音 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, blocks in (("我方", mine), ("客户", theirs)):
        n = max(len(blocks), 1)
        words = [len(b.text.split()) for b in blocks]
        short = sum(1 for w in words if w <= 5)
        lower = sum(1 for b in blocks if b.text and b.text.lstrip()[:1].islower())
        noend = sum(1 for b in blocks if b.text and b.text.rstrip()[-1:] not in ".!?")
        emo = sum(len(EMOJI_RE.findall(b.text)) for b in blocks)
        accent = sum(1 for b in blocks if ES_CHAR_RE.search(b.text))
        L.append(
            f"| {name} | {len(blocks)} | {sum(words) / n:.1f} | {short / n * 100:.0f}% | "
            f"{lower / n * 100:.0f}% | {noend / n * 100:.0f}% | {emo} | {accent / n * 100:.0f}% |"
        )
    L.append("")

    ec: Counter = Counter()
    for b in mine:
        ec.update(EMOJI_RE.findall(b.text))
    L.append("## 我方 emoji 用量")
    L.append("")
    L.append(" · ".join(f"{e} ×{c}" for e, c in ec.most_common(15)) or "_未使用_")
    L.append("")

    wc: Counter = Counter()
    for b in mine:
        for w in re.findall(r"[a-záéíóúñü]+", b.text.lower()):
            if len(w) > 1 and w not in STOP:
                wc[w] += 1
    L.append("## 我方高频词 Top 30")
    L.append("")
    L.append(" · ".join(f"`{w}`×{c}" for w, c in wc.most_common(30)))
    L.append("")

    mc: Counter = Counter()
    for b in mine:
        mc.update(m.group(0) for m in MONEY_RE.finditer(b.text))
    L.append("## 我方金额写法（唯一值）")
    L.append("")
    L.append(" · ".join(f"`{v}`×{c}" for v, c in mc.most_common(60)) or "_无_")
    L.append("")

    L.append("## 承诺类表述扫描（仅我方，逐条原文）")
    L.append("")
    L.append("| 时间戳 | 原文 |")
    L.append("|---|---|")
    hits = 0
    for b in mine:
        if b.lines and COMMIT_RE.search(b.text):
            hits += 1
            L.append(f"| {b.raw_ts} | {' ⏎ '.join(b.lines).replace('|', '｜')[:300]} |")
    L.append("")
    L.append(f"_命中 {hits} 条_")
    L.append("")

    md = "\n".join(L)
    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(md, encoding="utf-8")
        out(f"OK -> {args.out}")
    else:
        out(md)
    out(f"我方 {len(mine)} 条 / 客户 {len(theirs)} 条 / 承诺类命中 {hits} 条")
    return 0


# ---------------------------------------------------------------- all


GROUP_KEYS = ([("群聊", re.compile(r"proyectos\s*colombia", re.I)),
               ("私聊", re.compile(r"fabian", re.I))])


def group_of(src: Source) -> str:
    hay = f"{src.path}\n{src.member}"
    for key, pat in GROUP_KEYS:
        if pat.search(hay):
            return key
    return "其他"


def last_dt(s: Source) -> datetime:
    """末条时间用解析后的 datetime 比较 —— 跨导出渠道的 raw_ts 格式不可比。"""
    return next((b.dt for b in reversed(s.blocks) if b.dt), datetime.min)


def pick_truth(items: list[Source]) -> Source:
    pool = [s for s in items if s.kind == "zip"] or items
    return max(pool, key=lambda s: (last_dt(s), s.raw_lines, 1 if s.kind == "zip" else 0))


def cmd_all(args) -> int:
    root = Path(args.root).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve() if args.out else root / "_提取"
    out_dir.mkdir(parents=True, exist_ok=True)
    date = args.date

    cands = sorted(root.rglob("*.zip")) + sorted(root.rglob("*.txt"))
    out(f"发现候选 {len(cands)} 份，开始加载…")
    srcs: list[Source] = []
    for p in cands:
        s = load_source(p)
        if s is not None:
            srcs.append(s)
            out(f"  · {p.name:<48} {s.raw_lines:>6,} 行  末条 {s.last_ts}")

    if not srcs:
        out("[错误] 无可用数据源")
        return 2

    # 报告 1：去重比对
    scan_md = render_scan_report(srcs, args.local_offset)
    scan_out = out_dir / f"_去重比对_{date}.md"
    scan_out.write_text(scan_md, encoding="utf-8")
    out(f"\n[1/3] 去重比对 -> {scan_out.name}")

    # 分组定真源
    groups: dict[str, list[Source]] = {}
    for s in srcs:
        groups.setdefault(group_of(s), []).append(s)

    targets = {
        "私聊": ("私聊 · Fabián Mercado（WhatsApp 全量）", f"私聊_Fabian_{date}.md"),
        "群聊": ("群聊 · ATS & Fabián / Proyectos Colombia", f"群聊_ATS_Fabian_Proyectos_{date}.md"),
    }

    truths: dict[str, Source] = {}
    for key, items in groups.items():
        if key not in targets:
            continue
        t = pick_truth(items)
        truths[key] = t
        out(f"\n[{key}真源] {t.path.name}"
            + (f" :: {t.member}" if t.member else "")
            + f"  {t.raw_lines:,} 行  末条 {t.last_ts}")

    # 报告 2：抽取两份
    out("\n[2/3] 抽取 Markdown")
    for key, (title, fname) in targets.items():
        if key not in truths:
            out(f"  [跳过] {key}：无数据源")
            continue
        src = truths[key]
        md = render_md(src, title)
        fp = out_dir / fname
        fp.write_text(md, encoding="utf-8")
        out(f"  {fname}  ({len(md):,} 字符)")
        verify_roundtrip(src, md, key)
        assert_clean(md, key)

    # 报告 3：附件清单
    out("\n[3/3] 附件清单")
    rows = []
    for key, src in truths.items():
        rows.extend(collect_attach_refs(src))
    rows.sort(key=lambda r: (r["raw_ts"] or "", r["name"]))

    pdf_notes: dict[str, tuple[str, str]] = {}
    if args.probe_pdf:
        for key, src in truths.items():
            if src.kind == "zip":
                found = probe_pdfs_in_zip(src.path)
                pdf_notes.update(found)
                out(f"  {key}：zip 内 PDF {len(found)} 份已判型")

    att_md = render_attach_report(rows, [truths[k] for k in targets if k in truths],
                                  pdf_notes, args.local_offset)
    att_out = out_dir / f"_附件清单_{date}.md"
    att_out.write_text(att_md, encoding="utf-8")
    out(f"  {att_out.name}  ({len(rows)} 条引用行)")

    # 汇总断言
    out("\n" + "=" * 60)
    if args.assert_private:
        priv = truths.get("私聊")
        if priv is not None:
            check(priv.raw_lines == args.assert_private, "私聊源行数符合基线",
                  f"实测 {priv.raw_lines:,} vs 期望 {args.assert_private:,}")

    out(f"\n结果：{'全部通过' if not FAILS else str(len(FAILS)) + ' 项 FAIL'}")
    for f in FAILS:
        out(f"  - {f}")
    return 0 if not FAILS else 1


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass

    ap = argparse.ArgumentParser(description="WhatsApp 导出包归档器")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("inspect",):
        p = sub.add_parser(name)
        p.add_argument("--src", nargs="+", required=True)
        p.set_defaults(func=cmd_inspect)

    p = sub.add_parser("scan")
    p.add_argument("--src", nargs="+", required=True)
    p.add_argument("-o", "--out", default="")
    p.add_argument("--local-offset", type=float, default=None)
    p.set_defaults(func=cmd_scan)

    p = sub.add_parser("extract")
    p.add_argument("--src", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--meta", action="append", default=[])
    p.add_argument("--assert-lines", type=int, default=0)
    p.set_defaults(func=cmd_extract)

    p = sub.add_parser("verify")
    p.add_argument("--src", required=True)
    p.add_argument("--md", required=True)
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("attachments")
    p.add_argument("--src", nargs="+", required=True)
    p.add_argument("-o", "--out", default="")
    p.add_argument("--probe-pdf", action="store_true")
    p.add_argument("--local-offset", type=float, default=None)
    p.set_defaults(func=cmd_attachments)

    p = sub.add_parser("stats")
    p.add_argument("--src", required=True)
    p.add_argument("-o", "--out", default="")
    p.set_defaults(func=cmd_stats)

    p = sub.add_parser("all")
    p.add_argument("--root", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--date", required=True)
    p.add_argument("--local-offset", type=float, default=None)
    p.add_argument("--probe-pdf", action="store_true")
    p.add_argument("--assert-private", type=int, default=0)
    p.set_defaults(func=cmd_all)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
