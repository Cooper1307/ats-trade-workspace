# 长期记忆：07_外贸业务

> 2026-09-21 二次精简（防注入截断）；逐日细节见 `.codebuddy/memory/YYYY-MM-DD.md`。

## 用户画像与协作要求
- 外贸小白 + 机械新手。主体：武汉艾特斯进出口贸易有限公司（ATS INTERNATIONAL TRADING），电动叉车整机 + 900+ SKU 配件出海，市场欧洲/中东/北非。主平台：**阿里国际站**（亚马逊/AliExpress 仅规范参考）。
- 协作铁律：①术语附一句人话定义，机械/流程先讲是什么、为什么重要；②复杂判断=结论+依据+下一步；③回复说人话少格式，写文件可结构化（humanize 只约束对外英文）；④填写值必溯源（`文件:行号` 或 图内位置），口头指示先逐字照录存档再引用；⑤时间只取系统时间（`Get-Date`），禁止 AI 推断；⑥一次性/存档文件名带 YYYYMMDD；⑦外贸=零度忠实，结论一律 `[建议]`，终裁权在用户。

## ★ 客户名单唯一真源（2026-12-01 起）
- `03_distilled/data/CRM客户主名册.csv`（33 列，一客户一行）+ `CRM跟进台账.csv`（只追加）+ `crm_customers.json`（机器副本禁手改）。口径与维护六步见 `03_distilled/27_CRM本地名册_口径与维护SOP.md`。首次建册=32条新导出∪10-03旧快照约305条∪工作台11条∪欧洲九家引用行；`ats_master.json` 的 customers/leads 段已标 `[待同步]`，不再当客户名单读；07_工作台 localStorage 降为展示，不回写名册。

## 目录与数据流
- 目录：00_Inbox(唯一入口) / 01_原始素材(只读) / 02_转写稿 / 03_distilled(唯一真源，编号01~22) / **04_审核记录**(命名 `[类型]_[对象]_[YYYYMMDD]_审核.md`；2026-11-03 分包为 `01_体检/02_审核/03_报告与方案/04_悍象PA/05_经营与发品`，根层 85→43 只留被跨域引用件，映射见 `04_审核记录/_分包_20261103_rename_map.csv`) / 05_归档(批次_YYYYMMDD_主题 + rename_map.csv) / 07_工作台 / 08_生图工作流 / 09_阿里后台AI知识库 / 10_对外交付 / 11_单据 / 98_外部规范存档 / tools / 设计文件(原 06_Prompt，2026-11-09 改名，映射表在 `04_审核记录/改名_06_Prompt到设计文件_映射表_20261109.csv`) / 名片 / .codebuddy。**索引统一 `00_索引.md`**（18 域全覆盖）；治理方案见 `04_审核记录/03_报告与方案/`（1103 结构治理、1115 深度治理降本增效两份）；体检工具 `tools/workspace_inventory.py --audit`（默认不扫 >5MB 大文件，加 `--with-big` 才扫）。
- 03_distilled：README=索引；`data/ats_master.json`=机器可读主数据；新素材→更新编号文件+JSON。18=定向征品发品实盘；19=AI Studio 上传硬门槛；20=破零开单作战方案（三武器 RFQ/访客营销/数字人直播截流）；21=供应链与货代SOP（来源为幕布网页存档，数量断言 `[待核]`）；22=工位接待直播SOP（用户提供、生成方未标明；算法/时段/阈值等 8 条平台规则断言 `[待核]`，与 20 号武器3互补）。
- `prompts/P3_AIStudio_总控SOP`=SI v4 快照，升级只追加不删 v4。02号§六=在谈线索（Murat/Jocelyn/Wasuphon/Stefano/ToroToro/Hussein/FellSaeed/Janez/Eugenio/David/直播Max）。
- AI Studio 上传硬门槛：图片仅 PNG/JPEG/WEBP/HEIC/HEIF（AVIF 不行，淘宝素材常伪装扩展名须魔数归一）；≤10MB/文件；音频先切片 mono 24kHz 64kbps；文本直接粘贴；历史导出 JSON 永不回传。
- 网页存档转文本：`pandoc -t plain --wrap=none`（别用 `-t gfm`）。
- 工程元数据：`.codebuddy/todo.md`+`implementation.md`；活文件变更追加 `CHANGELOG.md`。
- **工作台（09-21 建）**：`07_工作台/index.html`＝单文件外贸工作台（顶部常驻时钟 24 城 + 汇率五源降级；页签＝客户与询盘 / 开发信模板 / 市场情报 / 工具箱 / 今日待办），双击即用，数据存浏览器 localStorage（KEY `ats_wb_v1`），右上角一键导出/导入 JSON 备份＝唯一防灾手段。种子来源标注在文件内（模板依商务英文标准；热卖品类引 `06_Prompt`；客户引 `02_客户档案 §六`）。前端冒烟测试法：Edge `--headless=new --dump-dom` 导出 + node 正则断言关键字。
- **云备份体系（09-21 起，已上线）**：GitHub **私有**仓库 `https://github.com/Cooper1307/ats-trade-workspace`（账号 Cooper1307，分支 `main`，首次推送 09-21 完成）+ skill `repo-sync`（提交前三查：体积/敏感/意外文件；敏感门禁；禁 force push）+ 三个 automation（周五 17:00 工作台导出提醒 / 工作日 21:00 云端同步巡检 / 周日 10:00 本地磁盘备份提醒）。Git 只管文本：`Acciowork installation/`（919MB）、`*.zip`（759MB）、`.tmp_imgedit/`、`.obsidian/`、`_私密_勿入库/`、`.git_old_20260921/` 均已忽略。
- **工作台备份路径（09-21 起）**：`07_工作台/index.html` 的「导出备份」用 File System Access API + IndexedDB 记住目录句柄，**授权一次后直写 `07_工作台/backup/`**（随 Git 上云），不支持的环境降级为浏览器下载；设置面板内有「工作台数据备份目录」可更改/清除。本人敏感值（身份证/手机/银行卡）已脱敏入库，原件在 `_私密_勿入库/原件备份_20260921/`。
- 转写→蒸馏分工：AI Studio 只转写（P1 prompt），蒸馏/入库/JSON 归 CodeBuddy（P2）；蒸馏只留事实，冲突并列「⚠ 冲突」，错误前提入「🔧 纠偏」，敏感标「🔒」。

