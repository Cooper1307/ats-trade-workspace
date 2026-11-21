# AGENTS.md · 这个工作区怎么用（常驻精简版）

> 找东西优先看 `00_工作区导航.md` 与 `.codebuddy/CODEBUDDY.md`（自动加载的速查表）。
> 本文件只留**铁律 + 入口**；详细规矩（目录数据流、命名规范、完整命令集）在 `.codebuddy/AGENTS.full.md`，需要时 `read_rules('.codebuddy/AGENTS.full.md')` 调取。**不要每次开局全量读全文——那是 token 浪费。**

## 一、开局先读（按需，不贪多）
| 顺序 | 文件 | 作用 |
|---|---|---|
| 1 | `.codebuddy/rules/project_rules.md` | 规矩：原文不能改、审核分级、英文写法 |
| 2 | `.codebuddy/rules/trade-doc_rules.md` | 发票/装箱单/PI/合同 15 条逐项检查 |
| 3 | `.codebuddy/memory/MEMORY.md` | 长期记着的事、用户习惯、踩过的坑 |
| 4 | `.codebuddy/memory/YYYY-MM-DD.md` | 最近 1–2 天流水（接手前看） |
| 5 | `.codebuddy/skills/engineering-ops/SKILL.md` | 敲命令/改文件/提交时防坑 |
| 6 | `.codebuddy/skills/repo-sync/SKILL.md` | 云端同步怎么提交 |

## 二、红线（任何任务生效，不可破）
1. 不发价格、不提质保（底牌未锁绝不报价）。
2. 单证字段逐字保真；金额/单号/地址不得改写。
3. 供应商与买家绝对隔离；对外文件不含上游厂名。
4. `01_原始素材` 只读；旧文件只挪进 `05_归档`，不删（挪了登记 rename_map.csv）。
5. 时间只取系统时间，严禁 AI 推断日期。
6. 禁幻觉：未核实标 `[待核]`，行业常识标 `[通用参考]`；法规/税率/HS/认证必须联网核查（`skills/web-verify`）。
7. 敏感字段（身份证/银行卡/手机号/SWIFT/账号/成本价/客户联系方式）对外交付前脱敏；`_私密_勿入库/` 永不入库。
8. Git：禁 `git add -A`；提交前三查；单行提交；永不 force push；改 `.gitignore` 先备份。
9. 禁 `shutil.rmtree`；删除用 `os.remove` / `rmdir`，大批量 `cmd /c rmdir /s /q`。
10. 数据落 D 盘；工具选型优先通用 CLI，不写一次性脚本（用完即删）。

## 三、接手标准动作
1. 看 `MEMORY.md` + 最近 1–2 天日记忆，确认在谈项目/待办。
2. 接手单子先定位到对应目录，读 `00_索引.md` 再看原件。
3. 改前先实测（列目录/脚本），不揣测；敏感数据附可核验直链。
4. 出对外件前过 `ux_verify.py` 与对应 guard skill。

## 四、详细规矩去哪看
- 目录与数据流、命名目录规范、常用命令全集、叫法速查：见 `.codebuddy/AGENTS.full.md`。
- 检索优先用 `tools/10_通用工具/find.py`（索引优先 + 大目录封顶），别把大目录全量 dump 进上下文。
- 改这两个文件前先想：该进 stub（每次都读）还是 full（按需）。
