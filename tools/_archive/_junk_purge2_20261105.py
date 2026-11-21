# -*- coding: utf-8 -*-
"""第二批无关文件清理：零字节垃圾 + 非冻结区空目录 → 回收站。默认 dry-run，--go 执行。

保留（有引用，删则断链）：
  04_审核记录/对外邮件_Faizane_Martino_20260921_审核.md（6 处引用）
  04_审核记录/06_底稿与快照/草稿4_PA500_最小改动优化补丁_20261023.md（7 处引用）
  各 __init__.py（Python 包标记）
  01_原始素材/**（冻结区）
"""
import ctypes
import os
import sys
from ctypes import wintypes

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
GO = "--go" in sys.argv

KEEP_ZERO = {
    r'04_审核记录\对外邮件_Faizane_Martino_20260921_审核.md',
    r'04_审核记录\草稿4_PA500_最小改动优化补丁_20261023.md',
}

FO_DELETE = 3
FOF_ALLOWUNDO = 0x0040
FOF_NOCONFIRMATION = 0x0010
FOF_NOERRORUI = 0x0400
FOF_SILENT = 0x0004


class SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [('hwnd', wintypes.HWND), ('wFunc', wintypes.UINT),
                ('pFrom', wintypes.LPCWSTR), ('pTo', wintypes.LPCWSTR),
                ('fFlags', ctypes.c_uint16), ('fAnyOperationsAborted', wintypes.BOOL),
                ('hNameMappings', wintypes.LPVOID), ('lpszProgressTitle', wintypes.LPCWSTR)]


def to_recycle(paths):
    if not paths:
        return 0
    op = SHFILEOPSTRUCTW()
    op.hwnd = None
    op.wFunc = FO_DELETE
    op.pFrom = '\0'.join(paths) + '\0\0'
    op.pTo = None
    op.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_NOERRORUI | FOF_SILENT
    res = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    return 0 if (res != 0 or op.fAnyOperationsAborted) else len(paths)


def collect():
    files, dirs = [], []
    for cur, subdirs, fs in os.walk(ROOT, topdown=False):
        parts = cur.split(os.sep)
        if any(s in parts for s in ('.git', '.git_old_20260921')):
            continue
        rel_dir = os.path.relpath(cur, ROOT)
        if rel_dir.startswith('01_原始素材'):
            continue
        # 空目录（非冻结区、非根）
        try:
            if rel_dir != '.' and not os.listdir(cur):
                dirs.append(rel_dir)
        except OSError:
            pass
        for f in fs:
            p = os.path.join(cur, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith('01_原始素材') or f == '__init__.py':
                continue
            if rel in KEEP_ZERO:
                continue
            try:
                if os.path.getsize(p) == 0:
                    files.append(rel)
            except OSError:
                pass
    return files, dirs


def main():
    files, dirs = collect()
    print(f"零字节垃圾 {len(files)} 个：")
    for f in files:
        print("   " + f)
    print(f"空目录 {len(dirs)} 个：")
    for d in dirs:
        print("   " + d)
    if not GO:
        print("\n[dry-run] 加 --go 执行（送回收站，可恢复）")
        return
    ok = 0
    ok += to_recycle([os.path.join(ROOT, f) for f in files])
    ok += to_recycle([os.path.join(ROOT, d) for d in dirs])
    print(f"\n[apply] 已送回收站 {ok} 项（回收站未清空，可恢复）")


if __name__ == '__main__':
    main()
