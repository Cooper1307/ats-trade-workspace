---
name: patrick-whatsapp-archive
overview: 把 Patrick 的两个 WhatsApp 导出包（私聊 + 群聊）解压归档、逐条双语结构化、30 个媒体全量解读，产出单客户资料清单、合并时间线与采购需求分析，并按去重/过时/缺失口径登记，全部落在 00_Inbox/whatsapp聊天记录/客户_Patrick/ 内。
todos:
  - id: unpack-and-fingerprint
    content: 用 [skill:engineering-ops] 解压两个 zip 到 2026-11-05_私聊/_解压 与 _群聊/_解压，登记 MD5/SHA-256 指纹，重复 mp4 只留一份建占位说明
    status: completed
  - id: build-bilingual-corpus
    content: 用 wa_archive.py extract 生成逐日分块稿，叠加中文译文层，产出 264 条全量双语语料并通过 verify
    status: completed
    dependencies:
      - unpack-and-fingerprint
  - id: decode-media
    content: 用 ffmpeg 抽 6 片视频关键帧、fitz 抽方案册 PDF、逐张看图 22 张，写 [skill:chat-voice-mirror] 口径的画面与作用描述
    status: completed
    dependencies:
      - unpack-and-fingerprint
  - id: media-ledger
    content: 汇总 29 条唯一媒体解读为 04_媒体解读台账，每条含画面内容、对话作用、相对路径
    status: completed
    dependencies:
      - decode-media
  - id: merged-timeline
    content: 合并私聊、群聊、包外三类来源为 02_全量双语时间线，按日分节并标注来源图例
    status: completed
    dependencies:
      - build-bilingual-corpus
      - media-ledger
  - id: customer-list
    content: 用 [skill:customer-profile-standard] 与 [skill:evidence-first-no-guess] 产出 01_客户资料清单，含字段来源、分类标签、缺失标注、分类标准说明
    status: completed
    dependencies:
      - merged-timeline
  - id: demand-analysis
    content: 产出 03_采购需求分析：需求分层、三条硬否决、价格锚点链、出 PI 缺口与下一步
    status: completed
    dependencies:
      - merged-timeline
  - id: dedupe-log-and-index
    content: 写 05_去重与过时登记、00_索引_README，并在 whatsapp聊天记录 顶层索引增补 Patrick 一节
    status: completed
    dependencies:
      - customer-list
      - demand-analysis
  - id: verify-and-receipt
    content: 跑 verify 与只读断言（264 块 / 29 唯一媒体 / 路径可达 / 哈希一致），用 [skill:file-first-deliverable-guard] 出回执
    status: completed
    dependencies:
      - dedupe-log-and-index
---

## User Requirements

- 输入：`00_Inbox/whatsapp聊天记录/客户_Patrick/` 下两个导出包 —— 1 对 1 私聊（193 条消息块、2026-09-30 至 2026-11-05 16:34）与群聊 `ATS x Patrick-Stone Machinery`（71 条、2026-09-30 建群至 10-13），媒体合计 30 件（22 图 / 7 视频 / 1 份意语方案册 PDF，其中 1 个视频双包重复）。
- 要求一：汇总客户基本信息（姓名、联系方式、公司、职位等），按行业或合作状态分类归档，去除重复与过时记录，统一格式与字段命名，对缺失关键信息逐条标注，输出结构清晰、便于检索的客户资料清单，并说明分类标准与数据来源。
- 要求二：按时间线完整梳理聊天记录，图片、视频、PDF 等媒体需结合聊天上下文读取并就地解读，不能只登记文件名。
- 追加要求：**必须单独产出采购需求分析**（需求分层、否决项、价格锚点、成单缺口）。
- 已确认口径：只动 `00_Inbox/whatsapp聊天记录/` 目录内文件，照 `客户_Fabian` 惯例建 `YYYYMMDD_私聊/_解压` 结构；不回写 `00_Inbox/客户档案/` 既有档案；媒体全量解读（图逐张看 + 视频抽帧 + PDF 抽文字）；时间线全量逐条双语对照；导出包外进展（11-05 17:00 之后）合并入时间线但须标注来源。

## Product Overview

一个自包含的内部客户档案包：解压归档可回溯到原始字节，逐条双语语料可全文检索，媒体台账与时间线互相咬合，客户清单与采购需求分析各成一份可直接用于跟进决策的文档。全部文件标「内部使用，含客户个人信息，不得外发」。

