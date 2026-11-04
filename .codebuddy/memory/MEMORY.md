# 长期记忆：07_外贸业务

> 2026-09-21 二次精简（防注入截断）；逐日细节见 `.codebuddy/memory/YYYY-MM-DD.md`。

## 用户画像与协作要求
- 外贸小白 + 机械新手。主体：武汉艾特斯进出口贸易有限公司（ATS INTERNATIONAL TRADING），电动叉车整机 + 900+ SKU 配件出海，市场欧洲/中东/北非。主平台：**阿里国际站**（亚马逊/AliExpress 仅规范参考）。
- 协作铁律：①术语附一句人话定义，机械/流程先讲是什么、为什么重要；②复杂判断=结论+依据+下一步；③回复说人话少格式，写文件可结构化（humanize 只约束对外英文）；④填写值必溯源（`文件:行号` 或 图内位置），口头指示先逐字照录存档再引用；⑤时间只取系统时间（`Get-Date`），禁止 AI 推断；⑥一次性/存档文件名带 YYYYMMDD；⑦外贸=零度忠实，结论一律 `[建议]`，终裁权在用户。

## 目录与数据流
- 目录：00_Inbox(唯一入口) / 01_原始素材(只读) / 02_转写稿 / 03_distilled(唯一真源，编号01~22) / **04_审核记录**(命名 `[类型]_[对象]_[YYYYMMDD]_审核.md`；2026-11-03 分包为 `01_体检/02_审核/03_报告与方案/04_悍象PA/05_经营与发品`，根层 85→43 只留被跨域引用件，映射见 `04_审核记录/_分包_20261103_rename_map.csv`) / 05_归档(批次_YYYYMMDD_主题 + rename_map.csv) / 06_Prompt / 07_工作台 / 08_生图工作流 / 09_阿里后台AI知识库 / 10_对外交付 / 11_单据 / 98_外部规范存档 / tools / 名片 / .codebuddy。**索引统一 `00_索引.md`**（18 域全覆盖）；治理方案见 `04_审核记录/方案_工作区结构治理_20261103.md`；体检工具 `tools/workspace_inventory.py --audit`。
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

