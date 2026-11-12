# -*- coding: utf-8 -*-
"""只读：查 tools 脚本 import 到的第三方包，在本机装了哪个版本。"""

import os
import re
import sys
from collections import defaultdict
from importlib import metadata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "tools")

STD = {
    "os", "sys", "re", "json", "csv", "time", "subprocess", "shutil", "hashlib",
    "argparse", "collections", "pathlib", "datetime", "io", "glob", "ast", "typing",
    "importlib", "textwrap", "itertools", "math", "random", "tempfile", "traceback",
    "fnmatch", "unicodedata", "base64", "urllib", "html", "copy", "stat", "enum",
    "functools", "warnings", "contextlib", "string", "socket", "threading", "platform",
    "locale", "operator", "struct", "zipfile", "ctypes", "dataclasses", "uuid",
    "sqlite3", "ssl", "concurrent", "unittest",
}
# 本工作区自己的模块，不是第三方包
LOCAL = {"scope_common", "who_mentions", "pdf_draw_zh", "render_ec500_diagram",
         "dwg_dxf_render", "libredwg", "wa_txt_to_csv", "folder_budget",
         "token_budget", "check_unsaved"}

# import 名 → PyPI 包名
PKG = {
    "PIL": "Pillow", "fitz": "PyMuPDF", "pymupdf": "PyMuPDF",
    "cv2": "opencv-python", "docx": "python-docx",
    "openpyxl": "openpyxl", "reportlab": "reportlab", "ezdxf": "ezdxf",
    "numpy": "numpy", "requests": "requests", "scrapling": "scrapling",
    "xlrd": "xlrd", "olefile": "olefile", "xlwt": "xlwt", "xlutils": "xlutils",
}

hits = defaultdict(lambda: {"count": 0, "files": set()})
for cur, dirs, files in os.walk(TOOLS):
    dirs[:] = [d for d in dirs if d not in ("_archive", "__pycache__", "tests")]
    for f in files:
        if not f.endswith(".py"):
            continue
        p = os.path.join(cur, f)
        try:
            s = open(p, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for m in re.finditer(r"^(?:from|import)\s+([A-Za-z_][A-Za-z0-9_]*)", s, re.M):
            name = m.group(1)
            if name in STD or name in LOCAL or name.startswith("_"):
                continue
            hits[name]["count"] += 1
            hits[name]["files"].add(os.path.relpath(p, ROOT).replace("\\", "/"))

print("第三方 import（按出现次数）：")
for name in sorted(hits, key=lambda n: -hits[n]["count"]):
    h = hits[name]
    pkg = PKG.get(name, name)
    try:
        ver = metadata.version(pkg)
    except metadata.PackageNotFoundError:
        ver = "未安装/本地模块"
    print(f"  {name:<18} {h['count']:>3} 处  → {pkg:<16} {ver}")
    print(f"      例：{sorted(h['files'])[0]}")
