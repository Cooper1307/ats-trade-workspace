# 工作区 Skill 索引与调用说明

> 本文件是 `.codebuddy/skills/` 的**总目录**，回答三个问题：有哪些技能、什么场景用哪个、怎么引用。
> 建档：2026-10-16 ｜ 最近更新：2026-11-05（新增 `customer-profile-standard` 客户档案标准化：四类必含内容 + 十一节骨架 + 命名公式 + 三处索引同步 + 生命周期状态机，配套模板与 `scripts/profile_lint.py`）

## 一、技能是怎么被调用的

| 项 | 说明 |
| :--- | :--- |
| **自动发现** | IDE 启动时扫描 `.codebuddy/skills/*/SKILL.md`，读取 frontmatter 的 `name` 与 `description` |
| **触发方式** | **靠 `description` 里的触发词语义匹配**，不需要用户说"用某个技能"。所以 description 写得越具体（含场景词、别名、例句），命中越准 |
| **加载结果** | 技能正文（SKILL.md 全文）被载入上下文，按其流程执行；技能引用的附件由主会话用 Read 工具按路径读取 |
| **手动指定** | 用户可直接说「用 xxx 技能」；也可用斜杠命令形式调用 |
| **项目级 vs 用户级** | 本目录是**项目级**（随仓库同步，团队共用）。用户级技能放在 `~/.workbuddy-ai/skills/`，跨项目生效。本项目当前无用户级技能 |

**引用规范**：其他文档要指向某个技能时，统一写 `.codebuddy/skills/<技能名>/SKILL.md`，不要写相对路径（跨工具时相对路径会失效）。

## 二、技能总索引

### A. 规则与工程（不产出内容，管"怎么干"）

