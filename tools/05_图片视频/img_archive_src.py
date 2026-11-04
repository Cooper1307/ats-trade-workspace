"""把「已转出同名 .jpg」的 AVIF/WEBP 原图归拢到同级 _原始图备份/ 子目录。

安全规则:
- 只移动同目录存在 <同名>.jpg 的 .avif/.webp（即已转换过，JPG 是可用副本）。
- 没转换过的原图保留原位，并在报告中单独列出 —— 绝不弄丢唯一副本。
- 目标已存在同名文件 → COLLISION 跳过，不覆盖。
- 递归扫描，自动跳过 _ 开头的工作子目录（_原始图备份 / _重复待删 等）。

用法:
    python -X utf8 tools/05_图片视频/img_archive_src.py <目录或glob> [--go]
    默认干跑，--go 实际移动。中文路径用 ASCII 通配符（Python glob 支持中间段通配）。
    例:
    python -X utf8 tools/05_图片视频/img_archive_src.py "d:\\MyData\\projects\\01-*\\07_*\\01_*\\*\\产品发布素材" --go
"""
import glob
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC_EXT = (".avif", ".webp")
SKIP_DIR_PREFIX = "_"


def main():
    args = sys.argv[1:]
    go = "--go" in args
    pats = [a for a in args if not a.startswith("--")]
    if not pats:
        print(__doc__)
        return 1

    roots = sorted({h for p in pats for h in glob.glob(p) if os.path.isdir(h)})
    if not roots:
        print("未命中任何目录")
        return 1
    print(f"根目录 {len(roots)} 个  模式: {'实际移动' if go else '干跑'}\n" + "=" * 100)

    tot_moved = tot_keep = 0
    for root in roots:
        print(f"\n### 根: {root}")
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [x for x in dirnames if not x.startswith(SKIP_DIR_PREFIX)]
            movable, keep = [], []
            for fn in filenames:
                if os.path.splitext(fn)[1].lower() not in SRC_EXT:
                    continue
                twin = os.path.splitext(fn)[0] + ".jpg"
                (movable if os.path.exists(os.path.join(dirpath, twin)) else keep).append(fn)
            if not movable and not keep:
                continue
            rel = os.path.relpath(dirpath, root)
            tag = "." if rel == "." else rel
            if movable:
                print(f"  [{tag}] 可归拢 {len(movable)} 张:")
                for fn in movable:
                    print(f"    -> {fn}")
            if keep:
                print(f"  [{tag}] ⚠ 未转换、保留原位 {len(keep)} 张:")
                for fn in keep:
                    print(f"    -- {fn}")
            tot_keep += len(keep)

            if go and movable:
                bak = os.path.join(dirpath, "_原始图备份")
                os.makedirs(bak, exist_ok=True)
                for fn in movable:
                    src = os.path.join(dirpath, fn)
                    dst = os.path.join(bak, fn)
                    if os.path.exists(dst):
                        print(f"    COLLISION {fn}")
                        continue
                    shutil.move(src, dst)
                    tot_moved += 1

    print("\n" + "=" * 100)
    if go:
        print(f"汇总: 实际归拢 {tot_moved} 张到 _原始图备份/ ｜ 未转换保留原位 {tot_keep} 张")
    else:
        print(f"汇总(干跑): 可归拢见上 ｜ 未转换保留原位 {tot_keep} 张 ｜ 加 --go 执行")
    return 0


if __name__ == "__main__":
    sys.exit(main())
