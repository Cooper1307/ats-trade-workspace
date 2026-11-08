# -*- coding: utf-8 -*-
"""全仓「数据污染源」扫描与安全处置（常驻工具）。

污染分类（与 2026-11-05 报告 D1–D7 判定标准一致，扩展为全仓口径）：

  P1 临时探针       `.tmp_*` / `_tmp_*` / `*.tmp` / `*.bak-*` / `*.bak_*`
  P2 零字节文件      size==0（`__init__.py` 除外）
  P3 同目录重复      MD5 相同 ≥2（只标记，不删）
  P4 下载/网盘残渣   `*.download` / `*.crdownload` / `*.part` / `*.baiduyun.uploading.cfg`
  P5 副本命名        `*- 副本*` / `*(1).*` / `*_副本_待确认*`（不含已标 `_重复副本`）
  P6 缓存与系统垃圾  `__pycache__/` / `*.pyc` / `.DS_Store` / `Thumbs.db` / `desktop.ini`
  P7 失效引用        md 中「工作区顶层域开头」的路径在磁盘不存在

处置策略（分级，绝不误伤业务件）：
  - `--fix-safe`  仅处置 P4 + P6（纯垃圾，无业务价值）→ 送 Windows 回收站
  - `--archive`   P1 + P5 → 移入 `05_归档/批次_YYYYMMDD_污染清理/`（只移不删，留 rename_map）
  - P2/P3       **只报告**（零字节可能有语义占位；重复件需人工确认）
  - P7          **只报告**（改引用需逐条判断）

排除（永不处置）：`01_原始素材/`（冻结）、`05_归档/`、`.git/`、`.accio/`、`.codebuddy/`
以及红线区 `00_Inbox/whatsapp聊天记录/`、`00_Inbox/_网页AI交付包_FBYS-HA_*`、`00_Inbox/焊象*`

用法：
    python -X utf8 tools/pollution_scan.py                # 只扫描
    python -X utf8 tools/pollution_scan.py --json         # 机读
    python -X utf8 tools/pollution_scan.py --fix-safe     # 处置 P4+P6（回收站）
    python -X utf8 tools/pollution_scan.py --archive      # 归档 P1+P5
"""
import argparse
import csv
import ctypes
import hashlib
import json
import os
import re
import sys
import time
from ctypes import wintypes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SKIP_DIRS = {".git", ".git_old_20260921", "node_modules", "__pycache__"}
EXCLUDE_PREFIX = (
    "01_原始素材", "05_归档", ".accio", ".codebuddy",
    "00_Inbox/whatsapp聊天记录", "00_Inbox/_网页AI交付包_FBYS-HA", "00_Inbox/焊象",
)

P1 = re.compile(r"(^\.?tmp_|_tmp_|\.tmp$|\.bak-|\.bak_)", re.I)
P4 = re.compile(r"(\.download$|\.crdownload$|\.part$|\.baidubun\.uploading\.cfg$|\.baiduyun\.uploading\.cfg$)", re.I)
# 仅按命名判副本会误伤（如 `X (1).zip` 可能是另一份更大的导出，MD5 不同）。
# 故 P5 只认明确标记；`(N)` 类命名交由 P3（同目录同 MD5）判定。
P5 = re.compile(r"(- 副本|_副本_待确认|copy \d+|- Copy)", re.I)
P6 = re.compile(r"(^\.DS_Store$|^Thumbs\.db$|^desktop\.ini$|\.pyc$)", re.I)

# 【故意保留】按既有决策必须留原地的备份件——不算污染，永不处置
#   ats_master.json.bak_*   主数据历史回滚点（2026-10-07 起的 v1~v4）
#   index.html.bak-*        工作台审校基线，tools/wb_audit.js 依赖
#   .gitignore.bak-*        忽略规则改前证据（已另有批次归档，残留亦不处置）
KEEP = re.compile(
    r"(ats_master\.json\.bak_|index\.html\.bak-|\.gitignore\.bak-)", re.I)

# 并发会话在写：只报告、不处置（避免改动他人正在运行的工具/产物）
CONCURRENT = ("00_Inbox/2026年10月28日商品优化/", ".tmp_patrick")

# 文档里的 glob / 占位符示例，不是真实路径
PLACEHOLDER = re.compile(r"(\*|YYYY|MM-DD|批次_YYYYMMDD|NN_|[<>{}])", re.I)

FO_DELETE = 3
FOF_ALLOWUNDO = 0x0040
FOF_NOCONFIRMATION = 0x0010
FOF_NOERRORUI = 0x0400
FOF_SILENT = 0x0004


class SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT),
                ("pFrom", wintypes.LPCWSTR), ("pTo", wintypes.LPCWSTR),
                ("fFlags", ctypes.c_uint16), ("fAnyOperationsAborted", wintypes.BOOL),
                ("hNameMappings", wintypes.LPVOID), ("lpszProgressTitle", wintypes.LPCWSTR)]


