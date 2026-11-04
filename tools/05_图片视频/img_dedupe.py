"""内容级图片去重：MD5 相同的组保留 1 个，其余移入 <目录>\\_重复待删\\（可逆，不删除）。

保留规则：优先保留无 "(1)" 后缀的基础名文件；同级取文件名最短者。

用法:
    python -X utf8 tools/05_图片视频/img_dedupe.py <目录或glob通配符>            # 干跑
    python -X utf8 tools/05_图片视频/img_dedupe.py <目录或glob通配符> --go       # 实际移动
    中文路径用 ASCII 通配符让 glob 解析:
    python -X utf8 tools/05_图片视频/img_dedupe.py "d:\\MyData\\projects\\01-*\\07_*\\01_*\\*\\*FIFO*" --go
"""
import glob
import hashlib
import os
import re
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def md5(path, chunk=1 << 20):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    pat = sys.argv[1]
    go = "--go" in sys.argv
    hits = [h for h in glob.glob(pat) if os.path.isdir(h)]
    if not hits:
        print(f"未找到目录: {pat}")
        return 1
    if len(hits) > 1:
        print(f"通配符命中 {len(hits)} 个目录，请更精确:")
        for h in hits:
            print("  " + h)
        return 1
    d = hits[0]
    print(f"目录: {d}\n")

    groups = {}
    for fn in os.listdir(d):
        p = os.path.join(d, fn)
        if os.path.isfile(p):
            groups.setdefault(md5(p), []).append(fn)

    def rank(n):
        base = os.path.splitext(n)[0]
        return (1 if re.search(r"\s*\(\d+\)$", base) else 0, len(n))

    moves = []
    for h, names in groups.items():
        if len(names) < 2:
            continue
        s = sorted(names, key=rank)
        for extra in s[1:]:
            moves.append((extra, s[0]))

    if not moves:
        print("（无内容重复文件）")
        return 0

    print(f"{'移动':<58} 保留")
    print("-" * 110)
    for extra, keep in moves:
        print(f"{extra[:56]:<58} {keep}")

    if not go:
        print(f"\n[干跑] 共 {len(moves)} 个文件将移入 _重复待删/。加 --go 执行。")
        return 0

    dup_dir = os.path.join(d, "_重复待删")
    os.makedirs(dup_dir, exist_ok=True)
    done = 0
    for extra, _ in moves:
        src = os.path.join(d, extra)
        dst = os.path.join(dup_dir, extra)
        if os.path.exists(dst):
            print(f"COLLISION {extra}")
            continue
        shutil.move(src, dst)
        done += 1
    print(f"\n已移动 {done}/{len(moves)} 个文件到 _重复待删/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
