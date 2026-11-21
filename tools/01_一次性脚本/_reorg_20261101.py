# -*- coding: utf-8 -*-
"""工作区结构治理 2026-11-01（一次性脚本，跑完可删）。

步骤：①重命名两个重号目录 ②删空目录 + 归位游离图 ③归位散落顶层文件
④全仓文本前缀替换（04_对外交付→10_对外交付，05_单据→11_单据）。
Git 已跟踪，出错可 git checkout 回滚。脚本本身不做任何内容"改写"，仅目录改名/移动/删除 + 机械前缀替换。
"""
import os
import shutil

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
SCRIPT = os.path.basename(__file__)

TEXT_EXT = (".md", ".txt", ".json", ".csv", ".html", ".htm", ".js", ".py",
            ".ps1", ".yaml", ".yml", ".xml", ".cfg")
SKIP_DIRS = {".git", "_私密_勿入库", "node_modules", "01_原始素材", "AccioWork_MVP"}

RENAMES = [
    ("04_对外交付", "10_对外交付"),
    ("05_单据", "11_单据"),
]

LOOSE_FILE_MOVES = [
    ("20261008_Patrick_车间升级DDP交付方案_双轨执行.md",
     r"10_对外交付\Patrick_ATS-SC50_crusher_IT_20261012"),
    ("草稿4_PA500_最小改动优化补丁_20261023.md", r"04_审核记录"),
    ("可用性评估报告_workspace_inventory.py.md", r"04_审核记录"),
    ("WhatsApp全量导出方案_20261026.md", r"04_审核记录"),
    ("ATS商品列表_价格合规版_20260929.csv", r"03_distilled\data"),
    ("ATS商品列表_价格合规版_20260929.json", r"03_distilled\data"),
    ("ATS商品列表_清洗版.csv", r"03_distilled\data"),
    ("ATS商品列表_清洗版.json", r"03_distilled\data"),
    ("ATS商品列表_清洗说明.md", r"03_distilled\data"),
]

PREFIX_FIX = [
    ("04_对外交付", "10_对外交付"),
    ("05_单据", "11_单据"),
]

# 散落顶层文件移动后，旧位置（根目录裸名）的引用需改为新相对路径
FILENAME_FIX = [
    ("草稿4_PA500_最小改动优化补丁_20261023.md",
     "04_审核记录/06_底稿与快照/草稿4_PA500_最小改动优化补丁_20261023.md"),
    ("可用性评估报告_workspace_inventory.py.md",
     "04_审核记录/01_体检/可用性评估报告_workspace_inventory.py.md"),
    ("WhatsApp全量导出方案_20261026.md",
     "04_审核记录/05_经营与发品/04_工具与方案/WhatsApp全量导出方案_20261026.md"),
    ("20261008_Patrick_车间升级DDP交付方案_双轨执行.md",
     "10_对外交付/Patrick_ATS-SC50_crusher_IT_20261012/20261008_Patrick_车间升级DDP交付方案_双轨执行.md"),
    ("ATS商品列表_价格合规版_20260929",
     "03_distilled/data/ATS商品列表_价格合规版_20260929"),
    ("ATS商品列表_清洗版",
     "03_distilled/data/ATS商品列表_清洗版"),
    ("ATS商品列表_清洗说明.md",
     "03_distilled/data/ATS商品列表_清洗说明.md"),
]


def log(msg):
    print(msg, flush=True)


def do_renames():
    for old, new in RENAMES:
        src = os.path.join(ROOT, old)
        dst = os.path.join(ROOT, new)
        if os.path.isdir(src):
            if os.path.exists(dst):
                log(f"[重命名] 目标已存在，跳过：{new}")
                continue
            os.rename(src, dst)
            log(f"[重命名] {old} -> {new}")
        else:
            log(f"[重命名] 源不存在：{old}")


def do_empty_dirs():
    # image/ 内含一个空垃圾文件 .md，先删文件再删目录
    junk = os.path.join(ROOT, "image", ".md")
    if os.path.isfile(junk):
        try:
            os.remove(junk)
            log(f"[删垃圾文件] image/.md")
        except OSError as e:
            log(f"[删垃圾文件] 失败 image/.md （{e}）")
    for d in ["image", "audit_inventory"]:
        p = os.path.join(ROOT, d)
        if os.path.isdir(p):
            try:
                os.rmdir(p)  # 仅当为空才成功
                log(f"[删空目录] {d}")
            except OSError as e:
                log(f"[删空目录] 非空或失败，保留：{d} （{e}）")


def do_generated_images():
    src_dir = os.path.join(ROOT, "generated-images")
    if not os.path.isdir(src_dir):
        return
    files = [f for f in os.listdir(src_dir)
             if os.path.isfile(os.path.join(src_dir, f))]
    dst_dir = os.path.join(ROOT, "08_生图工作流")
    for f in files:
        dst = os.path.join(dst_dir, f)
        if os.path.exists(dst):
            log(f"[游离图] 目标已存在，跳过重名：{f}")
            continue
        shutil.move(os.path.join(src_dir, f), dst)
        log(f"[游离图] 归位 {f} -> 08_生图工作流/")
    # 删空目录
    try:
        os.rmdir(src_dir)
        log("[删空目录] generated-images")
    except OSError as e:
        log(f"[删空目录] generated-images 非空，保留（{e}）")


def do_loose_moves():
    for fn, sub in LOOSE_FILE_MOVES:
        src = os.path.join(ROOT, fn)
        dst = os.path.join(ROOT, sub, fn)
        if not os.path.isfile(src):
            log(f"[归位] 源不存在：{fn}")
            continue
        os.makedirs(os.path.join(ROOT, sub), exist_ok=True)
        if os.path.exists(dst):
            log(f"[归位] 目标已存在，跳过：{fn}")
            continue
        shutil.move(src, dst)
        log(f"[归位] {fn} -> {sub}/")


def do_prefix_fix():
    changed = 0
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel_top = os.path.relpath(dirpath, ROOT).split(os.sep)[0]
        if rel_top in SKIP_DIRS:
            dirnames[:] = []
            continue
        for fn in filenames:
            if fn == SCRIPT:
                continue
            if not fn.lower().endswith(TEXT_EXT):
                continue
            p = os.path.join(dirpath, fn)
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as fh:
                    text = fh.read()
            except OSError:
                continue
            scanned += 1
            new_text = text
            for old, new in PREFIX_FIX:
                if old in new_text:
                    new_text = new_text.replace(old, new)
            for old, new in FILENAME_FIX:
                if old in new_text:
                    new_text = new_text.replace(old, new)
            if new_text != text:
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(new_text)
                changed += 1
                log(f"[链接修复] {os.path.relpath(p, ROOT)}")
    log(f"[链接修复] 扫描 {scanned} 个文本，改动 {changed} 个文件")


if __name__ == "__main__":
    log("=== 阶段1：重命名重号目录 ===")
    do_renames()
    log("=== 阶段2：清理空目录 + 游离图归位 ===")
    do_empty_dirs()
    do_generated_images()
    log("=== 阶段3：归位散落顶层文件 ===")
    do_loose_moves()
    log("=== 阶段4：全仓前缀替换 ===")
    do_prefix_fix()
    log("=== 完成 ===")
