# CODEBUDDY.md（项目记忆 · 自动加载）

> **分诊表**：按任务类型查「该读哪份文件」，正文不在此重复（避免与规则原文漂移）。
> 总入口 `00_工作区导航.md`｜工程规约 `AGENTS.md`｜长期记忆 `.codebuddy/memory/MEMORY.md`｜下表 `skills/` 指 `.codebuddy/skills/`

## 主体

- 武汉艾特斯进出口贸易有限公司（ATS INTERNATIONAL TRADING）；工业设备与工程机械出海（电动叉车整机 + 900+ SKU 易损配件）
- 市场：欧洲 / 中东 / 北非；主平台：阿里国际站（上架、定价、标题卖点以平台规则为准）
- 工作区：`D:\MyData\projects\01-活跃项目\07_外贸业务`

## 分诊表（任务 → 先读什么）

| 任务 | 先读 |
|---|---|
| 写/改对客邮件、IM、商详、FAQ | `rules/cooper_ops_persona.md` + `skills/chat-voice-mirror/` + `skills/plain-idiomatic-copy/` |
| 报价 / 定价 / 折扣 / 账期 / 费用承担 | `skills/commitment-guard/`（事实核验→权限确认→措辞留痕） |
| 做 PI / CI / 合同 / 装箱单 | `rules/trade-doc_rules.md`（R1–R15）+ `skills/deal-folder-hygiene/` |
| 汇率取数 | `skills/fx-chinamoney/`（只认中国货币网 CFETS 中间价，禁第三方源） |
| 发品 / 上架 / 标题 / 属性 / 国别价 | `skills/listing-ops-workflow/` → `skills/alibaba-listing-guard/` |
| 改图 / 生图 / 参数图 / 视觉规范 / 接线图 | `skills/image-prompt-guide/`、`image-edit-brief/`、`canvas-parameter-generator/`、`swiss-style-design/`、`wiring-diagram-i18n/` |
| 对外发图 / 发厂家 / 防跳单 / 找货源 | `skills/asset-desensitization-preflight/`、`supplier-anonymity-guard/`、`source-supplier-recon/` |
| 工程操作 / 目录命名 / 索引 / 工作区体检 | `skills/engineering-ops/` + `skills/workspace-governance/` + `skills/folder-structure-guard/` |
| 审核单据 / 联网核实 / 需求含糊 / 拿不准的事实 | `agents/trade-reviewer.md` + `skills/evidence-first-no-guess/` + `skills/web-verify/` + `skills/prompt-sharpener/` |
| 客户线与在谈项目状态 | `skills/ats-b2b-memory/`（路由到 `03_distilled/ATS业务交接档案/`） |
| 整理客户档案 / 建档 / 跟进状态 / 客户标签 | `skills/customer-profile-standard/`（四类必含 + 十一节骨架 + 索引同步 + `scripts/profile_lint.py`） |

## 红线（任何任务都生效）

1. 🔒 不发价格、不提质保（底牌未锁绝不报价）
2. 单证字段逐字保真；金额 / 单号 / 地址不得改写
3. 供应商与买家绝对隔离；对外文件不含上游厂名
4. `01_原始素材` 冻结；`05_归档` 只移不删（配 `rename_map.csv`）
5. 定向 `git add` + `git commit --only`；禁 `git add -A`、禁 force push
6. Markdown 只用手写工具改，禁脚本编辑

> 常用：验收 `python -X utf8 tools/ux_verify.py`｜配置双侧 `config_sync.py --check`｜技能双侧 `skills_sync.py --check`｜全仓体检 `workspace_inventory.py --audit`｜**数据落盘 / CLI 清单 / img_1x1 用法见 `AGENTS.md` §4.1–4.2**
> 正本：白名单 `.codebuddy/safe_commands.json`（用 `tools/safe_cmd_ctl.py` 改）｜技能总览 `skills/README.md`｜改动记录 `.codebuddy/CHANGELOG.md`
> 维护：本文件只放「路由 + 红线 + 命令」，**≤40 行**；细则一律写进对应规则/技能原文。
