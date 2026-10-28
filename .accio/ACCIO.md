# ACCIO.md · Accio Work 项目入口（07_外贸业务）

> 定位：本工作区在 **Accio Work** 上的专属入口与差异层。
> **单一真源原则**：业务规则、技能正文、长期记忆**不在本目录复制**，一律指路径（`.codebuddy/` 为真源）。本目录只放「Accio 侧调用方式」和「平台差异」。
> 建立：2026-10-22 ｜ 依据：Accio Work 官方帮助中心（skills-guide / agent-team-guide / automations-guide / channels-guide）+ 本工作区 `.codebuddy` 目录结构

---

## 0. 读取方式（先看这条）

| 层 | 文件 | 说明 |
| :--- | :--- | :--- |
| 跨工具自动入口 | `AGENTS.md`（根目录） | 所有 IDE/Agent 通用，Accio 会话按工作区加载 |
| Accio 专属入口 | `.accio/ACCIO.md`（本文件） | Accio 无固定命名的自动加载约定；会话开头说一句「读 `.accio/ACCIO.md`」即可 |

## 1. 三分钟接手（按顺序）

1. 本文件
2. `AGENTS.md` 第一节「必须先读的文件」——红线与目录数据流
3. `.codebuddy/memory/MEMORY.md`——长期记忆（用户画像、环境坑、业务知识点）
4. `.codebuddy/memory/YYYY-MM-DD.md`——最近 1–2 天逐日进展
5. `06_Prompt/交接胶囊_*.md`——有则先读（标明当前任务/已完成/待办/红线）

## 2. 项目速览

| 项 | 内容 |
| :--- | :--- |
| 主体 | 武汉艾特斯进出口贸易有限公司（ATS INTERNATIONAL TRADING） |
| 业务 | 工业设备与工程机械出海（电动叉车整机 + 900+ SKU 易损配件） |
| 市场 | 欧洲、中东、北非 |
| 主平台 | 阿里国际站（Alibaba.com）——上架/定价/标题卖点规则以此为准 |
| 工作区 | `D:\MyData\projects\01-活跃项目\07_外贸业务` |
| 使用者 | 外贸业务员 Cooper（外贸小白，术语需附人话解释） |

## 3. CodeBuddy → Accio 能力对照

| 用途 | CodeBuddy 侧（真源） | Accio 侧怎么做 |
| :--- | :--- | :--- |
| 项目入口 | `.codebuddy/CODEBUDDY.md`（自动加载） | `AGENTS.md` + 本文件（显式读） |
| 业务规则 | `.codebuddy/rules/*.md` | 同左（正文不动）+ `.accio/rules/accio_deltas.md`（平台差异） |
| 技能 | `.codebuddy/skills/<name>/SKILL.md`（自动扫描 25 个） | 装 1 个桥接技能 `ats-workspace-router`，按需读主源；详见 `.accio/skills/README.md` |
| 子代理/角色 | `.codebuddy/agents/*.md` | 建成 Accio Agent 或群聊角色卡，见 `.accio/agents/` |
| 定时任务 | `.codebuddy/automations/` | Accio「自动化」页面或用自然语言描述 cron，见 `.accio/automations/` |
| 快捷指令 | `.codebuddy/commands/*.md`（斜杠命令） | Accio 无斜杠命令 → `.accio/commands/` 复制粘贴卡 |
| 记忆 | `.codebuddy/memory/`（长期 + 逐日） | 同左为真源；Accio 另有平台工作区记忆，见 `.accio/memory/README.md` |
| 计划文档 | `.codebuddy/plans/` | 沿用同目录；Accio 专用见 `.accio/plans/README.md` |
| 店铺数据 | 无原生能力 | **国际站生意助手插件**（发品/诊断/RFQ/广告/物流等） |
| 对外触达 | 无 | 钉钉 / 飞书 / 微信 / Telegram / Discord 渠道 |

## 4. Accio 下的六条硬约束

1. **沙箱**：文件操作限制在工作区内。`D:\MyData\OneDrive`、`D:\MyData\OneDriveBusiness1` 等盘外路径可能被拒绝——先落到工作区，再外发。
2. **敏感动作显式授权**：发送消息、发布商品、支付、浏览器控制等需当次授权；群聊成员不得代用户对外发送。
3. **零度忠实**：金额/数量/日期/单号/HS Code/公司名/人名/地址/账号逐字保真，疑似笔误只标 `[!] 待核`。
4. **结论一律 `[建议]`**，终裁权在用户；法规/税率/HS/认证必须联网核查留记录（`.codebuddy/skills/web-verify/`）。
5. **汇率唯一权威源**：中国货币网 CFETS 中间价（`.codebuddy/skills/fx-chinamoney/`，取数 `scripts/fetch_ccpr.py`），禁止第三方源报价。
6. **时间只取系统时间**，禁止模型推断「今天」。

## 5. 技能怎么用（一句话版）

默认安装 `.accio/skills/ats-workspace-router/` 一个技能即可覆盖全部 25 个既有技能：它只做路由，命中后读 `.codebuddy/skills/<name>/SKILL.md` 原文。索引与安装步骤见 `.accio/skills/README.md`。

## 6. 定时任务

Accio 自动化在**本地执行**，错过的运行会在启动后补跑；创建方式＝聊天里描述 cron，或在自动化页面配置。
所有任务 prompt 必须**自包含**（数据源、时间范围、指标、输出位置、约束），不能依赖会话记忆。
登记表见 `.accio/automations/registry.md`。

## 7. 目录地图（本目录）

```
.accio/
├── ACCIO.md                    本文件（Accio 入口）
├── README.md                   目录说明 + 与 .codebuddy 的映射与维护约定
├── CHANGELOG.md                本目录变更记录
├── agents/                     Accio Agent / 群聊角色卡
├── automations/                定时任务规范与登记表
├── commands/                   无斜杠命令 → 快捷指令卡
├── memory/                     Accio 记忆分层说明
├── plans/                      计划文档规范
├── rules/                      Accio 平台差异（业务规则仍指 .codebuddy）
├── scripts/                    Accio 专用脚本（通用脚本仍在 .codebuddy/scripts）
└── skills/                     技能桥接与索引（ats-workspace-router）
```

> 业务工程细节见 `.codebuddy/implementation.md` / `todo.md` / `CHANGELOG.md`。
