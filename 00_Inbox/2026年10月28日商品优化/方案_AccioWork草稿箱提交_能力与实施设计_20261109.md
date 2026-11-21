# 方案 · AccioWork 直连店铺后台草稿箱 · 能力核实与实施设计（2026-11-09）

> **核实方式**：联网检索（Accio 官方帮助中心 / 阿里开放平台 API 文档 / 官方授权渠道文档）+ 本地流水实证（`.publish_summary.json`、`.run_publish_ledger.json`、`.accio/config/machine-config.json`）。所有接口名、状态字段、链接格式均有出处，不臆造。
> **范围**：仅设计「提交到**草稿箱**」，**不含发布上架**。
> **红线（本地硬约束，优先于本方案）**：`.accio/config/machine-config.json` → `redLines: 第三方控制台零代操作`；`.accio/agents/listing-ops-operator.md:21` → 「不对外发送、**不发布商品**；对外动作由用户确认后执行」；各目录 `README_任务卡.md` → 「**只落草稿不触发提交**」；`清单_待处理问题_20261109.md` P1-14 → 「后台草稿态维持」。
> **结论**：本方案是**待授权设计稿**。未经你一句明确授权，不执行任何后台调用。

---

## 〇、信息补全情况（先回答你的第一个问题）

### 0.1 图位与文档（实测 `audit_slot_gaps.py` / `audit_publish_readiness.py`）

| 目录 | 主图 | M 缺 | 详情 D1–D5 | 方案文档 | 已有草稿流水 |
| :--- | :-: | :--- | :-: | :-: | :--- |
| 01 控制板 FSZ/EC500 | 2 | M2–M6 | ✅ 齐 | 6 | ✅ `material/draft` |
| 02 滑板车胎 | 3 | M4–M6 | ✅ 齐 | 5 | ❌ 无 |
| 03 PU承载轮 | 6 | M6 | ✅ 齐（含 D6/D7） | 14 | ❌ 无 |
| 04 剪叉升降台 | 2 | M3–M6 | ✅ 齐 | 3 | ❌ 无 |
| 05 叉车轮辋 | 2 | M3–M6 | ✅ 齐 | 11 | ❌ 无 |
| 06 PU穿梭车轮 | 9 | ✅ 齐 | ✅ 齐 | 3 | ✅ `url-direct/draft` task `257914359` |
| 07 6204RS 轴承 | 3 | M4–M6 | ✅ 齐 | 10 | ❌ 无 |
| 08 金刚石切割导轮 | 2 | M3–M6 | ✅ 齐 | 2 | ✅ `url-direct/draft` task `258605045` |
| 09 导轮（品A/品B） | 4 | M3–M6 | ✅ 齐 | 2+拆分件 | ✅ `url-direct/draft` task `258552363` |
| 10 洗涤龙 PU 轮 | 1 | M2–M6 | ✅ 齐 | 2 | ✅ `url-direct/draft` task `257112153` |

**关键事实：10 个品里 5 个已经在 2026-11-04 提交过草稿**（01 走 material、06/08/09/10 走 url-direct，全部 `publishType=draft`、`settled=true`）。所以「直接提交草稿箱」不是新建能力，**是已跑通的既有链路**；本方案的重点是补齐剩余 5 个 + 给已入库草稿做状态核验与增量更新。

### 0.2 字段级补全（发布草稿真正卡在这层，不是图片）

| 字段 | 状态 | 影响 |
| :--- | :--- | :--- |
| 商品标题 | ✅ 10 个目录均有 ≤128 字符实测方案 | 可直接填 |
| **类目 `catId`** | ⛔ **全批次为空**（`202611061106/00_商品优化清单:19` 明确「catId 全部为空」） | **P0**：无 catId 无法调 `icbu.category.attribute.get` 取属性规则 |
| **商品详细描述** | ⛔ 未序列化进保存页，全部【待用户提供】 | 草稿可留空，但质量分低 |
| **关键词 / 标签** | ⛔ 未提取（6204RS 实测 0/384） | 草稿可留空 |
| **价格 / SKU / 库存** | ⛔ 未提取；`底牌未锁绝不报价` | **不得代填**；草稿态可留空 |
| MOQ | 部分有（03/07 有，01/02/05 缺） | 影响草稿完整度 |
| 属性 | 部分有，多处错配（6204RS `Ball Transfer Unit`、06 `1.3` 无量纲） | 需先修正 |
| 主图 ≥4 张 | 仅 03/06/09 达标 | 平台硬门槛，其余会被判质量分不足 |
| 详情图 | ✅ 全批 D1–D5 齐 | 可上传 |
| **图片银行 URL** | ⛔ 无（本地图未上传） | `icbu.photobank.upload` 必经步骤 |

