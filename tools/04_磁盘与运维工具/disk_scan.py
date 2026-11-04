"""C 盘占用扫描（只读，不删任何东西）。用法: python -X utf8 .tmp_cdisk_scan.py [quick|deep|user]"""
import os
import sys
import time
import ctypes

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def gb(n):
    return n / 1024 ** 3


def dirsize(path, deadline=None):
    total = 0
    files = 0
    truncated = False
    stack = [path]
    while stack:
        if deadline and time.time() > deadline:
            truncated = True
            break
        d = stack.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False):
                            stack.append(e.path)
                        elif e.is_file(follow_symlinks=False):
                            total += e.stat(follow_symlinks=False).st_size
                            files += 1
                    except OSError:
                        pass
        except OSError:
            pass
    return total, files, truncated


def show():
    free = ctypes.c_ulonglong(0)
    total_b = ctypes.c_ulonglong(0)
    ctypes.windll.kernel32.GetDiskFreeSpaceExW(
        "C:\\", None, ctypes.byref(total_b), ctypes.byref(free)
    )
    t, f = gb(total_b.value), gb(free.value)
    print(f"C: 总 {t:.1f} GB | 已用 {t - f:.1f} GB | 空闲 {f:.1f} GB")
    print()


CANDIDATES = [
    (r"C:\Windows\Temp", "Windows临时"),
    (r"C:\Users\Lenovo\AppData\Local\Temp", "用户临时"),
    (r"C:\Windows\SoftwareDistribution\Download", "Win更新缓存"),
    (r"C:\Windows\Logs", "Windows日志"),
    (r"C:\Windows\Prefetch", "Prefetch"),
    (r"C:\ProgramData\Package Cache", "安装包缓存"),
    (r"C:\Windows\Installer", "MSI安装库"),
    (r"C:\Users\Lenovo\AppData\Local\CrashDumps", "崩溃转储"),
    (r"C:\Users\Lenovo\AppData\Local\pip\cache", "pip缓存"),
    (r"C:\Users\Lenovo\AppData\Local\npm-cache", "npm缓存"),
    (r"C:\Users\Lenovo\AppData\Roaming\npm-cache", "npm缓存roam"),
    (r"C:\Users\Lenovo\AppData\Local\Microsoft\Windows\INetCache", "系统INet缓存"),
    (r"C:\Users\Lenovo\AppData\Local\Microsoft\Windows\Explorer", "缩略图缓存"),
    (r"C:\Users\Lenovo\AppData\Local\Google\Chrome\User Data\Default\Cache", "Chrome缓存"),
    (r"C:\Users\Lenovo\AppData\Local\Microsoft\Edge\User Data\Default\Cache", "Edge缓存"),
    (r"C:\Users\Lenovo\Downloads", "下载文件夹"),
    (r"C:\$Recycle.Bin", "回收站"),
    (r"C:\Users\Lenovo\OneDrive", "OneDrive"),
    (r"C:\hiberfil.sys", "休眠文件"),
    (r"C:\pagefile.sys", "虚拟内存"),
]


def quick():
    print("=== 常见可清理目标 ===")
    rows = []
    for p, label in CANDIDATES:
        if os.path.isfile(p):
            try:
                s = os.path.getsize(p)
            except OSError:
                s = 0
            rows.append((s, label, p, 1, False))
        elif os.path.isdir(p):
            s, f, to = dirsize(p, deadline=time.time() + 60)
            rows.append((s, label, p, f, to))
        else:
            rows.append((-1, label, p, 0, False))
    rows.sort(reverse=True)
    for s, label, p, f, to in rows:
        if s < 0:
            print(f"{label:<14} {'—— 不存在':>12}   {p}")
        else:
            flag = " (超时未扫完)" if to else ""
            print(f"{label:<14} {gb(s):>8.2f} GB  {f:>7} 文件{flag}  {p}")
    print()


def topdirs(root, limit=25, budget=600):
    from concurrent.futures import ThreadPoolExecutor
    print(f"=== {root} 一级目录占用（按大小）===")
    deadline = time.time() + budget
    try:
        entries = [e for e in os.scandir(root) if e.is_dir(follow_symlinks=False)]
    except OSError as ex:
        print("无法读取:", ex)
        return

    def work(e):
        s, f, to = dirsize(e.path, deadline=deadline)
        return (s, e.name, f, to)

    with ThreadPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(work, entries))
    rows.sort(reverse=True)
    for s, name, f, to in rows[:limit]:
        flag = " (超时)" if to else ""
        print(f"{gb(s):>8.2f} GB  {f:>8} 文件  {name}{flag}")
    print()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "quick"
    show()
    if mode == "quick":
        quick()
    elif mode == "deep":
        quick()
        topdirs("C:\\")
    elif mode == "user":
        topdirs(r"C:\Users\Lenovo", limit=30, budget=300)
    elif mode == "appdata":
        topdirs(r"C:\Users\Lenovo\AppData\Local", limit=30, budget=300)
    elif mode == "roaming":
        topdirs(r"C:\Users\Lenovo\AppData\Roaming", limit=30, budget=300)
    elif mode == "path":
        topdirs(sys.argv[2], limit=int(sys.argv[3]) if len(sys.argv) > 3 else 30, budget=300)
    elif mode == "multi":
        for p in sys.argv[2:]:
            topdirs(p, limit=10, budget=200)
    elif mode == "growing":
        from concurrent.futures import ThreadPoolExecutor
        minutes = int(sys.argv[2]) if len(sys.argv) > 2 else 30
        cutoff = time.time() - minutes * 60
        roots = sys.argv[3:] or [r"C:\Users\Lenovo", r"C:\MyData", r"C:\ProgramData", r"C:\Program Files", r"C:\Program Files (x86)"]
        print(f"=== 最近 {minutes} 分钟内修改过、且 >20MB 的文件 ===")
        hits = []

        def walk(root):
            out = []
            for dirpath, dirnames, filenames in os.walk(root, onerror=lambda e: None):
                for fn in filenames:
                    fp = os.path.join(dirpath, fn)
                    try:
                        st = os.stat(fp)
                    except OSError:
                        continue
                    if st.st_mtime > cutoff and st.st_size > 20 * 1024 * 1024:
                        out.append((st.st_size, st.st_mtime, fp))
            return out

        with ThreadPoolExecutor(max_workers=len(roots)) as pool:
            for r in pool.map(walk, roots):
                hits.extend(r)
        hits.sort(reverse=True)
        for s, mt, fp in hits[:40]:
            print(f"{gb(s):>7.2f} GB  {time.strftime('%H:%M:%S', time.localtime(mt))}  {fp}")
        if not hits:
            print("(无)")
        print()
