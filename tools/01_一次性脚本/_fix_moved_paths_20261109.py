# -*- coding: utf-8 -*-
"""搬完文件后，把现役文档里的旧路径改成新路径。

不靠「计划里的分组」，而是扫当前实际位置反推——搬了几轮也不会错。

用法：
    python -X utf8 tools/_fix_moved_paths_20261109.py --base 09_阿里后台AI知识库
    python -X utf8 tools/_fix_moved_paths_20261109.py --base 09_阿里后台AI知识库 --go

只改带完整目录前缀的形态（`<base>/<文件名>` → `<base>/<子目录>/<文件名>`）。
照录件、红线区、归档、治理报告、名录快照、状态基线、主数据、存档一律跳过
——那些提到旧名字是「当时的记录」，改了反而失真。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scope_common import project_root, is_history, is_redline

ROOT = project_root()
TEXT_EXT = (".md", ".py", ".json", ".csv", ".tsv", ".txt", ".ps1")
SNAPSHOT = ("目录整理_", "改名_", "16_bilingual_glossary_kb.md", "ATS_KB_Publish_",
            "_临时_kb", "AGS_KB_Publish_")


def skip(path):
    p = path.replace("\\", "/")
    return (is_history(p) or is_redline(p)
            or any(s in p for s in SNAPSHOT)
            or "/01_体检/" in p
            or "shop_status_" in p
            or p.endswith("data/ats_master.json")
            or p.endswith("todo_archive.md")
            or p.endswith("00_索引_存档.md")
            or p.endswith("AGENTS.full.md")
            or p.startswith("tools/refcheck_")
            or p.startswith("tools/01_一次性脚本/")
            or p.startswith("tools/_archive/")
            or p.startswith("设计文件/")      # 别的会话正在改名分组，2026-11-09 不碰
            or p.startswith("06_Prompt/"))


def main():
    base = None
    if "--base" in sys.argv:
        base = sys.argv[sys.argv.index("--base") + 1]
    if not base:
        print("要指定 --base，例如 --base 09_阿里后台AI知识库")
        return 1
    go = "--go" in sys.argv

    # 扫当前实际位置：文件名 → 相对 base 的目录（空 = 根层）
    moved = {}
    for cur, dirs, files in os.walk(os.path.join(ROOT, base)):
        dirs[:] = [d for d in dirs if d not in ("__pycache__",)]
        for f in files:
            rel = os.path.relpath(os.path.join(cur, f), os.path.join(ROOT, base))
            sub = os.path.dirname(rel).replace("\\", "/")
            if sub:
                moved.setdefault(f, set()).add(sub)

    pairs = [(f"{base}/{f}", f"{base}/{sorted(s)[0]}/{f}")
             for f, s in moved.items() if len(s) == 1]
    print(f"{base}：{len(pairs)} 个文件已挪进子目录，准备改引用。")

    hits = []
    for cur, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in
                   (".git", "node_modules", "__pycache__", ".git_old_20260921")]
        for fn in files:
            if not fn.lower().endswith(TEXT_EXT):
                continue
            p = os.path.join(cur, fn)
            rel = os.path.relpath(p, ROOT).replace("\\", "/")
            if skip(rel):
                continue
            try:
                txt = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            new = txt
            n = 0
            for old, dst in pairs:
                if old in new:
                    n += new.count(old)
                    new = new.replace(old, dst)
            if new != txt:
                hits.append((rel, n))
                if go:
                    open(p, "w", encoding="utf-8", newline="").write(new)

    print(f"{'已改' if go else '待改'} {len(hits)} 个引用方，共 {sum(n for _, n in hits)} 处：")
    for rel, n in sorted(hits, key=lambda x: -x[1])[:15]:
        print(f"  {n:4d}  {rel}")
    if not go:
        print("\n干跑结束。加 --go 执行。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
