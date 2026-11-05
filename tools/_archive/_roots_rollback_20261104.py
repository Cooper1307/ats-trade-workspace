# -*- coding: utf-8 -*-
"""回滚批 3 中 00_Inbox 的移动（照录链互引/红线引用清单/并发脚本硬编码 → 强耦合豁免）。"""
import csv
import os
import subprocess
import sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
MAP = "04_审核记录/01_体检/_roots_split_20261104_map.csv"
GO = "--go" in sys.argv


def main():
    with open(os.path.join(ROOT, MAP.replace('/', os.sep)), encoding='utf-8-sig') as fh:
        rows = list(csv.reader(fh))[1:]
    targets = [r for r in rows if len(r) >= 2 and r[0].startswith('00_Inbox/')]
    print(f"待回滚 {len(targets)} 件（仅 00_Inbox）")
    ok = skip = 0
    for old, new, *_ in targets:
        src = os.path.join(ROOT, new.replace('/', os.sep))
        dst = os.path.join(ROOT, old.replace('/', os.sep))
        if not os.path.isfile(src):
            print("  MISS ", new); skip += 1; continue
        if os.path.exists(dst):
            print("  EXIST", old); skip += 1; continue
        if GO:
            p = subprocess.run(["git", "ls-files", "--", new], cwd=ROOT, capture_output=True, text=True)
            if (p.stdout or "").strip():
                subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--", new, old],
                               cwd=ROOT, check=True)
            else:
                os.rename(src, dst)
        ok += 1
        print(("  GO   " if GO else "  DRY  ") + old)
    print(f"{'[apply]' if GO else '[dry-run]'} 回滚 {ok} 跳过 {skip}")
    if GO:
        base = os.path.join(ROOT, '00_Inbox')
        print("回滚后根层文件 =", len([f for f in os.listdir(base) if os.path.isfile(os.path.join(base, f))]))


if __name__ == '__main__':
    main()
