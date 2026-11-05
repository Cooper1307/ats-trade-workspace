# -*- coding: utf-8 -*-
"""无关文件清理：删除到 Windows 回收站（可恢复，不清空回收站）。默认 dry-run，--go 执行。

只处理纯运行态垃圾；业务原件（入库/未入库）一律不动：
  1) 浏览器「另存为」未完成下载 *.download / *.crdownload / *.part
  2) Python 缓存 __pycache__/ 与 *.pyc
  3) MD5 已核实同图的 *_重复副本（用户已授权）
  4) AI 工具日志 .skills-sync.log
"""
import ctypes
import os
import sys
from ctypes import wintypes

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
GO = "--go" in sys.argv

FO_DELETE = 3
FOF_ALLOWUNDO = 0x0040
FOF_NOCONFIRMATION = 0x0010
FOF_NOERRORUI = 0x0400
FOF_SILENT = 0x0004


class SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [
        ('hwnd', wintypes.HWND),
        ('wFunc', wintypes.UINT),
        ('pFrom', wintypes.LPCWSTR),
        ('pTo', wintypes.LPCWSTR),
        ('fFlags', ctypes.c_uint16),
        ('fAnyOperationsAborted', wintypes.BOOL),
        ('hNameMappings', wintypes.LPVOID),
        ('lpszProgressTitle', wintypes.LPCWSTR),
    ]


def to_recycle(paths):
    """批量送回收站，返回 (成功数, 失败数)。"""
    if not paths:
        return 0, 0
    op = SHFILEOPSTRUCTW()
    op.hwnd = None
    op.wFunc = FO_DELETE
    op.pFrom = '\0'.join(paths) + '\0\0'
    op.pTo = None
    op.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_NOERRORUI | FOF_SILENT
    res = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    aborted = bool(op.fAnyOperationsAborted)
    if res != 0 or aborted:
        return 0, len(paths)
    return len(paths), 0


def collect():
    items = []
    for cur, dirs, files in os.walk(ROOT):
        if '.git' in cur.split(os.sep):
            continue
        for d in list(dirs):
            if d == '__pycache__':
                items.append(('pycache目录', os.path.join(cur, d), True))
                dirs.remove(d)
        for f in files:
            p = os.path.join(cur, f)
            low = f.lower()
            if low.endswith(('.download', '.crdownload', '.part')):
                items.append(('未完成下载', p, False))
            elif low.endswith('.pyc'):
                items.append(('pyc', p, False))
            elif '_重复副本' in f:
                items.append(('重复副本', p, False))
    log = os.path.join(ROOT, '.skills-sync.log')
    if os.path.isfile(log):
        items.append(('工具日志', log, False))
    return items


def size_of(p, isdir):
    if not isdir:
        try:
            return os.path.getsize(p)
        except OSError:
            return 0
    s = 0
    for cur, _d, fs in os.walk(p):
        for x in fs:
            try:
                s += os.path.getsize(os.path.join(cur, x))
            except OSError:
                pass
    return s


def main():
    items = collect()
    total = sum(size_of(p, d) for _, p, d in items)
    print(f"待删 {len(items)} 项 / {total / 1048576:.1f} MB")
    from collections import Counter
    for k, n in Counter(k for k, _, _ in items).most_common():
        print(f"  {k} = {n}")
    for k, p, _d in items[:8]:
        print("    " + k + "  " + os.path.relpath(p, ROOT))
    if not GO:
        print("\n[dry-run] 加 --go 执行（送回收站，不清空）")
        return
    # 分批，避免命令行长度与单次操作过大
    ok = fail = 0
    BATCH = 50
    for i in range(0, len(items), BATCH):
        chunk = [p for _, p, _d in items[i:i + BATCH]]
        a, b = to_recycle(chunk)
        ok += a
        fail += b
    print(f"\n[apply] 已送回收站 {ok} 项；失败 {fail} 项（回收站未清空，可恢复）")


if __name__ == '__main__':
    main()
