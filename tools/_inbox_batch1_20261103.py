# -*- coding: utf-8 -*-
"""00_Inbox 批1（安全子集）：一次性检查产物归位。
证据调整（相对 plan 的原始批1清单）：
  - 排除 转写切片（被 02_转写稿/README.md、新录音195.md 当作转写源音频引用）
  - 排除 3 个空目录（物流凭证/私域与销售技巧模板/阿里店铺分类方案，命名含业务语义疑占位）
  - 增带 2 枚引用 _extracted 的临时脚本，确保引用闭环
未碰 00_Inbox/00_索引.md（并发 D&S 会话占用），索引更新留待会话结束后补。
默认 dry-run，--go 才执行。
"""
import os, sys, subprocess, csv, datetime

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
DST = r"05_归档\批次_20261102_Inbox一次性产物"
GO = "--go" in sys.argv

# (src_rel, is_tracked)  —— 只移不删，原名不动
MOVES = [
    ("00_Inbox/_crop2", False),
    ("00_Inbox/_pa600_check", False),
    ("00_Inbox/_zipcheck", False),
    ("00_Inbox/frames_check", False),
    ("00_Inbox/_extracted", False),
    ("00_Inbox/_tmp_inspect_st.py", True),
    ("00_Inbox/_tmp_split_preview.py", True),
]

def file_count(path):
    n = 0
    for _, _, fs in os.walk(path):
        n += len(fs)
    return n

def sh(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def main():
    os.chdir(ROOT)
    rows = []
    print(("=== DRY-RUN ===" if not GO else "=== EXECUTE ==="))
    for src_rel, tracked in MOVES:
        src = os.path.join(ROOT, src_rel)
        dst = os.path.join(ROOT, DST, os.path.basename(src_rel))
        if not os.path.exists(src):
            print(f"  [SKIP] 不存在: {src_rel}")
            continue
        cnt = file_count(src) if os.path.isdir(src) else 1
        if GO:
            if tracked:
                rc, out, err = sh(f'git -c core.quotepath=false mv -- "{src_rel}" "{DST}\\{os.path.basename(src_rel)}"')
                if rc != 0:
                    print(f"  [FAIL] git mv {src_rel}: {err.strip()}")
                    continue
            else:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                os.replace(src, dst) if os.path.isfile(src) else os.rename(src, dst)
            print(f"  [MOVED] {src_rel}  ({cnt} 件)")
        else:
            print(f"  [PLAN] {src_rel} -> {DST}\\{os.path.basename(src_rel)}  ({cnt} 件)")
        rows.append((src_rel, f"{DST.replace(chr(92),'/')}/{os.path.basename(src_rel)}", cnt))
    # 写 rename_map.csv（仅 --go 时落盘）
    if GO and rows:
        csv_path = os.path.join(ROOT, DST, "rename_map.csv")
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["旧名", "新名", "件数", "原因", "引用数", "处理人"])
            for old, new, cnt in rows:
                w.writerow([old, new, cnt, "一次性检查产物/临时脚本（只移不删）", 0, "CodeBuddy"])
        print(f"  [CSV] {csv_path}")
    print(f"  total moved: {len(rows)}")

if __name__ == "__main__":
    main()
