# -*- coding: utf-8 -*-
"""00_Inbox 根层散件归位（只搬文件、不改文档内容、不删任何东西）。

文档内容里的路径由人工用 replace_in_file 逐条改，本脚本不碰一个字。
用法：python -X utf8 tools/_inbox_tidy_20261106.py [--go]
"""
import csv
import os
import subprocess
import sys
import time

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
INBOX = os.path.join(ROOT, "00_Inbox")
GO = "--go" in sys.argv

GROUPS = {
    "01_照录归档": [
        "020594ad-fafd-4c0b-9187-9bdd83cedb34.jpg",
        "20261005_ATS_两线作战全盘交接档案_Liliana与Patrick_照录与复核.md",
        "20261006_ATS多通道与多机构推测_照录与复核.md",
        "20261027_飞书跨境电商部_Max指示_配件公式化问题.jpg",
        "20261029_工作区污染源清理_交接件_v1.md",
        "20261102_Max官方英文地址与ATS-Direct人设_照录.md",
        "商品分组.txt",
        "外汇水单对账表_20260923.xlsx",
        "阿里国际站_视频质量标准_20261010.md",
    ],
    "02_主题照录/TRILIGHT_Jocelyn": [
        "20260923_TRILIGHT_Jocelyn_CRM建档填报与最新背调_照录.md",
        "20260923_TRILIGHT_Jocelyn_发票ATS20260903穿透与资本背调_照录.md",
        "20260923_TRILIGHT_Jocelyn_客户深度画像与二开方案_照录.md",
        "20260923_ATS内部_Cooper锁单与信息管控策略_照录.md",
    ],
    "02_主题照录/公海线索_20261003": [
        "20261003_ATS_公海线索池清洗分层与P0P1档案建议_照录.md",
        "20261003_阿里国际站_公海召回客户线索清单_照录.md",
        "20261003_阿里国际站_公海召回客户线索清单_页2_照录.md",
        "20261003_阿里国际站_公海召回客户线索清单_页3_照录.md",
    ],
    "02_主题照录/BiTech_VaughnBurton": [
        "20261004_BiTechnologies_VaughnBurton_30MWp光伏支架直采破冰方案_照录与复核.md",
        "20261004_BiTechnologies_VaughnBurton_邮件v2与10.05三线作战时刻表_照录与复核.md",
    ],
    "02_主题照录/Max_独立站与AI": [
        "20261030_微信_与Max讨论独立站与AI应用_照录与复核.md",
        "20261030_微信_与Max讨论独立站与AI应用_图1_域名whois.png",
        "20261030_微信_与Max讨论独立站与AI应用_图2_AI与沟通边界.png",
    ],
}

# 绝不搬动的名单（红线 / 并发 / 脚本写死 / 说明书）
NEVER = {
    "00_索引.md", "00_README_接续说明_20260925.md",
    "_网页AI交付包_FBYS-HA_20261003.zip", "_网页AI交付包_FBYS-HA_20261003_轻量图.zip",
    "20261002_ATS_翻板运输车电动_复核回应定案v2_照录.md",
    "20261002_ATS_翻板运输车电动_改图定案P0修正_照录.md",
    "20261002_ATS_翻板运输车电动_主图6位与详情4图集改图指令_照录.md",
    "20261002_ATS_翻板运输车电动_主图与详情页改图指令_照录.md",
    "官方模版已填_PU承载轮_20261103.xlsx", "官方模版已填_v2_原地改_PU承载轮_20261104.xlsx",
    "后台导出_1103_0639export.xlsx", "发品模板_导入用_PU承载轮首行_20261104.xlsx",
    "发品模板_工作台_批量上品正本_v1_20261104.xlsx",
    "Gemini_新对话接续Prompt_Liliana_BasileStone联系方式侦察_20261106_v01.md",
    "PI制作1-PI模板位置查找_20261010154119.json",
}


def tracked(rel):
    q = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files", "--", rel],
                       cwd=ROOT, capture_output=True, text=True)
    return bool((q.stdout or "").strip())


def main():
    # 前置检查
    seen = set()
    for g, names in GROUPS.items():
        for n in names:
            if n in NEVER:
                print(f"[ABORT] {n} 在禁止搬动名单里")
                return 2
            if n in seen:
                print(f"[ABORT] 重复名单：{n}")
                return 2
            seen.add(n)
            if not os.path.isfile(os.path.join(INBOX, n)):
                print(f"[ABORT] 找不到源文件：{n}")
                return 2
            if os.path.exists(os.path.join(INBOX, g.replace("/", os.sep), n)):
                print(f"[ABORT] 目标已存在：{g}/{n}")
                return 2

    rows = []
    for g, names in GROUPS.items():
        dest_dir = os.path.join(INBOX, g.replace("/", os.sep))
        if GO:
            os.makedirs(dest_dir, exist_ok=True)
        for n in names:
            src_rel = "00_Inbox/" + n
            dst_rel = "00_Inbox/" + g + "/" + n
            if GO:
                src = os.path.join(INBOX, n)
                dst = os.path.join(dest_dir, n)
                if tracked(src_rel):
                    r = subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--", src_rel, dst_rel],
                                       cwd=ROOT, capture_output=True, text=True)
                    if r.returncode != 0:
                        print(f"[ABORT] git mv 失败 {n}: {r.stderr.strip()}")
                        return 3
                else:
                    os.rename(src, dst)
            rows.append((src_rel, dst_rel, g, time.strftime("%Y-%m-%d %H:%M:%S")))

    print(f"[{'apply' if GO else 'dry-run'}] 共 {len(rows)} 件，分 {len(GROUPS)} 组")
    for g, names in GROUPS.items():
        print(f"    {g}: {len(names)} 件")
    if GO:
        mp = os.path.join(INBOX, "rename_map_20261106.csv")
        with open(mp, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["原路径", "新路径", "分组", "执行时间"])
            w.writerows(rows)
        print(f"[map] {os.path.relpath(mp, ROOT)}")
        left = len([f for f in os.listdir(INBOX) if os.path.isfile(os.path.join(INBOX, f))])
        print(f"[after] 00_Inbox 根层文件 = {left}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
