#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
便携式牵引葫芦 · 清洗投喂包构建脚本（轨三 2026-10-19）
=====================================================
用途：把 1688 快照 _files 下的 5 张源图【格式归一 + 复制】到
      06_新品_便携式牵引葫芦/_清洗投喂包_20261019/底图/，
      供 AI Studio img2img 清洗投喂（一次一张底图 + 一条指令）。

铁律（与 PA600 流水线一致，不可破）：
  - 源目录只读，本脚本不写源目录任何字节；
  - 只做 webp->PNG 格式归一，【不裁、不缩放、不加字、不贴标】；
  - 输出文件名带角色编号，与《04_改图指令_可投产版_v1.md》生产卡一一对应；
  - 重复运行为幂等覆盖（确定性转换），可安全重跑。

运行（managed venv 无 PIL 时用 legacy venv，与工程说明一致）：
  "C:/Users/Lenovo/.workbuddy-ai/binaries/python/envs/default/Scripts/python.exe" tools/normalize_ph_feed.py
"""
import os
import sys
from PIL import Image

SRC_DIR = ("D:/MyData/projects/01-活跃项目/07_外贸业务/01_原始素材/产品发布素材/悍象/"
           "03_1688页面快照/供应便携式牵引葫芦微型电动葫芦升降起重机吊机小型提升机高层 - 阿里巴巴_files")
OUT_DIR = ("D:/MyData/projects/01-活跃项目/07_外贸业务/01_原始素材/产品发布素材/悍象/"
           "06_新品_便携式牵引葫芦/_清洗投喂包_20261019")
OUT_SUB = os.path.join(OUT_DIR, "底图")

# (序号, 源文件名 token, 角色) —— 与生产卡编号绑定；token 已逐张人工核验
JOBS = [
    (1, "O1CN01O5Xp1B2NQMIcH9XhV_!!3177019957-0-cib.jpg_.webp", "白底整机"),
    (2, "O1CN01sJO4JB2NQMIWNSHki_!!3177019957-0-cib.jpg_.webp", "工作侧视"),
    (3, "O1CN01mrx6S42NQMIX6lb1M_!!3177019957-0-cib.jpg_.webp", "第二角度"),
    (4, "O1CN01m9eGw12NQMbV930Zj_!!3177019957-0-cib.jpg_.webp", "配件全家福"),
    (5, "O1CN01F9vS0O2NQMIWNSYOL_!!3177019957-0-cib.jpg_.webp", "四格控制海报"),
]

EXPECT_DIM = (800, 800)


def main():
    if not os.path.isdir(SRC_DIR):
        sys.exit("FATAL: 源目录不存在: %s" % SRC_DIR)
    os.makedirs(OUT_SUB, exist_ok=True)

    rows = []
    ok = True
    for idx, token, role in JOBS:
        src = os.path.join(SRC_DIR, token)
        if not os.path.exists(src):
            print("MISSING #%d %s -> %s" % (idx, role, token))
            ok = False
            continue
        with open(src, "rb") as f:
            head = f.read(16)
        if not (head[:4] == b"RIFF" and head[8:12] == b"WEBP"):
            print("WARN #%d 魔数非 WEBP: %s (%s)" % (idx, token, head[:4].hex()))
        im = Image.open(src)
        dim = im.size
        note = "" if dim == EXPECT_DIM else "  <== 尺寸异常(期望 %s)" % (EXPECT_DIM,)
        out_name = "底图_PH%02d_%s.png" % (idx, role)
        out = os.path.join(OUT_SUB, out_name)
        im.convert("RGB").save(out, "PNG")
        rows.append((idx, out_name, os.path.getsize(src), os.path.getsize(out), dim, note))
        if note:
            ok = False

    print("=" * 78)
    print("投喂包: %s" % OUT_DIR)
    print("%-3s %-34s %10s %10s %-12s" % ("#", "输出文件", "源B", "PNG B", "尺寸"))
    for idx, name, sb, ob, dim, note in rows:
        print("%-3d %-34s %10d %10d %-12s%s" % (idx, name, sb, ob, "%dx%d" % dim, note))
    print("-" * 78)
    print("共 %d/5 张。%s" % (len(rows), "全部就绪。" if ok and len(rows) == 5 else "存在异常，请先处理再投喂。"))
    print("下一步：按《04_改图指令_可投产版_v1.md》§2/§3 生产卡，一次一张底图+一条指令投喂 AI Studio。")


if __name__ == "__main__":
    main()
