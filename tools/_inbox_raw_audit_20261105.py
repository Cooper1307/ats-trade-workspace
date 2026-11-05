# -*- coding: utf-8 -*-
"""00_Inbox 与 01_原始素材 基线 + 脏数据扫描（只读）。

判定标准（写入报告，逐条可复跑）：
  D1 零字节文件        → 无效数据（`__init__.py` 除外）
  D2 同目录同 MD5 ≥2   → 重复项（保留一份，其余标 `_重复副本`，不删）
  D3 失效引用          → md 中反引号包裹的路径在磁盘不存在
  D4 命名格式错误      → 含连续空格 / 全角空格 / 首尾空格 / 非法字符 <>:"|?*
  D5 md 缺 H1 标题     → 结构不完整
  D6 过期候选          → 文件名含 待确认/临时/_tmp/草稿/旧/wip 且 mtime > 30 天
  D7 索引缺登          → 01_原始素材 一级目录/一级文件未在该域索引中出现

用法：python -X utf8 tools/_inbox_raw_audit_20261105.py [--json]
"""
import hashlib
import json
import os
import re
import sys
import time

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
INBOX = os.path.join(ROOT, "00_Inbox")
RAW = os.path.join(ROOT, "01_原始素材")
AS_JSON = "--json" in sys.argv

STALE_MARK = re.compile(r"(待确认|临时|_tmp|草稿|旧版|wip)", re.I)
BAD_NAME = re.compile(r'( {2,}|\u3000|^ | $|[<>:"|?*])')
NOW = time.time()


