---
name: ATS服务范围手册_外部评价逐条裁定清单与回译稿归档
overview: 按用户三项选择，产出一份《外部评价逐条裁定清单》（8 条替换建议 + 5 条信任细节 + 6 条 Plain English 原则，逐条标「采纳/部分采纳/驳回 + 理由 + 锚点段落 + 门禁依据」），并把外部回译中文稿归档留证移出交付目录；全程不修改手册 docx/PDF、不重出、不改两个构建脚本的清洗表。
todos:
  - id: verify-anchors
    content: 只读复核 8 条建议锚点、中英标题对应与归档目录，用 [skill:plain-idiomatic-copy] 跑体检
    status: completed
  - id: write-verdict
    content: 手写落盘裁定清单，用 [skill:humanize]、[skill:human-texture] 判文风，[skill:fulfillment-risk-hedging-guard] 判履约风险
    status: completed
    dependencies:
      - verify-anchors
  - id: archive-draft
    content: 归档回译稿并登记去向，用 [skill:supplier-anonymity-guard]、[skill:enterprise-entity-guard] 写风险摘要
    status: completed
    dependencies:
      - verify-anchors
  - id: final-check
    content: 终检手册与脚本零改动，确认清单落盘并展示结果
    status: completed
    dependencies:
      - write-verdict
      - archive-draft
---

## 产品概述

对一份外部 AI 通读评价做逐条裁定，产出一份可回滚、可逐条挑选执行的《外部评价裁定清单》；同时把随评价附来的外部中文回译稿归档留证、移出对外交付目录。本轮不改动手册本身、不重出任何 docx 或 PDF。

## 核心 Features

- 8 条英文替换建议逐条判定「采纳 / 部分采纳 / 驳回」，每条写清理由、精确锚点（源文段号或成品章节号）与门禁依据，不照单全收。
- 5 条客户信任细节、6 条简明国际商务英语原则、可读性评分结论与「不推倒重写」建议一并给出裁定，覆盖评价全文无遗漏。
- 公司身份表述（贸易及出口协调服务商）单列为「已知边界 · 待用户拍板」，不擅自改口径；补欧盟合规免责时不得新引入认证宣称。
- 每条裁定附「若采纳的后续动作」，方便后续只挑采纳项落地，清单本身不承担改写。
- 外部中文回译稿归档留证：移出 `10_对外交付`，只移不删，登记去向、解码后中文名与风险摘要（供应商信息、注册地址口径、无权限锁）。
- 清单以表格化呈现，每条一行、裁定标签醒目；按「建议类别」分区，附一节「本轮零改动确认」明确哪些文件未被动过。

## 技术栈与既有约定

本轮不新增技术栈，沿用工作区既有只读工具链做事实复核：Python 3.13 + python-docx（读 docx 段落/样式/页眉页脚/设置部件）、PyMuPDF（抽取 PDF 全文做词组与章节命中核对）、pypdf（只读复核权限位）、zipfile（读 `word/settings.xml` 判断只读保护）。文档与索引一律用 `write_to_file` / `replace_in_file` 手写落盘，遵守 `feedback_no_script_edits`「脚本不改字」；脚本只做只读实测与文件移动。

## 实现策略

产出收敛为「一份新增清单 + 一次文件移动 + 一处登记」，不触碰任何手册产物。裁定采用「先实测锚点、再逐条判断、最后留痕」三步：先用只读探查把 8 条建议钉到具体段落与章节标题，确认 `CE` 在成品中零命中、中文版标题层与英文非逐字对应、回译稿红线位置；再按术语准确性、履约风险、企业主体门禁、供应商隔离四类依据逐条裁定；最后把每条的「采纳等级 + 理由 + 锚点 + 依据 + 后续动作」写入清单。这是记忆 ID 26128051 对外部回流建议的既定做法（逐条实测、冲突措辞驳回并记录理由）。

关键取舍：

- 「不改文件」边界按用户 q-0 理解为**不重出手册 docx/PDF**；q-1 的归档是用户单独授权的一次移动，两者不冲突，但执行时必须严格限定移动范围，避免顺手改脚本或刷新权限锁。
- 裁定 `Freight Rescue` 类措辞时区分「行业不常用」与「事实错误」；`Irrevocable Sight Letter of Credit` 与 `Importer of Record` 的替换建议按术语精度驳回或部分采纳，不牺牲单证级准确性换通俗度。
- `EU-Ready` 相关裁定只处理联想风险，不引入 `CE` 字样或认证暗示，避免把「未渲染的资质」变成新的合规敞口。
- 缩写首次全称解释这条通用原则可采纳，但须按风格不突变与去 AI 痕迹约束落地，不改变既有语域。

