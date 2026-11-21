---
name: listing-image-pipeline
overview: 把「商品草稿图片不足时如何补图与质检」固化为常驻规则 + 可复用技能流水线（扫快照→出缺口表→按来源分级补图→质检门禁），并用既有实拍原图产出样例成品验证脚本可用。
todos:
  - id: rule-draft
    content: 写 .codebuddy/rules/listing_image_pipeline.md：图位基准、缺口阈值、T1–T4 分级、网络素材四禁、落盘与质检断言
    status: pending
  - id: skill-scaffold
    content: 建 .codebuddy/skills/listing-image-pipeline/ 的 SKILL.md 与三合一模板，规则只引用不复写
    status: pending
    dependencies:
      - rule-draft
  - id: scan-gap
    content: 实现 scan_draft_images.py 与 image_gap.py，对 07_6204RS 快照实跑出缺口表验证
    status: pending
    dependencies:
      - skill-scaffold
  - id: build-slots
    content: 用 [subagent:code-explorer] 梳理 _work 算法后实现 build_slot_images.py 的 main/detail/dim 三模式与 --dry-run
    status: pending
    dependencies:
      - scan-gap
  - id: ledger-qc
    content: 实现 source_ledger.py 与 qc_image_gate.py，落地 9 条质检断言与来源反向校验
    status: pending
    dependencies:
      - build-slots
  - id: sample-run
    content: 用 [skill:canvas-parameter-generator] 在 03_PU 实拍原图上跑出样例成图与质检报告，标注「流水线自检非交付」
    status: pending
    dependencies:
      - ledger-qc
  - id: wire-and-verify
    content: 改 CODEBUDDY.md 分诊表与 CHANGELOG、批次索引追加，跑 skills_sync --check 与 ux_verify 收尾
    status: pending
    dependencies:
      - sample-run
---

## Product Overview

把「商品草稿图片不足时如何补齐并验收」从一次性手工操作，固化为常驻规则 + 可复用流水线：任何草稿进场，先量出「现有几张、缺哪几位」，再按来源分级补图，最后过质检门禁才算素材合格。本轮不批量处理具体商品，只交付规则、流水线脚本，以及用既有实拍原图跑出的自检样例。

## Core Features

- **图位基准表**：主图 6 位（1 主视觉、2 正面、3 尺寸标注、4 结构/密封对比、5 应用场景、6 包装）+ 详情 6 区块（参数、尺寸、细节、场景、包装、公司介绍），每位写明画面要求、是否可外采、最低张数。
- **现状扫描与缺口表**：读发布页快照，列出主图 URL、详情图 x/y、公司介绍图 x/y、后台报错项；与基准表比对，输出「缺哪一位、缺几张、补法、优先级」。
- **来源分级**：T1 实拍原图（仅擦凸印、像素级比对）、T2 实拍像素确定性排版、T3 代码矢量制图、T4 模型合成（仅详情背景/场景，且须标注）。主图 1–2 位只认 T1/T2。
- **网络素材使用边界**：只补详情位的场景/应用/包装类；必须去水印、去第三方 logo、不改产品结构；每张登记来源链接与抓取时间，无来源不入库。
- **成品输出规格**：主图 1:1、1000×1000、≤5 MB、纯白底；详情图 750 宽画布、正文字号 ≥16 px、表格单元格自动换行。
- **质检门禁**：尺寸与比例、体积、白底四角、边缘残影、EXIF 清理、中文字残留、第三方 logo 人工目检、图文数字一致性；不过门禁的图不允许进「可上传」目录。
- **样例能力验证**：用一批真实实拍原图跑通全流程，产出可直接看的成品图与质检报告，并明确标注「流水线自检、非商品交付」。

## Tech Stack