| 技能 | 用途 | 何时用 |
| :--- | :--- | :--- |
| `engineering-ops` | 工程防坑铁律：Git / 命令行 / 敏感扫描 / 工具选型 | 提交推送、改 `.gitignore`、删改文件、跑 PowerShell |
| `repo-sync` | 云同步 SOP（GitHub 私有仓库 `ats-trade-workspace`） | 用户说「同步/推送/备份」 |
| `session-handoff` | 会话交接胶囊生成（落 `06_Prompt/`） | 换工具接续、压缩上下文 |
| `context-compaction` | 上下文总结/压缩 SOP：Claude Code 生产级压缩 Prompt（正本在 `06_Prompt/`）+ Codex 轻量 checkpoint，强制携带工作区硬约束，防任务漂移 | 上下文过长要压缩、总结会话、生成 checkpoint 摘要 |
| `web-verify` | 联网核查：真实性待证 / 时效性 / 平台规范 / 敏感内容 | 任何"仅凭记忆不能确证"的断言之前 |
| `ai-assistant-workspace` | **跨工具 AI 助手工作区编排**：Magpie 模型网关、ai-memory Git+Markdown 记忆、最小权限、密钥隔离、备份恢复与 GitHub 方案比较 | 配置模型网关/跨工具记忆、迁移 AI 工程文件、规划安全备份时 |
| `fx-chinamoney` | **汇率唯一权威源**：中国货币网（CFETS）人民币汇率中间价抓取 + 本地 CORS 代理 | 任何报价 / PI / 规格书 / 成本核算取汇率时（**强制**） |
| `prompt-sharpener` | 需求澄清与结构化（含糊需求先回读成任务卡片） | 消息含糊、多任务混杂、指代不明 |
| `proxy-node-selfhost` | **自建代理节点**：Oracle 免费机 + sing-box/Reality 服务端 + Clash Verge 接入 + 阿里域名体检 | 「不想续费机场」「自建节点」「有没有免费方案」「换节点后验证」 |
| `safe-command-guard` | **安全命令白名单闸门**：PreToolUse hook 每条命令判定 `allow/ask/deny`，红线不可覆盖；`scctl.py` 做增删改查 + 判定解释 + 日志审计 | 「白名单」「自动放行」「为什么这条要我确认」「命令被拒」「查命令日志」 |
| `commitment-guard` | **利益承诺拦截闸门（常开）**：任何涉及钱/货/税/期/责/权的对客表述先拦截——三步流（亮牌+测算+权限 → 两个替代方案 → 授权后带有效期与调整机制）、五条硬禁、`【承诺核对】`块、发前六问；含已授权白名单与两份可移植浓缩版（ChatGPT/Claude/Gemini、AGENTS.md/.cursorrules） | 要发「运费我出」「税点我承担」「给他免了」「保证几天到门」「清关包过」「这单开票怎么开」，或起草任何含价格让步/账期/赔付/时效承诺的消息、PI、报价单 |
| `deal-folder-hygiene` | **单据目录「一屏化」整理**：三段式（现行件 + `00_索引_README.md` + `_历史/` 只移不删）、索引四段模板、迁移三铁律、门禁两条自检（根目录白名单 / PDF 落后于 HTML 源）；附开单骨架脚本 `scripts/scaffold_deal_folder.py` | 用户说「文件太多太乱」「减少核验成本」「整理/归档目录」；每开一单新建目录时 |
| `inquiry-preflight-guard` | **询盘报价前的「产品身份核验」门禁**：P1 认品（看图与 `Lift Drive/Actuation` 属性，不看标题）→ P2 商品页/工厂表/报价单三方对账 → P3 报价与页面展示价差额倍数预警（>1.2 停、>1.5 必停）→ P4 客户质疑时先回查再开口（禁 "outdated/旧价/系统错误"）；含内部汇报纪律（对老板一句话不用表格）与产品身份卡抽取脚本 `scripts/product_identity_card.py` | 收到询盘、要报价、客户说「你页面价不是这个数」、要判断手动还是电动时 |
| `supplier-anonymity-guard` | **对外文件「源头厂家信息隔离」门禁**：七条红线（文件名/拼音厂名、"our supplier/factory price"措辞、厂址电话、源表行号、PDF与Excel元数据、页眉水印、把贸易商写成工厂）；标准替换写法对照；外发五步与 ATS 命名规范；附红线扫描脚本 `scripts/anonymity_lint.py`（扫文件名+正文+PDF元数据+Excel属性） | 用户说「不要体现厂家」「不要出现供应商」「脱敏」「隔离」「外发文件」「封装成 skill」；任何 PDF/Excel/图片/报价表要发给买家前 |
| `asset-desensitization-preflight` | **外发资产脱敏与反跳单前置门禁（Priority #1）**：A/B/C 三级处置（A 国际大牌保留 Logo 但**物理切除封底联系方式与二维码** / B 同行代工厂水印 100% 抹除 / C 自研中立件冠名 `ATS`）；转国内厂家前必裁买家实拍图的姓名·设备·时间戳；**三级寻源顺序**（产业带原厂或总代 → 产地本地源头厂 → 贸易商仅套件号）；附自检脚本 `scripts/desensitization_lint.py`（EXIF / 带上下文电话 / 非白名单邮箱 / 海外人名 / 设备水印 / 时间戳 / 关系措辞，err 即不得外发） | 用户说「脱敏」「裁图」「水印」「外发」「发给工厂」「买家照片实拍图」「询价」「找厂家寻源」「防跳单」「防坐地起价」；任何图纸、画册、参数图、视频、照片、报价表对外或转厂前 |
| `verified-spec-delivery` | **对外规格书「只输出已确认数据」闸门**：五级归类（verified/derived/inferred/unconfirmed/fabricated）、来源编号规范 S1–S4/D1、未确认项一律不渲染、多语种一页一语、单页与目检断言；附闸门脚本 `scripts/spec_fact_gate.py`（manifest → 校验 → 多语种 HTML → PDF）+ 三语术语表 + 两种 manifest 范例 | 用户说「不要输出没有确认过的东西」「这条数据哪来的」「参数来源何在」「重新出一版干净的」「翻成客户母语」；发任何规格书 / 型号总表 / 报价 PDF 前 |
| `source-supplier-recon` | **源头供应商（货源）联系方式侦察**：复述产品+寻源理解 → 主供应商全渠道深挖（官网/英文站/1688/企百科/展会）与档案私人值对账 → 替代厂三级寻源广撒网 → 落盘「照录+复核」报告；每条联系必附可核验直链，查不到标【待核实】 | 用户说「找源头供应商」「找厂家联系方式」「给货源信息」「对公电话/私人微信/邮箱/官方店铺」「寻源」「哪家工厂能做这个」「比价备份」「封装货源侦察」 |
| `folder-structure-guard` | **目录结构与命名守卫 · 常驻**：把 `AGENTS.md` §六 落成门禁，补 00_Inbox 专用分层（`YYYYMMDD_主题` / `客户_姓名_日期` / `待分拣/` / `_临时/` / `_历史/`）；五条铁律（只移不删、存量只登记、不动进行中目录、内容不明不臆造、改名必留 `rename_map.csv`）；新建前四问 + 收尾三查；附只读体检脚本 `scripts/audit_naming.py`（P0/P1/P2 分级） | 新建目录或业务文件、整理文件夹、文件名体检、00_Inbox 分拣、不知道文件放哪、索引缺失 |