def md5(p):
    try:
        h = hashlib.md5()
        with open(p, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return ""


def scan_inbox():
    files = []
    for cur, dirs, fs in os.walk(INBOX):
        dirs[:] = [d for d in dirs if d not in ("__pycache__",)]
        for f in fs:
            p = os.path.join(cur, f)
            rel = os.path.relpath(p, ROOT)
            try:
                sz = os.path.getsize(p)
                mt = os.path.getmtime(p)
            except OSError:
                continue
            files.append({"rel": rel, "name": f, "dir": os.path.dirname(rel),
                          "size": sz, "mtime": mt, "ext": os.path.splitext(f)[1].lower()})
    return files


def dup_groups(files):
    by = {}
    for f in files:
        if f["size"] == 0 or f["size"] > 20 * 1024 * 1024:
            continue
        by.setdefault((f["dir"], md5(os.path.join(ROOT, f["rel"]))), []).append(f["rel"])
    return [(k[0], k[1], v) for k, v in by.items() if len(v) >= 2 and k[1]]


def bad_refs(files):
    """md 中反引号路径 → 磁盘不存在。只校验看起来像路径的片段。"""
    out = []
    for f in files:
        if f["ext"] != ".md":
            continue
        p = os.path.join(ROOT, f["rel"])
        try:
            txt = open(p, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for m in re.finditer(r"`([^`\n]{4,200})`", txt):
            cand = m.group(1).strip()
            if any(c in cand for c in "*<>") or cand.startswith(("http", "python", "git", "node", "powershell")):
                continue
            if not re.search(r"\.(md|json|xlsx|csv|pdf|png|jpg|jpeg|mp4|zip|txt|py|ps1|docx|html)$", cand, re.I):
                continue
            # 只认「以工作区顶层域开头」的绝对式路径；排除相对路径与域名 URL（否则大量误报）
            TOPS = ("00_Inbox/", "01_原始素材/", "02_转写稿/", "03_distilled/", "04_审核记录/", "05_归档/",
                    "06_Prompt/", "07_工作台/", "08_生图工作流/", "09_阿里后台AI知识库/", "10_对外交付/",
                    "11_单据/", "98_外部规范存档/", "tools/", ".codebuddy/", ".accio/", "名片/")
            if not cand.startswith(TOPS):
                continue
            if cand.startswith(("../", "./")) or re.match(r"^[a-z0-9\-]+\.[a-z]{2,}/", cand, re.I):
                continue
            if not os.path.exists(os.path.join(ROOT, cand.replace("/", os.sep))):
                out.append({"file": f["rel"], "ref": cand})
    return out


def scan_raw():
    idx_p = os.path.join(RAW, "00_索引.md")
    idx = open(idx_p, encoding="utf-8", errors="ignore").read() if os.path.isfile(idx_p) else ""
    dirs = sorted(d for d in os.listdir(RAW)
                  if os.path.isdir(os.path.join(RAW, d)) and not d.startswith("."))
    files = sorted(f for f in os.listdir(RAW)
                   if os.path.isfile(os.path.join(RAW, f)) and f != "00_索引.md")
    miss_dir = [d for d in dirs if d not in idx]
    miss_file = [f for f in files if f not in idx]
    empties, empty_files = [], 0
    for cur, ds, fs in os.walk(RAW):
        rel = os.path.relpath(cur, ROOT)
        if not ds and not fs and rel != os.path.relpath(RAW, ROOT):
            empties.append(rel)
        empty_files += sum(1 for f in fs if os.path.getsize(os.path.join(cur, f)) == 0)
    total = sum(len(fs) for _c, _d, fs in os.walk(RAW))
    return {"n_dirs": len(dirs), "n_files": len(files), "n_recursive": total,
            "miss_dir": miss_dir, "miss_file": miss_file,
            "empty_dirs": sorted(empties), "zero_byte": empty_files}


def main():
    inbox = scan_inbox()
    root_files = [f for f in inbox if f["dir"] == "00_Inbox"]
    d1 = [f["rel"] for f in inbox if f["size"] == 0 and not f["name"] == "__init__.py"]
    d2 = dup_groups(inbox)
    d3 = bad_refs(inbox)
    d4 = [f["rel"] for f in inbox if BAD_NAME.search(f["name"])]
    d5 = []
    for f in inbox:
        if f["ext"] != ".md":
            continue
        try:
            head = open(os.path.join(ROOT, f["rel"]), encoding="utf-8", errors="ignore").readline()
        except OSError:
            continue
        if not head.startswith("# "):
            d5.append(f["rel"])
    d6 = [f["rel"] for f in inbox
          if STALE_MARK.search(f["name"]) and (NOW - f["mtime"]) > 30 * 86400]
    raw = scan_raw()

    res = {"inbox_root_files": len(root_files), "inbox_all_files": len(inbox),
           "D1_zero_byte": d1, "D2_dups": d2, "D3_bad_refs": d3,
           "D4_bad_names": d4, "D5_no_h1": d5, "D6_stale": d6, "raw": raw}
    if AS_JSON:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return
    print(f"00_Inbox 根层 {len(root_files)} 件 / 全量 {len(inbox)} 件")
    print(f"\nD1 零字节 {len(d1)} 件：")
    for x in d1[:10]:
        print("    " + x)
    print(f"\nD2 同目录重复 MD5 {len(d2)} 组：")
    for d, h, v in d2[:10]:
        print(f"    [{h[:8]}] {d}: " + " | ".join(os.path.basename(x) for x in v))
    print(f"\nD3 失效引用 {len(d3)} 处：")
    for x in d3[:15]:
        print(f"    {x['file']}  ->  {x['ref']}")
    print(f"\nD4 命名格式错误 {len(d4)} 件：")
    for x in d4[:10]:
        print("    " + x)
    print(f"\nD5 md 缺 H1 {len(d5)} 件：")
    for x in d5[:10]:
        print("    " + x)
    print(f"\nD6 过期候选 {len(d6)} 件：")
    for x in d6[:10]:
        print("    " + x)
    print(f"\n=== 01_原始素材 ===")
    print(f"  一级目录 {raw['n_dirs']} / 一级文件 {raw['n_files']} / 递归 {raw['n_recursive']}")
    print(f"  索引缺登：目录 {len(raw['miss_dir'])} 个 {raw['miss_dir']}｜文件 {len(raw['miss_file'])} 个")
    print(f"  空目录 {len(raw['empty_dirs'])} 个；零字节文件 {raw['zero_byte']} 个")


if __name__ == "__main__":
    main()
