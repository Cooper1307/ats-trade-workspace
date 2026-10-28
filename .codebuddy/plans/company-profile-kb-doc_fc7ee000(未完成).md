---
name: company-profile-kb-doc
overview: 联网核查官网 atstrading.cn 后，全量创建 implementation/01_company_profile_knowledge_base.md（公司介绍 / 六大优势 / 定制能力与服务流程，中英双语正本），官网无据的数字型断言标【待核实】，敏感扫描零泄漏后以限定 pathspec 提交 git。
todos:
  - id: verify-website-facts
    content: 用 [skill:web-verify] 联网核查 atstrading.cn 英文站与中文站，验证 80+ 国、ISO9001、EU Top-Seller、CE 与原产地证代办、年限等断言
    status: in_progress
  - id: write-kb-doc
    content: 全量创建 implementation/01_company_profile_knowledge_base.md：双语四大章落盘，地址用执照定案全称、年限切分团队口径、无据项标【待核实】
    status: pending
    dependencies:
      - verify-website-facts
  - id: compliance-review
    content: 用 [skill:alibaba-listing-guard] 与 [subagent:trade-reviewer] 复核真实性与中英数字一致性，修正后定稿
    status: pending
    dependencies:
      - write-kb-doc
  - id: scan-and-commit
    content: 用 [skill:engineering-ops] 跑四类敏感扫描，pathspec 限定提交并验证 implementation/ 干净
    status: pending
    dependencies:
      - compliance-review
---

## 用户需求

在工程目录下全量创建 `implementation/01_company_profile_knowledge_base.md`，作为阿里国际站【生意助手 - 知识库 - 公司信息知识库】的第一份可上传交付文档，内容采用中英双语结构化设计，包含公司介绍、六大出口保障壁垒、定制能力与服务流程、商业合作与服务底线四大板块，供导出 PDF / Word 后直接上传。

## 核心内容

- **双语正文**：每章中文在前、英文对照在后，保持与已定稿的两份正本（plan.md、knowledge_base_assets.md）相同的排版风格与章节编号体例。
- **四大板块**：公司介绍（业务定位与全球网络、供应链合作模式与真实性声明）、公司核心优势（六大出口保障壁垒）、定制能力与工程支持（机械电气定制范围、五步定制流程）、商业合作与服务底线（质保底线、报价有效期、发货期定义）。
- **抬头六项**：官网、平台背书（Alibaba 官方认证 EU Top-Seller）、注册主体、总部地址、官方联系人、官方邮箱。
- **公域发布要求**：文档将挂"全域买家可见"，需通过官网真实信息核查，凡官网无据的数字型断言一律标【待核实】或降级为定性表述，终裁权留给用户。

## 视觉与交付效果

Markdown 单文件，标题层级清晰、双语对照、关键数字加粗，末尾附待核实项清单。上传后台后由 RAG 引擎自动应答买家关于"你们是谁 / 有何优势 / 能否定制 / 质保如何"的提问，并在公域展示为专业壁垒。

## 技术栈选择

沿用项目既有文档工程模式，不引入新依赖：

- **文档落盘**：`write_to_file` 工具直接写 UTF-8 Markdown（严格遵守 `feedback_no_script_edits` 铁律：md 文档增删改一律 `write_to_file` / `replace_in_file`，脚本只做改名转码等文件系统操作）
- **联网核查**：`web-verify` skill（真实性待证项必须联网核证，禁止凭记忆断言）
- **合规复核**：`alibaba-listing-guard` skill（主体固定 ATS International Trading，第一要义信息真实，无依据一律标【待核实】）+ `trade-reviewer` subagent（对外英文质量与反幻觉三查）
- **版本留痕**：Git CLI（PowerShell），遵循 `engineering-ops` skill 铁律：pathspec 限定 add、`--cached` 置于 pattern 前、单行 commit message

## 实现方案

### 核心策略

以用户给出的 draft 为**内容基线**（只增不减），用 `web-verify` 联网核查 `atstrading.cn` 英文站 `/en` 与中文站 `/zh`，对三处高风险表述做定向修正或降级处理，其余逐字保留；随后做对外真实性复核 + 敏感扫描 + 限定 pathspec 提交。