## 工程约定
- rules：`project_rules.md`（保真红线/F1-F4 忠实分级/商务英文/审校11条/质量门禁/反幻觉三查）、`trade-doc_rules.md`（R1-R15）、`cooper_ops_persona.md`（**v2.1 终审，2026-10-26**：原件照录 + 置信度三级标注 / 底牌未锁不报价 / 防超期承诺 / 行程摸排锁客 / 供应链隔离 / 轨道 B Step 0 档案先行 / E1.2·E1.8 尾数池）；agent：trade-reviewer。框架版未确认内容用 `{{占位符}}` 禁代填；投喂外部平台前剔除 LOCAL 层。
- skills：engineering-ops / humanize / prompt-sharpener / web-verify / **source-supplier-recon**（2026-11-02 新增：源头供应商联系方式侦察，逐条附URL铁律+三级寻源+脱敏红线）；`.codebuddy/CODEBUDDY.md`=自动加载入口。待建：trade-drafter、trade-term-keeper、biz-english-sop、corpus-builder、glossary.md。

## 工具链与环境坑（Windows/PowerShell）
- 工具选型铁律：优先通用 CLI，不写一次性脚本；非管理员装工具 `winget --scope user`；工具可装 C:，数据必须落 D:。
- 已装：ffmpeg 7.1.1+ffprobe、PyMuPDF/pypdf、Pillow 11+（原生 AVIF）、yuque-dl 1.0.86（npm -g，抓语雀知识库：目录还原+图片本地化+`--incremental` 增量）。未装：ImageMagick/pngquant/exiftool/tesseract。假阳性：`convert`=磁盘工具、`gm`=Get-Member。
- tools/ 自研：`img_1x1.ps1`（阿里主图1:1批转；单文件作 `-In` 触发参数歧义→先复制到临时目录按目录处理）、`img_norm.ps1`（图片归一）、`aistudio_extract.py`（导出去噪；`Branch of`=链式快照最深前缀=活会话，createTime+8h=北京时间）、`ai_upload_prep.py`（上传体检，`--go` 出 `_upload/`+MANIFEST）、`disk_scan.py`/`rm_tree.py`/`ditto_orphan_clean.py`（默认干跑 `--go` 才删）、`clash_api.py`（Clash 诊断）、`media_rename.py`/`contact_sheet.py`（批量改名/编号联络表，均支持 `--filter notprefix:ats-`）、`video_firstframe.py`、`dup_scan.py`（MD5 查重）。
- PS 坑：命令通道吞 `$` → 复杂逻辑写 Python；`Get-ChildItem` 通配符仅最后一段生效；`python -c` 内联中文不可靠（写临时 .py 跑完删）；pip 不在 PATH（`python -m pip`）；删除勿 `shutil.rmtree`（用 os.remove+os.rmdir，大批量用 `cmd /c rmdir /s /q`，批准超时≠拒绝）；重写 .ps1 必须重存 UTF-8 BOM（`[IO.File]::WriteAllText`）；双引号内 `$x:` 被当作用域限定符须反引号转义。
- ffmpeg 7.x：单图输出必须 `-frames:v 1 -update 1`；RGBA 压白底 `color=white[bg];[bg][0:v]overlay,format=rgb24`。看图三件套：24×24 灰度字符矩阵 / geq 白像素占比（白底主图 60–80%）/ 四角 crop+signalstats 查贴边。保真增强：AI 生图必改内容；preserve exactly 一律算法增强（hqdn3d+lanczos+unsharp 仅亮度）。

