# -*- coding: utf-8 -*-
"""只读：统计每个 SKILL.md 的 frontmatter description 字符数，列出 >120 的。

用于 token 降本：只压缩明显超长的（>120 字）description，短于 120 的已合规，不改。
不修改任何文件。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from scope_common import project_root  # noqa: E402

ROOT = project_root()
SKILLS = os.path.join(ROOT, ".codebuddy", "skills")


def extract_desc(text):
    # 稳健：直接搜 description 字段，边界 = 下一个非空白开头的行 / frontmatter 结束 / 文本结束
    m = re.search(r"description:\s*(.*?)(?=\n\S|\n---|\Z)", text, re.S)
    if not m:
        return None
    desc = m.group(1)
    desc = desc.replace(">-", "").replace("|", "")
    desc = re.sub(r"\n\s+", " ", desc).strip().strip("\"'")
    return desc


def main():
    rows = []
    no_desc = 0
    for d in sorted(os.listdir(SKILLS)):
        p = os.path.join(SKILLS, d, "SKILL.md")
        if not os.path.isfile(p):
            continue
        try:
            txt = open(p, encoding="utf-8-sig").read()
        except OSError:
            continue
        desc = extract_desc(txt)
        if desc is None:
            no_desc += 1
            continue
        n = len(desc)
        rows.append((n, d, desc))
    rows.sort(reverse=True)
    print(f"有description: {len(rows)}，无frontmatter/无description: {no_desc}")
    print(f"超120字: {sum(1 for r in rows if r[0] > 120)}，最长: {rows[0][0] if rows else 0}")
    for n, d, desc in rows[:15]:
        print(f"{n}\t{d}\t{desc[:40]}")


if __name__ == "__main__":
    main()
