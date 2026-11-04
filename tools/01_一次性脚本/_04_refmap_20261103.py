# -*- coding: utf-8 -*-
"""04_审核记录 分包前置：逐文件统计「现役引用」，输出保留/待分包两份清单（只读）。"""
import os, subprocess

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
BASE = "04_审核记录"

# 历史/镜像来源：不算阻断
HIST_EXCL = (
    '.accio/', '.codebuddy/CHANGELOG.md', '.codebuddy/memory/', '.codebuddy/plans/',
    '.workbuddy', '.workbuddy-ai', '05_归档/', '照录',
    '04_审核记录/00_索引.md', 'tools/_archive/',
    # —— 名录快照/AI上下文/备份：内含全量文件名，但不是真实依赖 ——
    '00_Inbox/PI制作1-', '07_工作台/backup/', '00_Inbox/未整理/ATS工作台备份_',
    '.codebuddy/automations/', 'tools/01_一次性脚本/_reorg_20261101.py',
    # —— 同域(04_审核记录内部)互相提及：移动后由新索引覆盖，不算跨域阻断 ——
    '04_审核记录/',
)

def live_refs(name):
    p = subprocess.run(
        ["git", "-c", "core.quotepath=false", "grep", "-I", "-l", "--fixed-strings", "--", name,
         "--", "*.md", "*.py", "*.json", "*.txt", "*.csv", "*.jsonl"],
        cwd=ROOT, capture_output=True, text=True)
    files = [x for x in (p.stdout or "").splitlines() if x.strip()]
    live = [x for x in files if not any(e in x.replace("\\", "/") for e in HIST_EXCL)]
    return live

def group_of(name):
    base = name
    if base.startswith("悍象"):
        return "04_悍象PA"
    if base.endswith("_审核.md") or base.startswith("上架审核"):
        return "02_审核"
    for pre in ("报告_", "方案_", "报告一", "整理_", "供应商背调", "欧洲九大背调"):
        if base.startswith(pre):
            return "03_报告与方案"
    for pre in ("引用存在性体检", "引用断链体检", "文件结构与依赖体检", "文件名体检",
                "refcheck_", "map_images", "可用性评估报告", "工作区清理",
                "归档实测事实底稿", "清单_工作区_存档与建档待办", "C盘垃圾扫描报告"):
        if base.startswith(pre):
            return "01_体检"
    return "05_经营与发品"

def main():
    entries = sorted(os.listdir(os.path.join(ROOT, BASE)))
    files = [e for e in entries if os.path.isfile(os.path.join(ROOT, BASE, e)) and e != "00_索引.md"]
    dirs = [e for e in entries if os.path.isdir(os.path.join(ROOT, BASE, e))]
    print(f"根层文件 {len(files)} 个，子目录 {len(dirs)} 个: {dirs}\n")

    keep, move = [], []
    for f in files:
        refs = live_refs(f)
        if refs:
            keep.append((f, refs))
        else:
            move.append((f, group_of(f)))

    print(f"=== A. 保留根层（现役引用>{0}）：{len(keep)} 件 ===")
    for f, refs in keep:
        print(f"  {f}   <- {len(refs)} 处: {', '.join(refs[:3])}{' …' if len(refs) > 3 else ''}")

    print(f"\n=== B. 待分包（零现役引用）：{len(move)} 件 ===")
    from collections import defaultdict
    g = defaultdict(list)
    for f, grp in move:
        g[grp].append(f)
    for grp in sorted(g):
        print(f"  [{grp}] {len(g[grp])} 件")
        for f in g[grp]:
            print(f"      {f}")

    print(f"\n合计：保留 {len(keep)} + 移动 {len(move)} = {len(keep) + len(move)}（根层文件 {len(files)}）")

if __name__ == '__main__':
    main()
