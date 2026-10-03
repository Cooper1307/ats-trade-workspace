# AGENTS.md · 07_外贸业务 工作区入口（所有 IDE 智能体通用）

> 本文件是**跨工具统一入口**（Qoder / Trae / Cursor / CodeBuddy / Antigravity 通用）。
> CodeBuddy 另有自动加载入口 `.codebuddy/CODEBUDDY.md`；**两者都不存"副本"，单一真源见下**。
> 使用者：外贸业务员 Cooper（外贸小白，术语需附人话解释）。
> 更新时间：2026-09-23

## 一、必须先读的文件（按顺序）

| 顺序 | 文件 | 作用 |
|---|---|---|
| 1 | `.codebuddy/rules/project_rules.md` | 通用规则：保真红线 / F1–F4 忠实分级 / 商务英文标准 / 审校 11 维 / 质量门禁 / 反幻觉三查 |
| 2 | `.codebuddy/rules/trade-doc_rules.md` | 单证专项 R1–R15（发票 / 装箱单 / PI / 合同） |
| 3 | `.codebuddy/memory/MEMORY.md` | 长期记忆：用户画像、目录约定、工具链、环境坑、业务知识点 |
| 4 | `.codebuddy/memory/YYYY-MM-DD.md` | 最近几天的逐日进展（**接手前先读最近 1–2 天**） |
| 5 | `.codebuddy/skills/engineering-ops/SKILL.md` | 工程防坑铁律：Git / 命令行 / 敏感扫描 / 工具选型 |
| 6 | `.codebuddy/skills/repo-sync/SKILL.md` | 云同步 SOP：提交前三查、命令序列、故障处理 |

## 二、目录与数据流

> `98_外部规范存档/` = 外部规范存档（ASD-STE100 等），**默认不加载**；仅当用户本次会话点名该规范时才查阅。可借鉴口径见 `03_distilled/23_受控英语写作_ASD-STE100借鉴.md`。

```
00_Inbox/     新素材唯一入口（先入此再分流）
01_原始素材/   只读原件，整目录不入 Git
02_转写稿/     音频转写稿
03_distilled/  ★唯一真源（01~22 号编号文件 + data/ats_master.json）
04_审核记录/   审核报告（命名 [类型]_[对象]_[YYYYMMDD]_审核.md）
05_归档/       完结批次
06_Prompt/     提示词、交接胶囊、方案稿
07_工作台/     ATS 外贸工作台（单页应用）
tools/         自研 CLI 工具
_私密_勿入库/  脱敏前原件，永不入库（已 gitignore）
```

**真源优先级**：`03_distilled/*.md` > `data/ats_master.json` > 其他。冲突时以 md 为准并标待同步。

## 三、不可越的红线（硬约束）

1. **零度忠实**：金额 / 数量 / 单价 / 日期 / 单号 / HS Code / 公司名 / 人名 / 地址 / 账号逐字保真；疑似笔误只标 `[!] 待核`，禁止"好心修正"。
2. **结论一律 `[建议]`**，终裁权在用户；审核意见必须锚定具体字段/行号/原文片段。
3. **时间只取系统时间**（`Get-Date` / `%date% %time%`），**严禁 AI 推断日期**。
4. **禁幻觉**：未核实标 `[待核]`，行业常识标 `[通用参考]`，**不得当事实对外**；法规/税率/HS/认证必须联网核查并留记录（`skills/web-verify`）。
5. **敏感字段**：身份证 / 银行卡 / 手机号 / SWIFT / 银行账号 / 成本价 / 客户联系方式 —— 对外交付前脱敏；`_私密_勿入库/` 内文件**永不入库**。
6. **Git**：禁 `git add -A` 盲提交（先看清单）；提交前三查（体积 >10MB / 敏感 / 意外文件）；commit 单行；**永不 force push**；改 `.gitignore` 前先备份。
7. **删除文件**用 `os.remove` + `os.rmdir`，大批量用 `cmd /c rmdir /s /q`；**禁 `shutil.rmtree`**。
8. **数据落 D 盘**；工具可装 C 盘；非管理员装工具用 `winget --scope user`。
9. 工具选型：**优先通用 CLI（ffmpeg / pandoc / jq / PyMuPDF），不写一次性脚本**；一次性脚本用完即删。

## 四、常用命令

```powershell
# 工作台审校（退出码 0 = 通过）
node tools/wb_audit.js "07_工作台" --baseline "07_工作台/index.html.bak-20260922"

# 云同步（提交前三查 → 单行提交 → 推送）
cd "d:\MyData\projects\01-活跃项目\07_外贸业务"
git -c core.quotepath=false status --porcelain
git grep --cached -I -n -E "(^|[^0-9.])[0-9]{17}[0-9Xx]([^0-9]|$)|1[3-9][0-9]{9}|[0-9]{4} [0-9]{4} [0-9]{4} [0-9]{4}"
git add -- <指定路径>; git diff --cached --stat; git commit -m "sync: YYYYMMDD 简述"; git push
```

## 五、接手时的标准动作

1. 读第一节第 1–6 项（至少 1、3、4）
2. 有交接胶囊时**先读胶囊**（`06_Prompt/交接胶囊_*.md`），它标明当前任务、已完成、待办与红线
3. 动手前先复现验证（跑审校/测试命令），不要凭描述直接改
4. 改完必须复跑验证 + 更新 `04_审核记录/` + 追加 `.codebuddy/CHANGELOG.md` + 提交推送