### 关键决策与依据

**1. 地址升级为营业执照定案口径（重要修正）**

主数据 `03_distilled/01_主体_公司与团队.md` 已定案：对外单证一律使用执照住所还原的英文写法 `Room 2, 9th Floor, Building 5, Block B, Residential and Commercial Project (Shimao Shili Xinghe), 27 Zuoling Avenue, Donghu New Technology Development Zone, Wuhan, Hubei, China`，并明确"单元无编号，不得臆造 Unit 号"。draft 的 `Wuhan East Lake High-Tech Development Zone, Hubei, China` 过于笼统——该文档挂"全域买家可见"，买家若据此验厂会与执照地址对不上，存在验厂风险。计划：抬头保留精简短版供阅读，正文 1.1 节附完整执照地址英文写法 + 中文原文。

**2. "10 余年"口径拆解（重要修正）**

主数据警示：官网声明"出口经验 10+ 年"与"2013 年首次出海"互相印证，但**现法人主体成立于 2025-05-06**，现主体仅存续 1 年余，"10+ 年"属团队 / 实控人个人经历口径。draft 写"深耕跨境工业贸易 10 余年"若被买家追问"公司成立才一年，凭什么 10 年"，会形成 RAG 硬伤。计划：改写为"核心团队自 2013 年起从事跨境工业品出口，累计行业经验 10 余年"——既保住官网口径，又把主体与团队口径切开。

**3. 供应链表述与既有免责声明模板对齐**

`06_Prompt/模板_对外法律与技术免责声明专区_v1_20261009.md` §2「Manufacturing & Supply Chain Notice」为全品类通用禁删块，标准措辞是 `Products are manufactured by ATS contracted {{INDUSTRY}} manufacturing partners in China` + `ATS International Trading serves as the technical export and quality control partner`。draft 1.2 节的中文表述与之同构，保留并对齐（`contracted manufacturing partners` 复数形式 + 技术出口与品控伙伴定位），确保三份文档口径完全统一，杜绝"自营产线"红线。

**4. 未支撑断言的处理策略**

以下 draft 断言需联网核证，无据则标【待核实】或降级：官网 80+ 国覆盖范围（主数据载官网列东南亚/中东/欧洲/北美/南美/非洲/大洋洲/中亚，draft 只列5 个区域）、ISO9001 与自有检测中心（主数据载官网声明 2026-09-03 抓取，但平台关联验真仍需证书文件）、CE 证书与原产地证代办（CO / Form E / Form F）、24 小时出具 CAD 图纸、30~50 天海上盐雾耐受、熏蒸 / 免熏蒸胶合板封闭木箱、"海运加固包装"细节。**原产地证 Form E 属东盟自贸协定、Form F 属中澳自贸协定**，对欧洲买家无适用场景，标注时提示按目的地国选择，避免误导。

**5. 联系方式管控**

draft 抬头使用 `cooper.c@atstrading.cn` / `+86 152 8265 1307` / Cooper Chen（Technical Sales Director）——符合 `project_contact_cooper` 与 `feedback_contact_privacy` 红线（对外只留 Cooper 号 + 邮箱；+39 5679 = Max、8888 = 连董、私人号严禁对外）。注意主数据另载官网询盘邮箱 `maxtan@atstrading.cn`，属 Max 商务窗口，按"对外只留 Cooper"红线**不写入**本文档。官网域名写 `https://atstrading.cn/en`（英文站，定案路径）。

**6. LaTeX 残留清理**

