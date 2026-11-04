# -*- coding: utf-8 -*-
"""整理轨 2026-10-18 引用反查（只读）：候选文件被工作区内哪些文本引用。

用途：工作区结构整理阶段 0。移动文件前必须知道谁引用了它——被引用的文件移动后
需要同步修链（参考 04_审核记录/引用断链体检_20261007.md 与 引用存在性体检_根目录_20261007.md 的方法）。
不移动、不修改任何文件。

匹配两种形态：
  1) 裸文件名（如 `AGENTS.md`、`202609281725`）
  2) 含目录的相对路径片段（如 `06_Prompt/01_交接胶囊/**/*.md`、`./03_distilled/...`）
排除：.git / _私密_勿入库 / node_modules / 01_原始素材 内的海量素材文本（HTML 快照等，
        用 --include-raw 才纳入）；文件自引用跳过。

用法:
  python -X utf8 tools/refcheck_20261018.py --targets root 06_Prompt
  python -X utf8 tools/refcheck_20261018.py --targets root --include-raw
"""
import argparse
import os
import sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"

TEXT_EXT = (".md", ".txt", ".json", ".csv", ".html", ".htm", ".js", ".py",
            ".ps1", ".yaml", ".yml", ".xml", ".cfg")

SKIP_DIRS = {".git", "_私密_勿入库", "node_modules", "__pycache__",
             ".tmp_imgedit", "AccioWork_MVP", "gemini_skills_upload"}

# 01_原始素材 默认跳过：内含大量平台 HTML 快照，裸文件名匹配噪音极高
RAW_DIR = "01_原始素材"


def iter_text_files(include_raw):
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        top = rel.split(os.sep)[0]
        if top in SKIP_DIRS:
            dirnames[:] = []
            continue
        if not include_raw and top == RAW_DIR:
            dirnames[:] = []
            continue
        for fn in filenames:
            if fn.lower().endswith(TEXT_EXT):
                yield os.path.join(dirpath, fn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", nargs="+", default=["root", "06_Prompt"])
    ap.add_argument("--include-raw", action="store_true")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    # 收集候选文件名
    targets = {}
    for t in args.targets:
        d = ROOT if t == "root" else os.path.join(ROOT, t)
        for fn in sorted(os.listdir(d)):
            p = os.path.join(d, fn)
            if os.path.isfile(p):
                targets[fn] = os.path.relpath(p, ROOT)

    # 预读所有文本文件（限制单文件 2MB，防 HTML 快照炸内存）
    corpus = []
    for p in iter_text_files(args.include_raw):
        try:
            if os.path.getsize(p) > 2 << 20:
                continue
            with open(p, "r", encoding="utf-8", errors="ignore") as fh:
                corpus.append((os.path.relpath(p, ROOT), fh.read()))
        except OSError:
            pass

    print(f"# 候选 {len(targets)} 个文件；语料 {len(corpus)} 个文本（include_raw={args.include_raw}）")
    for fn in sorted(targets):
        refs = []
        for relpath, text in corpus:
            if relpath == targets[fn]:
                continue  # 自引用跳过
            if fn in text:
                refs.append(relpath)
        if refs:
            print(f"\n## {fn}  <- 被 {len(refs)} 个文件引用")
            for r in refs[:12]:
                print(f"   {r}")
            if len(refs) > 12:
                print(f"   ...另有 {len(refs)-12} 个")
        else:
            print(f"\n## {fn}  <- 无引用")


if __name__ == "__main__":
    main()
