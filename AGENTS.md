# AGENTS.md · 07_外贸业务 工作区入口（所有 IDE 智能体通用）

> 本文件是**跨工具统一入口**（Qoder / Trae / Cursor / CodeBuddy / Antigravity 通用）。
> CodeBuddy 另有自动加载入口 `.codebuddy/CODEBUDDY.md`；Accio Work 侧入口为 `.accio/ACCIO.md`（2026-10-22 建立）；**均不存"副本"，单一真源见下**。
> 使用者：外贸业务员 Cooper（外贸小白，术语需附人话解释）。
> 更新时间：2026-11-02（顶层收敛：根目录 39→白名单、冗余/一次性/散件按"只移不删"归档、索引统一 00_索引.md、implementation 联接解除；详见 `04_审核记录/整理_工作区结构_20261102_执行记录.md`）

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
01_原始素材/   只读原件，整目录不入 Git，索引 00_索引.md
02_转写稿/     转写稿（音频转写 + AI Studio 导出），索引 00_索引.md
03_distilled/  ★唯一真源（01~24 号编号文件 + data/ats_master.json
               + 子集：语雀发品蒸馏/ · JOY离职蒸馏/ · AIStudio对话蒸馏/ · ATS业务交接档案/），索引 00_索引.md
04_审核记录/   审核报告（命名 [类型]_[对象]_[YYYYMMDD]_审核.md）；2026-11-03 分包为 01_体检/02_审核/03_报告与方案/04_悍象PA/05_经营与发品（根层 85→43，映射见 _分包_20261103_rename_map.csv），索引 00_索引.md
05_归档/       完结批次 + 待归属容器（含 批次_20261102_顶层收敛/），索引 00_索引.md
06_Prompt/     提示词、交接胶囊、方案稿（2026-11-04 按「≤10」拆 01_交接胶囊/并行轨、02_上架与发品、03_Prompt与图片、04_知识总纲与行业、05_方法论与笔记；根层仅索引），索引 00_索引.md
07_工作台/     ATS 外贸工作台（单页应用），索引 00_索引.md
08_生图工作流/ 生图工作流资产与配置，索引 00_索引.md
09_阿里后台AI知识库/ 阿里知识库正本（implementation 联接已解除，09_ 为唯一真源），索引 00_索引.md
10_对外交付/   对外交付件（按客户/项目分目录），索引 00_索引.md
11_单据/       对外单证（PI/CO/合同/资质），索引 00_索引.md
98_外部规范存档/ 外部规范存档（ASD-STE100 等），默认不加载，索引 00_索引.md
AccioWork_MVP/ 早期 MVP 工程产物（历史遗留，保留原位），索引 00_索引.md
ats-trade-skills/ Gemini 技能上传合集包（保留），索引 00_索引.md
deliveries/   外部工具产物落盘区（在用，gitignore），索引 00_索引.md
名片/         ATS 对外电子名片套件（被 tools/export_card_pdf.py 引用，不可移动），索引 00_索引.md
.codebuddy/skills/  技能库，总索引见 README.md
tools/         自研 CLI 工具（2026-11-04 拆 01_一次性脚本 … 10_通用工具 共 10 个语义组；根层 61 件为被现役文档按 `tools/<名>` 硬引用的稳定入口层，不拆），索引 00_索引.md
_私密_勿入库/  脱敏前原件，永不入库（已 gitignore）
（隐藏运行态：.accio/.codebuddy/.git/.git_old_20260921/.obsidian/.bgcheck_runs/.buyer-execution-hooks/.scheduled-workflows/.workbuddy/.workbuddy-ai/.workctl_tmp —— 工具/平台运行态，保留原位并 gitignore，不计入业务白名单）
```

**根目录散件状态（2026-11-02 收敛后）**：业务/资产域目录与工具运行态目录保留；根层散件中 `.codebuddy (2).zip`、3 份 `.gitignore.bak`、2 份日志、FEDEX/中领模板共 7 件已按 `05_归档/批次_20261102_顶层收敛/根目录散件/` 归档；保留原位的有：ATS商品列表 6 件（活跃定价数据集，被技能文档裸名引用，红线禁动）、FBYS-HA 在途材料 2 件（红线禁动）、Patrick 双轨执行文件 1 件（被 `.codebuddy/plans/` 引用）、隐藏工具运行态目录（`.accio/.codebuddy/.workctl_tmp` 等，gitignore）。详见 `05_归档/批次_20261102_顶层收敛/README.md`。

**根层白名单（2026-11-05 生效，文件 ≤10）**：`AGENTS.md`、`00_工作区导航.md`（**唯一总入口**，新会话先读）、`.gitignore`、`.ai-memory.toml`。其余根层散件一律按 `05_归档/批次_YYYYMMDD_主题/` 归档（配 `rename_map.csv` + README 归因），运行产物归位到所属域（如生图产物 → `08_生图工作流/_产物/`）。`.gitignore` 已加根锚定规则 `/drafts-*.png`、`/_dl_assets_*.ps1`、`/media-output/` 等防复发。

**真源优先级**：`03_distilled/*.md` > `data/ats_master.json` > 其他。冲突时以 md 为准并标待同步。
**技能调用**：见 `.codebuddy/skills/README.md`（技能靠 frontmatter 的 `description` 触发词自动命中，无需点名）。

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

# 命令白名单（hook 自动判定：白名单放行 / 红线拒绝 / 其余转人工）
# 注：原 `.codebuddy/skills/safe-command-guard/scripts/scctl.py` 已不存在，改用下方工具
python -X utf8 tools/safe_cmd_ctl.py --list
python -X utf8 tools/safe_cmd_ctl.py --check
python -X utf8 tools/safe_cmd_ctl.py --add --id W-0xx --match exact --cmd "<只读命令>" --note "<用途>"

# 结构与配置体检（结构变更后必跑，返回码 0 = 通过）
python -X utf8 tools/ux_verify.py                 # 工作区十项验收
python -X utf8 tools/config_sync.py --check       # .codebuddy ↔ .accio 配置双侧一致
python -X utf8 tools/skills_sync.py --check       # 技能双侧集合一致

# 云同步（提交前三查 → 单行提交 → 推送）
cd "d:\MyData\projects\01-活跃项目\07_外贸业务"
git -c core.quotepath=false status --porcelain
git grep --cached -I -n -E "(^|[^0-9.])[0-9]{17}[0-9Xx]([^0-9]|$)|1[3-9][0-9]{9}|[0-9]{4} [0-9]{4} [0-9]{4} [0-9]{4}"
git add -- <指定路径>; git diff --cached --stat; git commit -m "sync: YYYYMMDD 简述"; git push
```

### 4.1 数据落盘（用户硬性要求）

全部数据尽量留 **D 盘**：OneDrive Personal=`D:\MyData\OneDrive`；工作区=`D:\MyData\projects\...`；
OneDrive Business1=`D:\MyData\OneDriveBusiness1`；坚果云登录时同步目录指向 D 盘。
C 盘只放程序与系统缓存，不放大件业务数据（安装路径规范另见 `app-installation-path-guard` 技能）。

### 4.2 工具选型铁律

**优先用通用 CLI，不写一次性脚本**（可复用 / 可批处理 / 不重复造轮子）。

| 用途 | 工具 |
|---|---|
| 图片处理 | `ffmpeg` / `magick`（ImageMagick） |
| 元数据 | `exiftool` |
| PDF 取字 | `fitz`（PyMuPDF） |
| 文档转换 | `pandoc` |
| JSON 处理 | `jq` |

- 图片批量转 1:1：`tools/img_1x1.ps1 -In "<目录>" -Size 1000 -Bg 0xFFFFFF`（封装 ffmpeg，输出到独立目录，**原图不覆盖**）
- 装 CLI 工具（非管理员）：`winget install --id <id> --scope user --accept-source-agreements --accept-package-agreements --disable-interactivity`（装完需刷新 PATH）
- 安装 Python 包统一用 `python -m pip`
- 删除文件用 `os.remove` + `os.rmdir`，**勿用 `shutil.rmtree`**（CodeBuddy shim 转回收站会失败）

## 五、接手时的标准动作

1. 读第一节第 1–6 项（至少 1、3、4）
2. 有交接胶囊时**先读胶囊**（`06_Prompt/01_交接胶囊/**/*.md`），它标明当前任务、已完成、待办与红线
3. 动手前先复现验证（跑审校/测试命令），不要凭描述直接改
4. 改完必须复跑验证 + 更新 `04_审核记录/` + 追加 `.codebuddy/CHANGELOG.md` + 提交推送

## 六、命名与目录规范（v1.0 · 2026-10-28 生效）

> **只管新文件、新目录。** 存量一律"只登记不改名"（§6.4）。完整论证与基线数据见 `04_审核记录/报告_工作区命名与目录结构优化_20261028.md`。

### 6.1 文件命名（业务区 L1/L2）

```
[类型]_[对象]_[限定]_[YYYYMMDD][_vN].ext
例：核验表_ATS-ESTC500-HA_上架信息_20261018.md
    方案_Patrick_车间升级DDP_20261008.md