draft 中 `$\ge \$800 转为纯文本 `≥ $800`，与前两份正本处理方式一致。

## 实现注意事项

- **禁改内容**：Max 拍板 4 项底牌（contracted manufacturing partners 身份 / ≥$800 免费送仓门槛 / 机械 12 个月质保 + 随箱易损件包 + 终身视频指导与塑料耗材关闭质保 / 意西母语破冰英文报价）逐字保留，仅可调整周边表述
- **不写敏感项**：银行账号、SWIFT、USD 收款地址、法人姓名、统一社会信用代码、内部风险案例（海关卡货 80 美金/天、提单改单费 2000+ 美金）、团队薪酬结构均不得进入对外文档
- **敏感扫描正则**：`1[3-9][0-9]{9}` 手机号、定向禁例 `15927204010`（Max 私人号）、`5679`（Max 海外号尾段）、`8888`（连董海外号尾段，⚠ 正则需带边界以免误命中金额）、违规工厂表述 `our own factory|assembly line|manufacturing base`、密钥 `(api[_-]?key|password|secret|bearer|token)`
- **git 铁律**：仓库有大量其他脏文件，仅 `git add implementation/01_company_profile_knowledge_base.md` 单文件 pathspec，禁 `git add .` / `-A`；commit message 单行（PowerShell 中文多行会报 `string is missing the terminator`）；提交后 `git log -1 --stat` + `git status --short -- implementation/` 验证
- **上传动作属用户侧**：My Alibaba → 生意助手 → 知识库 → 公司信息知识库 → `+ 上传知识` → 分类选【公司介绍 / 公司优势 / 定制能力】→ 勾选"配置知识库文件全域买家可见"，本次不代执行

## 目录结构

```
implementation/
├── plan.md                            # [不改] v1.1 方案正本，已提交 023cf52
├── knowledge_base_assets.md           # [不改] 30 组问答语料底稿，已提交 86782e5，留作后续《沟通技巧与买家 FAQ》素材
└── 01_company_profile_knowledge_base.md  # [新建] 阿里【公司信息知识库】上传正本：中英双语四大章 #   抬头六项（官网 / 平台背书 / 注册主体 / 总部地址 / 官方联系人 / 官方邮箱）
                                        #   §1 公司介绍（1.1 业务定位与全球网络含执照地址全称、1.2 供应链合作模式与真实性声明）
                                        #   §2 公司核心优势（2.1 六大出口保障壁垒）
                                        #   §3 定制能力与工程支持（3.1 机械与电气定制范围、3.2 五步定制流程）
                                        #   §4 商业合作与服务底线（质保底线 / 报价有效期 14 天 / 发货期定义）
                                        #   §5 待核实项清单（联网核查无据项，逐条列明供用户终裁）
```

## 关键内容结构

待核实项清单采用固定三段式，便于用户逐条裁决：

```markdown
| 编号 | 原稿断言 | 核查结果 | 处置 |
| :--- | :--- | :--- | :--- |
| V1 | 服务全球 80 多个国家和地区 | 官网【待核实/已证】 | 保留 / 改为官网全称六区域 / 降级定性 |
```

## Agent Extensions

### Skill

- **web-verify**
- Purpose：联网核查 `atstrading.cn` 英文站与中文站，验证 80+ 国覆盖、ISO9001 与自有检测中心、EU Top-Seller 认证、CE 与原产地证代办能力、出口经验年限、官网定位 slogan 等真实性待证项
- Expected outcome：每项断言输出"已证 / 无据 / 与内部主数据冲突"三态结论与可点击来源 URL，无据项在文档中落为【待核实】，禁止凭记忆断言

- **alibaba-listing-guard**
- Purpose：按阿里国际站信息核验标准复核对外物料真实性，主体名称锁定 `ATS International Trading`（不带 `Co., Ltd.` 后缀），逐项检查名称、认证、联系方式、产地表述一致性
- Expected outcome：输出问题清单与修正建议，确保公域可见文档零虚假陈述、零红线表述

- **engineering-ops**
- Purpose：约束 git 提交与敏感信息扫描（pathspec 限定 add、`--cached` 置于 pattern 前、PowerShell 单行 message 防解析失败、四类敏感正则复扫）
- Expected outcome：提交范围精确仅含单个新文件，敏感扫描零泄漏，命令执行零踩坑

### SubAgent

- **trade-reviewer**
- Purpose：对成稿做对外商务英文质量审核（商务英文标准、审校维度）与反幻觉三查（日期 / 法规 / 数值），重点核验双向数字一致性（中文段与英文段的价格门槛、质保期、有效期天数必须逐项对齐）
- Expected outcome：审核报告 + 落盘修正，确保上传文档英文地道、数字无矛盾、无幻觉数据