### B. 上架与素材链路

| 技能 | 用途 | 何时用 |
| :--- | :--- | :--- |
| `listing-ops-workflow` | **上架运营编排层**：素材/后台草稿 → 可发布商品，七阶段（含 §零 常驻交付标准：A–D 置信度、18 语种、参数表重制、区域定价、索引收口） | 任何发品、后台草稿优化、标题/属性、国别定价 |
| `alibaba-listing-guard` | 上架信息核验与填报：矛盾排查、标题、卖点、FAQ 8 条、填报清单 | 上传产品素材后要出上架方案 |
| `image-edit-brief` | 改图指令翻译器 + 平台图片合规规格 | 上传主图/详情图说要「改图」「写成 prompt」 |
| `image-prompt-guide` | **AI 图像生成与全场景视觉工程**：37 个全量场景指导库（白底图/去水印/文字修改/SKU换色/PDP详情页/技术图/平台规范） | 提示词工程、AI 生图、图生图编辑、电商套图制作 |
| `canvas-parameter-generator` | **工业级商详参数图与尺寸标线矢量排版**：Python PIL/SVG 引擎，生成零变形参数表、CAD 尺寸标线、箱规图 | 绘制精准参数图、1000mm 尺寸线、箱规包装图、防 AI 字符扭曲 |
| `nano-banana-2` | Google Gemini/Imagen 在 RunComfy 上的生图与排版技能 | 调用 RunComfy API 快速生成概念图、社媒缩略图 |
| `asset-filename-guard` | 原始素材乱名文件检测与规范化 | 「整理/检查文件名」 |
| `dwg-cad-read` | **买家 CAD 图纸（.dwg/.dxf）精确读取**：LibreDWG 转换 + ezdxf 全量提取文字/图层/坐标/块名 + 自审对账；为西语/英语翻译预留映射 | 收到买家 .dwg 图纸、要读图里文字/端子/故障码、或要把图纸文字翻成外语 |
| `ai-studio-handoff` | 打包「本地素材 + 改图指令」成可投喂 AI Studio 的目录 | 「给 AI Studio 的包」「配对索引」 |
| `alibaba-compliance-guard` | **账号风控底座宪法**：侵权警告 / 交易纠纷判责 / 扣分降权 / 灰产红线评估（与 `alibaba-listing-guard` 上下位） | 收到平台警告、买家开纠纷、要评估某操作是否触线 |
| `alibaba-im-compliance-guard` | **阿里 IM 聊天防违禁词与合规获客守卫**：防导流脱单违规、过滤 email/WhatsApp 敏感词、合规引导名片交换、极限词过滤与免责留痕 | 起草阿里旺旺/IM消息、询盘回复、索要客户联系方式、买家提线下支付 |

### C. 文体与视觉

