---
name: kb-official-templates-fill
overview: 按阿里生意助手知识库官方三大铁律与已定四项口径，产出公司信息知识库上传正本 md，并用参数化脚本把 12 组销售技巧 + 48 组私域问答填入官方 Excel 模板工作副本，全量零双引号、零虚假陈述，完成核查后 pathspec 限定提交 git。
todos:
  - id: create-kb-docs
    content: 全量创建 01_company_profile_knowledge_base.md 与 kb_qa_dataset.json，落实四项决策口径
    status: completed
  - id: build-fill-script
    content: 新建 tools/fill_kb_xlsx.py，复制模板为工作副本并填充 12 条与 48 条
    status: completed
    dependencies:
      - create-kb-docs
  - id: verify-xlsx
    content: 跑写后断言校验：行数、零双引号、禁例号码、模板首两行未改
    status: completed
    dependencies:
      - build-fill-script
  - id: compliance-review
    content: 用 [skill:alibaba-listing-guard] 与 [subagent:trade-reviewer] 复核并修正英文与数字一致性，落盘内部核查台账
    status: completed
    dependencies:
      - create-kb-docs
  - id: scan-and-commit
    content: 用 [skill:engineering-ops] 跑四类敏感扫描，pathspec 限定提交并验证 implementation/ 干净
    status: completed
    dependencies:
      - verify-xlsx
      - compliance-review
---

## 用户需求

为阿里国际站【生意助手 - 知识库】产出可直接上传的三份交付物，并完成真实性核查与版本留痕：

1. **公司信息知识库上传正本**：`implementation/01_company_profile_knowledge_base.md`，纯英文正文，含公司介绍、六大出口保障壁垒、定制能力与工作流、商业合作与服务底线。
2. **销售技巧表**：官方模板 `销售技巧.xlsx` 填12 组买家异议应对。
3. **私域问答表**：官方模板 `私域问答知识模版 (1).xlsx` 填 48 组买家 FAQ。

两张 Excel 均自第 3 行起写入 A 列 index / B 列 content，产出可直接上传的文件。

## 官方三大铁律（硬约束）

1. 内容严禁包含任何英文双引号，因解析器遇引号会截断错位；
2. 严禁写死浮动产品单价，只讲阶梯策略、工况价值与运费破局，避免与商详价格打架；
3. 正文 100% 优先全英文，确保 AI 提取后可直接生成买家可读的地道文本。

## 已定四项口径（本轮用户决策，必须执行）

| 项 | 处置 |
| --- | --- |
| 公司年限 | 写核心团队自 2013 年起从事跨境工业出口、累计 10 余年行业经验；不得写 founded in 2015 / 11 years |
| 国别覆盖 | 写 80+ countries and regions（与官网一致）；不得写 120+ |
| 欧洲网络 | 只写欧洲本地售后与备件支持网络；不公开 Hannover / Parma 具体城市与实体 |
| 低报条目 | 改为合规口径：发票金额与 HS 编码必须一致，不接受低报或不一致申报 |


## 核心内容

- **公司信息正本**：抬头六项（官网 / 注册主体 / 执照地址英文定案 / 平台背书 / 质量体系 / 对外联系人）；六大优势（合作主机制造网络、出口级品控、远洋海运加固包装、拼柜免运费送仓破局、合规单证与清关协助、欧标工况适配）；定制范围与五步工程流程；商业与服务底线（12 个月核心件质保 + 随箱易损件包 + 终身视频指导、塑料耗材关闭质保、报价有效期、发货期定义、付款条件）。
- **销售技巧 12 条**：运费高、有无更便宜渠道、为何走阿里、质检与缺陷处理、批量议价、MOQ 协商、样品不满、转向同行、货损索赔、价高对比、第三方验货、我方优势。
- **私域问答 48 条**：公司定位与工厂性质、付款与 LC、混柜与木箱包装、新品与热销型号、质量控制与验厂报告、CE 与各类证书、质保与备件、订单跟踪与生产周期、装运与清关责任、代理与经销合作等。
- **内部核查台账**（不上传）：记录每条官网无据或与主数据冲突的断言、处置方式与依据来源，供终裁留痕。

## 视觉效果

Markdown 层级清晰、英文为主、关键数字加粗、零内部标记；Excel 严格沿用官方模板首两行说明与表头，仅 A/B 两列填充，第 3 行起顺序排列，可直接拖入后台上传。

## 技术栈选择

沿用项目既有工程模式，不引入新依赖：

- **语料正本**：JSON（`implementation/kb_qa_dataset.json`），结构化可 diff、可重复生成，xlsx 为派生产物，避免二进制不可追溯
- **文档落盘**：`write_to_file` 直接写 UTF-8 Markdown（遵守 `feedback_no_script_edits`：md 一律 write_to_file / replace_in_file，脚本只做 xlsx 填充与文件系统操作）
- **Excel 填充**：`tools/fill_kb_xlsx.py`（openpyxl），沿用 `tools/` 既有约定 —— 文件头 `# -*- coding: utf-8 -*-` + docstring 说明用途/原则/用法 + `sys.argv` 参数化（参照 `tools/gen_eu9_customer_matrix_xlsx.py`、`tools/sync_xlsx_from_csv.py`）
- **版本留痕**：Git CLI（PowerShell），遵循 `engineering-ops` skill 铁律