## 网络（Clash Verge Rev）
- 混合端口 **7897**；控制只走命名管道 `\\.\pipe\verge-mihomo`（用 `tools/clash_api.py`）；服务商魔法喵（mofmiao.com）；上网=手机热点 SAMSUNG Galaxy S24+。
- **git 全局代理**：`http.proxy`/`https.proxy` = `http://127.0.0.1:7897`（09-21 修正）。此前指向已废弃的 7890，导致推送报 `Failed to connect to 127.0.0.1 port 7890`；凡是 git 网络类报错，先查这一项（用 `git config --global --get http.proxy` 与端口探测确认）。
- 09-18 现状：订阅 09-18 新导入（300GiB），旧 token 已废；`aistudio`/`gemini`/`generativelanguage` 三域名全部 38 节点 TLS 握手即断（SNI 触发，机场/Google 对 HK AS138997 机房 IP 的 AI 域名限制）→ 需换解锁 Google AI 的线路并向客服确认；节点列表顶部「剩余流量/到期/发布页」是假信息节点；Verge 设系统代理 true 但注册表 ProxyEnable=0（浏览器自走 7897，非主因）。

## 业务知识点（细节按需读，别一次全背）

> 下面两块是查资料时才用的，原文已经整段搬进 `topics/`，一个字没改。
> 遇到发品、定价、汇率、合规、Fabián 线，按表去读对应那份即可。

| 什么时候读 | 打开哪份 | 里面有什么 |
|---|---|---|
| 业务知识点 | `topics/业务知识点.md` | 上架命名、定价与国别矩阵、汇率唯一权威源、阿里硬门槛与卖点、多语言标题、CE/贴牌、产品档案、Faizanè 案等约 20 条 |
| Fabián多线_20261102 | `topics/Fabián多线_20261102.md` | 扶手带价源未锁、50KG 海关红线与两票拆分、OTIS 板待对件、脱敏三级、三级寻源、Fabián 语感、CO01 账目链、断链登记 |
## 治理勘误（勿再犯）
- **folder_budget.py 不接忽略规则**（2026-11-22 用户裁决，永久关闭）：接入会把「只数 git 管的东西」，件数口径失真（如 01_原始素材 40→1）。件数口径 = 物理件数（`__pycache__` 已特判）。任何会话不得再发起此话题。

## 数据落盘（硬性要求）
- 全部数据尽量落 D 盘：OneDrive Personal=`D:\MyData\OneDrive`；工作区=`D:\MyData\projects\...`；OneDrive Business1=`D:\MyData\OneDriveBusiness1`；坚果云登录时同步目录指 D 盘。