- 语言与库：Python 3 + Pillow（工作区已在用，`03_PU承载轮` 的 `_work/` 与 `tools/05_图片视频/` 均为 Pillow 路线，不新增依赖）。
- 快照解析：正则解析发布页 HTML（沿用 `07_6204RS` 与 `03_PU` 已用做法：抓 `image-upload-mainImg-tag` 区段、`sc0x.alicdn.com/kf/` 图片 URL、`Details of the picture (x/y)`、`Company Picture (x/y)`、`Error Item`）。
- 文档产出：Markdown（规则、SKILL、缺口表、质检报告、台账），一律用写入/替换工具生成，不用脚本改 md。
- 调用方式：CLI 参数化脚本，PowerShell 逐个调用（遵守 `engineering-ops`：一条命令一件事，不串长链）。

## Implementation Approach

**总体策略**：规则层负责「什么算合格、什么不许做」，技能层负责「怎么做」，脚本层负责「批量且可复跑」。三层各自单一职责，规则是唯一判据来源，SKILL 只引用不重写规则原文，避免漂移。

**关键决策**

1. **复用既有约定而不是另起一套**：图位命名沿用 `{型号}_{主图NN|详情DN}_{位名}_v{n}.png` + `_1000.png` 派生；来源分级直接沿用 `03_PU…/03_产出/图位/图位对照_全套_20261103.md` 已落地的 T1–T4，不新造概念。
2. **把一次性脚本抽成 CLI**：`03_PU…/图位/_work/` 的 27 个 py 里，`deemboss_lib.py`（擦凸印）、`clamp.py`（边缘钳白）、`matte.py`（白底化）、`reframe.py`（等比补白）、`verify_edit.py`（像素级比对）已具备核心算法，抽成参数化入口，不再散落复制。
3. **白底钳制用边缘连通域而非全局阈值**：从四边 flood fill 判定背景连通域，只把与边界相连的白/近白像素钳到 `#FFFFFF`，产品内部高光不动——这是 `03_PU` 已验证可保住轮廓的做法，避免把轮面/密封圈高光一起漂白。
4. **T1 必须有可计算的证据**：与原图逐像素比对，差异 >40 的像素占比 ≤0.05%、轮廓 bbox 位移 ≤1 px、宽高比 Δ ≤0.005，三条同时满足才允许标 T1；否则降级 T2/T4 并在台账写明。
5. **网络素材「先登记后使用」**：`source_ledger.py` 生成 `来源台账_图位_YYYYMMDD.md`，每行含 URL、抓取时间、Tier、使用位、处理动作、授权判断；台账没写的图，质检直接判不合格。
6. **不引入 OCR 硬依赖**：中文字残留检测优先走「可选 pytesseract，缺失则降级为人工目检清单」，避免为一处检查装一整套 OCR 环境。

**性能与可靠性**

- 单图按需加载、处理完显式 `close()`；批量默认逐张流式，2048² RGBA 峰值内存约数十 MB，50 张内不累积。
- 白底钳制为线性扫描 + flood fill，复杂度 O(W·H)，单张 2048² 在秒级。
- 体积控制双保险：PNG 优先，超 5 MB 自动回退量化/JPEG q90 并记录实际体积。
- 所有脚本 `--dry-run` 先出计划再落盘，避免误覆盖；输出目录已存在同名文件时拒绝写入并提示版本号递增。

**避免技术债**：不新建第二套命名法、不复制算法、不在规则里写死某一商品；新规则通过 `CODEBUDDY.md` 分诊表路由，保持该文件 ≤40 行（只加一行、必要时合并现有行）。

## Architecture Design

三层单向依赖：规则（判据）→ 技能（流程）→ 脚本（执行）。脚本不读规则文件，判据以参数/常量注入；规则不写脚本细节，只写阈值与红线。

```mermaid
flowchart LR
  A[发布页快照 HTML] --> B[scan_draft_images.py]
  B -->|现状 JSON| C[image_gap.py]
  C -->|缺位表 MD| D{补图}
  D -->|T3 矢量制图| E[build_slot_images.py --mode detail]
  D -->|T1/T2 实拍或实拍修图| E
  D -->|网络素材 仅详情位| F[source_ledger.py]
  F --> E
  E -->|成品 PNG| G[qc_image_gate.py]
  G -->|通过| H[02_素材/图位/可上传]
  G -->|不通过| D
  G -->|质检报告| I[质检_图位_YYYYMMDD.md]
```

