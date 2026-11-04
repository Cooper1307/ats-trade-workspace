---
name: ds_drivewheel_sourcing_and_skill
overview: 复述 Jerry Canfield（D&S 驱动轮 ATS-DW100-280）产品信息与寻源理解，联网广撒网抓源头供应商（上海博盛 PEPSEN 为主 + PU 包胶轮产业带替代厂）的全渠道联系方式（URL/对公/私人/邮箱），落盘货源侦察报告，并把该寻源工作流封装为新技能 source-supplier-recon。
todos:
  - id: restate-product-sourcing
    content: 基于档案 05 与 ats_master.json 复述产品信息、商业态势与寻源理解，作为报告开头章节
    status: completed
  - id: recon-bosheng-channels
    content: 联网深挖上海博盛/PEPSEN 官网与全渠道联系方式（URL/对公/私人/邮箱/店铺），与档案 05 已核实值逐项对账，冲突项待用户裁定
    status: completed
  - id: recon-alt-suppliers
    content: 按三级寻源铁律广撒网 PU 包胶轮源头替代厂 3-6 家，逐条附可核验直链，查不到标【待核实】
    status: completed
  - id: write-report-and-register
    content: 落盘货源侦察报告到 00_Inbox 照录+复核结构，登记 00_索引.md，档案 05 证据索引只增追加指向行
    status: completed
  - id: create-source-supplier-recon-skill
    content: 封装 source-supplier-recon 技能（SKILL.md：触发词/渠道清单/逐条附URL铁律/脱敏红线/输出模板），登记 skills/README.md 与 CODEBUDDY.md
    status: completed
  - id: update-memory-log
    content: 更新 .codebuddy/memory/2026-11-02.md 日志与 MEMORY.md 索引，向用户完整汇报货源信息全文
    status: completed
---

## User Requirements

- 原始请求（逐字）：“首先复述一下你看到的产品信息以及寻找源头供应商的理解，然后找找源头供应商的联系方式——给出具体url和对公以及私人联系方式邮件等等，把能找到嗯货源信息都找一下输出给我，不要吝啬token和篇幅长度”——封装为skills
- 待接上下文：前会话 pending handoff「看看本地工作区域对于Jerry canfield的记录」（未产出文件，本次补齐）

## Product Overview

面向 D&S Car Wash 驱动轮（客户图号 16WHL001 / 对外 ATS-DW100-280）这条业务线，产出一份**源头供应商货源侦察报告**：先复述产品信息与寻源理解，再全渠道收集源头供应商（主攻已建联的上海博盛 PEPSEN，同时抓 PU 包胶轮产业带替代厂）的官网 URL、对公联系方式（座机/邮箱/地址）、私人联系方式（手机/微信/QQ）、平台店铺链接，逐条附可核验直链。最后把这套「复述→寻源理解→全渠道找联系方式→落盘输出」工作流封装为可复用技能。

## Core Features

- 产品信息与寻源理解复述：11 条技术 Notes 骨架、商业态势（议价成交 270/240/1800、批量倒挂、工厂手握 2 家比价）
- 主供应商（上海博盛/PEPSEN）全渠道联系方式与官网/店铺 URL 深挖，与档案 05 已核实值逐项对账
- 替代源头供应商广撒网：1688/阿里国际站/企业名录/招聘/展会线索，按三级寻源铁律分级
- 货源侦察报告物理落盘（照录+复核双层结构），敏感数据逐条内嵌可核验直链
- 工作流封装为技能并登记索引

## Tech Stack Selection

纯资料侦察 + 知识沉淀任务，无代码实现。产物为 Markdown 落盘文件 + SKILL.md，联网检索以「官方网站 / 1688 / 阿里国际站 / 企查查类工商公示 / 招聘平台 / 展会名录」为渠道池，每条联系方式必须带可点击核验 URL。

## Implementation Approach

