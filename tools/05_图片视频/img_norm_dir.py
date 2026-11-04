"""素材目录批处理：① 内容级去重（MD5）② 调 tools/img_norm.ps1 格式归一。

为什么包一层 Python: PowerShell Get-ChildItem 通配符只在最后一段生效，中文路径必须
由 Python glob（支持中间段通配）解析后以 Unicode 传参调用。

用法:
    python -X utf8 tools/05_图片视频/img_norm_dir.py <glob1> [glob2 ...] [--go] [--no-dedupe]
    默认干跑，--go 才实际执行。glob 用 ASCII 通配符，中文交给 glob 解析。
    例:
    python -X utf8 tools/05_图片视频/img_norm_dir.py "d:\\MyData\\projects\\01-*\\07_*\\01_*\\*\\*202609161538*" --go

流程（每个目录）:
    1. 内容级去重: MD5 相同的组保留 1 个（优先无 "(N)" 后缀），其余移入 <目录>\\_重复待删\\（可逆）
    2. img_norm.ps1: 非 jpg/png → 真 JPG（600px 保底），原图永不删除；
       同名 .jpg 已存在则 EXISTS 跳过 → 重复执行安全，已处理过的自动跳过
"""
import glob
import hashlib
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".avif", ".bmp", ".gif")


def md5(path, chunk=1 << 20):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def true_format(path):
    with open(path, "rb") as f:
        head = f.read(16)
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "PNG"
    if head.startswith(b"\xff\xd8\xff"):
        return "JPEG"
    if head.startswith(b"RIFF"):
        tag = head[8:12]
        return {"WEBP": "WEBP", "AVIF": "AVIF"}.get(tag.decode("ascii", "replace"), "RIFF?")
    if head[4:12] == b"ftypavif":
        return "AVIF"
    return "?"


def scan(d):
    """轻量盘点: 返回 (计数dict, 非标准文件列表)"""
    cnt = {}
    bad = []
    for fn in os.listdir(d):
        p = os.path.join(d, fn)
        if not os.path.isfile(p):
            continue
        ext = os.path.splitext(fn)[1].lower()
        if ext not in IMG_EXT:
            continue
        tf = true_format(p)
        cnt[tf] = cnt.get(tf, 0) + 1
        if tf not in ("JPEG", "PNG"):
            bad.append((fn, tf))
    return cnt, bad


def dedupe(d, go):
    files = [f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f))]
    groups = {}
    for fn in files:
        groups.setdefault(md5(os.path.join(d, fn)), []).append(fn)

    def rank(n):
        base = os.path.splitext(n)[0]
        return (1 if re.search(r"\s*\(\d+\)$", base) else 0, len(n))

    moves = []
    for h, names in groups.items():
        if len(names) < 2:
            continue
        s = sorted(names, key=rank)
        moves.extend((extra, s[0]) for extra in s[1:])

    if not moves:
        return 0, []
    for extra, keep in moves:
        print(f"    重复: {extra}  -> 保留 {keep}")
    if not go:
        return len(moves), []
    dup_dir = os.path.join(d, "_重复待删")
    os.makedirs(dup_dir, exist_ok=True)
    done = 0
    for extra, _ in moves:
        src, dst = os.path.join(d, extra), os.path.join(dup_dir, extra)
        if os.path.exists(dst):
            print(f"    COLLISION {extra}")
            continue
        shutil_move(src, dst)
        done += 1
    return len(moves), [m[0] for m in moves]


def shutil_move(src, dst):
    import shutil
    shutil.move(src, dst)


def run_norm(ws, d):
    tools = os.path.join(ws, "tools", "img_norm.ps1")
    cmd = [
        "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
        f"[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; & '{tools}' -Dir '{d}'",
    ]
    r = subprocess.run(cmd, capture_output=True)
    out = r.stdout.decode("utf-8", "replace")
    stats = {}
    for line in out.splitlines():
        tag = line.split("\t")[0].strip()
        if tag:
            stats[tag] = stats.get(tag, 0) + 1
    detail = [ln for ln in out.splitlines() if not ln.startswith("SKIP")]
    return stats, detail, r.stderr.decode("utf-8", "replace")


def main():
    args = sys.argv[1:]
    go = "--go" in args
    no_dedupe = "--no-dedupe" in args
    pats = [a for a in args if not a.startswith("--")]
    if not pats:
        print(__doc__)
        return 1

    ws = glob.glob(r"d:\MyData\projects\01-*\07_*")[0]
    dirs = []
    for p in pats:
        dirs.extend(h for h in glob.glob(p) if os.path.isdir(h))
    dirs = sorted(set(dirs))
    if not dirs:
        print("未命中任何目录")
        return 1
    print(f"命中 {len(dirs)} 个目录  模式: {'干跑' if not go else '实际执行'}\n" + "=" * 100)

    tot = {"dup": 0, "converted": 0, "skipped": 0, "fail": 0}
    for d in dirs:
        print(f"\n### {os.path.basename(d)}")
        cnt, bad = scan(d)
        std = sum(v for k, v in cnt.items() if k in ("JPEG", "PNG"))
        print(f"    图片: {std} 标准(JPEG/PNG) / {len(bad)} 非标准({', '.join(sorted({t for _, t in bad})) or '-'})"
              + (f" / 其他格式计数 {cnt}" if not bad and cnt else ""))
        if not go:
            if bad:
                for fn, tf in bad:
                    print(f"      待转: {fn} [{tf}]")
            if not no_dedupe:
                n, _ = dedupe(d, go=False)
                if n:
                    print(f"    待去重: {n} 个冗余文件")
            print("    [干跑] 未做任何修改")
            continue

        # 实际执行
        if not no_dedupe:
            n, _ = dedupe(d, go=True)
            tot["dup"] += n
            print(f"    去重: 移动 {n} 个冗余文件")
        stats, detail, err = run_norm(ws, d)
        c = stats.get("CONVERTED", 0)
        tot["converted"] += c
        tot["skipped"] += stats.get("SKIP", 0) + stats.get("EXISTS", 0)
        tot["fail"] += stats.get("FAIL", 0) + stats.get("UNKNOWN-CODEC", 0) + stats.get("UNREADABLE", 0)
        print(f"    归一: CONVERTED={c} SKIP={stats.get('SKIP', 0)} EXISTS={stats.get('EXISTS', 0)} "
              f"RENAMED={stats.get('RENAMED', 0) + stats.get('RENAMED-src', 0)} "
              f"COLLISION={stats.get('COLLISION', 0)} FAIL={stats.get('FAIL', 0)}")
        for ln in detail:
            print(f"      {ln}")
        if err.strip():
            print("    [stderr] " + err.strip()[:300])
        cnt2, bad2 = scan(d)
        print(f"    处理后: 非标准格式剩 {len(bad2)} 张")

    print("\n" + "=" * 100)
    print(f"汇总: 去重 {tot['dup']} 个 / 转换 {tot['converted']} 张 / 跳过(含已处理) {tot['skipped']} / 失败 {tot['fail']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