## 实现 Notes（防回归）

- 只读复核阶段用 `plain-idiomatic-copy` 的 `copy_lint.py` 做一次只读体检，只取词数/超长句/禁用词结果作裁定依据，不写回任何文件。
- 归档遵循工作区红线 4：只移进 `05_归档`、不删、登记 `rename_map.csv`；目标目录命名沿用 `YYYYMMDD_主题`，归档前只读确认该目录下既有命名与 `rename_map.csv` 实际位置，不新建平行体系、不新建交付目录索引（超出授权）。
- 交付目录内 WPS 锁文件 `~$S_Service_Scope_Manual.docx` 属用户实例，保留不动；`_assets/` 与两个构建脚本的 `CLEAN_RULES` / `CLEAN_RULES_CN` 一律不动。
- 裁定清单落盘后做一次零改动终检：四个手册文件大小与只读保护状态、PDF 权限位、脚本清洗表 keys 与复核阶段一致。

## 架构与目录结构

本轮无架构变更，仅新增一份审核记录并移动一件留证文件。

```
工作区根 d:\MyData\projects\01-活跃项目\07_外贸业务\

04_审核记录/
└── 裁定清单_外部评价_ATS_Service_Scope_Manual_20261109.md   # [NEW] 唯一新增交付物。含 8 条替换建议裁定表、5 条信任细节、6 条原则、评分结论、不推倒重写结论、公司身份待拍板边界、回译稿归档去向与风险摘要、本轮零改动确认。手写落盘。
05_归档/
├── rename_map.csv                                            # [MODIFY] 追加一行登记移动记录（原路径、目标路径、解码后中文名、日期、原因）；位置以只读探查为准。
└── 20261109_外部回译中文稿_ATS服务范围手册/
    └── ATS服务范围手册_完整中文翻译.docx                     # [MOVE] 由 10_对外交付 移入，只移不删，保留原始字节不改内容。
10_对外交付/ATS_Service_Scope_Manual_20261109/
├── ATS%E6%9C%8D...完整中文翻译.docx                         # [MOVE OUT] 移走后交付目录不再含该件。
├── ATS_Service_Scope_Manual.docx / .pdf                     # [只读] 零改动，含只读保护与 owner 密码权限锁。
├── ATS_Service_Scope_Manual_CN.docx / .pdf                  # [只读] 零改动。
├── _assets/ats_logo.png                                     # [只读] 零改动。
└── ~$S_Service_Scope_Manual.docx                            # [只读] WPS 锁文件，保留。
tools/build_service_scope_manual.py                           # [只读] CLEAN_RULES 不动。
tools/build_service_scope_manual_cn.py                        # [只读] CLEAN_RULES_CN 不动。
tools/docx_to_pdf.py                                          # [只读] 本轮不调用。
```

## 关键结构（裁定清单字段）

每条裁定固定六列：编号、外部建议原文、裁定（采纳/部分采纳/驳回）、理由、精确锚点、门禁依据；另加一列「若采纳的后续动作」。清单末尾列「本轮零改动确认」与「待用户拍板项」，不生成任何代码或脚本。

## Agent Extensions

### Skill

- **humanize**
- Purpose: 按 `humanizer-en.md` 模式清单判断「拆长句、换基础词」是否会引入机械排比、空洞收尾等新 AI 痕迹。
- Expected outcome: 裁定清单中给出文风维度结论，明确哪些可读性改法可采纳、哪些会造成风格突变。
- **human-texture**
- Purpose: 用「去空洞 / 不画饼 / 篇幅预算」校准 Plain International Business English 六原则的适用边界。
- Expected outcome: 明确其 IM 篇幅预算不适用于整本手册、字段级单证禁用，产出一条适用性说明写入清单。
- **plain-idiomatic-copy**
- Purpose: 为 8 条替换建议提供简明地道、术语统一、风格不突变的判定口径，并跑 `copy_lint.py` 只读体检。
- Expected outcome: 每条建议有词数/超长句/禁用词实测依据，术语冲突项被明确驳回或部分采纳。
- **fulfillment-risk-hedging-guard**
- Purpose: 裁定 5 条信任细节中质保、交期、条件限定与欧盟合规免责事项。
- Expected outcome: 保留既有条件表达、去绝对化，且不新引入认证宣称。
- **supplier-anonymity-guard**
- Purpose: 判定回译稿中供应商信息与英文版历史 P-19 残留的隔离风险。
- Expected outcome: 风险摘要条目化，归档登记写明不可外发原因。
- **enterprise-entity-guard**
- Purpose: 核定回译稿注册地址「B区5栋9层2室」与锁死口径的差异。
- Expected outcome: 清单中给出主体口径差异结论，作为归档理由之一。