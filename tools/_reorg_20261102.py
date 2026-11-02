# -*- coding: utf-8 -*-
"""
工作区顶层收敛执行脚本（2026-11-02）
====================================
映射表驱动：把根目录未纳管目录、根散件、死重副本、一次性产物、安装包
按「只移不删」归集到 05_归档/批次_20261102_顶层收敛/ 或移出工作区，
并解除 implementation 目录联接入口。

用法：
    python -X utf8 tools/_reorg_20261102.py            # 干跑，只打印计划 + 出 CSV
    python -X utf8 tools/_reorg_20261102.py --go       # 执行
    python -X utf8 tools/_reorg_20261102.py --go --csv X.csv   # 指定 CSV 路径

原则（对照 AGENTS.md §6.4 / engineering-ops）：
- 删除铁律不适用于本脚本（全部为「移动」，无删除内容）；空目录用 rmdir。
- 中文路径：一律 ROOT 绝对路径 + -X utf8，不用 -c 内联。
- 已跟踪文件一律 git mv（保留历史）；未跟踪文件 git mv 自动加暂存。
- 外部安装包移出工作区（同盘 D:），不删。
- implementation 为目录联接（Junction），只 rmdir 入口，不搬 09_ 真源。
"""
import os
import sys
import csv
import stat
import subprocess
import hashlib
import datetime