> **一句话**：图片层基本补齐了，**字段层还差 `catId` 与价格/SKU**，且这两项按红线不能由 AI 代填。所以草稿可建、可存，但**不能补全成可发布状态**。

---

## 一、联网核实结果：AccioWork 与 MCP 的能力边界

### 1.1 已证实（A 级，官方/电商官方来源）

| 项 | 事实 | 出处 |
| :--- | :--- | :--- |
| 产品定位 | AccioWork 是可执行、能调工具、能跑流程的 AI 智能体，内置技能模块对接国际站/1688/浏览器/表格 | 阿里国际站中文官网 `supplier.alibaba.com/us/news/PX002DLHK.htm` |
| **草稿发布能力** | 安装「生意助手」Agent 并关联店铺授权后，可通过 API 获取经营数据、生成标题/详情，**存入发布草稿等待商家审核**；官方明确「最后仍由商家确认关键操作」 | 同上 / 渠道实操文档 |
| MCP 架构 | 设置 → 系统 → 启用「自定义 MCP 服务器」→ 插件 → MCP → 添加自定义 MCP Server；内置 `alibaba` 工具包（190 工具）等 61 个工具包、1594 工具 | 优麦云 `Accio-配置教程`；大数跨境《Accio 能力与边界》 |
| **官方草稿 API** | `alibaba.icbu.product.add.draft`（ICBU 商品发布草稿接口，免费、**需要授权**，支持 sourcing/一口价、英文及多语言原发）；参数含 `attributes`（≤100）、`attribute_id/name`、`value_id/name`、`sku_custom_value_name`、`sku_custom_image_url`、SKU 属性图、`category_id/cat_id`、`product_description`、语种 `en_US` | `developer.alibaba.com/docs/api.htm?apiId=46164` |
| 配套 API | `icbu.category.get`（类目）→ `icbu.category.attribute.get`（属性规则）→ `icbu.product.schema.get`（发布规则）→ `icbu.product.schema.render.draft`（渲染草稿数据）→ `icbu.photobank.upload`（图片银行）→ `icbu.product.schema.add.draft`（草稿转正式） | `developer.alibaba.com` 国际站商品 API 目录 |
| **积分机制** | Free 每 24h **20 积分**（从首次使用计时、不结转）；新户一次性 500（7 天）；消耗取决于①模型②任务复杂度/上下文长度③工具调用数④并行任务数 | `zh.accio.com/wow/doc-help-credits.html`（官方帮助中心）；企丞《Accio Work 积分怎么算》更新日期 2026-09-23 |
| **模型与倍率** | 官方模型含 Auto / Gemini 3 Flash / Claude Sonnet 4.6 / Claude Opus 4.6 / Gemini 3.1 Pro；**`Qwen 3.8 Flash` 为轻量档 0.04×**（对照 Sonnet 4.6=1×、Opus 4.6=5×）；渠道表另列 Qwen 3 Max=1×、Qwen 3.6 Plus=1.5× | Accio 帮助中心 + 第三方模型倍率评测 + 社区省钱指南 |
| `qwen3.8flash` 名称 | 真实存在，正式名 **`Qwen3.8-Flash`** / 模型 ID `qwen3.8-flash`，阿里云百炼多模态 MoE、百万级上下文，现价输入 ¥0.80、输出 ¥2.70 每百万 token | `aliyun.com/notice/detail?notice-id=118600`、百炼控制台 |

### 1.2 未证实 / 需在客户端确认（不臆造，写进交接指令让用户核）

