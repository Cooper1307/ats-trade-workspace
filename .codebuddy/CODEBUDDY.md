# CODEBUDDY.md（项目记忆 · 自动加载）

> 本文件供 CodeBuddy 自动加载，作为项目级记忆入口。详细规范见 `.codebuddy/memory/MEMORY.md` 与各 `rules/` 文件。
> 来源：依据 CodeBuddy 官方 `.codebuddy` 目录结构最佳实践补建（原工作区缺少此自动加载入口）。

## 项目概览

- **主体**：武汉艾特斯进出口贸易有限公司（ATS INTERNATIONAL TRADING）
- **业务**：工业设备与工程机械出海供应链（电动叉车整机 + 900+ SKU 易损配件）
- **市场**：欧洲、中东、北非
- **主要平台**：阿里国际站（Alibaba.com）——上架/定价/标题卖点规则以该平台为准（详见 `03_distilled/10_*`、`14_*`）
- **工作区**：`D:\MyData\projects\01-活跃项目\07_外贸业务`

## 关键约定（速查）

- **保真红线 / 审核分级 / 商务英文标准**：`rules/project_rules.md`
- **单证专项 R1–R15**：`rules/trade-doc_rules.md`
- **Cooper 操盘手人设与交付协议 v2.1（MUST）**：`rules/cooper_ops_persona.md`——涉及上架方案/改图指令/买家回访 CRM/报价定价/对外话术时先读；轨道 A（发品全量文档）与轨道 B（回访 4 段结构）严禁串轨；只增不减、版本递增、免责声明兜底；**v2.1 增补**：置信度三级标注（高·已核实／中·行业基准／低·待核验，追至文末《交办件存证》）、底牌未锁绝不报价、防超期承诺与弹性交期、供应链与买家绝对隔离、买家档案先行看人下菜（轨道 B Step 0）、E1.2/E1.8 尾数池
- **审核 agent**：`agents/trade-reviewer.md`（字段 / 英文质量 / 反幻觉三维度）
- **工程防坑**：`skills/engineering-ops/`
- **联网核查**：`skills/web-verify/`；**需求澄清**：`skills/prompt-sharpener/`
- **★ 汇率唯一权威源（2026-10-16 用户定案）**：`skills/fx-chinamoney/`——汇率**以实时北京时间的中国货币网（`chinamoney.com.cn`，人民银行授权 CFETS 人民币汇率中间价）为准**；取数 `scripts/fetch_ccpr.py`，引用须注明数据日期与时刻，核算留 1%~1.5% 安全垫。**禁止**用 open.er-api / frankfurter / 搜索引擎摘要等第三方源报价
- **图片处理与视觉工程套件（2026-10-27 补齐闭环）**：
  - **AI 生图与全场景指导**：`skills/image-prompt-guide/`（37 个全量场景库：白底图/去水印/文字修改/SKU换色/PDP详情页/平台规范）
  - **工业矢量参数图生成**：`skills/canvas-parameter-generator/`（Python PIL 零变形参数大表、CAD 尺寸标线、集装箱规卡片）
  - **改图指令 Prompt 翻译**：`skills/image-edit-brief/`（中文改图需求 → 英文 Prompt + 平台图片硬约束）
  - **本地图像批处理脚本**：`.codebuddy/scripts/image_processor.py`（支持 `--square` 1:1 白底垫底、`--clean-exif` 元数据脱敏、`--audit` 分辨率体检）
  - **修图快捷指令库**：`.codebuddy/commands/photoshop.md`（单图精修、双图融合、素材预审、文字合规模板）