def is_junction(path):
    """Windows Junction / Symlink 都带 REPARSE_POINT 属性位（0x400）。"""
    try:
        st = os.lstat(path)
        return bool(st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except Exception:
        return False

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
ARCHIVE = r"05_归档\批次_20261102_顶层收敛"
EXT_INSTALL = r"D:\MyData\installations\Acciowork"

# (src_rel, dst_rel_or_None, kind, category, reason, ref_count)
# kind: dir | file
MOVES = [
    # 旧技能包（已被 .codebuddy/skills 取代，gitignore 已忽略）
    ("ats-skills-t1", f"{ARCHIVE}\\旧技能包_ats-skills-t1-t3\\ats-skills-t1", "dir", "旧技能包", "旧版技能包已被 .codebuddy/skills 取代", 0),
    ("ats-skills-t2", f"{ARCHIVE}\\旧技能包_ats-skills-t1-t3\\ats-skills-t2", "dir", "旧技能包", "旧版技能包已被 .codebuddy/skills 取代", 0),
    ("ats-skills-t3", f"{ARCHIVE}\\旧技能包_ats-skills-t1-t3\\ats-skills-t3", "dir", "旧技能包", "旧版技能包已被 .codebuddy/skills 取代", 0),
    # 一次性产物（无外部引用）
    ("temp", f"{ARCHIVE}\\一次性产物_temp", "dir", "一次性产物", "剧本 MTPE 一次性体检脚本，已无引用", 0),
    ("media-output", f"{ARCHIVE}\\一次性产物_media-output", "dir", "一次性产物", "生图产物，按 D6 本应归 08_生图工作流/_产物，本轮统一归档", 0),
    (".tmp_imgedit", f"{ARCHIVE}\\一次性产物_tmp_imgedit", "dir", "一次性产物", "图像编辑调试缓存，无引用", 0),
    ("_tmp", f"{ARCHIVE}\\一次性产物_tmp", "dir", "一次性产物", "_tmp 7 天 TTL 已过期", 0),
    # 发品专案（无现行外部引用，已跟踪）
    ("1008塑料托盘上架素材与方案", f"{ARCHIVE}\\发品专案_1008塑料托盘", "dir", "发品专案", "历史发品专案，无现行引用", 0),
    ("CHILWEE 3-EVF-200A铅酸蓄电池_上架素材与方案", f"{ARCHIVE}\\发品专案_CHILWEE", "dir", "发品专案", "单文件产品档案，无现行引用", 0),
    # 头像（无引用，归入只读素材区）
    ("头像", r"01_原始素材\个人素材_头像", "dir", "个人素材", "个人头像，无引用，归入只读素材区", 0),
    # 根目录散件
    (".codebuddy (2).zip", f"{ARCHIVE}\\根目录散件\\.codebuddy (2).zip", "file", "根目录散件", "历史压缩包，此前待裁定，现归档", 0),
    (".gitignore.bak-20261022", f"{ARCHIVE}\\根目录散件\\.gitignore.bak-20261022", "file", "根目录散件", ".gitignore 备份件", 0),
    (".gitignore.bak-20261028", f"{ARCHIVE}\\根目录散件\\.gitignore.bak-20261028", "file", "根目录散件", ".gitignore 备份件", 0),
    (".gitignore.bak-20261028-2", f"{ARCHIVE}\\根目录散件\\.gitignore.bak-20261028-2", "file", "根目录散件", ".gitignore 备份件", 0),
    ("ai-memory.log.2026-10-27", f"{ARCHIVE}\\根目录散件\\ai-memory.log.2026-10-27", "file", "根目录散件", "AI 记忆运行日志", 0),
    ("FEDEX操作指引(2).xlsx", f"{ARCHIVE}\\根目录散件\\FEDEX操作指引(2).xlsx", "file", "根目录散件", "FedEx 操作指引副本", 0),
    ("中领发票模板.xls", f"{ARCHIVE}\\根目录散件\\中领发票模板.xls", "file", "根目录散件", "中领发票模板", 0),
]

EXTERNAL = [("Acciowork installation", EXT_INSTALL, "应用安装包", "376MB 安装包，非工作区文件，移出至 D:\\MyData\\installations", 0)]
JUNCTIONS = [("implementation", "目录联接，指向 09_阿里后台AI知识库；只解除入口不搬内容", 0)]
EMPTY_REMOVE = [(".screenshots", "空目录（仅 .tmp），清理")]

CSV_HEADER = ["旧名", "新名", "大小", "MD5", "原因", "引用数", "处理人"]


def sh(cmd):
    r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def is_tracked(rel):
    rc, out, _ = sh(f'git ls-files -- "{rel}"')
    return out.strip() != ""


def md5_of(path):
    h = hashlib.md5()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return "ERR"


def size_desc(src_abs, kind):
    if kind == "dir":
        n = 0
        for _, _, fs in os.walk(src_abs):
            n += len(fs)
        return f"{n} 文件"
    try:
        return f"{os.path.getsize(src_abs)} 字节"
    except Exception:
        return "NA"


def do_move(src_rel, dst_rel, kind, category, reason, ref_count, go, rows):
    src = os.path.join(ROOT, src_rel)
    dst = os.path.join(ROOT, dst_rel)
    if not os.path.exists(src):
        print(f"  [SKIP 不存在] {src_rel}")
        return
    if os.path.exists(dst):
        print(f"  [SKIP 目标已存在] {dst_rel}")
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    md5 = md5_of(src) if kind == "file" else "目录(NA)"
    if go:
        if is_tracked(src_rel):
            rc, out, err = sh(f'git mv -- "{src_rel}" "{dst_rel}"')
        else:
            rc, out, err = sh(f'git mv -- "{src_rel}" "{dst_rel}"')  # git mv 亦可处理未跟踪（转为新增）
        if rc != 0:
            # 回退到普通移动（未跟踪场景 git mv 偶发失败时使用）
            try:
                os.rename(src, dst)
                rc = 0
            except Exception as e:
                print(f"  [FAIL] {src_rel} -> {dst_rel} : {err.strip()} | {e}")
                return
        if rc != 0:
            print(f"  [FAIL] {src_rel} -> {dst_rel} : {err.strip()}")
            return
        print(f"  [MOVED] {src_rel} -> {dst_rel}")
    else:
        print(f"  [PLAN] {src_rel} -> {dst_rel}  ({kind}, tracked={is_tracked(src_rel)})")
    rows.append([src_rel, dst_rel, size_desc(src, kind), md5, reason, ref_count, "CodeBuddy"])


def do_external(src_rel, dst_abs, category, reason, ref_count, go, rows):
    src = os.path.join(ROOT, src_rel)
    if not os.path.exists(src):
        print(f"  [SKIP 不存在] {src_rel}")
        return
    os.makedirs(os.path.dirname(dst_abs), exist_ok=True)
    if os.path.exists(dst_abs):
        print(f"  [SKIP 目标已存在] {dst_abs}")
        return
    md5 = "目录(NA)"
    if go:
        try:
            os.rename(src, dst_abs)
            print(f"  [MOVED-OUT] {src_rel} -> {dst_abs}")
        except Exception as e:
            print(f"  [FAIL] {src_rel} -> {dst_abs} : {e}")
            return
    else:
        print(f"  [PLAN-OUT] {src_rel} -> {dst_abs}")
    rows.append([src_rel, dst_abs, size_desc(src, "dir"), md5, reason, ref_count, "CodeBuddy"])


def do_junction(src_rel, reason, ref_count, go, rows):
    src = os.path.join(ROOT, src_rel)
    is_j = is_junction(src)
    if go:
        if is_j:
            rc2, out2, err2 = sh(f'cmd /c rmdir "{src_rel}"')
            if rc2 != 0:
                print(f"  [FAIL] rmdir junction {src_rel} : {err2.strip()}")
                return
            print(f"  [JUNCTION-REMOVED] {src_rel} (入口已解除，真源 09_ 不动)")
        else:
            print(f"  [WARN] {src_rel} 非联接（实测不是 Junction），未做删除，请人工确认")
            return
    else:
        print(f"  [PLAN-JUNCTION] {src_rel} 判定为联接={is_j} -> rmdir 入口（不搬 09_ 内容）")
    rows.append([src_rel, "(解除联接入口)", "目录联接", "NA", reason, ref_count, "CodeBuddy"])


def do_empty_remove(src_rel, reason, go, rows):
    src = os.path.join(ROOT, src_rel)
    if not os.path.isdir(src):
        print(f"  [SKIP 不存在] {src_rel}")
        return
    leftover = list(os.walk(src))
    files = sum(len(fs) for _, _, fs in leftover)
    if files != 0:
        print(f"  [SKIP 非空] {src_rel} 含 {files} 文件，不删")
        return
    if go:
        os.rmdir(src)
        print(f"  [REMOVED-EMPTY] {src_rel}")
    else:
        print(f"  [PLAN-REMOVE-EMPTY] {src_rel}")
    rows.append([src_rel, "(删除空目录)", "空目录", "NA", reason, 0, "CodeBuddy"])


def main():
    go = "--go" in sys.argv
    csv_path = None
    if "--csv" in sys.argv:
        csv_path = sys.argv[sys.argv.index("--csv") + 1]
    if csv_path is None:
        csv_path = os.path.join(ROOT, "05_归档", "批次_20261102_顶层收敛", "rename_map.csv")
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    print(f"=== 顶层收敛 {'执行' if go else '干跑'} ===  时间 {datetime.datetime.now():%Y-%m-%d %H:%M:%S}")
    rows = []
    print("-- 仓库内移动（git mv，保留历史）--")
    for src, dst, kind, cat, reason, ref in MOVES:
        do_move(src, dst, kind, cat, reason, ref, go, rows)
    print("-- 移出工作区（外部安装包）--")
    for src, dst, cat, reason, ref in EXTERNAL:
        do_external(src, dst, cat, reason, ref, go, rows)
    print("-- 目录联接处理（implementation）--")
    for src, reason, ref in JUNCTIONS:
        do_junction(src, reason, ref, go, rows)
    print("-- 空目录清理 --")
    for src, reason in EMPTY_REMOVE:
        do_empty_remove(src, reason, go, rows)
    # 写 CSV
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(CSV_HEADER)
        w.writerows(rows)
    print(f"\nCSV 已写出：{csv_path} （{len(rows)} 行）")
    print("干跑结束。" if not go else "执行结束。请跑 git status 复核，并提交。")


if __name__ == "__main__":
    main()