## Core Features

- 归档：原包与解压产物同日目录并存，内容指纹（MD5/SHA-256）登记，重复件去重不删除。
- 客户资料清单：统一字段表 + 分类标签 + 合作状态 + 缺失标注 + 逐字段来源。
- 全量时间线：264 条消息逐条「时间 / 发送者 / 意语原文 / 中文」，私聊、群聊、包外三类来源可辨。
- 媒体台账：22 图逐张视觉描述、6 个唯一视频抽帧解读、12.9MB 方案册 PDF 分页提文，每条给「画面内容 + 在对话中的作用」。
- 采购需求分析：需求分层（已放弃 / 在评估 / 新升级 / 潜在打包）、硬否决项、价格锚点链、出 PI 前缺口。
- 去重与过时登记：被取代的旧报价、被否决的方案登记为「已作废 + 被谁取代」，只登记不删。
- 索引挂接：顶层 `00_索引.md` 增补 Patrick 线，包内 `00_索引_README.md` 做文件地图。

## Tech Stack Selection

- 归档/解析：Python，**复用** `tools/whatsapp/wa_archive.py`（inspect / scan / extract / verify / attachments / all）与 `tools/whatsapp/wa_txt_to_csv.py`，不另写解析器，避免正则口径漂移。
- 媒体：`ffmpeg`（`C:\ProgramData\chocolatey\bin\ffmpeg.exe`）抽帧；`PyMuPDF (fitz)` 抽 PDF 文字与页图；`read_file` 直读 jpg 做视觉判读。
- 交付：手写 Markdown（`write_to_file` / `replace_in_file`），**禁脚本生成正文**；脚本只做解压、抽帧、哈希、统计。
- 校验：`wa_archive.py verify` 反解析回消息块逐行比对 + 只读断言脚本（条数 / 媒体数 / 哈希 / 相对路径可达）。

## Implementation Approach

四段式：**归并 → 结构化 → 解读 → 成文校验**。

1. **归并**：两个 zip 各自按内容 SHA-256 建指纹表，先判重再解压。`VID-20261013-WA0003.mp4`（8,509,873 B）双包重复，只保留私聊目录实体，群聊侧建同名占位说明，不复制两份 8.5MB。
2. **结构化**：`wa_archive.py extract` 按日渲染，保留原始时间戳逐字（不做时区换算、不改 12/24 时制）；再在渲染稿之上叠中文译文列。中文译文为**新写层**，原文行一个字不动，这样 `verify` 仍能通过。
3. **解读**：媒体按「文件名 → 时间戳 → 前后 3 条消息」定位上下文，先看内容再写作用，避免看图说话脱离对话。
4. **成文**：清单、时间线、需求分析、媒体台账、去重登记各自单文件，互不重复叙述，靠交叉引用连接。

关键决策与取舍：

- **译与原文分列而非混排**：混排会让 `verify` 失效、也会让后续写话术时找不到原句；分列多占版面但保住了语料的可回灌性。
- **媒体只写一行描述 + 路径**：29 个媒体若各写一段，时间线会被图片描述淹没；一行描述 + 相对路径既满足「结合聊天解读」又保住可读性，细节留给媒体台账。
- **过时记录「登记不删除」**：$998 EXW / $1,790 DDP SIF 口径与「电动版」方案都被后文推翻，删掉会导致复盘时看不出客户为什么转向；改用「状态 + 被取代方」两列。
- **包外进展同表但标来源**：用户要求合并可读，故时间线按真实时间排序，来源列写 `[私]` `[群]` `[包外·交接档案]`，一眼可辨哪些不在导出包内。

性能与可靠性：

- 264 条消息、50.6MB 视频，规模小，瓶颈只在视频抽帧。抽帧用 `-ss` 关键帧定位（每片 3–5 帧：首帧 / 1/4 / 1/2 / 3/4 / 末帧），避免全片解码；抽出的帧降采样到长边 1024 再读，控制读图 token。
- PDF 12.9MB 为图册型，逐页提文字量少，按页渲染缩略图判读版式，不整本高分辨率渲染。
- 全程只读源包，写操作只落在新建目录；一旦断言失败，回滚成本仅为删新建目录。

## Implementation Notes

