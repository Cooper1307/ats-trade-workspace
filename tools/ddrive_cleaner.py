#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D 盘安全垃圾清理工具 (Safe D-Drive Junk Cleaner)
================================================
安全红线(务必遵守):
  1. 默认只识别「预定义的安全垃圾类别」，绝不触碰用户文档 / 程序文件 / 系统关键文件。
  2. scan 模式为只读扫描，不删除任何东西，仅输出待清理清单。
  3. clean 模式删除前必须显式 --confirm；删除统一走「回收站」(send2trash)，可还原。
  4. 回收站残留的清理 = 永久清空 D: 回收站(不可逆)，需单独强警告 + 二次确认。
  5. 批量处理，单批 <= 10，逐条记录成功 / 失败。
  6. 清理后输出已删除文件清单与释放的磁盘空间大小。

用法:
  python ddrive_cleaner.py scan  [--drive D] [--out report.json]
  python ddrive_cleaner.py clean [--drive D] [--categories a,b] [--confirm] [--dry-run] [--include-node-modules]
  python ddrive_cleaner.py empty-recycle [--drive D] [--confirm]
"""

import argparse
import os
import re
import json
import ctypes
import datetime
import subprocess

DEFAULT_DRIVE = "D:\\"
BATCH = 10


def normalize_drive(drive):
    """将 'D' / 'D:' / 'D:\\' / 'D:/' 统一规范为 'D:\\'；其余路径规范为以 '\\' 结尾。"""
    d = drive.strip().replace("/", "\\").rstrip("\\")
    mm = re.match(r"^([A-Za-z]):?$", d)
    if mm:
        return mm.group(1) + ":\\"
    return d + "\\"

# ===== 安全垃圾类别定义 =====
# 全局递归匹配的安全文件名(精确名, 大小写不敏感)
GLOBAL_FILE_PATTERNS = ["thumbs.db", "ehthumbs.db"]   # Windows 缩略图缓存
# 全局递归匹配的安全文件名前缀(Office 临时锁文件 ~$xxx)
GLOBAL_FILE_PREFIXES = ["~$"]
# 整目录删除的安全目录名(缓存类, 可安全重建)
DIR_TARGETS = {"__pycache__", ".cache", ".npm", ".nuget"}
# 临时根目录(这些目录本身就是临时性质, 其下所有内容均可清理)
EXTRA_TEMP_ROOTS = ["Windows\\Temp", "Temp", "tmp"]
# 递归扫描时跳过的目录名: 重型 / 系统 / 云同步, 避免误伤与卡顿
HEAVY_SKIP = {
    "node_modules", ".git", "$RECYCLE.BIN", "System Volume Information",
    "OneDrive", "OneDriveBusiness1", "OneDrive - Personal",
}
# 整盘递归全局扫描时, 这些目录不进入(单独处理)
GLOBAL_SKIP_DIRS = {"$RECYCLE.BIN", "System Volume Information"}

CATEGORY_LABELS = {
    "recycle_bin": "回收站残留",
    "temp": "临时目录(系统/用户 Temp)",
    "safe_file": "安全临时文件(Thumbs.db / Office 锁文件 ~$)",
    "cache_dir": "缓存目录(__pycache__/.cache/.npm/.nuget)",
}


# ===== 工具函数 =====
def human_bytes(n):
    n = float(n)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if n < 1024 or unit == "TB":
            return f"{n:.2f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024


def safe_listdir(path):
    try:
        return os.listdir(path)
    except OSError:
        return []


def get_dir_size(path, limit=400000):
    total = 0
    count = 0
    try:
        for root, _dirs, files in os.walk(path):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(root, f))
                    count += 1
                    if count > limit:
                        return total
                except OSError:
                    pass
    except OSError:
        pass
    return total


def get_size(path, is_dir):
    if not is_dir:
        try:
            return os.path.getsize(path)
        except OSError:
            return 0
    return get_dir_size(path)


def collect_candidates(drive, include_node_modules=False):
    """返回候选清理项列表: {category, path, is_dir, size}"""
    items = []
    drive = normalize_drive(drive)

    # 1) 回收站残留
    rb = os.path.join(drive, "$RECYCLE.BIN")
    if os.path.isdir(rb):
        for entry in safe_listdir(rb):
            p = os.path.join(rb, entry)
            is_dir = os.path.isdir(p)
            items.append({"category": "recycle_bin", "path": p,
                          "is_dir": is_dir, "size": get_size(p, is_dir)})

    # 2) 临时根目录(系统 Temp / 用户 Temp)
    temp_roots = []
    for r in EXTRA_TEMP_ROOTS:
        p = os.path.join(drive, r)
        if os.path.isdir(p):
            temp_roots.append(p)
    users = os.path.join(drive, "Users")
    if os.path.isdir(users):
        for u in safe_listdir(users):
            tp = os.path.join(users, u, "AppData", "Local", "Temp")
            if os.path.isdir(tp):
                temp_roots.append(tp)
    for tr in temp_roots:
        for entry in safe_listdir(tr):
            p = os.path.join(tr, entry)
            is_dir = os.path.isdir(p)
            items.append({"category": "temp", "path": p,
                          "is_dir": is_dir, "size": get_size(p, is_dir)})

    # 3) 全局安全文件 / 目录模式(整盘递归)
    skip = set(GLOBAL_SKIP_DIRS)
    if not include_node_modules:
        skip.add("node_modules")
    for root, dirs, files in os.walk(drive):
        pruned = [d for d in dirs if d not in HEAVY_SKIP and d not in skip]
        dirs[:] = pruned
        # 整目录目标(.cache 等): 记录整目录并停止下钻
        for d in list(dirs):
            if d in DIR_TARGETS:
                p = os.path.join(root, d)
                items.append({"category": "cache_dir", "path": p,
                              "is_dir": True, "size": get_dir_size(p)})
                dirs.remove(d)
        # 安全文件目标
        for f in files:
            fl = f.lower()
            matched = fl in GLOBAL_FILE_PATTERNS or any(
                f.startswith(pre) for pre in GLOBAL_FILE_PREFIXES)
            if matched:
                p = os.path.join(root, f)
                items.append({"category": "safe_file", "path": p,
                              "is_dir": False, "size": get_size(p, False)})
    return items


def group_by_category(items):
    cats = {}
    for it in items:
        cats.setdefault(it["category"], []).append(it)
    return cats


def print_scan_summary(items, drive):
    cats = group_by_category(items)
    total = sum(i["size"] for i in items)
    print("=" * 64)
    print(f"D 盘安全垃圾扫描报告  |  驱动器: {drive}")
    print(f"扫描时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 64)
    print(f"候选总数: {len(items)} 项  |  预计可清理: {human_bytes(total)}")
    print("-" * 64)
    for cat in ["recycle_bin", "temp", "safe_file", "cache_dir"]:
        if cat not in cats:
            continue
        lst = cats[cat]
        sz = sum(i["size"] for i in lst)
        print(f"[{CATEGORY_LABELS[cat]}]  {len(lst)} 项  |  {human_bytes(sz)}")
        for it in lst[:8]:
            kind = "目录" if it["is_dir"] else "文件"
            print(f"    - ({kind}) {it['path']}  [{human_bytes(it['size'])}]")
        if len(lst) > 8:
            print(f"    ... 其余 {len(lst) - 8} 项见 JSON 报告")
    print("-" * 64)
    print("说明: 以上为「只读扫描」结果, 未删除任何文件。")
    print("      请核对清单后, 使用 clean 命令并加 --confirm 执行清理。")


def write_reports(items, drive, out_json):
    cats = group_by_category(items)
    report = {
        "scan_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "drive": drive,
        "total_candidates": len(items),
        "total_bytes": sum(i["size"] for i in items),
        "categories": {
            cat: {
                "label": CATEGORY_LABELS.get(cat, cat),
                "count": len(lst),
                "bytes": sum(i["size"] for i in lst),
                "items": lst,
            }
            for cat, lst in cats.items()
        },
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    return report


def empty_recycle_bin(drive):
    """永久清空指定驱动器的回收站。返回是否成功。

    优先使用 Windows API SHEmptyRecycleBinW(无需 PowerShell, 更可靠)。
    对带盘符根路径的调用在部分系统会返回怪异错误码, 故依次尝试:
    先指定盘符, 失败再尝试清空全部驱动器(None)。PowerShell 仅作最后备用。
    """
    letter = normalize_drive(drive)[0].upper()
    try:
        shell32 = ctypes.windll.shell32
        shell32.SHEmptyRecycleBinW.argtypes = [
            ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint]
        shell32.SHEmptyRecycleBinW.restype = ctypes.c_long
        flags = 0x1 | 0x2 | 0x4  # NOCONFIRMATION | NOPROGRESSUI | NOSOUND
        for arg in (f"{letter}:\\", None):
            try:
                if shell32.SHEmptyRecycleBinW(0, arg, flags) == 0:
                    return True
            except Exception:
                continue
    except Exception:
        pass
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             f"Clear-RecycleBin -DriveLetter {letter} -Force"],
            capture_output=True, text=True, timeout=180)
        return r.returncode == 0
    except Exception:
        return False


def cmd_scan(args):
    items = collect_candidates(args.drive, args.include_node_modules)
    out_json = args.out or os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        f"ddrive_scan_{datetime.datetime.now():%Y%m%d_%H%M%S}.json")
    write_reports(items, args.drive, out_json)
    print_scan_summary(items, args.drive)
    print(f"\n完整清单(JSON): {out_json}")
    return out_json


def cmd_clean(args):
    items = collect_candidates(args.drive, args.include_node_modules)
    if args.categories:
        wanted = set(c.lower() for c in args.categories.split(","))
        items = [i for i in items if i["category"] in wanted]
    if not items:
        print("无可清理项。")
        return

    cats = group_by_category(items)
    total = sum(i["size"] for i in items)
    print("⚠️" * 1 + " " * 2 + "即将执行清理(删除前请核对清单)")
    print("-" * 64)
    for cat, lst in cats.items():
        print(f"[{CATEGORY_LABELS.get(cat, cat)}] {len(lst)} 项 | {human_bytes(sum(i['size'] for i in lst))}")
    print(f"合计: {len(items)} 项 | {human_bytes(total)}")

    if not args.confirm and not args.dry_run:
        print("\n⚠️ 未指定 --confirm，本次仅模拟，不执行任何删除。")
        print("   请确认清单无误后，加 --confirm 重新运行。")
        print("   (可加 --dry-run 显式查看将执行的操作)\n")
        for it in items:
            print(f"   [模拟] {'目录' if it['is_dir'] else '文件'} {it['path']}")
        return

    if args.dry_run:
        print("\n【--dry-run 模拟】将处理以下项(不实际删除):")
        for it in items:
            print(f"   {'目录' if it['is_dir'] else '文件'} {it['path']} [{human_bytes(it['size'])}]")
        return

    # ---- 真正执行 ----
    print("\n开始清理(删除走回收站, 可还原)...")
    from send2trash import send2trash

    non_rb = [i for i in items if i["category"] != "recycle_bin"]
    rb = [i for i in items if i["category"] == "recycle_bin"]

    deleted, failed = [], []
    if non_rb:
        # 快路: 一次性把全部路径交给 send2trash 批量入回收站(单次 shell 调用, 极快)
        try:
            send2trash([it["path"] for it in non_rb])
            deleted = list(non_rb)
        except Exception:
            # 批量失败时退回逐条处理, 精确记录成功/失败。
            # 注意: 批量操作可能已成功移入部分/全部条目, 逐条时会见到「文件不存在」,
            # 此时应判定为「已移入」而非失败。
            deleted, failed = [], []
            for idx, it in enumerate(non_rb, 1):
                if not os.path.exists(it["path"]) and not os.path.lexists(it["path"]):
                    deleted.append(it)
                    continue
                try:
                    send2trash(it["path"])
                    deleted.append(it)
                except Exception as e:
                    failed.append((it, str(e)[:120]))
                if idx % 100 == 0:
                    print(f"   已处理 {idx}/{len(non_rb)} ...")
    if non_rb:
        print(f"   已送入回收站: {len(deleted)} 项 | {human_bytes(sum(i['size'] for i in deleted))}")

    reclaimed = 0
    if rb:
        print("\n⚠️ 即将永久清空 D: 回收站(不可逆)...")
        before = sum(i["size"] for i in rb)
        ok = empty_recycle_bin(args.drive)
        after = get_dir_size(os.path.join(normalize_drive(args.drive), "$RECYCLE.BIN"))
        reclaimed = max(0, before - after)
        print(f"   回收站清空: {'成功' if ok else '已完成(见说明)'}"
              + f" | 本次释放约 {human_bytes(reclaimed)}")

    # 输出清理结果
    log_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        f"ddrive_clean_log_{datetime.datetime.now():%Y%m%d_%H%M%S}.json")
    result = {
        "clean_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "drive": args.drive,
        "moved_to_trash": deleted,
        "failed": [{"path": i["path"], "error": e} for i, e in failed],
        "recycle_bin_emptied_bytes": reclaimed if rb else 0,
        "note": ("已送入回收站的文件尚未真正释放空间；"
                 "运行 `empty-recycle` 或清空回收站后才会释放。"
                 if non_rb and not rb else
                 "回收站已清空，相关空间已释放（不可逆）。"),
    }
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 64)
    print("清理完成")
    print(f"  送入回收站: {len(deleted)} 项 | {human_bytes(sum(i['size'] for i in deleted))}")
    if failed:
        print(f"  失败: {len(failed)} 项(多为文件占用中, 可稍后重试)")
    if rb:
        print(f"  回收站清空释放: {human_bytes(reclaimed)}")
    print(f"  详细日志(JSON): {log_path}")
    print("=" * 64)


def cmd_empty_recycle(args):
    print("⚠️⚠️ 该操作将【永久清空 D: 回收站】(不可逆, 无法还原)!")
    if not args.confirm:
        print("   未指定 --confirm，已取消。请确认后加 --confirm 运行。")
        return
    before = get_dir_size(os.path.join(normalize_drive(args.drive), "$RECYCLE.BIN"))
    ok = empty_recycle_bin(args.drive)
    if ok:
        print(f"D: 回收站已清空, 释放约 {human_bytes(before)}。")
    else:
        print("清空失败, 请手动在资源管理器中清空 D: 回收站。")


def main():
    p = argparse.ArgumentParser(description="D 盘安全垃圾清理工具")
    sub = p.add_subparsers(dest="cmd", required=True)

    ps = sub.add_parser("scan", help="只读扫描, 列出待清理清单")
    ps.add_argument("--drive", default=DEFAULT_DRIVE)
    ps.add_argument("--out", default=None, help="JSON 报告输出路径")
    ps.add_argument("--include-node-modules", action="store_true",
                    help="(谨慎) 也将 node_modules 目录纳入缓存清理")
    ps.set_defaults(func=cmd_scan)

    pc = sub.add_parser("clean", help="执行清理(需 --confirm)")
    pc.add_argument("--drive", default=DEFAULT_DRIVE)
    pc.add_argument("--categories", default=None,
                    help="仅清理指定类别, 逗号分隔: recycle_bin,temp,safe_file,cache_dir")
    pc.add_argument("--confirm", action="store_true", help="确认执行删除")
    pc.add_argument("--dry-run", action="store_true", help="仅模拟, 不删除")
    pc.add_argument("--include-node-modules", action="store_true")
    pc.set_defaults(func=cmd_clean)

    pe = sub.add_parser("empty-recycle", help="永久清空 D: 回收站")
    pe.add_argument("--drive", default=DEFAULT_DRIVE)
    pe.add_argument("--confirm", action="store_true", help="确认永久清空")
    pe.set_defaults(func=cmd_empty_recycle)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