1. **复述层**：真源锁定 `03_distilled/ATS业务交接档案/05_业务交接_20261019_美国DS驱动轮议价成交与供应商归档.md`（2026-11-02 日志确认无更新），辅以 `03_distilled/data/ats_master.json` 的 `suppliers[SUP-BOSHENG-01]` 与 `active_deals[DEAL-DS-DW100]`。复述分三块：产品技术身份 / 商业态势 / 寻源理解（为什么博盛只是「已建联的第一家」而非「唯一源头」，替代寻源的必要性）。
2. **侦察层**：对 PEPSEN（www.pepsen.cn）做官网深挖（联系我们/关于我们/招聘页/备案信息），抓对公电话、邮箱、法人、分支机构；再按三级寻源抓 PU 包胶轮/浇注型聚氨酯辊轮产业带（上海嘉定、江苏、浙江、河北邢台等聚散地）的替代源头厂 3–6 家，每家给官网 URL + 对公 + 可得私人联系方式，查不到的项明确标【待核实】，不编造。
3. **对账层**：侦察结果与档案 05 已核实值（胡睿强 18616366794 / 1264182577@qq.com / 021 39900370 / 嘉定区华亭镇高石公路 2439 号）逐项对账，冲突项列表待用户裁定，不自行取舍。
4. **沉淀层**：把工作流封装为技能 `source-supplier-recon`（触发词：源头供应商、货源、找厂家联系方式、寻源电话、对公账户、官方店铺），内置渠道清单、逐条必附 URL 铁律、脱敏红线（博盛名称严禁向客户披露）与输出模板。
5. **登记层**：技能索引 README、CODEBUDDY.md、00_Inbox 索引、当日日志与记忆条目同步。

### Performance & Reliability

- 侦察报告按「主供应商深挖 → 替代厂广撒网 → 冲突对账 → 待核实清单」四段组织，篇幅不设上限但每条信息必须可追溯（URL + 采集日期）。
- 档案 05 遵守只增不减：侦察报告以 00_Inbox 新件形式存在，档案 05 仅在证据索引追加一行指向（不改正文）。

## Directory Structure

```
07_外贸业务/
├── 00_Inbox/
│   ├── 20261102_D&S驱动轮_源头供应商货源侦察_照录与复核.md   # [NEW] 主交付：产品复述+寻源理解+全渠道联系方式+替代厂清单+冲突对账
│   └── 00_索引.md                                            # [MODIFY] 根层件名登记
├── 03_distilled/ATS业务交接档案/
│   └── 05_业务交接_20261019_美国DS驱动轮议价成交与供应商归档.md # [MODIFY·只增] §九证据索引追加侦察报告指向行
├── .codebuddy/skills/source-supplier-recon/
│   └── SKILL.md                                              # [NEW] 寻源联系方式侦察工作流技能（渠道清单/铁律/输出模板/触发词）
├── .codebuddy/skills/README.md                               # [MODIFY] 技能索引登记
├── .codebuddy/CODEBUDDY.md                                   # [MODIFY] 关键约定加一行
└── .codebuddy/memory/
    ├── 2026-11-02.md                                         # [MODIFY] 当日日志追加本次章节
    └── MEMORY.md                                             # [MODIFY] 追加记忆索引行
```

## Agent Extensions

### Skill

- **ats-b2b-memory**
- Purpose: 路由到档案 05 与 ats_master.json，锁定 D&S 驱动轮线真源与供应商底牌
- Expected outcome: 复述层与对账层的输入全部来自已归档权威源，无凭记忆引用
- **evidence-first-no-guess**
- Purpose: 强制每条联系方式附实测 URL，查不到标【待核实】，不拿搜索摘要当存在性证据
- Expected outcome: 报告零臆造项，冲突项显式列出让用户裁定
- **asset-desensitization-preflight**
- Purpose: 引用其三级寻源铁律（产业带原厂/总代 → 产地本地源头厂 → 贸易商仅套件号）组织替代厂清单
- Expected outcome: 替代供应商按寻源层级正确分级
- **file-first-deliverable-guard**
- Purpose: 侦察报告必须物理落盘 00_Inbox，禁止只在气泡里输出长文
- Expected outcome: 主交付为可归档的 md 文件并在索引登记
- **skill-creator**
- Purpose: 按既有技能结构规范封装 source-supplier-recon 技能
- Expected outcome: SKILL.md 含 frontmatter/触发词/铁律/输出模板，完成索引登记