- **源件不可变**：两个 zip 只做移动（移入日期目录）与解压，不解压覆盖、不改名内部条目；移动前先记 SHA-256，移动后复核一致。
- **中文路径坑**：PowerShell 调 Python 时用 `python -X utf8`，路径用绝对路径引号包裹；`python -c` 内联长中文易 mojibake，改用 `runpy.run_path` 或落 `.py` 文件执行。
- **字段只认三个来源**：① 聊天原文 ② 既有 `档案_Patrick_意大利石材工坊_20261105.md` 已确认项（须标出处）③ 用户交接档案（标「包外」）。OSINT/推断一律 `【待核实·推断】` 且不进「基本信息」主表。
- **缺失即标注**：职位、平台档案、买家 ID、年采购额等包内无证据的字段写 `【待补】` / `【无平台档案】`，不猜填。
- **金额与汇率**：原文金额逐字保留（`$1.790` 不改成 1,790.00）；仅在采购需求分析内做人民币折算时用 `1 USD ≈ 6.73 RMB` 并标注「折算基准日 2026-11-05，仅供内部测算，不进对客件」。
- **供应商隔离**：三德 / 万龙 / Stoneplus 等上游名称只出现在「内部来源」小节，不出现在任何拟发文本；本次不产出对客稿。
- **红线**：不发价格、不提质保、不起草发给 Patrick 的消息；文件头统一「内部使用 · 含客户个人信息 · 不得外发」。
- **不动无关目录**：不修改 `00_Inbox/客户档案/`、`03_distilled/`、`10_对外交付/`；`00_索引.md` 只在 whatsapp聊天记录 顶层索引内追加一节。

## Architecture Design

```mermaid
flowchart LR
  A[两个 zip 原件] --> B[内容指纹 MD5/SHA-256]
  B --> C{重复判定}
  C -->|唯一| D[2026-11-05_私聊/_解压<br/>2026-11-05_群聊/_解压]
  C -->|重复 VID-20261013| E[保留一份 + 占位说明]
  D --> F[wa_archive extract<br/>逐日分块 md]
  D --> G[媒体批处理]
  G --> G1[read_file 看图 22 张]
  G --> G2[ffmpeg 抽帧 6 片]
  G --> G3[fitz 抽 PDF 文字/页图]
  F --> H[叠加中文译文层]
  G1 --> I[媒体解读台账]
  G2 --> I
  G3 --> I
  H --> J[全量双语时间线]
  I --> J
  B --> K[去重与过时登记]
  H --> L[客户资料清单]
  J --> M[采购需求分析]
  L --> N[00_索引_README + 顶层索引补节]
  M --> N
  J --> N
  K --> N
  N --> O[verify + 只读断言]
```

## Directory Structure

```
00_Inbox/whatsapp聊天记录/客户_Patrick/
├── 2026-11-05_私聊/
│   ├── WhatsApp Chat with Patrick ♉.zip          # [MOVE] 原件移入，不改名
│   └── _解压/                                     # [NEW] 目录
│       ├── WhatsApp Chat with Patrick ♉.txt      # [NEW] 原文，逐字不动
│       └── IMG-*.jpg ×15 / VID-*.mp4 ×4          # [NEW] 19 件媒体
├── 2026-11-05_群聊/
│   ├── WhatsApp Chat with ATS x Patrick-Stone Machinery.zip  # [MOVE]
│   └── _解压/                                     # [NEW]
│       ├── WhatsApp Chat with ATS x Patrick-Stone Machinery.txt
│       ├── IMG-20261008-WA0005~0011.jpg ×7
│       ├── VID-20261001-WA0001.mp4 / VID-20261008-WA0000.mp4
│       ├── VID-20261013-WA0003.mp4_重复件说明.md # [NEW] 不复制 8.5MB，指向私聊实体 + SHA-256
│       └── ATS_Soluzioni_Officina_Marmo_IT.pdf   # 12.9MB 意语车间方案册
└── _提取_20261105/                                # [NEW] 本次全部产出
    ├── 00_索引_README.md                          # 文件地图 + 阅读顺序 + 断言结果 + 源件哈希表
    ├── 01_客户资料清单_Patrick.md                 # 基本信息表（字段/值/来源/状态）、分类标签、合作状态、缺失标注、分类标准、数据来源分级
    ├── 02_时间线_全量双语_20260930-20261105.md    # 按日分节，四条 264 行：时间|发送者|原文|中文，媒体行就地嵌入
    ├── 03_采购需求分析_Patrick.md                 # 需求分层、硬否决项、价格锚点链、决策链、出 PI 缺口、跟进动作
    ├── 04_媒体解读台账_20261105.md                # 29 条唯一媒体，每条：文件/时间/方向/画面内容/对话作用/路径
    ├── 05_去重与过时登记_20261105.md              # 双包重复、被取代报价、被否决方案，登记不删除
    └── _frames/                                   # [NEW] 6 片视频抽帧，命名 VID-xxx_f01.jpg
00_Inbox/whatsapp聊天记录/00_索引.md               # [MODIFY] 增补 Patrick 客户线一节
```