| 技能 | 用途 | 何时用 |
| :--- | :--- | :--- |
| `b2b-email-composer` | 对外商务邮件：签名档、多端排版、反垃圾网闸、语域调频 | 写/改给海外买家的**邮件** |
| `b2b-casual-mobile-texting` | 跨境 B2B 移动端网聊随手体（单气泡、全小写） | WhatsApp / 阿里卖家 App **即时消息** |
| `casual-social-texting` | 跨文化社交/私聊随手体 | 非外贸的社交破冰 |
| `humanize` | **去 AI 写作痕迹（中英文）· 常驻** | 定稿前扫残留（任何对外文本收尾默认过一遍） |
| `human-texture` | **对外交流「真人质感」门禁 · 常驻**：手打痕迹（句末无句号/小写/拆条/极轻手误与自我更正）、篇幅预算（IM ≤30 词/条、邮件 ≤120 词、一段 ≤2 行）、去空洞（砍 professional / win-win / hope this finds you well 类零信息句）、有观点有情绪（给判断、承认不确定、一句一锚点）、不画饼（不空口承诺未来支持与无限售后）；含数字/型号/日期/联系方式零错禁区与 A–D 语域分档 | 写 WhatsApp / 阿里 IM / 邮件 / 社媒 / 跟进话术；用户说「别啰嗦」「太像 AI」「像人打的」「字数少点」「说点真的」「别画饼」 |
| `plain-idiomatic-copy` | **对外文案「简明地道」门禁**：字数与句长预算（PI ≤500 词、条款 ≤4 条 ≤25 词）、三语术语对照、生僻词/翻译腔禁用清单（写进断言）、一份单证一种语言、金额不写装饰零尾、防风格突变自检表；附可复跑体检脚本 `scripts/copy_lint.py`（词数/长句/禁用词/零尾/术语混用/双语混排） | 写或改 PI、报价单、条款、邮件、IM、商详；用户说「用词简单精确但要地道」「减少生僻词」「减少整页字数/尽量精简」「别像机翻/合同腔」「风格别突变」「术语统一」 |
| `chat-voice-mirror` | **对客话术「语气镜像」前置**：写 WhatsApp/IM/邮件前必须读客户历史聊天，提 8 维语气指纹（称呼·开头·大小写·句长·标点·金额写法·结构·emoji）再照着重写；A/B/C/D 四档语域（涉金额与条款降级为标准商务体但保持短气泡）；含 CO01 正反例与反例库；输出气泡组 + 中文对照 + 语气对齐说明 | 写任何对客话术；用户说「风格畸变了」「不像我们说话」「看看之前的聊天记录」「怎么回这个客户」 |
| `match-my-writing-style` | **写作风格总入口**：按场景路由到上述文体规范 + 维护个人风格卡 | 任何写作请求，或「按我的风格写」 |
| `swiss-style-design` | 瑞士国际主义排版规范 + ATS 物料落地铁律 | 「瑞士风格」「要干净/有秩序感」 |
| `b2b-nre-pivot-and-pacing` | **NRE 谈判与回复节奏**：买家自带图纸要减免研发费时的让步谈判、利润剪刀差、沉没成本钩子 | 打样/定制项目的研发费议价、回复节奏控盘 |
| `distill` | 知识蒸馏：语雀/原始素材 → `03_distilled/` | 「蒸馏/提炼/结构化」长文 |

### D. 业务数据入口（★ 2026-10-16 新增）

| 技能 | 用途 | 何时用 |
| :--- | :--- | :--- |
| `ats-alibaba-kb` | 阿里生意助手知识库语料 + 统一商务口径（交期/付款/质保/免运费）。**正本在 `implementation/`** | 生成知识库条目、导出 Excel、核对对外口径 |
| `ats-b2b-memory` | 业务线底牌与在谈项目状态总入口，路由到 `03_distilled/ATS业务交接档案/` **01–07 号档案** | 提到具体客户/供应商/货代，或要「接续上次那条线」 |

### E. 商机甄别与客户开发

| 技能 | 用途 | 何时用 |
| :--- | :--- | :--- |
| `rfq-quality-screen` | **RFQ / 询盘 / 展会名片的质量甄别与 A/B/C/D 分级**：100 分评分表、骗局红旗清单、买家画像、打分脚本与甄别记录模板 | 收到 RFQ/询盘问「靠谱吗」「要不要报」「哪个先跟」；批量商机排优先级；疑似骗局/套价甄别 |
| `customer-profile-standard` | **客户档案标准化建档**：四类必含（基本信息/沟通记录/分类标签/跟进状态）+ 十一节骨架 + 单文件唯一入口 + 三处索引同步 + 生命周期状态机（选型期→…→已成交/沉默/流失）+ 命名公式 `档案_<客户名>_<限定>_<YYYYMMDD>.md` + 固定标签词表；配套 `templates/客户档案模板.md` 与 `scripts/profile_lint.py`（8 项结构体检） | 用户说「整理客户档案」「给这个客户建档」「客户资料放哪」「更新客户档案」「CRM 建档」「跟进状态怎么记」；收到一批买家资料（截图/背调/聊天/后台数据）要落盘时 |

## 三、2026-10-16 批量导入记录