## 实现方案

### 核心策略

以用户两批草稿为内容基线（只增不减），先落 JSON 语料正本与 md 正本（口径在此层一次性收敛），再用参数化脚本把 JSON 灌入官方模板工作副本，最后做写后断言校验 + 合规复核 + 敏感扫描 + pathspec 限定提交。

### 关键决策与依据

**1. 不覆盖 Downloads 官方原件（用户原话是覆盖，此处调整）**

官方模板是平台下发的可回溯凭证，直接覆盖后若填充口径出错无法重置。改为先把两张模板复制为工作副本到 `implementation/kb_xlsx/`，填充副本并以 `ATS_` 前缀命名，Downloads 原件零改动。这与项目"只增不减"与 `asset-filename-guard` 的原始素材保护原则同构。

**2. 数据正本与派生产物分离**

60 条问答若直接写进 xlsx，改一个字就得重跑脚本且无法 code review。落 JSON 后：内容变更可 diff、可由 [subagent:trade-reviewer] 逐条审英文，xlsx 随时重建。

**3. 断言校验替代人工抽查**

60 个单元格逐个目检易漏。脚本内置机器可验断言：行数 = 12 / 48、无空单元格、全表 `"` 计数 = 0、禁例号码零命中、模板首两行与原件逐字一致。任一断言失败即中止，不产出半成品。

**4. 冲突内容的降级而非删除（保留商业张力）**

-认证类：官网仅 ISO9001、且未提及 CE。CE 一律改为"面向欧盟目的地按所选型号提供适用合规文件，确认型号与目的国后可提供完整文件包"；删除 RoHS / UKCA / SGS 断言式表述与具体指令号（2006/42/EC、2014/35/EU）。

- 工厂能力类：删除 robotic welding、weld seam ultrasound inspection、explosion-proof valves、cold-storage hydraulic oil rated down to -25°C —— 既无官网与主数据支撑，又暗示自营产线，触 contracted 口径红线。
- 型号类：`CBD20 series` 无主数据支撑，泛化为 compact lithium-electric pallet trucks。
- 年限与国别：按用户决策落2013 起团队口径与 80+ countries。

**5. 同库数字一致性治理（消除 RAG 自相矛盾）**

草稿中同时存在 5~8 / 7~8 天、15~20 / 15~25 天两套时效与两套付款口径，知识库内自相矛盾会导致 AI 乱答。统一为 Max 拍板口径：现货与标准件 7~8 个工作日、定制 15~25 个工作日；海运参考欧洲 25~35 天、美西 18~28 天、东南亚 12~20 天；付款统一 30% T/T 定金排产 + 70% 尾款见提单副本与装运前验货照片后放柜，删除"70% before factory release"表述。展会行去掉 CeMAT (Hannover) 与"每年欧洲现场拜访"等无据表述，改为定性表述；DDP/DAP 按项目规则写明指定地点并说明取决于目的地国进口合规与清关能力。

**6. 保留 Max 四项底牌**

contracted manufacturing partners 身份口径、≥ $800 免运费送仓门槛（佛山/水头/义乌/宁波，属服务门槛非产品单价，不违反铁律 2）、机械 12 个月核心件质保 + 随箱易损件包 + 终身视频指导 / 塑料耗材关闭质保、意西母语破冰英文报价。

## 实现注意事项

