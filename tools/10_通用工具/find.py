# -*- coding: utf-8 -*-
"""find.py -- 低成本检索封装（token 友好版）。

设计目标：压制大目录搜索的爆炸式输出，把"先查索引、再降级 grep、结果封顶"
的最佳实践固化成一个命令，避免每次会话手滑把 8328 个文件的 01_原始素材 全量 dump 进上下文。

两层检索：
  1) 索引优先：先在各目录的 00_索引.md（若有）里匹配，体积小、命中即停。
  2) 正文降级：索引没命中时，递归扫文本，但默认跳过超大大目录
     （01_原始素材 / 00_Inbox / 05_归档），除非显式 --deep。
     命中行数封顶（默认 40），超出只报"还有 N 条"。

用法：
    python -X utf8 tools/find.py "关键词"
    python -X utf8 tools/find.py "Fabián" --top 20
    python -X utf8 tools/find.py "控制板" --deep      # 含大目录
    python -X utf8 tools/find.py "HS 编码" --index-only  # 只看索引

退出码：0 = 命中；1 = 没命中。记账只输出结论，不打印文件内容本身以外的东西。
"""

import os
import re
import sys

from scope_common import project_root

ROOT = project_root()
# 默认跳过的超大大目录（文件数 > 2000），除非 --deep
HEAVY_DIRS = {"01_原始素材", "00_Inbox", "05_归档"}
TEXT_EXTS = {".md", ".txt", ".py", ".js", ".json", ".csv", ".tsv", ".html", ".css", ".yaml", ".yml"}
INDEX_NAME = "00_索引.md"


def iter_text_files(base, deep=False):
    for dirpath, dirnames, filenames in os.walk(base):
        # 跳过 .git / 工具缓存等
        dirnames[:] = [d for d in dirnames if not d.startswith(".git") and d != "node_modules"]
        top = os.path.relpath(dirpath, ROOT)
        first = top.split(os.sep)[0] if top != "." else ""
        if not deep and first in HEAVY_DIRS:
            dirnames[:] = []  # 不再下钻
            continue
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() in TEXT_EXTS:
                yield os.path.join(dirpath, fn)


def search_in_file(path, pat, top):
    hits = []
    try:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            for i, line in enumerate(fh, 1):
                if pat.search(line):
                    hits.append((i, line.rstrip("\n")))
                    if len(hits) >= top:
                        break
    except OSError:
        return hits
    return hits


def find_indexes(base):
    res = []
    for dirpath, _, filenames in os.walk(base):
        if INDEX_NAME in filenames:
            res.append(os.path.join(dirpath, INDEX_NAME))
    return res


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    keyword = args[0]
    top = 40
    deep = "--deep" in args
    index_only = "--index-only" in args
    if "--top" in args:
        idx = args.index("--top")
        try:
            top = int(args[idx + 1])
        except (IndexError, ValueError):
            pass
    pat = re.compile(re.escape(keyword), re.IGNORECASE)

    total = 0
    # 第一层：索引优先
    indexes = find_indexes(ROOT)
    print(f"# 关键词「{keyword}」· 命中封顶 {top} 行/层")
    if indexes:
        print(f"## 索引层（{len(indexes)} 个 00_索引.md）")
        for idxp in indexes:
            rel = os.path.relpath(idxp, ROOT)
            for ln, text in search_in_file(idxp, pat, top):
                total += 1
                print(f"  {rel}:{ln}: {text[:160]}")
                if total >= top:
                    break
            if total >= top:
                break
        if total:
            print(f"  → 索引层命中 {total} 行，已封顶。")
        else:
            print("  索引层无命中，降级正文。")

    if index_only:
        return 0 if total else 1

    # 第二层：正文降级
    print("## 正文层（默认跳过超大目录，--deep 关闭）")
    counted = 0
    scanned = 0
    for path in iter_text_files(ROOT, deep=deep):
        scanned += 1
        hits = search_in_file(path, pat, top)
        for ln, text in hits:
            counted += 1
            rel = os.path.relpath(path, ROOT)
            print(f"  {rel}:{ln}: {text[:160]}")
            if counted >= top:
                break
        if counted >= top:
            break
    if counted:
        print(f"  → 正文层再命中 {counted} 行（扫了 {scanned} 个文件），已封顶。")
    else:
        print(f"  → 正文层无命中（扫了 {scanned} 个文件）。")
    return 0 if (total + counted) else 1


if __name__ == "__main__":
    sys.exit(main())