- **视觉风格规范（瑞士风格 Swiss Style）**：`skills/swiss-style-design/`（12 栏网格 / 只用 400+700 两字重 / 全左对齐 / 黑+米白+单一强调红 `#DA291C` / 平涂细线；品牌标识颜色为唯一例外）。配套电子名片套件在 `名片/`：**经典四版** `card_A_platform_safe / card_B_whatsapp / card_C_wechat / card_D_wechat_cn` + **瑞士四版** `card_sw_A/B/C/D_*`（一版一页，共用 `card.css`），二维码生成 `make_qr.py` 与解码自检 `check_qr.py`
- **★ 利益承诺拦截闸门（常驻，2026-10-26）**：`.codebuddy/skills/commitment-guard/SKILL.md`——涉及钱/货/税/期/责/权的对客表述先过闸，不得替公司让利、不得替用户承诺；五条硬禁 + `【承诺核对】`块 + 发前六问；常驻条款在 `rules/project_rules.md`（LOCAL 完整版 + UNIVERSAL 精简版）
- **★ 对外文案「简明地道」门禁（2026-10-28）**：`.codebuddy/skills/plain-idiomatic-copy/SKILL.md`——PI/报价/条款/邮件/IM/商详一律短句常用词（外语件 ≤500 词、单句 EN ≤25 / ES ≤30 词、条款 ≤4 条）；**一份单证一种语言**（仅标题与签署行双语）；**金额不写装饰零尾**（420 不写 420.00，实小数照留）；生僻词与翻译腔清单写进 `MUST_NOT` 断言；改完跑 `scripts/copy_lint.py`（词数/长句/禁用词/零尾/术语混用/双语混排），并用页填充率 70%–80% 证明「字少了版面没塌」；版式/字号/配色/签章零改动防风格突变
- **★ 去 AI 腔常驻门禁（2026-11-03 用户交办）**：`.codebuddy/skills/humanize/SKILL.md`——所有**对外叙述性文本**（邮件正文、商详卖点、FAQ、SOP、社媒稿）定稿前默认扫一遍 AI 腔（夸大升华、宣传腔、三段式排比、破折号与加粗滥用、空洞正能量结尾），命中即改写；**字段级数据不适用**（PI/CI/合同/型号/参数/金额属零度忠实区，一字不改）。常驻条款见 `rules/project_rules.md`「去 AI 腔门禁」
- **★ 真人质感门禁 · 对外交流常驻（2026-11-03 用户交办）**：`.codebuddy/skills/human-texture/SKILL.md`——五层：①手打痕迹（句末常不带句号、小写开头、拆 2–3 条补发、每段对话 ≤1 处极轻手误与自我更正）②篇幅预算（IM 单气泡 ≤30 词、邮件正文 ≤120 词、附件说明 ≤60 词、一段一件事）③去空洞（砍 professional / reliable / win-win / hope this finds you well / looking forward to your early reply 等零信息句，删一句补一个具体锚点）④有观点有情绪（给判断不只给选项、承认不确定、一句一锚点）⑤不画饼（不空口承诺未来支持、不打包票、不给无边界"随时找我"）。**硬禁区**：数字/金额/单位/型号/尺寸/日期/人名/公司名/邮箱/电话/链接/账户零错；PI/CI/合同/报价单/规格书/条款句/索赔沟通/首封开发信关闭手误层。执行顺序：`plain-idiomatic-copy` → `humanize` → `human-texture` → `commitment-guard`
- **★ 目录结构与命名守卫 · 常驻（2026-11-03 用户交办）**：`.codebuddy/skills/folder-structure-guard/SKILL.md`——把 `AGENTS.md` §六 落成门禁，并补 00_Inbox 专用分层（`YYYYMMDD_主题/`、`客户_姓名_日期/`、`待分拣/`、`_临时/`、`_历史/`）。**新建目录/文件前先过自检四问**：有无空格与中文标点、有无真实 `YYYYMMDD`、属于哪个批次或客户、要不要同步 `00_索引.md`。五条铁律：只移不删 / 存量只登记 / 不动进行中目录 / 内容不明不臆造 / 改名必留 `rename_map.csv`。体检脚本 `scripts/audit_naming.py`（只读，`--root` `--out` `--level` `--json`），引用体检配 `tools/struct_audit.py refs`
- **★ 对客话术语气镜像（2026-10-28）**：`.codebuddy/skills/chat-voice-mirror/SKILL.md`——写 WhatsApp / 阿里 IM / 邮件话术前，**必须先读该客户历史聊天**（`00_Inbox/whatsapp聊天记录/…/chat.txt`）提 8 维语气指纹（称呼·开头·大小写·句长·标点·金额写法·结构·emoji），照我们自己过去的原话写；涉金额/单据/条款降 C 档＝语域降级为商务体但**保持短气泡**；无样本先要样本，禁止默认写成公文腔（2026-10-28 真实翻车案例已在技能内留档）
- **★ 单据目录一屏化（2026-10-28）**：`.codebuddy/skills/deal-folder-hygiene/SKILL.md`——每个 Deal 目录根层只留现行件（≈15 件）+ `00_索引_README.md`（唯一真源四段：真源/外发件/内部现行件/历史去向）；被取代的稿子移入 `_历史/旧稿/`、一次性产物进 `_历史/_临时/`，**只移不删、原名不动、逐条归因**；开新单用 `scripts/scaffold_deal_folder.py`；门禁内置「根目录白名单」与「PDF 落后于 HTML 源」两条自检
- **★ 源头供应商（货源）联系方式侦察（2026-11-02）**：`.codebuddy/skills/source-supplier-recon/SKILL.md`——复述产品+寻源理解 → 主供应商全渠道深挖（官网/英文站/1688/企百科/展会）与档案私人值对账 → 替代厂三级寻源广撒网 → 落盘「照录+复核」报告；**每条联系必附可核验直链**，查不到标【待核实】，不编造；上游厂名对客户/转厂一律不披露
- **★ 外发资产脱敏与反跳单门禁（2026-11-02）**：`.codebuddy/skills/asset-desensitization-preflight/SKILL.md`——外发任何图纸/画册/参数图/视频/照片前先过门：**A 级国际大牌保留 Logo 但物理切除封底联系方式与二维码｜B 级同行代工厂水印 100% 抹除｜C 级自研中立件冠名 `ATS`**；把买家实拍图转给国内厂家前必裁**姓名·设备·时间戳**（防上游识别海外急单而坐地起价或跳单）；附**三级寻源**（产业带原厂/总代 → 产地本地源头厂 → 贸易商仅套原厂件号）与自检脚本 `scripts/desensitization_lint.py`（err 级命中即不得外发）。与 `supplier-anonymity-guard` 分工：那个查上游身份泄露，这个查外发件自身痕迹与封底联系方式
- **★ 接线图三语改版与 CAD 交付（2026-10-30）**：`.codebuddy/skills/wiring-diagram-i18n/SKILL.md`——图纸/接线图类任务强制走：素材三件套（原中文图定措辞、实拍板定端子与数字顺序、CAD 源定可编辑交付）缺一即先要路径不臆造；逐格出四栏对照表；页眉页脚统一（公司中英名＋地址＋个人＋双域名，新站标 coming soon）；交可编辑 DXF（文字须仍是 TEXT/MTEXT）+ 三类图片 + 合并 PDF + 单一 zip；DWG 用 `aspose-cad` 读（评估水印件只读图不进交付），厂家 DXF 用 `ezdxf.recover` 存，3DSOLID 渲染空白时改用厂家导出的 PDF/SVG
- **★ 不揣测纪律（2026-10-30）**：`.codebuddy/skills/evidence-first-no-guess/SKILL.md`——素材路径/数字/端子参数只报实测值（列目录或文件系统枚举，不拿索引搜索的 0 命中当"不存在"）；查不到就写"未找到 + 需要什么 + 放到哪里"；被水印或低分辨率挡住的一律标【待确认】，禁止用行业常识补写
- **技能总索引（新增技能必登记）**：`.codebuddy/skills/README.md`——全量技能、触发场景与调用速查
- **业务数据入口（2026-10-16 导入）**：
  - `skills/ats-b2b-memory/` → 在谈项目底牌与状态索引，路由到 `03_distilled/ATS业务交接档案/`（四份会话交接档案，含工厂底价/货代协议/报价台账；🔒 敏感，对外严禁引用）
  - `skills/ats-alibaba-kb/` → 阿里生意助手知识库语料与统一商务口径（交期 7-8/15-25 工作日、付款 30/70、质保 12 个月、≥$800 免运费送仓）；**正本在 `implementation/`**，技能只做路由
  - `skills/match-my-writing-style/` → 写作风格路由（邮件/移动端/中文分渠道），个人风格卡在 `style_card.md`
