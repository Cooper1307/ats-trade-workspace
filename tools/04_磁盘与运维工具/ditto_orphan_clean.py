"""清理 Ditto 剪贴板库中的「孤儿 Data 数据」。

背景: 用户把 MaxEntries 改成 200 后，Ditto 把 Main 表从 10001 条降到 200 条，
但 Data 表（存剪贴板正文 BLOB）里的老数据没被删，成了孤儿，仍占满库文件。

关键设计: 按累计体积分块提交（默认每批 ≈128MB），避免单一大事务产生数 GB
回滚日志把只剩几 GB 空闲的 C 盘撑爆。

用法:
    python -X utf8 .tmp_ditto_trim.py            # 干跑
    python -X utf8 .tmp_ditto_trim.py --go       # 实际清理（自动关闭并重启 Ditto）
"""
import ctypes
import os
import sqlite3
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DB = r"C:\Users\Lenovo\AppData\Roaming\Ditto\Ditto.db"
EXE = r"D:\MyData\installations\Ditto\Ditto.exe"
BATCH_BYTES = 128 * 1024 * 1024
BATCH_MAX_ROWS = 500


def gb(n):
    return n / 1024 ** 3


def free_c():
    f = ctypes.c_ulonglong(0)
    ctypes.windll.kernel32.GetDiskFreeSpaceExW("C:\\", None, None, ctypes.byref(f))
    return f.value


def ditto_running():
    out = subprocess.run(
        ["tasklist", "/FI", "IMAGENAME eq Ditto.exe", "/NH"],
        capture_output=True, text=True, errors="replace",
    ).stdout
    return "Ditto.exe" in out


def orphan_stats(cur):
    total = cur.execute(
        "SELECT COUNT(*), COALESCE(SUM(LENGTH(ooData)),0) FROM Data "
        "WHERE lParentID NOT IN (SELECT lID FROM Main)"
    ).fetchone()
    keep = cur.execute(
        "SELECT COUNT(*), COALESCE(SUM(LENGTH(ooData)),0) FROM Data "
        "WHERE lParentID IN (SELECT lID FROM Main)"
    ).fetchone()
    return total, keep


def main():
    go = "--go" in sys.argv

    print(f"库: {DB}")
    print(f"文件大小: {gb(os.path.getsize(DB)):.2f} GB")
    print(f"C 盘空闲: {gb(free_c()):.2f} GB")
    print(f"Ditto 运行中: {ditto_running()}")

    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=20)
    con.execute("PRAGMA temp_store=MEMORY")
    cur = con.cursor()
    n_main = cur.execute("SELECT COUNT(*) FROM Main").fetchone()[0]
    (o_n, o_b), (k_n, k_b) = orphan_stats(cur)
    con.close()

    print(f"\nMain 保留条目: {n_main} 条")
    print(f"孤儿 Data  : {o_n:>7} 条  {o_b / 1024 ** 3:>7.2f} GB   <- 可清理")
    print(f"有效 Data  : {k_n:>7} 条  {k_b / 1024 ** 3:>7.2f} GB   <- 保留")

    if not go:
        print("\n[干跑模式] 未修改任何数据。加 --go 才执行。")
        return 0

    # 关闭 Ditto
    if ditto_running():
        print("\n正在关闭 Ditto ...")
        subprocess.run(["taskkill", "/IM", "Ditto.exe"], capture_output=True)
        for _ in range(15):
            if not ditto_running():
                break
            time.sleep(1)
        if ditto_running():
            print("优雅关闭超时，强制结束 ...")
            subprocess.run(["taskkill", "/IM", "Ditto.exe", "/F"], capture_output=True)
            time.sleep(2)
        print(f"关闭完成 (Ditto 运行中: {ditto_running()})")

    before_free = free_c()
    before_size = os.path.getsize(DB)

    con = sqlite3.connect(DB, timeout=60, isolation_level=None)
    con.execute("PRAGMA temp_store=MEMORY")
    cur = con.cursor()

    print("\n读取孤儿清单 ...")
    orphans = cur.execute(
        "SELECT lID, COALESCE(LENGTH(ooData),0) FROM Data "
        "WHERE lParentID NOT IN (SELECT lID FROM Main)"
    ).fetchall()
    print(f"待删 {len(orphans)} 条")

    batch, bsize, deleted = [], 0, 0
    rounds = 0

    def flush(b):
        nonlocal deleted, rounds
        ph = ",".join("?" * len(b))
        cur.execute("BEGIN")
        cur.execute(f"DELETE FROM Data WHERE lID IN ({ph})", b)
        cur.execute("COMMIT")
        deleted += len(b)
        rounds += 1
        if rounds % 20 == 0:
            print(f"  已删 {deleted} 条, 文件 {gb(os.path.getsize(DB)):.2f} GB, "
                  f"空闲 {gb(free_c()):.2f} GB")
            sys.stdout.flush()

    for lid, sz in orphans:
        batch.append(lid)
        bsize += sz
        if bsize >= BATCH_BYTES or len(batch) >= BATCH_MAX_ROWS:
            flush(batch)
            batch, bsize = [], 0
    if batch:
        flush(batch)

    cur.execute("PRAGMA wal_checkpoint(TRUNCATE)") if False else None
    con.close()
    time.sleep(1)

    mid_size = os.path.getsize(DB)
    print(f"\n删除完成: {deleted} 条 / {rounds} 批, 库文件现 {gb(mid_size):.2f} GB")

    if mid_size > 512 * 1024 * 1024:
        print("库文件仍 >512MB，执行 VACUUM 收缩 ...")
        con = sqlite3.connect(DB, timeout=120, isolation_level=None)
        con.execute("VACUUM")
        con.close()
        time.sleep(1)

    after_size = os.path.getsize(DB)
    after_free = free_c()
    print(f"\n库文件: {gb(before_size):.2f} GB -> {gb(after_size):.2f} GB")
    print(f"C 盘空闲: {gb(before_free):.2f} GB -> {gb(after_free):.2f} GB  "
          f"(释放 {gb(after_free - before_free):.2f} GB)")

    if os.path.exists(EXE):
        print("\n重新启动 Ditto ...")
        subprocess.Popen([EXE], cwd=os.path.dirname(EXE))
        time.sleep(2)
        print(f"Ditto 运行中: {ditto_running()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
