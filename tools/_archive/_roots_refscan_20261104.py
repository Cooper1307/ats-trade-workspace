# -*- coding: utf-8 -*-
"""精确复扫：已移动文件的旧完整路径（如 04_审核记录/xxx.md）在现役文档中的残留。"""
import csv
import os
import subprocess

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
MAP = "04_审核记录/01_体检/_roots_split_20261104_map.csv"
# 历史/镜像/名录快照：不算现役断链
EXCL = ('.accio/', '.codebuddy/CHANGELOG.md', '.codebuddy/memory/', '.codebuddy/plans/',
        '.workbuddy', '05_归档/', '07_工作台/backup/', 'ATS工作台备份_',
        '00_Inbox/PI制作1-', '04_审核记录/01_体检/引用存在性体检_',
        '04_审核记录/01_体检/引用更新清单_', '04_审核记录/01_体检/文件结构与依赖体检_',
        '04_审核记录/01_体检/工作区清理_', '04_审核记录/整理_工作区结构_')


def main():
    with open(os.path.join(ROOT, MAP.replace('/', os.sep)), encoding='utf-8-sig') as fh:
        rows = list(csv.reader(fh))[1:]
    hits = []
    for r in rows:
        if len(r) < 2:
            continue
        old = r[0]
        for sep in ('/', '\\'):
            p = subprocess.run(["git", "-c", "core.quotepath=false", "grep", "-I", "-n",
                                "--fixed-strings", "--", old.replace('/', sep),
                                "--", "*.md", "*.py", "*.json", "*.csv"],
                               cwd=ROOT, capture_output=True, text=True)
            for line in (p.stdout or "").splitlines():
                src = line.split(':', 1)[0]
                if any(e in src.replace("\\", "/") for e in EXCL):
                    continue
                if line not in hits:
                    hits.append(line)
    print(f"移动 {len(rows)} 件；旧完整路径现役残留 {len(hits)} 处\n")
    for h in hits:
        print("  " + (h if len(h) < 230 else h[:230]))


if __name__ == '__main__':
    main()