```

- **类型**（12 个，禁自造）：`索引` `审核` `方案` `核验表` `清单` `记录` `档案` `模板` `胶囊` `报告` `复盘` `SOP`
- **对象**：客户名 / 产品型号 / 项目代号 / 主题；不要重复目录名里已有的信息
- **限定**（可选）：语种、阶段、形态，≤12 字
- **日期**：只用 `YYYYMMDD`，整名只出现一次，且必须是真实日期（`[datetime]::ParseExact` 校验，防 `20269151116` / `20261047` 这类脏 token）
- **版本**：只用 `_v1` / `_v2`；禁 `final` `最终` `定稿` `副本` `(2)` `new` `最新`
- **分隔符**：字段之间用 `_`；同一字段内英文词组用 `-`（`DS-DriveWheel`、`3-EVF-200A`）；同一字段不许混用
- **允许字符**：中文、字母、数字、`_` `-` `.`；**禁**空格 `()（）` `[]【】` `：:、,` `/` `#` emoji 连续 `__`
- **长度**：不含扩展名 ≤60 字符；扩展名必填（现存 196 件无扩展名）
- **大小写**：型号/品牌/客户名保官方写法，其余英文小写；禁全大写文件名
- **分域补充 · 客户档案**：`00_Inbox/客户档案/` 新建件用 `档案_<客户名>_<限定>_<YYYYMMDD>.md`（类型=档案，对象=客户名，限定=国家+主题）；结构、字段、索引同步与状态机见 `.codebuddy/skills/customer-profile-standard/SKILL.md`。存量 `<客户名>_<国家>_<内容类型>.md` 按 §6.4 只登记不改名

