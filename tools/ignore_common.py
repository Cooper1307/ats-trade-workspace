# -*- coding: utf-8 -*-
"""合并 .gitignore + .ignore 的 gitignore 语义匹配，供索引/扫描脚本跳过冗余文件。

本工作区原则：IDE 缓存、系统缓存、AI 编码助手目录、依赖/构建产物都既不进 Git，
也不该被本工作区的索引/扫描工具（folder_budget / workspace_inventory / ux_verify 等）
扫进结果。Git 与 ripgrep/fd 各自读 .gitignore / .ignore 自动尊重，但本工作区自研 Python
脚本不读这两份文件——本模块补足这最后一环：脚本遍历前 load() 一次，遍历时对相对仓库根
的路径调用 is_ignored() 跳过，等价于 Git 与 ripgrep 行为。

匹配语义（自实现最小集，覆盖本任务涉及的规则）：
  - `#` 注释 / 空行跳过
  - `!` 前缀 = 反忽略（最后一条匹配生效，反忽略优先）
  - 尾 `/` = 目录限定（匹配目录本身及其下所有内容）
  - 前导 `/` = 锚定仓库根；否则相对任意层级匹配
  - `**` 任意层、`*` 非斜杠、`?` 单字符
pathspec 未安装，故自实现；若日后安装可平滑替换。
"""

import os
import re

# tools/ 的上两级 = 仓库根（07_外贸业务），与 scope_common.project_root() 等价
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_IGNORE_FILES = (".gitignore", ".ignore")

# 内置：Git 内部目录与镜像目录不该被索引工具扫描（非业务文件）
_BUILTIN = (".git", ".accio")


def _parse_line(line):
    """返回 (negated, pattern) 或 None（注释/空行）。"""
    s = line.strip()
    if not s or s.startswith("#"):
        return None
    negated = False
    if s.startswith("!"):
        negated = True
        s = s[1:].strip()
    if not s:
        return None
    # git 语义：前导反斜杠转义后续字面字符（如 \#*\# 表示字面 # 开头，否则会被当注释）
    if s.startswith("\\"):
        s = s[1:]
    return negated, s


def _to_regex(pattern):
    """单条 gitignore 模式 → 编译正则。见模块 docstring 的语义约定。"""
    anchored = pattern.startswith("/")
    if anchored:
        pattern = pattern[1:]
    dir_only = pattern.endswith("/")
    if dir_only:
        pattern = pattern[:-1]
    if not pattern:
        return re.compile(r"(?!x)x")  # 永远不匹配

    out = []
    i, n = 0, len(pattern)
    while i < n:
        c = pattern[i]
        if c == "[":
            # 字符类（gitignore 与正则兼容：匹配其中任一字符），原样保留
            j = i + 1
            while j < n and pattern[j] != "]":
                j += 1
            if j < n:
                out.append(pattern[i:j + 1])
                i = j + 1
                continue
            out.append(re.escape(c))
            i += 1
            continue
        if c == "*":
            if i + 1 < n and pattern[i + 1] == "*":
                # ** 系列
                if i + 2 < n and pattern[i + 2] == "/":
                    out.append("(?:.*/)?")  # **/xxx 或 a/**/b 的 **/ 前缀
                    i += 3
                    continue
                # 末尾或孤立 **：前面的 / 已由普通字符输出，这里只补 .*
                out.append(".*")
                i += 2
                continue
            out.append("[^/]*")  # 单 *
            i += 1
            continue
        if c == "?":
            out.append("[^/]")
            i += 1
            continue
        out.append(re.escape(c))
        i += 1

    body = "".join(out)
    if dir_only:
        suffix = r"(?:/.*)?$"  # 目录本身或目录下任意
    else:
        suffix = r"$"
    if anchored:
        regex = "^" + body + suffix
    else:
        regex = r"(?:^|/)" + body + suffix
    return re.compile(regex)


def _compile_file(fp):
    """读一个忽略文件，返回 [(negated, regex), ...]（按文件内出现顺序）。"""
    rules = []
    try:
        with open(fp, encoding="utf-8") as fh:
            for line in fh:
                parsed = _parse_line(line)
                if parsed is None:
                    continue
                negated, pat = parsed
                rules.append((negated, _to_regex(pat)))
    except FileNotFoundError:
        pass
    return rules


_compiled = None  # 全局编译缓存


def load(root=None):
    """读仓库根 .gitignore 与 .ignore，编译规则（幂等，遍历脚本启动调用一次）。

    顺序：先 .gitignore 后 .ignore（两者里的反忽略规则按各自位置参与「最后匹配生效」）。
    文件缺失则跳过，不报错。
    """
    global _compiled
    root = root or _ROOT
    rules = []
    for fname in _IGNORE_FILES:
        fp = os.path.join(root, fname)
        rules.extend(_compile_file(fp))
    _compiled = rules
    return rules


def is_ignored(rel_path, root=None):
    """rel_path 为相对仓库根的路径（与 git 一致，用 '/' 分隔）。

    被任意正向规则匹配且未被后续反忽略覆盖 → 返回 True。
    内置跳过 .git / .accio（Git 内部与镜像目录，非业务文件）。
    """
    rel = rel_path.replace(os.sep, "/").strip("/")
    if not rel:
        return False
    base = rel.split("/")[0]
    if base in _BUILTIN:
        return True

    if _compiled is None:
        load(root)

    last = False
    for negated, rx in _compiled:
        if rx.search(rel):
            last = not negated
    return last


if __name__ == "__main__":
    load()
    import sys
    # 命令行自测：python -X utf8 ignore_common.py <相对路径> ...
    for arg in sys.argv[1:]:
        print("%-50s %s" % (arg, "IGNORE" if is_ignored(arg) else "keep"))