| 项 | 状态 |
| :--- | :--- |
| AccioWork 当前客户端**模型下拉是否含 `Qwen3.8-Flash`** | 联网只查到「Qwen 3.8 Flash 0.04×」的倍率描述，**未取得官方模型列表原文截图** → 交接指令要求执行前在模型下拉确认；若无则选 `Auto`（官方标注最省）或最便宜 Qwen 档 |
| 「国际站生意助手」MCP **全量接口清单** | 有社区方法：向生意助手发「整理国际站 MCP API 完整细节版本，生成 HTML 并注明具体路径」可导出；**但本轮未执行**（会耗积分、且属第三方控制台操作） |
| `icbu.product.add.draft` 是否可由 AccioWork 插件**直接调用** | 本地流水证明 AccioWork 有自己的 `url-direct` / `material` 发品链路，**不等于**直接调 TOP 接口；两条路径的映射未取得官方文档 → 方案按「用已跑通的插件链路」设计，不假设裸 API 可直连 |
| 10 积分的**精确扣减** | 官方只给影响因素，无「每步扣几分」的公开表 → 按「单轮 ≤N 次工具调用」控量，不承诺精确数值 |

---

## 二、方案设计：提交到草稿箱（不发布）

### 2.1 路线选型

**选 AccioWork 插件链路（已跑通），不选裸 TOP API 直连。**
理由：① 本地 5 份 `.run_publish_ledger.json` 证明插件链路已成功产出 `publishType=draft`；② 裸 API 需独立 OAuth 授权与签名，且「第三方控制台零代操作」红线更敏感；③ 插件链路自带图片银行上传、schema 渲染、状态回执。

| 模式 | 适用 | 本地先例 |
| :--- | :--- | :--- |
| `url-direct` | 已有供方/平台商品链接，走「链接→生成草稿」 | 06/08/09/10，taskId 257914359 / 258605045 / 258552363 / 257112153 |
| `material` | 本地素材（图片+文本）→ 上传图片银行 → 生成草稿 | 01 FSZ，`uniqueRequestId=e9a7f69b…` |

**本批 5 个未入库目录（02/03/04/05/07）建议走 `material`**：素材都在本地 `03_产出/图位/`，无需供方链接。

### 2.2 输入字段清单（`material` 模式）

| 字段 | 来源 | 必填 | 本批状态 |
| :--- | :--- | :-: | :--- |
| `productTitle` | 各目录 `方案_*.md` 的 A 首选标题 | ✅ | ✅ 10 个都有，≤128 实测 |
| `catId` / `category_id` | 后台类目 | ✅ | ⛔ **全空 → 阻塞**，须 Cooper 选类目（不代填） |
| `language` | 固定 `en_US` | ✅ | ✅ |
| `attributes[]` | 方案属性表 | ⚠ 视类目 | 部分有、多处错配，须先修 |
| `mainImages[]` | `03_产出/图位/*主图*` → 图片银行 URL | ✅（≥4 张） | 仅 03/06/09 达标；其余先上传现有张数存草稿 |
| `detailImages[]` | `03_产出/图位/*详情D*` | ⚠ | ✅ 全批 D1–D5 齐 |
| `productDescription` | 未序列化 | ❌ 草稿可空 | ⛔【待用户提供】，**不代编** |
| `keywords[]` | 方案关键词段 | ❌ 草稿可空 | 部分有 |
| `minOrderQuantity` | 方案/快照 | ⚠ | 部分缺 |
| `price` / `sku[]` / `stock` | 未锁底牌 | ❌ 草稿可空 | ⛔ **一律不填**（`底牌未锁绝不报价`） |
| `publishType` | 固定 `draft` | ✅ | ✅ 任务卡已写死 |
| `uniqueRequestId` | 每次提交生成 UUID/哈希 | ✅ 幂等键 | 本地 material 先例有 |
| `decorationPlan` | `standard` | ⚠ | 本地先例有 |

### 2.3 接口 / 工具调用方式（按本地流水复原的 stages）