来源：`C:\Users\Lenovo\Downloads\` 下 7 个 zip。处置如下。

| 原包 | 内容 | 处置 | 落位 |
| :--- | :--- | :--- | :--- |
| `ats-b2b-memory-1~4.zip` | 4 份会话交接档案（共 76KB） | **归档 + 建索引技能**。正文逐字照录、零改写，按业务线与日期重命名 | 数据 → `03_distilled/ATS业务交接档案/`（含 `00_索引_README.md`）；入口 → `.codebuddy/skills/ats-b2b-memory/` |
| `ats-alibaba-kb.zip` | SKILL.md + 7 个 references（含 2 份 PDF） | **建路由技能，不复制副本**。经逐字节比对，包内 references 与工作区 `implementation/` 完全一致，故技能只指路径 | `.codebuddy/skills/ats-alibaba-kb/` |
| `match-my-writing-style.zip` | 749 字节纯描述型技能 | **改造后安装**。原设定风格卡存 Google Drive，改为本地 `style_card.md`，并复用工作区既有文体规范 | `.codebuddy/skills/match-my-writing-style/`（含 `style_card.md`） |
| `swiss-style-design.zip` | 2,537 字节旧版 | **不覆盖，归档**。工作区已有 6,624 字节 v2，是其严格超集 | `05_归档/skill导入_20261016/`（含取代关系核验） |

### 三条处置原则（供后续导入参考）

1. **内容已在工作区的不重复落盘**：先 diff，一致就只建路由技能，避免双份漂移。
2. **旧版不覆盖新版**：比对体积与内容覆盖关系，确认是子集才归档；否则要合并而非丢弃。
3. **原档不改写**：业务档案逐字照录，重命名只动文件名，事实勘误另开条目（本项目零度忠实红线）。

### 同日补装：`fx-chinamoney`（非本次 zip，属"已建未装"）

| 项 | 内容 |
| :--- | :--- |
| 发现 | `ats-trade-skills/`（Gemini 上传包，2026-10-07 生成）内已有 `fx-chinamoney/`，接口逆向验证于 2026-10-10，但**从未装进主源 `.codebuddy/skills/`**，因此一直不生效 |
| 处置 | 安装到 `.codebuddy/skills/fx-chinamoney/`：`SKILL.md` + `references/endpoint.md` + `scripts/fetch_ccpr.py` + `scripts/fx_proxy.py`；**剔除** `references/api_reference.md` 与 `assets/example_asset.txt`（两者均为 skill-creator 的未填充模板占位符） |
| 定案 | 用户 2026-10-16 定案：**汇率以实时北京时间的中国货币网为准**。已在 `SKILL.md` 顶部补「工作区汇率口径（硬约束）」一节 |
| 实测 | 2026-10-16 09:15 中间价 USD/CNY **6.7220**、EUR/CNY 7.5228；`fetch_ccpr.py` 跑通 |

> ⚠ `ats-trade-skills/` 是**导出包不是主源**（其 README 亦声明"更新 skill 请改主源"）。该包内 `alibaba-compliance-guard`、`b2b-nre-pivot-and-pacing` 两个技能原**未装进主源**，**已于 2026-10-16 17:0x 补装完毕**（见 §六 待办处置记录）。

### 同日补装：两个「已建未装」技能 + 两处 frontmatter（2026-10-16 17:0x）

| 项 | 处置 |
| :--- | :--- |
| `alibaba-compliance-guard` | 从 `ats-trade-skills/` 装入 `.codebuddy/skills/alibaba-compliance-guard/`（SKILL.md 单文件，含完整 frontmatter） |
| `b2b-nre-pivot-and-pacing` | 装入 `.codebuddy/skills/b2b-nre-pivot-and-pacing/`（SKILL.md 单文件） |
| `ai-studio-handoff` frontmatter | **仅取导出包 frontmatter 前插**；正文经 `diff` 校验**逐字一致**，未覆盖 |
| `listing-ops-workflow` frontmatter | **仅取 frontmatter**；主源正文比导出包**多 2 行**（`0. 文档编辑禁用脚本` 铁律，属主源更新），**保留主源正文**，未覆盖 |

## 四、调用速查（我想做 X → 用哪个）

| 我想做 | 先加载 |
| :--- | :--- |
| 给意大利客户写报价跟进邮件 | `b2b-email-composer` →（涉具体项目时）`ats-b2b-memory` 取底价与红线 |
| 在 WhatsApp 回一句「收到，马上去查」 | `b2b-casual-mobile-texting` |
| 问「Fabián 那单谈到哪了」 | `ats-b2b-memory` |
| 查阿里生意助手知识库该写什么 | `ats-alibaba-kb` |
| 新产品上架全流程 | `listing-ops-workflow` |
| 把工厂图改成主图 | `image-edit-brief` |
| 买家发来 .dwg 图纸，要读里面的文字/坐标/翻译 | `dwg-cad-read` |
| 起草一份对外方案，要求不像 AI 写的 | `match-my-writing-style` + `humanize` + `human-texture` |
| 客户回复太啰嗦/太空洞，要短、要像人打的、别画饼 | `human-texture`（篇幅预算 + 去空洞 + 不画饼）→ 涉承诺再走 `commitment-guard` |
| PI / 报价单要「简单地道、字数少、别像合同翻译腔」 | `plain-idiomatic-copy`（改完跑 `scripts/copy_lint.py`） |
| 接线图/图纸要三语化、要交 CAD 或要脱敏 | `wiring-diagram-i18n`（素材三件套缺一即先要路径；实拍定顺序、原图定措辞） |
| 要一份素材路径，但我不确定它在哪 | `evidence-first-no-guess`（只报实测路径与"缺什么、放哪里"） |
| 给客户写 WhatsApp / IM 话术，怕"不像我们说话" | `chat-voice-mirror`（先读聊天记录提语气指纹）→ `b2b-casual-mobile-texting` |
| 图纸/画册/照片要外发，或要把买家实拍图发给工厂询价 | `asset-desensitization-preflight`（先判 A/B/C 级，裁姓名·设备·时间戳水印）→ 再跑 `scripts/desensitization_lint.py` |
| 找厂家、问底价、问件号 | `asset-desensitization-preflight` §5 三级寻源（不跳级）→ 报价前先锁底价 |
| 单据目录太乱、不知道哪份是现行版 | `deal-folder-hygiene`（`00_索引_README.md` + `_历史/` 归档） |
| 新建文件夹/文件不知道叫什么、放哪；00_Inbox 太乱要分拣 | `folder-structure-guard`（先跑 `scripts/audit_naming.py`，再按 P0/P1/P2 处置）→ 素材乱名再叠 `asset-filename-guard` |
| 核实某个 HS Code / 汇率 / 平台费率 | `web-verify`；**汇率固定走** `fx-chinamoney` |
| 把长文蒸馏成 SOP | `distill` |
| 提交推送前检查 | `engineering-ops` + `repo-sync` |
| 机场要到期了 / 想自建节点 | `proxy-node-selfhost` |

## 五、维护约定

1. **新增技能**：在 `.codebuddy/skills/<name>/SKILL.md` 建文件，frontmatter 必须有 `name` 与 `description`，description 里写足触发词。然后在本文件第二节对应分组加一行。
2. **description 必填**：当前 `ai-studio-handoff` 与 `listing-ops-workflow` **缺 `description` 字段**（只有正文标题），会导致自动触发不可靠——[建议] 补齐，见下节待办。
3. **不重复落盘**：技能需要引用已有资产时，指路径而非复制文件。
4. **冲突优先级**：专项规则 > 编排层技能。如 `listing-ops-workflow` 与其兄弟技能冲突，以兄弟技能为准（该技能已自行声明）。

## 六、待办（[建议]，终裁权在用户）

- [x] ~~给 `ai-studio-handoff` 与 `listing-ops-workflow` 补 `description` frontmatter~~ — **已完成（2026-10-16）**，两个技能现可自动触发。
- [ ] `03_distilled/ATS业务交接档案/` 含供应商底价与客户身份信息原值，当前在 Git 仓库内。若要更严格，可整体移入 `_私密_勿入库/`（已 gitignore）。
- [ ] `match-my-writing-style` 的 `style_card.md` §5 列出两个待补项：个人句长/用词统计画像、中文口头表达特征。需要时从 `10_对外交付/` 与历史中文对话取样补。
- [x] ~~`ats-trade-skills/` 导出包内另有 `alibaba-compliance-guard` 与 `b2b-nre-pivot-and-pacing` 两个技能，主源里没有。~~ — **已补装（2026-10-16）**，见 §三 同日补装表。
- [x] ~~把导出包为 `ai-studio-handoff`、`listing-ops-workflow` 补写的 frontmatter 同步回主源~~ — **已完成（2026-10-16）**。按约定**只取 frontmatter**；`diff` 校验后确认 `listing-ops-workflow` 主源正文比导出包多 2 行（编辑禁用脚本铁律），**保留主源正文**。