## Directory Structure

```
.codebuddy/
├── CODEBUDDY.md                                  # [MODIFY] 分诊表加一行「补图/图位/素材不足 → rules/listing_image_pipeline.md + skills/listing-image-pipeline」；控制在 40 行内，必要时合并现有行
├── CHANGELOG.md                                  # [MODIFY] 追加本次新增规则与技能条目
├── rules/
│   └── listing_image_pipeline.md                 # [NEW] 常驻规则正本。含：①图位基准（主图 6 位 + 详情 6 区块，每位张数与画面要求）；②缺口判定阈值（主图 <6 或详情 <6 或详情 0 张即判不足）；③来源分级 T1–T4 定义与允许位（主图 1–2 位只认 T1/T2）；④网络素材四条硬禁（主图不得用他人产品图、必须去水印、必须去第三方 logo、不得改产品结构）；⑤落盘命名与目录（02_素材/图位、可上传/、_历史/）；⑥质检 9 条断言与放行口径；⑦与 image-edit-brief / canvas-parameter-generator / asset-desensitization-preflight 的引用关系。
└── skills/
    └── listing-image-pipeline/
        ├── SKILL.md                              # [NEW] 技能入口。写触发词（补图、图位、素材不足、图片不够、改图、质检）、六步流程、与规则的引用边界、常见误用（把 T4 当主图、跳过台账、跳过 QC）。
        ├── templates/
        │   └── 图位基准_主图6位_详情6区块.md      # [NEW] 可直接抄的图位表模板 + 缺口表模板 + 质检报告模板（三合一，含填写示例）
        └── scripts/
            ├── README.md                         # [NEW] 五个脚本的入参、出参、典型调用序列与失败处置
            ├── scan_draft_images.py              # [NEW] 解析快照 HTML：输出 itemId/标题/主图 URL 列表/详情图 x,y/公司图 x,y/报错项；可选 --download 把远程图存到 02_素材/主图_现有/ 并按内容重命名
            ├── image_gap.py                      # [NEW] 读现状 JSON + 图位基准，输出 清单_图位缺口_YYYYMMDD.md（缺位、缺张数、建议 Tier、素材要求、优先级、阻塞项）
            ├── build_slot_images.py              # [NEW] 出图主入口。--mode main：白底化+边缘钳白+等比补白 1:1+1000×1000+≤5MB；--mode detail：750 宽画布排版（标题条、页脚、表格，正文 ≥16px，单元格自动换行）；--mode dim：尺寸标线图（d/D/B 三向箭头）；全部支持 --dry-run、--tier 标注、--out 指定目录
            ├── qc_image_gate.py                  # [NEW] 质检门禁：尺寸/1:1 偏差 ≤0.5%/体积 ≤5MB/四角白底/边缘残影（差异 >40 像素占比）/EXIF 已清/可选 OCR 中文/台账登记；输出 质检_图位_YYYYMMDD.md 与机器可读 PASS-FAIL
            └── source_ledger.py                  # [NEW] 外部素材台账：登记 URL、抓取时间、Tier、使用位、处理动作、授权判断；提供 --check 反向校验「目录里每张外采图都能在台账中找到」

00_Inbox/2026年10月28日商品优化/
├── 00_索引.md                                    # [MODIFY] 追加一节「图片流水线」，只追加不整写，列规则/技能路径与样例位置
└── 03_PU承载轮_80x75-6204/03_产出/图位/
    └── _样例_流水线自检_20261105/                # [NEW] 样例输出。用该目录既有实拍原图（主图01 v2 底图、详情D3 细节底图）跑通：主图白底 1000² 1 张、详情 750 画布 1 张、尺寸图 1 张、QC 报告 1 份、README 1 份
        └── README.md                             # [NEW] 明确写「流水线自检样例，非商品交付，不得直接上传」
```