```
material 链路：
  material-fetch            → 落地素材文件
  material-extract          → 抽图片/文本/PDF，生成 fingerprint
  upload-images             → 调 icbu.photobank.upload 拿图片银行 URL
  material-collect --submit → 提交，带 uniqueRequestId
  fetch-material-result     → 轮询（本地实测耗时 126 s），返回 itemCount
  publish-from-json --prepare-items
  render-product-excel      → 产物 xlsx

url-direct 链路：
  url-validate                     → 链接合法性
  precheck-url-product-generate    → 预检
  start-url-product-generate       → 返回 taskId
  list-task-list                   → 轮询至「子任务均结束」（本地实测 50 s）
```

**调用方式的现实约束**：以上是**结果流水记录**，脚本/插件本体在 AccioWork 云端（`.publish_summary.json` 的 `next_step` 明确引用 `reference/url-direct-publish.md` 与 `SKILL.md`，这些文件不在本工作区）。所以**本地不写调用代码**，方案以「交接指令」形式交给 AccioWork 执行 —— 这也正是你最后一句要求的形态。

### 2.4 草稿状态确认机制（只认流水字段，不靠猜）

| 判据 | 规则（来自 `.publish_summary.json` 的 `next_step` 原文） |
| :--- | :--- |
| **唯一真源** | 逐 item **只认 `publish_results[].publishType`**，禁止从其它字段推断 |
| `draft` | 逐个透出 `https://post.alibaba.com/product/publish.htm?itemId=<productId>&pubAction=draft`；有标题时把链接挂在标题上，**多个品逐条都要挂、不得丢超链接** |
| `product`（正式） | 统一透出 `https://hz-productposting.alibaba.com/product/manage_products.htm#/product/all`；**禁止给正式品拼 `pubAction=draft`** |
| `unknown` | 只说「已建品、发布类型需后台核查」，**不得声称上架或拼草稿链接** |
| `publishType=draft` 且 `first_time_publish_error` 非空 | 表示首次正式发布被拦、云端**回退存草稿**；须原样引用 `errorCode｜errorMsg` 说明原因，**不翻译不改写** |
| `publishType=draft` 且 `quality_score.deductReasons` 非空 | 须勾选 `image_num` 原因，提示主图不足导致质量分低、可补图后重试（仅草稿内编辑，**不发布**） |
| 失败 item | 展示 `publish_results[].error` 原文；**这些品云端已定夺，禁止本地重发** |
| `url_invalid[]` 非空 | 如实告知被剔除链接与原因 |
| `url-direct` 链路 | **无 Product.xlsx 产物**，禁止输出文件清单或提示保存 Excel |

### 2.5 失败重试与异常处理

| 场景 | 处置 | 红线 |
| :--- | :--- | :--- |
| **重复提交** | 先读 `.run_publish_ledger.json`；`settled=true` 的**一律跳过**，不重发 | 摘要原文：「发品非幂等，**禁止为抽汇总重跑脚本**」 |
| 幂等 | 每次提交带唯一 `uniqueRequestId`；同一素材 fingerprint 不重复提交 | material 先例有 fingerprint |
| 失败 item | **不重试**（云端已定夺），只登记 `error` 原文，转人工 | 摘要原文：「**失败 item …【禁止】本地重发**」 |
| 轮询超时 | `fetch-material-result` / `list-task-list` 设最长等待（本地实测 126 s / 50 s）；超时记「状态未知」，下次只查询不重提 | 避免非幂等 |
| 图片上传失败 | 单张重试 ≤2 次；仍失败则跳过该图、草稿照存并登记缺失图位 | 不因单图阻塞整批 |
| `catId` 空 | **不代选类目**，标记 `blocked: catId`，该品不进入提交队列 | 红线 + `evidence-first-no-guess` |
| 价格/SKU 空 | 留空存草稿，不代填 | `底牌未锁绝不报价` |
| 首次发布被拦回退草稿 | 原样引用 `errorCode｜errorMsg`，不改写成「成功」 | 摘要原文 |
| 质量分低（image_num） | 补图后在**草稿内**编辑，不触发提交 | 任务卡「只落草稿」 |
| 积分不足 / 模型报错 | 换更轻模型（Auto / Qwen 轻量档）再试；**剩余配额却提示受限时官方建议就是换模型** | 官方帮助中心 |
| 网络/授权失效 | 停止整批、不重试，登记「需重新关联店铺授权」 | 避免半状态 |

---

## 三、可执行的实施步骤（授权后才跑）

