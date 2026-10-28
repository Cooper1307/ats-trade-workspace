# -*- coding: utf-8 -*-
"""整理轨 2026-10-18 只读扫描：枚举根目录单层文件 + 06_Prompt 单层文件。

用途：工作区结构整理阶段 0（只读）。输出 文件名/大小/mtime/MD5，供人工判定性质与重复关系。
不移动、不修改、不删除任何文件。

用法:
  python -X utf8 tools/root_scan_20261018.py            # 根目录
  python -X utf8 tools/root_scan_20261018.py 06_Prompt  # 指定目录
"""
import hashlib
import os
import sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"


def md5_file(path, chunk=1 << 20):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def scan(sub):
    target = os.path.join(ROOT, sub) if sub else ROOT
    rows = []
    for fn in sorted(os.listdir(target)):
        p = os.path.join(target, fn)
        if not os.path.isfile(p):
            continue
        try:
            sz = os.path.getsize(p)
            h = md5_file(p)
            import datetime
            mt = datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M")
        except OSError as e:
            rows.append((fn, -1, "ERR", str(e)))
            continue
        rows.append((fn, sz, mt, h))
    print(f"### {sub or '(root)'}  files={len(rows)}")
    for fn, sz, mt, h in rows:
        print(f"{sz:>10}  {mt}  {h}  {fn}")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    for sub in sys.argv[1:] or [""]:
        scan(sub)
