---
name: 极简EXW义乌PI_Excel制作
overview: 以用户上传的 ATS PI 母版 xlsx 为底稿（原文件不改动），按已确认口径做最小字段替换：换抬头官方地址、清空上一单样例值、填入全不锈钢液压搬运车 3 台 × USD 485、EXW Yiwu 条款与义乌交货地、插入产品实拍图，保留 ATS logo、版式、其余固定条款与第二张规格表，输出单个 Excel 文件。
todos:
  - id: landing-and-backup
    content: 按 [skill:folder-structure-guard] 建工作目录，下载并只读留根母版与实拍图
    status: completed
  - id: photo-preflight
    content: 用 [skill:asset-desensitization-preflight] 核查实拍图无厂名水印
    status: completed
    dependencies:
      - landing-and-backup
  - id: generate-pi
    content: 编写 make_pi_exw_yiwu.py 完成字段替换、条款改写与 L11 插图
    status: completed
    dependencies:
      - landing-and-backup
      - photo-preflight
  - id: audit-and-deliver
    content: 跑自审断言并按 [skill:file-first-deliverable-guard] 落盘交付单个 xlsx
    status: completed
    dependencies:
      - generate-pi
---

## 用户要求

基于现有 ATS PI 模板制作一份极简形式发票，输出为 Excel。保留原有 ATS logo 及模板既有版式、条款、银行信息；只按已确认口径替换指定字段，未提供的信息一律留空，不自行填写。

## 产品概述

一份单页英文形式发票，外观与母版完全一致（同样的 logo、图片位置、字号、边框、合并区、打印版式），仅抬头地址、表头留空字段、明细产品行、三处备注条款发生变化，并在 Reference Photo 位新增一张按比例缩放的不锈钢液压搬运车实拍图。整体干净、简洁、无额外说明文档。

## 核心功能

- 抬头官方地址改为指定英文长地址；抬头其余三行（公司名、Tel、Email）逐字保持母版原文。
- 清空上一单样例值：PI No.、ISSUE DATE、BUYER、Attn.、Add.、PAYMENT TERM 值、PO/QO No.、FROM、HS 等未提供字段全部留空；标签文字保留。
- 明细填一条产品：`All-stainless-steel hydraulic lift trolley, lifting height 0.7 m, load capacity 250 kg`；数量 3、单价 485、合计 1,455（USD，不写 .00 装饰尾数）。
- 贸易条款 `EXW Yiwu`，交货地点 `Yiwu`；币种由 EURO 改 USD；交期留空；装运港表述改为 `Delivery Place: Yiwu`；其余备注条款与银行信息逐字不动。
- 保留第二张 `CDD -1.5T` 规格表及其图片、ATS logo、签署区图；微信聊天截图仅作事实核对，不进交付件。
- 输出单个 `.xlsx` 文件，母版原文件不做任何改动。

## 技术栈选型

- **Python 3 + openpyxl**：工作区既有 PI 工具链（`tools/09_构建与导出/fill_pi_from_template.py`、`tools/fill_kb_xlsx.py`）已用同一套，直接复用，不引入新依赖、新框架。
- **requests**：下载三个 COS 签名附件（工作区已普遍使用）。
- **Pillow**（openpyxl 现有依赖）：产品实拍图按比例缩放。
- **交付格式**：原生 OOXML `.xlsx`，无前端、无服务、无数据库。

## 实现策略

采用「母版只读 + 单元格值级最小替换 + 图片增量插入 + 同脚本自审断言」的单次线性流水线，完整对齐 `fill_pi_from_template.py` 已验证的范式（母版只读、只改值、不动合并区/列宽/字体/边框、保留 logo）。关键决策与权衡：

1. **用 openpyxl 而非手写 zip/XML 手术**：符合项目既有实践且 `add_image` 可直接插图，实现最快；代价是 openpyxl 会重写整个包，理论上可能改动 drawing 锚点。用严格断言对冲：把备份母版与产物的 `xl/media/*` 逐字节比对、34 处合并区域/列宽/行高/图片锚点/第二表全部单元格逐项比对；一旦任一项漂移，才降级为 `xl/worksheets/sheet1.xml` 的 zip 级定点补丁。这样把「保真」变成可验证结果，而不是靠信任。
2. **金额以整数写入、保留模板公式**：`I11=3`、`J11=485`、`K11=1455`（对应母版 K11 为字面值 800 的写法），第 12 行 B12/I12/J12/K12/L12 全部清空，`K13` 保留 `=SUM(K11:K12)`；设置 `fullCalcOnLoad` 让 Excel 打开即重算。自审按 `3 × 485 = 1455` 独立算术核对，不依赖 `data_only` 缓存值（避免缓存为空导致误判）。
3. **抬头长地址**：地址约 190 字符，落在合并区 `I1:L2`（第 1、2 行合计约 106pt）。优先开启该单元格 `wrap_text`，必要时仅微调 `I1` 字号；仍溢出才最小幅度调整第 1–2 行行高，其余版式一律不动，并在校验报告中记录实际调整量。
4. **不改动 `11_单据/资质与模板/` 任何静态件**；不使用 `PI ATS 20260709R.xlsx`（斯里兰卡电池单历史样例，非本次母版）。

复杂度：单文件 538 KB、约 420 个单元格，一次加载一次保存，时间与空间均为 O(单元格数)，无 N+1、无重复遍历；三份附件各下载一次并本地留根缓存，脚本可重复执行且不重复请求网络。

## 执行要点（防回潮）