- **蒸馏真源**：`03_distilled/`（`data/ats_master.json` 机器可读主数据）
- **记忆系统**：`.codebuddy/memory/`（MEMORY.md 长期 + 每日日志）

## 数据落盘（用户硬性要求）

- 全部数据尽量留 D 盘：OneDrive Personal=`D:\MyData\OneDrive`；工作区=`D:\MyData\projects\...`；OneDrive Business1=`D:\MyData\OneDriveBusiness1`；坚果云登录时同步目录指 D 盘。

## 常用命令

- **工具选型铁律：优先用通用 CLI 工具，不写一次性脚本**（可复用 / 可批处理 / 不重复造轮子）。详见 `skills/engineering-ops/SKILL.md` §工具选型。
- 图片批量转 1:1：`tools/img_1x1.ps1 -In "目录" -Size 1000 -Bg 0xFFFFFF`（封装 ffmpeg，输出到独立目录，**原图不覆盖**）。
- 常用 CLI：图片 `ffmpeg` / `magick`；元数据 `exiftool`；PDF 取字 `fitz`(PyMuPDF)；文档转换 `pandoc`；JSON `jq`。
- 装 CLI 工具（非管理员）：`winget install --id <id> --scope user --accept-source-agreements --accept-package-agreements --disable-interactivity`（装完需刷新 PATH）。
- 安装 Python 包用 `python -m pip`。
- 删除文件用 `os.remove`+`os.rmdir`，**勿用 `shutil.rmtree`**（CodeBuddy shim 转回收站会失败）。