- **联系方式管控**：对外只留 Cooper Chen（Technical Sales Director）/ cooper.c@atstrading.cn / +86 152 8265 1307。官网公示的 `maxtan@atstrading.cn`、`+39 3939808888`、`+86 15927204010` 属 Max 与连董红线号码，禁止写入任何交付物；不提供银行与清关联系方式。
- **禁写项**：银行账号、SWIFT、USD 收款地址、法人姓名、统一社会信用代码、内部风险案例（海关卡货 80 美金/天、提单改单费 2000+ 美金）、团队薪酬结构。
- **敏感扫描正则**：`1[3-9][0-9]{9}` 手机号；定向禁例 `15927204010`（Max 私人号）、`5679`（Max 海外号尾段）、`8888`（连董海外号尾段，需带边界避免误命中金额）；违规工厂表述 `our own factory|assembly line|manufacturing base`；密钥 `(api[_-]?key|password|secret|bearer|token)`。
- **中文路径防乱码**（engineering-ops 铁律 6）：脚本以 `--template` / `--out` 参数接收路径，命令行不硬写中文；模板定位用 glob 匹配 `Downloads/*.xlsx` 并跳过 `~ 临时文件。
- **git 铁律**：仓库有大量其他脏文件，仅对本次新增文件做 pathspec 限定 add，禁 `git add .` / `-A`；commit message 单行（PowerShell 中文多行会报 string is missing the terminator）；提交后 `git log -1 --stat` + `git status --short -- implementation/` 验证。
- **性能**：单表 60 行写入，一次 load_workbook + 一次 save，复杂度 O(n) n=60，无需优化；校验读回一次即可。
- **上传动作属用户侧**：My Alibaba → 生意助手 → 知识库 → 对应库 → + 上传知识；公司信息库需勾选"配置知识库文件全域买家可见"，本次不代执行。

## 目录结构

```
implementation/
├── plan.md                                   # [不改] v1.1 方案正本（已提交 023cf52）
├── knowledge_base_assets.md                  # [不改] 30 组问答语料底稿（已提交 86782e5）
├── 01_company_profile_knowledge_base.md      # [新建] 公司信息知识库上传正本。纯英文正文；抬头六项（官网
│                                            #   https://atstrading.cn/en、注册主体 ATS International Trading、
│                                            #   执照地址英文定案全称、EU Top-Seller 背书、ISO 9001 官网声明、
│                                            #   Cooper 对外联系方式）；§1 公司介绍（定位与 80+ countries 网络、
│                                            #   contracted manufacturing partners 供应链模式）；§2 六大出口保障壁垒；
│                                            #   §3 定制能力与五步工程流程；§4 商业合作与服务底线。零产品单价、零 MOQ 数字
├── kb_qa_dataset.json                        # [新建] 两表语料正本。sales_tactics 12 条 + private_qa 48 条，
│                                            #   每条含 index 与 content；全量零英文双引号、字段内零逗号以规避│                                            #   CSV 结构冲突；数字口径与 md 正本一致
├── _internal_kb_fact_check.md                # [新建·不上传] 核查与冲突台账。逐条记录官网无据或与主数据冲突的
│                                            #   断言（CE/RoHS/UKCA/SGS、机器人焊接、焊缝超声检测、防爆阀、
│                                            #   -25C 低温液压油、CBD20 型号、120+ 国、2015 成立、Hannover/Parma、
│                                            #   低报条目）、处置方式、依据来源；并留痕用户四项决策
└── kb_xlsx/
    ├── ATS_Sales_Tactics_20261015.xlsx       # [新建] 销售技巧表。官方模板工作副本填充结果，12 行数据
    └── ATS_Private_QA_20261015.xlsx          # [新建] 私域问答表。官方模板工作副本填充结果，48 行数据
tools/fill_kb_xlsx.py                         # [新建] 参数化 Excel 填充与校验脚本。用法：
 #   python tools/fill_kb_xlsx.py --tpl <模板> --out <输出> --data <json>
                                             #   --sheet <工作表> --start-row 3；内置断言校验，失败即中止不产出半成品
```

## 关键代码结构

脚本与数据正本之间的契约（须精确，否则填充错位）：

```python
# tools/fill_kb_xlsx.py 参数契约
# --tpl      官方模板路径（只读，不修改）
# --out      输出工作副本路径
# --data     kb_qa_dataset.json 路径
# --sheet   目标工作表名（销售技巧=Sheet1，私域问答=qa_templates）
# --start-row 数据起始行，固定 3（第 1、2 行为官方说明与表头，禁止改动）

# kb_qa_dataset.json 数据契约
{
  "sales_tactics": [ # 12 条，填 销售技巧.xlsx
    { "index": "Freight costs are high.", "content": "For heavy machinery ... zero English double quote." }
  ],
  "private_qa": [                         # 48 条，填 私域问答知识模版 (1).xlsx
    { "index": "Where is your factory?", "content": "Our export operations headquarters ..." }
  ]
}

# 写后断言（全部通过才判定成功）
# 1) 第 1、2 行与官方模板原件逐字一致（含 A1 说明文本与 A2/B2 表头 index/content）
# 2) A/B 列数据行数 == 期望值（12 / 48），无空单元格
# 3) 全表英文双引号计数 == 0
# 4) 禁例号码 15927204010 / 5679 / 8888 零命中
# 5) 违规工厂表述 our own factory|assembly line|manufacturing base 零命中
```

## Agent Extensions

### Skill

- **alibaba-listing-guard**
- Purpose：按阿里国际站上架核验标准复核三份对外物料真实性，主体锁定 ATS International Trading（不带 Co., Ltd. 后缀），逐项核查认证表述、联系方式、产地与生产模式一致性，禁止无据数字
- Expected outcome：输出问题清单并逐条闭环，确保公域可见文档零虚假陈述、零红线表述，CE 等认证降级表述获确认

- **engineering-ops**
- Purpose：约束 git pathspec 限定提交、单行 commit message、中文路径防乱码、四类敏感正则复扫、写后断言校验流程
- Expected outcome：提交范围精确仅含本次新增文件，四类敏感扫描零泄漏，xlsx 断言全过，Downloads 官方原件零改动

### SubAgent

- **trade-reviewer**
- Purpose：对 md 正本与 60 条问答做对外商务英文质量审核（商务英文标准、审校维度、去 AI 痕迹）与反幻觉三查（日期 / 法规 / 数值），重点核验两张表与 md之间的时效、付款、质保、认证数字一致性
- Expected outcome：审核报告 + 落盘修正，英文地道、数字无矛盾、无幻觉数据，零英文双引号不被引入