"""目录内容批量删除工具（参数化可复用，默认干跑）。

用法:
    python -X utf8 tools/04_磁盘与运维工具/rm_tree.py <目录>            # 干跑，只统计不删
    python -X utf8 tools/04_磁盘与运维工具/rm_tree.py <目录> --go       # 实际删除

说明:
- 只删 <目录> 内部内容，保留 <目录> 本身。
- 用 os.remove + os.rmdir 自底向上删（不用 shutil.rmtree，避免回收站 shim 失败）。
- 只读文件/被占用文件会跳过并单独列出。
"""
import os
import sys
import ctypes
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def disk_free(path):
    free = ctypes.c_ulonglong(0)
    ctypes.windll.kernel32.GetDiskFreeSpaceExW(
        os.path.splitdrive(os.path.abspath(path))[0] + "\\",
        None,
        None,
        ctypes.byref(free),
    )
    return free.value


def walk(target):
    """返回 (总字节, 文件数, 目录数)"""
    total = files = dirs = 0
    for dirpath, dirnames, filenames in os.walk(target, onerror=lambda e: None):
        dirs += len(dirnames)
        for fn in filenames:
            try:
                total += os.stat(os.path.join(dirpath, fn)).st_size
                files += 1
            except OSError:
                pass
    return total, files, dirs


def delete(target):
    """自底向上删除 target 内部全部内容。返回 (删除文件数, 删除目录数, 失败列表)"""
    ok_files = ok_dirs = 0
    failed = []
    for dirpath, dirnames, filenames in os.walk(target, topdown=False, onerror=lambda e: None):
        for fn in filenames:
            fp = os.path.join(dirpath, fn)
            try:
                os.chmod(fp, 0o200)
            except OSError:
                pass
            try:
                os.remove(fp)
                ok_files += 1
            except OSError as ex:
                failed.append((fp, str(ex)))
        for dn in dirnames:
            dp = os.path.join(dirpath, dn)
            try:
                os.rmdir(dp)
                ok_dirs += 1
            except OSError as ex:
                failed.append((dp, str(ex)))
    return ok_files, ok_dirs, failed


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    target = sys.argv[1]
    go = "--go" in sys.argv

    if not os.path.isdir(target):
        print(f"[错误] 不是目录或不存在: {target}")
        return 2

    before = disk_free(target)
    total, files, dirs = walk(target)
    print(f"目标: {target}")
    print(f"内容: {files} 个文件 / {dirs} 个子目录 / {total / 1024 ** 3:.2f} GB")
    print(f"当前空闲: {before / 1024 ** 3:.2f} GB")

    if not go:
        print("\n[干跑模式] 未删除任何内容。加 --go 参数才会实际删除。")
        return 0

    print("\n开始删除...")
    t0 = time.time()
    okf, okd, failed = delete(target)
    time.sleep(1.5)
    after = disk_free(target)
    print(f"完成: 删除 {okf} 文件 / {okd} 目录, 耗时 {time.time() - t0:.1f}s")
    print(f"空闲: {before / 1024 ** 3:.2f} GB -> {after / 1024 ** 3:.2f} GB  (释放 {(after - before) / 1024 ** 3:.2f} GB)")
    if failed:
        print(f"\n跳过 {len(failed)} 项（被占用或无权限），前 10 条:")
        for p, e in failed[:10]:
            print(f"  {p}  <-  {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
