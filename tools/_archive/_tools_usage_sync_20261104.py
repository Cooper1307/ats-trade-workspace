# -*- coding: utf-8 -*-
"""同步已移动 tools 脚本内部 docstring 的运行示例路径（只改 .py，不动 md）。"""
import csv
import os
import sys
import ast

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
MAP = "04_审核记录/01_体检/_tools_split_20261104_map.csv"
GO = "--go" in sys.argv


def main():
    with open(os.path.join(ROOT, MAP.replace('/', os.sep)), encoding='utf-8-sig') as fh:
        rows = list(csv.reader(fh))[1:]
    # old basename -> new relative path (forward slash)
    mapping = {}
    for r in rows:
        if len(r) < 2:
            continue
        old, new = r[0], r[1]
        if not old.startswith('tools/'):
            continue
        name = os.path.basename(old)
        mapping[name] = new.replace('\\', '/')

    changed = []
    for root, _dirs, files in os.walk(os.path.join(ROOT, 'tools')):
        for f in files:
            if not f.endswith('.py'):
                continue
            p = os.path.join(root, f)
            try:
                src = open(p, encoding='utf-8').read()
            except (UnicodeDecodeError, OSError):
                continue
            out = src
            for name, newrel in mapping.items():
                for sep in ('/', '\\'):
                    out = out.replace('tools' + sep + name, newrel.replace('/', sep))
            if out == src:
                continue
            try:
                ast.parse(out)
            except SyntaxError:
                print('  SKIP_SYNTAX', os.path.relpath(p, ROOT)); continue
            changed.append(os.path.relpath(p, ROOT))
            if GO:
                with open(p, 'w', encoding='utf-8', newline='') as fh:
                    fh.write(out)
    print(f"{'[apply]' if GO else '[dry-run]'} 需同步 {len(changed)} 个 .py")
    for c in changed:
        print('  ' + c)


if __name__ == '__main__':
    main()