各文件实现要点：

- `01_客户资料清单_Patrick.md`：字段按 `customer-profile-standard` 四类必含（基本信息 / 沟通记录 / 分类标签 / 跟进状态），姓名 Patrick Lallai、公司 ART & STONE di Lallai Patrick、地区 Saluzzo (CN)、WhatsApp `+39 339 820 3898`、对接人 Cooper、状态「需求明确（品类已从搬运设备转向加工设备）」；职位、平台档案、买家 ID、年采购额写 `【待补】`；每个有值字段附来源标记。
- `02_时间线`：开头放「怎么读这张表」与来源图例；每个活跃日一节，节首一句当日主线；媒体行格式 `[媒体] IMG-xxx.jpg → 画面内容 → 作用`；关键承诺/报价用引用块单独摘出，不止写进表格。
- `03_采购需求分析`：必须回答「已放弃什么、在评估什么、新升级什么、能打包什么」「三条硬否决（3 米尺寸 / 无行吊 / 大理石粉尘）」「价格锚点从 $1,790 到欧版 4.5–6.5 万欧再到 3 轴 8–9k、5 轴 12k+ USD CIF Genova」「出 PI 还缺轴数、预算、CE 与清关口径」。
- `05_去重与过时登记`：逐条给「原记录 / 时间 / 被谁取代 / 现行口径 / 处置」，含双包重复的 mp4、$998 EXW 与 $1,790 DDP、被 `SCONSIGLIAMO la versione elettrica` 否决的电动版、以及被 11-05 反转取代的推车主线。
- 校验断言：私聊 193 块 / 群聊 71 块 / 合计 264 块；媒体 30 件、唯一 29 件；文件名与原文引用逐字一致；所有 `_解压/` 相对路径可打开；`wa_archive.py verify` 对两份 txt 均通过。

## Agent Extensions

### Skill

- **customer-profile-standard**
- Purpose：定死客户资料清单的四类必含内容、字段命名、状态机（选型期→需求明确→方案确认→已报价→谈判中→已成交）与缺失标注口径。
- Expected outcome：`01_客户资料清单_Patrick.md` 字段齐、状态可判、缺失项显式标注，且不与既有客户档案命名冲突。

- **folder-structure-guard**
- Purpose：校验 `2026-11-05_私聊/_解压`、`_提取_20261105` 等目录与文件命名是否符合 `AGENTS.md` §6.4。
- Expected outcome：新建文件全部符合「类型_对象_限定_YYYYMMDD」命名，无临时名、无重复件堆积。

- **evidence-first-no-guess**
- Purpose：约束字段与媒体描述只能来自实测（zip 内容、聊天原文、看图结果），查不到即写缺失。
- Expected outcome：清单中零臆测字段，所有 `【待补】` 有据可查，包外信息全部带来源标记。

- **chat-voice-mirror**
- Purpose：从 264 条真实对话提炼 Cooper 与 Patrick 的语气指纹（小写、少标点、短气泡、emoji 使用、称呼变化 `patrick`→`Coop`），作为时间线「语气与关系演变」小节的依据。
- Expected outcome：产出可复用的语气指纹段落，供后续写回复时对齐，不需重新翻聊天记录。

- **file-first-deliverable-guard**
- Purpose：确保清单、时间线、需求分析、媒体台账、去重登记全部物理落盘，不在对话里堆长文。
- Expected outcome：`_提取_20261105/` 下五份文件齐全，对话只给结论摘要与文件路径。

- **engineering-ops**
- Purpose：规避 PowerShell 中文路径编码、长命令截断、解压覆盖等操作坑。
- Expected outcome：解压与抽帧命令一次跑通，源件哈希在移动前后一致，无误删。