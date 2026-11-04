# -*- coding: utf-8 -*-
"""复扫：已移动 tools 文件的旧路径在现役文档中的残留（只读）。"""
import csv
import os
import subprocess

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
MAP = "04_审核记录/01_体检/_tools_split_20261104_map.csv"
EXCL = ('.accio/', '.codebuddy/CHANGELOG.md', '.codebuddy/memory/', '.codebuddy/plans/',
        '.workbuddy', '05_归档/', '照录', '07_工作台/backup/', 'ATS工作台备份_',
        '00_Inbox/PI制作1-', '04_审核记录/01_体检/引用存在性体检_',
        '04_审核记录/01_体检/引用更新清单_', '04_审核记录/01_体检/文件结构与依赖体检_',
        '04_审核记录/01_体检/工作区清理_', '04_审核记录/03_报告与方案/整理_工作区结构_')

def main():
    with open(os.path.join(ROOT, MAP.replace('/', os.sep)), encoding='utf-8-sig') as fh:
        rows = list(csv.reader(fh))[1:]
    names = sorted({os.path.basename(r[0]) for r in rows if r})
    hits = []
    for name in names:
        for pat in ("tools/" + name, "tools\\" + name):
            p = subprocess.run(["git", "-c", "core.quotepath=false", "grep", "-I", "-n",
                                "--fixed-strings", "--", pat, "--", "*.md", "*.py", "*.json", "*.ps1"],
                               cwd=ROOT, capture_output=True, text=True)
            for line in (p.stdout or "").splitlines():
                src = line.split(':', 1)[0]
                if any(e in src.replace("\\", "/") for e in EXCL):
                    continue
                if line not in hits:
                    hits.append(line)
    print(f"已移动 {len(names)} 个文件；旧路径现役残留 {len(hits)} 处\n")
    for h in hits:
        s = h if len(h) < 200 else h[:200]
        print("  " + s)

if __name__ == '__main__':
    main()