- **复用为准**：照 `fill_pi_from_template.py` 的「只读母版 + 另存新文件」结构写 `make_pi_exw_yiwu.py`；所有待写入字符串集中在一个常量区，便于逐字核对，禁止散落硬编码。
- **逐字保真清单（精确值）**：
- `I1` 新值 = `ATS international trading` + 换行 + `Room 2, 9th Floor, Building 5, Plot B, Shimao Shili XInghe (Residential &amp; Commercial Project), No.27 Zuoling Avenue, East Lake High-tech Development Zone, Wuhan City, Hubei Province, P.R.China`（以用户原文为准，含 `Shimao Shili Xinghe`、`&amp;` 解码为单个 `&`）+ 换行 + `Tel:+86 15927204010` + 换行 + `Email: atsj123@qq.com`。
- `K4` = `EXW Yiwu`；`A15` = `1. Currency: USD`；`A18` 清空为空白；`A21` 仅把首行 `port of loading Shanghai` 换为 `Delivery Place: Yiwu`，保留 `Country original: China.` 行与原有空白字符风格。
- 执行前先完整读取 `A16/A20/A22/A23` 等全文（准备阶段输出曾被截断），确保「其余条款不动」逐字成立。
- **图片**：先读母版两张图的 anchor 类型、第 11 行行高（365.476pt）与 `L` 列宽，按比例缩放实拍图后以 `OneCellAnchor` 锚到 `L11`，留少量边距、不遮挡文字；清除 `L11` 原有的 `-`。原 2 张图与 `CDD -1.5T` 的 2 张图锚点、字节内容必须不变。
- **日志与安全**：脚本只打印 PASS/FAIL 汇总与差异清单，不 dump 大段单元格文本，不打印含签名参数的 COS URL；不写入买家姓名、邮箱等 PII。
- **红线与爆炸半径**：对外件不含上游厂名；聊天截图不进交付件；不产生 Markdown 文件（亦不触碰「md 禁脚本编辑」红线）；不做 git 提交或 `git add -A`；仅新增 `00_Inbox` 一个工作目录、`tools/09_构建与导出/` 一个脚本、`11_单据/` 一个 xlsx。按项目既有口径用自跑审计脚本完成单证回归审核，不调用 `trade-reviewer` 子代理（用户已明确嫌其慢）。
- **自审断言组**：文件可被 openpyxl 打开且 zip 无损坏；sheet 名与顺序不变；34 处合并区域、列宽、其余行高不变；主表图片数 = 3（原 2 + 新 1）且原锚点不变、第二表图片数 = 2；第二表全部单元格值与母版逐项相同；抬头地址逐字相等；`K4/A15/A21` 精确匹配、`A18` 为空；上述未提供字段均为 `None`；`B11` 英文货描逐字；`I11=3 / J11=485 / K11=1455 / K13` 公式保留且算术自洽；全表无 `.00` 装饰尾数、无残留 `ATS20250918`/`CIF`/`EURO`/`800`/`2800`/`Genova`/`Max`/`3,600`/`45 days`（全表扫描结果以告警形式打印供人工过目，避免银行信息中的合法词误报）。

## 架构设计

简单线性四层，无新增架构模式，无需图示：
**素材层**（COS 签名附件 → `00_Inbox` 只读留根备份）→ **生成层**（`make_pi_exw_yiwu.py`：常量表 + 值替换 + 插图 + 另存）→ **校验层**（同脚本内断言组，与备份母版逐项比对）→ **交付层**（`11_单据/` 下唯一 xlsx）。
母版始终只读，产物与母版物理隔离；重跑即从备份重新生成，天然幂等。

## 目录结构

```
d:\MyData\projects\01-活跃项目\07_外贸业务\
├── 00_Inbox/
│   └── 20261105_PI_EXW义乌_全不锈钢液压搬运车/   # [NEW] 本单工作目录：中间素材留根，不进交付版
│       ├── ATS20251014MAX_PI模板_原样备份.xlsx    # [NEW] 从 COS 下载的母版，字节级只读留根，绝不改写、绝不覆写
│       ├── 产品实拍_全不锈钢液压搬运车.jpg        # [NEW] 从 COS 下载的产品实拍图，供 L11 插图，保留原图不裁剪
│       └── 聊天截图_口径核对.png                 # [NEW] 仅作事实核对留痕，不嵌入交付件
├── tools/
│   └── 09_构建与导出/
│       └── make_pi_exw_yiwu.py                   # [NEW] 生成器 + 自审断言一体脚本：下载/读备份、字段最小替换、L11 插图、另存新文件、打印校验汇总；常量区集中所有固定字符串；幂等可重跑
└── 11_单据/
    └── PI_EXW_Yiwu_Stainless_Steel_Hydraulic_Lift_Trolley_20261105.xlsx  # [NEW] 最终对外交付的唯一 Excel 件；保留 ATS logo、签署区图、第二张 CDD -1.5T 规格表及全部既有版式
```

## Agent Extensions

### Skill

- **folder-structure-guard**
- Purpose：新建 `00_Inbox/20261105_PI_EXW义乌_全不锈钢液压搬运车/` 工作目录与 `11_单据/` 下交付文件前，过命名自检四问，确保批次目录、文件名与 `AGENTS.md` §六 一致。
- Expected outcome：目录与文件名合规，不出现乱名或散落临时件，索引可追溯。
- **asset-desensitization-preflight**
- Purpose：产品实拍图嵌入对外 PI 前，快速核查是否含原厂品牌水印、上游厂名、联系方式或买家身份标记。
- Expected outcome：确认该图可按原样嵌入；若发现上游信息则只做裁切/抹除（不替换主体名称），并把处理动作记入校验汇总。
- **file-first-deliverable-guard**
- Purpose：确保最终 xlsx 物理落盘到 `11_单据/` 并作为文件交付，而非仅在对话里描述结果。
- Expected outcome：用户可直接打开的唯一交付件路径明确、文件存在且可打开。