def to_recycle(paths):
    if not paths:
        return 0
    op = SHFILEOPSTRUCTW()
    op.hwnd = None
    op.wFunc = FO_DELETE
    op.pFrom = "\0".join(paths) + "\0\0"
    op.pTo = None
    op.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_NOERRORUI | FOF_SILENT
    res = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    return 0 if (res != 0 or op.fAnyOperationsAborted) else len(paths)


def excluded(rel):
    r = rel.replace("\\", "/")
    return any(r == e or r.startswith(e + "/") for e in EXCLUDE_PREFIX)


def md5_of(p):
    h = hashlib.md5()
    try:
        with open(p, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return ""


def walk():
    for cur, dirs, files in os.walk(ROOT):
        rel_dir = os.path.relpath(cur, ROOT)
        rel_dir = "" if rel_dir == "." else rel_dir.replace("\\", "/")
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not excluded(f"{rel_dir}/{d}" if rel_dir else d)]
        if rel_dir and excluded(rel_dir):
            dirs[:] = []
            continue
        yield rel_dir, dirs, files, cur


def scan(with_p7=True):
    """with_p7=False 时跳过最贵的「文档里指错路的路径」检查，只看文件类污染。

    2026-11-08：默认摘要模式不需要 P7，跳过它能省掉一次全仓遍历和逐文件读全文。
    """
    buckets = {k: [] for k in ("P1", "P2", "P3", "P4", "P5", "P6", "P7")}
    by_dir_size = {}
    for rel_dir, dirs, files, cur in walk():
        for d in list(dirs):
            if d == "__pycache__":
                buckets["P6"].append(f"{rel_dir}/{d}" if rel_dir else d)
        for f in files:
            rel = f"{rel_dir}/{f}" if rel_dir else f
            p = os.path.join(cur, f)
            try:
                sz = os.path.getsize(p)
            except OSError:
                continue
            if KEEP.search(f) or any(rel.startswith(c) for c in CONCURRENT):
                continue  # 故意保留的备份 / 并发在写 → 不归类为污染
            if P6.search(f):
                buckets["P6"].append(rel)
            elif P4.search(f):
                buckets["P4"].append(rel)
            elif P1.search(f):
                buckets["P1"].append(rel)
            elif P5.search(f):
                buckets["P5"].append(rel)
            if sz == 0 and f != "__init__.py":
                buckets["P2"].append(rel)
            # 先按「同目录 + 同大小」筛候选，只有 ≥2 个才去算指纹（省掉大量全文件 MD5）
            if 0 < sz <= 20 * 1024 * 1024 and not rel.startswith(("05_归档", "01_原始素材")):
                by_dir_size.setdefault((rel_dir, sz), []).append((rel, p))
    for (_d, _sz), group in by_dir_size.items():
        if len(group) < 2:
            continue
        by_hash = {}
        for rel, p in group:
            h = md5_of(p)
            if h:
                by_hash.setdefault(h, []).append(rel)
        for h, v in by_hash.items():
            if len(v) >= 2:
                buckets["P3"].append(" | ".join(os.path.basename(x) for x in v))
    if not with_p7:
        return buckets
    # P7 失效引用（默认摘要模式跳过，--detail / --json 时才跑）
    TOPS = ("00_Inbox/", "02_转写稿/", "03_distilled/", "04_审核记录/", "05_归档/", "06_Prompt/",
            "07_工作台/", "08_生图工作流/", "09_阿里后台AI知识库/", "10_对外交付/", "11_单据/",
            "98_外部规范存档/", "tools/", ".codebuddy/", "名片/")
    # P7 只查「现役文档」。哪些算「当时的记录」，统一看 scope_common.py，别在这里抄一份
    from scope_common import HISTORY_PREFIXES as P7_EXCL
    for rel_dir, dirs, files, cur in walk():
        if any((rel_dir + "/").startswith(e) or rel_dir == e.rstrip("/") for e in P7_EXCL):
            continue
        for f in files:
            if not f.endswith(".md"):
                continue
            rel = f"{rel_dir}/{f}" if rel_dir else f
            if any(rel.startswith(e) for e in P7_EXCL):
                continue
            try:
                txt = open(os.path.join(cur, f), encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for m in re.finditer(r"`([^`\n]{6,200})`", txt):
                c = m.group(1).strip()
                if ("…" in c or "..." in c) or not c.startswith(TOPS):
                    continue
                if PLACEHOLDER.search(c):
                    continue  # 文档里的 glob / 占位符示例（如 `03_distilled/*.md`、`批次_YYYYMMDD_主题`）
                if not re.search(r"\.(md|json|xlsx|csv|pdf|png|jpg|jpeg|mp4|zip|txt|py|ps1|docx|html)$", c, re.I):
                    continue
                if not os.path.exists(os.path.join(ROOT, c.replace("/", os.sep))):
                    buckets["P7"].append(f"{rel} -> {c}")
    return buckets


def main():
    ap = argparse.ArgumentParser(description="全仓数据污染扫描与安全处置")
    ap.add_argument("--json", action="store_true", help="输出完整清单，给别的脚本读")
    ap.add_argument("--detail", action="store_true", help="默认只给结论，加这个才逐条列")
    ap.add_argument("--fix-safe", action="store_true", help="处置 P4+P6（送回收站）")
    ap.add_argument("--archive", action="store_true", help="归档 P1+P5 到 05_归档 批次")
    args = ap.parse_args()

    # 默认摘要不跑最贵的 P7；要逐条看或给脚本读时才跑。
    # 两种清理只针对 P4/P6/P1/P5，本来就用不到 P7。
    need_p7 = args.detail or args.json
    b = scan(with_p7=need_p7)
    if args.json:
        print(json.dumps({k: v[:500] for k, v in b.items()}, ensure_ascii=False, indent=2))
        return

    # 每一类都用普通话说明：查的是什么 / 要不要紧
    label = {
        "P6": "缓存和系统临时文件",
        "P4": "没下完的网盘文件",
        "P1": "自己留的临时件",
        "P5": "带「副本」字样的文件",
        "P2": "空文件",
        "P3": "同一目录里内容一样的文件",
        "P7": "文档里指错路的路径",
    }
    order = ("P6", "P4", "P1", "P5", "P2", "P3", "P7")
    counts = {k: len(b[k]) for k in order}

    if not args.detail:
        # 默认只给结论：一行一类，同模式的重复项合成计数，不逐条列
        print("工作区翻了一遍：")
        print("  " + "｜".join(f"{label[k]} {counts[k]}" for k in order if k != "P7") + "。")
        print("  文档里指错路的路径：这步较慢，默认没查，加 --detail 才查。")
        dirty = [k for k in ("P6", "P4") if counts[k]]
        if dirty:
            print(f"  要不要紧：有 {sum(counts[k] for k in dirty)} 个能直接清的垃圾。")
            print("  下一步：python -X utf8 tools/pollution_scan.py --fix-safe（送回收站，能还原）")
        else:
            print("  要不要紧：没有能直接清的垃圾，其余几类要看过内容才定。")
        print("  想逐条看，加 --detail；想给脚本读，加 --json。")
    else:
        why = {
            "P6": "多个程序留下的垃圾，删了没有任何影响",
            "P4": "网盘同步中断留下的半成品，占地方但没用",
            "P1": "调试时顺手写的，多半可以收进仓库；少数是故意留的备份",
            "P5": "可能是重复件，也可能只是命名带了个尾巴，要看内容再定",
            "P2": "可能是占位，也可能本来就没写；先看有没有别处引用它",
            "P3": "占地方，但删之前要确认没人按名字找它",
            "P7": "照着找会扑空；多数是搬过家的旧路径，少数是历史记录本来就该指旧地址",
        }
        print("工作区里翻了一遍，看到这些：\n")
        for k in order:
            n = counts[k]
            if n == 0:
                print(f"  {label[k]}：没有（{why[k]}）")
                continue
            print(f"  {label[k]}：{n} 处")
            print(f"      {why[k]}")
            for x in b[k][:6]:
                print(f"      · {x}")
            if n > 6:
                print(f"      … 还有 {n - 6} 处")
        print("\n看清楚了再动手。下面两种情况可以自动处理：")
        print("  · 缓存和没下完的网盘文件 → 加 --fix-safe（放进回收站，随时能还原）")
        print("  · 自己留的临时件和重复副本 → 加 --archive（收进 05_归档，不删）")
        print("  其余几类要不要动，得看过内容再定。")

    if args.fix_safe:
        targets = [os.path.join(ROOT, x.replace("/", os.sep)) for x in b["P6"] + b["P4"]]
        n = to_recycle(targets)
        print(f"\n已把 {n} 个垃圾文件放进回收站（共 {len(targets)} 个待处理）。回收站没清空，想找回随时可以。")

    if args.archive:
        batch = os.path.join(ROOT, "05_归档", "批次_" + time.strftime("%Y%m%d") + "_污染清理")
        rows = []
        for k, sub in (("P1", "01_临时探针"), ("P5", "02_副本命名")):
            for rel in b[k]:
                src = os.path.join(ROOT, rel.replace("/", os.sep))
                if not os.path.isfile(src):
                    continue
                dst_dir = os.path.join(batch, sub)
                os.makedirs(dst_dir, exist_ok=True)
                dst = os.path.join(dst_dir, os.path.basename(rel))
                if os.path.exists(dst):
                    continue
                try:
                    os.rename(src, dst)
                    rows.append([rel, f"05_归档/批次_{time.strftime('%Y%m%d')}_污染清理/{sub}/{os.path.basename(rel)}",
                                 sub, time.strftime("%Y-%m-%d %H:%M:%S")])
                except OSError as e:
                    print(f"    SKIP {rel}: {e}")
        if rows:
            os.makedirs(batch, exist_ok=True)
            with open(os.path.join(batch, "rename_map.csv"), "w", encoding="utf-8-sig", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["原路径", "新路径", "分组", "执行时间"])
                w.writerows(rows)
        print(f"\n已把 {len(rows)} 个文件收进 {os.path.relpath(batch, ROOT)}，原位置空了。"
              f"谁搬到哪，记在同目录 rename_map.csv，想退回照表移回即可。")


if __name__ == "__main__":
    main()