## 业务知识点
- 上架素材命名（09-19 确立）：`ats-<slug>-<描述>-<两位序号>.<原扩展名>`，全小写 ASCII+连字符。slug 表：pallet-shuttle-racking / heavy-duty-pallet-rack / heavy-duty-agv / cdd10r / cdd15n / cdd15rn-electric-stacker / bdd-electric-stacker / mobile-electric-hoist / hydraulic-scissor-stacker / 2ton-stationary-scissor-lift-table / 500kg-tilting-slab-table-cart / mecanum-wheel / forklift-drive-shaft / self-loading-truck / fork-hook-attachment(=SKU ATS-FFH1000 双叉套吊钩) / rubber-wheel。09-21 复核图片清晰化目录 466 文件 100% 规范（对照表在 `01_原始素材/产品发布素材/改名对照表_图片清晰化_20260919/`）。
- 产品归属纠偏（09-19 MD5）：universial propeller=**叉车传动轴**；麦克纳姆轮夹 Weixin 513–529=传动轴重复图；CDD10R/260918-180051=AGV 场景图；氢燃料夹=绿色 telehandler 展会图。全目录重复 65 组 137 文件约 112MB（未删）。
- 定价边界：14 号方法论系 AI 推算仅粗估不得定稿；顺序=先工厂实价再套系数公式；大件运杂费实付 ¥200–400；上架前必做竞品前 10 比价。BDD 口径：汇率 6.7、系数 1.2–1.3（按量递减）、单配置单链接×16 条。CBD15C 价格冲突未决（等厂家实价）。
- **国别定价军规（10-09 入库，用户既有规则）**：目标国挂牌=基准价×系数：美/加/澳/新 +16%、英/德/法/意 +11%、阿联酋/沙特/新加坡 +8%，其他=基准。凡发品/报价/规格书涉及多国，定价区块必须同时输出国别矩阵；挂牌前做当地竞品前 10 比价。首例 ATS-AF2000 v6.2（镀锌 $1,428→$1,657/$1,585/$1,542）。
- **定价默认动作（10-09 用户军规：凡发品/规格书/报价类交付，价格区不许留空等提醒）**：①无工厂实价→主动问价；有实价→立即按 Cooper 公式（汇率实时联网核验+1.5% 安全垫，系数 1.26–1.30/1.18–1.20/1.10–1.15）产出阶梯矩阵并落盘，实价入库后不得沿用反推值；②对外物料价格须过三道防火墙（锚点词/运费动态声明/FOB 引导）。首例：ATS-AF2000 v6.2（Sabrina 实价喷漆 ¥5,500 / 镀锌 ¥7,000，汇率 6.7367@2026-10-09）。
- **汇率口径（09-22 核查，记录 `04_审核记录/联网核查记录_20260922.md`）**：USD/CNY 实测 **6.7102**（open.er-api，UTC 00:02 更新；欧洲央行 6.6954；中间价 6.7487、在岸 6.6955）→ 与 BDD 口径 6.7 吻合。**免费公开接口均为日更，没有分钟级实时行情**；对外报价/PI 汇率以**中行现汇价**或公司核算口径为准，且须注明汇率基准日。工作台 `SEED.fxFallback` 已刷新为 09-22 值并标注"非实时"（旧值 7.12 偏差 −5.8%，TRY/INR/PHP 等偏差 −16%~−34%，用旧值报价会吞毛利）。
- **★ 汇率唯一权威源（10-16 用户定案，**取代上条仅"来源选择"部分**，上条的"日更、无分钟级行情""须注明基准日""安全垫"结论继续有效）**：汇率**以实时北京时间的中国货币网（`chinamoney.com.cn`，人民银行授权 CFETS 发布的人民币汇率中间价）为准**；**不再**以 open.er-api / frankfurter / jsDelivr / 搜索引擎摘要等第三方源作为报价依据。取数：`GET https://www.chinamoney.com.cn/r/cms/www/chinamoney/data/fx/ccpr.json`，或跑 `skills/fx-chinamoney/scripts/fetch_ccpr.py`（已验证）。中间价每日约 **09:15** 发布一次，周末/节假日取 `data.lastDate` 为数据日期；引用**必须同时写明数据日期与时刻**（例：`USD/CNY 6.7220 @ 2026-10-16 09:15 中国货币网`），禁止只写数字；成本核算仍留 **1%~1.5%** 安全垫；中间价 ≠ 银行结汇价，对外正式报价如公司另有核定汇率以公司口径为准但须注明基准日。首日实测 2026-10-16 USD/CNY 中间价 **6.7220**（技能 `skills/fx-chinamoney`）。
- **阿里国际站官方规则库（语雀）已全量落盘（09-22）**：源 `alibabaproduct.yuque.com/hf48q2/tomcfg`（公开库）→ `00_Inbox/yuque_国际站商品空间/`（99 篇 md + 1043 图，约 1.06GB，图片已本地化）；更新：`yuque-dl "<url>" -d "<dir>" --incremental`。2 篇需登录未抓（Excel发品使用教程、商品卖点上线）。
- 阿里硬门槛：主图 1:1（>640×640、≤1000×1000、≤5M、jpg/png）比例不合规即出局；详情图宽 ≥1200 只收 jpg/png。商品分组=自定义货架（三级、一级≤20、总数≤200）。卖点新规（09-16）：`Title: Content` 格式、大写开头、建议正好 5 条、≤2000 字符；**禁 `Φ` `%` `&` `/` `"` `•` 及手写序号**（`%`→Percent、`&`→and、`/`→to/or）；5 维度=核心亮点/重要功能/材质规格尺寸/场景体验/配件支持。多证书：最大风险「品证不符」，绑 1 张激活质量分；ISO9001 属体系证书发品处无法勾。定招「支持英国」由运费模板覆盖国家决定，全球统一美金价一律不勾。参数表对外遵 VDI 2198（`Φ` 可用），**阿里后台字段禁 `Φ`**。
- **多语言标题三条约定（09-22 与外站 AI 锁定，存档 `06_Prompt/标题多语言设置笔记_20260922.md`）**：①多语言标题按阿里后台弹窗从上到下顺序**线性输出**（方便从上往下复制粘贴；弹窗真实顺序 `[待核]`——外站 AI 两份清单不一致：18 语种版英语打头 vs 17 语种版德语打头无英语，疑英语=主语言单独填，序号"19"系渲染错乱）；②标题一律**不加 "ATS"**；③字符**≤128**。下次发品须截后台弹窗图核实顺序。
- 主题 18291824=叉车双叉套吊钩 Forklift Fork Hook Attachment：$65/$55、MOQ≤1、交期≤8 天、到货保障英国、包装 50×25×25cm/14kg、HS 84312000、SKU `ATS-FFH1000`。
- CE/贴牌（09-17 联网核查，`04_审核记录/联网核查记录_20260917.md`）：贴牌方在欧盟=法律制造商，须自行合格评定、签 DoC、贴 CE、对整机负责，技术文件与 DoC 留 ≥10 年；机械指令 2006/42/EC 附录 I §1.7.3 铭牌法定最低 6 项，**禁对 CE 标 pre/post-date**；2006/42/EC 至 2027-01-20 由 Regulation (EU) 2023/1230 取代。严禁自行加贴 CE 或改原铭牌/年份；后台型号必须与实物铭牌一致（型号字段疑非必填 `[待核]`，无法保证兑付前宁可不填）。属公司合规架构，上升 Max 决策。
- 对外身份口径（待 Max 确认）：不自称「采购负责人」；建议「ATS 跨境电商部 Cooper，负责欧洲市场供应链选品与产品参数对接」；不承诺公司不认的价格/账期、不虚构资质、不签无权签的文件。
- 对外 WhatsApp `wa.me/8615927204010`=Max 手机（`ats_master.json` 谭舒俊）；设个人业务号前先确认公司规定。
- 意大利大客户 Faizanè/Martino 案（09-21 活跃；审核见 `04_审核记录/对外邮件_Faizane_Martino_20260921_审核.md`）：500 kg/1.3 m 堆高车，报价 USD 269 FOB Shanghai（07-10 出、08-09 过期、买家已读未回 70+ 天）。**破冰稿（外站 AI）判定不可发送**：零工厂/零 CE 文件/零授权；其 VDI 参数表与 DoC「框架」严禁作附件；"与 Mirco 商定顺延至 10-31"不实。已核资产：官网 atstrading.cn ✓；飞书通讯录「销售部」四位商务经理（黄成楠 Federico / Mirco Candiani / 倪毓棠 Tommy / Stefano Santachiara，`federico.h@` `mirco.c@` `tommy.n@` `stefano.s@atstrading.cn`）✓；Mirco 公开身份＝Argo Tractors Head of Product Management。对外引用/抄送须本人同意 + Max 授权。
- 标准时效（09-21 核查）：**EN 1757-1:2001 已废止**（被 EN ISO 3691-5 取代；EN 1757:2022 仅平台车）；对外标准引用一律以工厂 DoC 为准；意大利语说明书系 2006/42/CE 法定要求。
- 判「编造」前先要证据（09-21 教训）：外站 AI 材料断真伪时，「工作区检索无出处」≠ 不存在（截图类证据常未入库）；先向用户索取原始截图再下结论。
- 产品档案（09-21 建，同日二次复核改判）：`01_原始素材/产品发布素材/2026年9月21日市场热卖/产品档案_基准图GroundTruth_20260921.md`＝Roll Container with Liner（主称谓唯一值；洗涤场景叫 Laundry/Linen Roll Trolley；拣货车剔除）基准图特征档案 + 6 条红线 + 5 维排查。改判：图内"前高后低/上宽下窄"＝**拍摄透视畸变**（keystone+近大远小，高机位俯拍），实物标准直角长方体 `[厂家正侧图/图纸待确认]`；颜色属性唯一值 Beige（RAL 色号待厂家）；尺寸图必须画直角长方体；网传 850×735×1700mm 系欧洲标准规格参考值，不得当本品尺寸填写。盲区（长方体确认/布套固定方式/后轮/材质/尺寸承重/型号铭牌）未核实禁写。同日存档同目录《平台反馈_防尘围帘架商品纠错_20260921.md》（对竞品误标"防尘围帘/隔断"的平台纠错反馈，正文 274 字复核 ✔，备注含内部 [建议] 不随文提交）。
- 产品档案（09-22 建）：`01_原始素材/产品发布素材/2026年9月22日/产品档案_基准图GroundTruth_托盘货架_20260922.md`（+同目录基准图 PNG 已落盘）＝**Selective Pallet Racking 横梁式托盘货架**：2 跨×3 层、3 立柱框连体（1主+1副）、蓝柱橙梁、8 木托盘点数一致；**疑 3D 渲染图非实拍**（实物细节不可确证）；图中木托盘判展示道具非供货范围 `[推断]`；孔型/承重/尺寸全盲区禁写；归属疑似 slug `heavy-duty-pallet-rack` 待确认。体例＝外站 AI 归档逐字照录 + CodeBuddy 独立复核判定表双轨。