## Key Code Structures

仅约定脚本的 CLI 契约，不预写实现：

- `scan_draft_images.py --html <path> --out <json> [--download <dir>]`
- `image_gap.py --state <json> --basis <md 模板或内置默认> --out <md>`
- `build_slot_images.py --src <img> --mode main|detail|dim --tier T1|T2|T3 --out <dir> [--dry-run]`
- `qc_image_gate.py --dir <dir> --ledger <md> --out <md>`，退出码 0/1 表示 PASS/FAIL

## Implementation Notes

- **不要覆盖既有文档**：`方案_/清单_/核验_*.md` 一律不碰；本次只新增 `listing_image_pipeline.md`、`listing-image-pipeline/` 与样例目录。
- **主图红线要写进断言而非注释**：`build_slot_images.py --mode main` 若 `--tier T4` 直接拒绝执行并报错，防止有人用生成图充主图。
- **样例必须可复跑**：样例 README 里写清源图绝对路径与完整命令行，任何人重跑得到同一结果（同参数同输出）。
- **中文路径坑**：PowerShell 调用 Python 时优先 `python -X utf8`，路径用引号包裹；不要在 `python -c` 里内联中文路径（工作区既有教训）。
- **双侧技能一致性**：收尾跑 `python tools/skills_sync.py --check`，按提示同步另一侧；同时跑 `python tools/ux_verify.py` 确认验收项未破。
- **md 只用手写工具改**：`CODEBUDDY.md`、`00_索引.md`、`CHANGELOG.md` 用替换/写入工具，禁止脚本批量改。
- **影响面控制**：本次不动任何商品后台字段、不动 `07_6204RS轴承` 四份产出、不动 `03_PU` 已有 24 张成品。

## Agent Extensions

### Skill

- **image-edit-brief**
- Purpose: 提供逐图英文改图指令模板与平台图片硬约束（主图/详情图尺寸、logo 白名单、Edit 与 Generate 的分界）
- Expected outcome: 规则里的「逐图 prompt 必填」与质检里的「元素 ≤3」有可直接引用的判据，不另造标准
- **canvas-parameter-generator**
- Purpose: 参数图/尺寸标线图/包装图的矢量排版规范（750 宽、字号、网格、箭头、多语种字体回退）
- Expected outcome: `build_slot_images.py --mode detail/dim` 的排版参数直接照此实现，避免文字重叠与乱码
- **asset-desensitization-preflight**
- Purpose: 网络外采素材的脱敏分级判定（A 级留 Logo 切联系方式、B 级水印 100% 抹除、C 级冠名 ATS）
- Expected outcome: 规则中的「去水印/去第三方 logo」有可执行分级，而非一句口号
- **engineering-ops**
- Purpose: PowerShell 调用、中文路径、批量文件操作的防坑纪律
- Expected outcome: 脚本调用序列不因编码或引号问题失败
- **file-first-deliverable-guard**
- Purpose: 保证规则、技能、缺口表、质检报告、样例全部物理落盘并给出路径
- Expected outcome: 交付物可点开、可复跑，不在对话里飘着

### MCP

- **magpie-image**
- Purpose: 仅用于详情位（场景/背景）与白底抠图辅助，主图禁用
- Expected outcome: 样例中「场景位」有可用成图，且产出附带 Tier 标注与「不得用于主图」的说明
- **magpie-web-search**
- Purpose: 演示并固化「从网络查找相似/相同素材」的检索与取证路径（记录 URL 与抓取时间）
- Expected outcome: `source_ledger.py` 有一份真实来源台账样例，证明「无来源不入库」可执行

### SubAgent

- **code-explorer**
- Purpose: 精读 `03_PU…/图位/_work/` 的 27 个一次性脚本，定位可复用的擦凸印、白底钳制、像素比对实现
- Expected outcome: 抽出可复用的算法入口清单，避免重写与复制粘贴