### 6.2 目录规则

| 编号 | 规则 |
|---|---|
| D1 | 根层编号 `NN_域` **唯一**；`04_`/`05_` 历史并号冻结不复用，新增从空号（`10_` 起）取 |
| D2 | 业务区路径 **≤6 层**（现状最深 9 层） |
| D3 | 单目录直接文件 **≤50**，超出按主题建子目录 |
| D4 | 每目录一个 `00_索引.md`（**不带日期**，头部写 `最后校验：YYYYMMDD`）；旧快照放 `_历史/00_索引_YYYYMMDD.md` |
| D5 | 根目录只放：`AGENTS.md`、`.gitignore`、`00~09` 域目录、`tools/`、`_tmp/`、`_归档/` |
| D6 | `_tmp/` 临时件 **7 天 TTL**；生图产物进 `08_生图工作流/_产物/YYYYMMDD_主题/` |
| D7 | 归档目录 `_归档/批次_YYYYMMDD_主题/`，与同批 `rename_map.csv` 同行 |
| D8 | `_历史/`、`_重复待确认/`、`未命名待归属/` 只读，不参与引用校验，不得被新文件引用 |

### 6.3 例外（永不套用本规范）

`01_原始素材/`（原件保真，已体检 GOOD=5450）、`00_Inbox/` **存量未分拣件**（新建件按 `§6.7` 执行）、`_历史/` 等容器内历史件、L3 技术资产（`tools/`、`.codebuddy/skills/`，按代码仓约定）；`implementation/` 经实测为指向 `09_阿里后台AI知识库/` 的目录联接，2026-11-02 已解除，不得以副本论处、红线区（FBYS-HA 在途材料、`_私密_勿入库/`）、历史审核报告。

### 6.7 00_Inbox 专用分层（2026-11-03 新增，执行细则见技能）

> 正本：`.codebuddy/skills/folder-structure-guard/SKILL.md`；体检脚本 `scripts/audit_naming.py`；基线报告 `04_审核记录/报告_00_Inbox命名与结构体检_20261103.md`。

```
00_Inbox/
├── 00_索引.md
├── YYYYMMDD_主题/          # 一次任务一目录，内含 01_快照 / 02_素材 / 03_产出
├── 客户_姓名_日期/          # 客户发来的素材
├── 客户档案/               # 长期客户档案（白名单容器）
├── 待分拣/                 # 未归类件唯一落点（原"未整理"并入）
├── _临时/                  # 一次性脚本与中间件，7 天 TTL
└── _历史/                  # 被取代的旧批次
```

- 新件**当天**进批次目录或 `待分拣/`，禁止躺根层；根层只允许上列 7 类。
- 批次内**一对象一目录**，目录内含 `01_快照 / 02_素材 / 03_产出`；**单目录直接文件 ≤20**，不设批次级公共产出目录。
- 存量按 §6.4 只登记不改名；确需治理分批 ≤30 件，留 `rename_map.csv` 并同步索引。
- 禁字符、日期 token、类型词、扩展名规则同 §6.1。

### 6.4 存量政策

1. 历史文件"只登记不改名"，由索引承载可读性。
2. 确需治理的重号（`03_distilled` 两个 `11_`）与日期 token 失真件，**分批**处理：单批 ≤30 件。
3. 每批必留 `05_归档/批次_YYYYMMDD_主题/rename_map.csv`（`旧名,新名,大小,MD5,原因,引用数,处理人`）。
4. 门禁：改名后**新增断链必须为 0**，否则按映射表回滚。

### 6.5 改名/移动五步（缺一不可）

**扫引用 → 生成映射表 → `git mv` → 同步索引 → 复跑校验**（`tools/refcheck_20261018.py`、`tools/struct_audit.py`）。索引未同步 = 未完成。

### 6.6 索引纪律

1. 目录索引固定 `00_索引.md`，不得另存"索引-新 / 索引-备份 / 索引_日期"副本（`11_单据` 曾出现两份快照，2026-10-28 已合并）。
2. 索引变更要在文件头更新 `最后校验：YYYYMMDD`，并把删除/改名记录进 `_历史/索引变更_YYYYMMDD.md`。
3. 真源优先级不变：`03_distilled/*.md` > `data/ats_master.json` > 其他索引；冲突标 `[待同步]` 当周修。