## 协作红线（给 AI）

- 外贸单证**零度忠实**：不擅自改写原文/数据；核查与审核结论一律 `[建议]`，终裁权在用户。
- 时效敏感事务以 `03_distilled/02_客户档案.md` 中的截单/船期为准，用户提及优先处理。

## 工作区治理（2026-11-03）

- **顶层白名单**：`00_Inbox`~`11_单据` + `98_外部规范存档` + `AccioWork_MVP`/`ats-trade-skills`/`deliveries`/`名片`/`tools` + 隐藏运行态目录；新增顶层须先入白名单。
- **索引唯一口径**：一目录一份 `00_索引.md`（`README.md` 仅作导航，不重复建索引）；4 份旧名已改名、10 份已补建。
- **归档**：`05_归档/批次_YYYYMMDD_主题/` + `rename_map.csv`（只移不删、原名不动、逐条归因）。
- **治理方案**：`04_审核记录/方案_工作区结构治理_20261103.md`——文件命名公式 `主体_产品_用途类型_YYYYMMDD_序号`；「不可读」三分类：A 业务件该改 / B 冻结导出源图（`*_files`、语雀 `_source`）不改 / C 在途图号件不改。
- **进度**：00_Inbox 子目录 30→18；安全区文件名规范化 89 个；`11_单据/外汇水单` 35 件按内容分型正名（类型_银行_真实日期_原号）。

> 工程细节见 `implementation.md` / `todo.md` / `CHANGELOG.md`；长期记忆见 `.codebuddy/memory/MEMORY.md`。