| 步 | 动作 | 谁做 | 产出 |
| :-: | :--- | :--- | :--- |
| 0 | **你给一句明确授权**：「允许 AccioWork 把下列品提交到草稿箱（不发布）」 | 你 | 授权记录 |
| 1 | 在 AccioWork 确认：模型下拉含 `Qwen 3.8 Flash`（0.04×）；不含则选 `Auto`/最省 Qwen 档 | 你 / AccioWork | 模型选定 |
| 2 | 确认「国际站生意助手」已装 + 店铺已授权（一次性点授权，之后全自动） | 你 | 授权态 |
| 3 | 执行**状态核验**：读 5 份 `.run_publish_ledger.json`，逐个访问 `pubAction=draft` 链接确认草稿仍在 | AccioWork | 状态表 |
| 4 | Cooper 补 `catId`（10 个品）；不给则该品跳过 | Cooper | catId 映射表 |
| 5 | 修属性错配（6204RS `Ball Transfer Unit`、06 `1.3` 量纲、04 `3 m` vs 1040 mm） | 本地 / AccioWork | 修正后的字段包 |
| 6 | 对 5 个未入库目录走 `material`：上传主图/详情图 → 提交 `publishType=draft` | AccioWork | 新草稿 productId |
| 7 | 按 §2.4 逐 item 校验 `publish_results[].publishType`，回写 `.run_publish_ledger.json` | AccioWork | 回执 |
| 8 | 汇总：每个品挂草稿链接、失败原文、跳过原因；**不点发布** | AccioWork | 汇总报告 |

**预期结果**：
- 5 个已有草稿：状态核验完成，链接可用；
- 5 个未入库品：**能建的建草稿**（受 catId 与授权限制，预计部分 `blocked`），每个拿到 `productId` + `pubAction=draft` 链接；
- 全批次维持 `publishType=draft`，**零发布上架**；
- 失败/跳过项逐条留原文与原因，无本地重发；
- 积分：单轮、串行、短上下文，目标 ≤10（见交接指令 §资源预算）。

---

## 四、风险与不做的事（明确边界）

1. **不点发布**：任务卡「只落草稿不触发提交」+ 角色卡「不发布商品」+ `machine-config` 「第三方控制台零代操作」。
2. **不代填 catId / 价格 / SKU / 质保 / 交期**：无依据不写死、底牌未锁绝不报价。
3. **不重复提交**：已有 `settled=true` 的 5 个品跳过；失败 item 不本地重发。
4. **不绕授权**：不写脚本直连 TOP API、不模拟登录、不抓后台 cookie。
5. **不声称上架**：`publishType` 只认回执字段。
6. **10 号浮雕胶**：即使建草稿，实物核实前仍维持「不得提交」（P0-1）。

---

## 五、可信度与来源清单

| 级别 | 内容 |
| :--- | :--- |
| A（官方/本地实证） | `alibaba.icbu.product.add.draft` 及配套 API（阿里开放平台）、Accio 积分规则与模型倍率（Accio 帮助中心）、本地 5 份发布流水与 `next_step` 原文、`machine-config.json` 红线、`qwen3.8-flash` 模型与价格（阿里云公告/百炼） |
| B（官方授权渠道/社区） | AccioWork 草稿发布与生意助手授权流程、MCP 工具包数量、模型倍率 0.04× |
| C（未证实，需客户端确认） | 当前模型下拉是否含 Qwen3.8-Flash、生意助手 MCP 全量接口清单、插件链路与 TOP 接口的映射、每步积分精确扣减 |

> 联网检索时间：2026-11-09 晚。平台政策/费率/模型列表随时可能变化，执行前以客户端当前页面为准（`web-verify` 纪律）。

## 变更摘要

| 版本 | 日期 | 变更 |
| :--- | :--- | :--- |
| v1.0 | 2026-11-09 | 首次系统核实 AccioWork / MCP / 草稿 API 能力与积分口径；盘点信息补全（10 目录、5 个已有草稿、catId 全空）；设计字段清单、调用 stages、状态确认、失败重试与异常处理、8 步实施与预期结果；明确 6 条红线边界。本文件为**待授权设计稿**，未执行任何后台调用。 |