## 数据落盘（硬性要求）
- 全部数据尽量落 D 盘：OneDrive Personal=`D:\MyData\OneDrive`；工作区=`D:\MyData\projects\...`；OneDrive Business1=`D:\MyData\OneDriveBusiness1`；坚果云登录时同步目录指 D 盘。

## 2026-11-02 新增业务知识点（外部 AI 会话总结落盘 · 来源 `00_Inbox/20261102_Fabian_多线推进_扶手带报价与OTIS板询盘_会话总结_照录与复核.md`，置信度见括号）
- **扶手带报价线（🔴 价源未锁，低置信度）**：现代 Hyundai 26.30m 哑光黑扶手带 ×2 + Semperit 热硫化工具箱；原文单价 `$888.25/条` EXW（无出厂依据、未发出）÷26.30m ≈ **$33.77/米（≈¥226/米 @6.69）**，与在档 `03` 号档案 Miya SJEC 橡胶扶手带 **¥66/米**（外宽75/总高27/内宽58/开口38）**差约 3.4 倍，属不同款，禁止混算反推**；截面 8 项（外宽80/内宽62-73/开口39/总高28.5/唇边10.6）无图纸存档；Semperit 全库零命中。
- **50 KG 海关红线与两票拆分（高置信度）**：哥伦比亚买家反复强调单票计费重严禁 >50 KG（客户档案 L16），**严禁加木架**（L79）；本次买方指令＝拆两票、FedEx + DHL 同时发货。
- **OTIS 驱动板新询盘（中置信度，全部待对件）**：件号 `GCA26800PS8`、序列号 `107631390029`、`Kw15`、PCB `(C) 2013`、固件 `U34 AP131400CBC`/`U41 AAA31485AAC`/`U31 AAA31471AAC`/`U15 KAA616A4B`、版本 `G4`；3 张实拍图**未入工作区**，水印含哥伦比亚工程师 `Gustavo Esquivel Sánchez`（转厂询价前必裁）；底牌未锁不报价不承诺交期。
- **外发资产脱敏三级门禁（高置信度，用户硬约束）**：A 国际大牌保留 Logo 但**物理切除封底联系方式/网站**；B 同行与代工厂水印 100% 抹除；C 中立件冠名 `ATS`；转国内厂家前裁买家实拍图的姓名/设备/时间水印防坐地起价与跳单。载体＝技能 `asset-desensitization-preflight`（与 `supplier-anonymity-guard` 分工：那个管上游身份隔离，本条管外发件自身水印与等级）。
- **三级寻源顺序（高置信度）**：① 产业带原厂/授权总代（上海 Semperit 李良、苏州新达 Miya）→ ② 产地本地源头厂（武汉金圣电气）→ ③ 贸易商（四川容百川 郭帅，仅套原厂件号不得成交）。
- **Fabián 语感铁律与三步翻译（高置信度）**：全小写、零标点（禁 `:` `()` `/` `¿¡` 及句号）、2–5 条短气泡、单条 ≤20 词、熟词 hermano/listo/claro/de una/afan/muchachos；用户要求转述时走「中文→英文→西语」三步；意大利客户一律用意大利语（Patrick 已验证）。
- **CO01 账目链（高置信度）**：首单实收 **USD 813.50**（PI `PI-ATS-20261013-CO01`；4PX `4PX3003293406822CN` + FedEx `879157594027`；差额 76.00 已并入第二单）；第二单 `PI-ATS-20261026-CO01-R2` **USD 1,807.07 定稿但对外尚未发送**；图纸包 `10_对外交付/ATS-EC500_FSZ6_Wiring_Diagram_20261029/07_打包/ATS-EC500_FSZ6_Wiring_Delivery_20261030.zip` 实测 14 MB 已发在途；防呆口径＝**带防尘盖 ec500（别墅梯）/ 无盖 fsz**。
- **断链登记（实测）**：`.codebuddy/skills/ats-b2b-memory/` 与 `.codebuddy/skills/ats-alibaba-kb/` 原为空目录——前者已于 2026-11-02 补建路由技能；后者正文原指「正本在 `implementation/`」，而工作区根**无该目录**（只有 `.codebuddy/implementation.md`）。**2026-11-03 空目录清理中 `ats-alibaba-kb/` 已删除**（0 文件空壳），如需该技能须先确认语料位置再重建。
