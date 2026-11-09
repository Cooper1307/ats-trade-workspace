# 阿里国际站后台 AI 知识库构建实施方案 (Implementation Plan)

- **文档版本**：v1.2 (后台物理对齐修订版 · 英文名与 Emoji 禁令已并入)
- **修订时间**：2026-10-15 (北京时间 UTC+8)
- **拟定时间**：2026-10-14 15:46 (北京时间 UTC+8)
- **业务账号**：阿里国际站 `ats202505` (平台认证 EU top-seller)
- **执行责任**：Cooper (业务操盘) ⟷ Max (风控与商务终审)
- **双向链路**：Google AI Studio ⟷(人工干预 1)⟷ 本地 IDE ⟷(人工干预 2)⟷ 阿里国际站后台 ⟶(人工干预 3)⟶ 买家端接待
- **交付倒计时**：2026-10-14 晚间完成 Max 对齐 ⟹ 2026-10-15 09:30 前完成后台录入与调测上线

---

## 一、 项目背景与核心诉求穿透

根据 2026-10-14 线下便签任务指示，当前阿里国际站后台自带的“智能接待机器人”与“AI 生成回复”存在三大业务硬伤：

1. **公关腔过重、缺乏工业成交感**：充斥 AI 生成的高频空话（如 `Certainly! I'd be more than happy to help you delve into this pivotal equipment...`），导致海外专业采购商流失；
2. **贸易商定性与工厂表述极易触碰红线**：要么干瘪回复“We are just a trading company”引发买家压价与弃单，要么越界宣传“自营装配工厂”面临验厂穿帮与侵权索赔；
3. **重货运费倒挂与履约脱节**：系统无法自动识别重工大件的拼柜特性，遇到运费远超货值的买家无法主动提出“国内集运免运费送仓”的破局解法。

**核心交付指标**：构建一套包含 5 大核心知识切片、融合风控防火墙、支持快速调用与机器人自动意图匹配的生产级知识库（Markdown / JSON 双格式），并在 2026-10-15 早间完成后台上线。

---

## 二、 完整协同架构：Google AI Studio ⟷ 本地 IDE ⟷ 阿里国际站

```text
┌──────────────────────────────────────────────────────────┐
│              1. Google AI Studio (云端大模型)              │
│  - 承载大批量、多语种（英/意/西/德/法）语料扩充与改写        │
│  - 执行 GitHub Humanize 去 AI 味语域调频                  │
└──────────────────────────┬───────────────────────────────┘
                           │ ▲
                 Prompt 交互│ │ 人工干预 1 (Cooper 语义审校)
                           ▼ │
┌──────────────────────────────────────────────────────────┐
│               2. 本地工程 IDE (VS Code / Trae)           │
│  - 存放单正本：09_阿里后台AI知识库/04_内部治理/plan.md               │
│  - 运行 Python 防呆脚本（敏感词扫描、字符数实测、格式校验）    │
│  - Git 仓库版本留痕 (repo-sync 规范)                      │
└──────────────────────────┬───────────────────────────────┘
                           │ ▲
                 汇报与定审 │ │ 人工干预 2 (Max 商务/风控拍板)
                           ▼ │
┌──────────────────────────────────────────────────────────┐
│            3. 阿里国际站后台 (账号: ats202505)              │
│  - 商家知识库 (Merchant Knowledge Base)                   │
│  - 自动接待机器人 (AI Receptionist) 问答对与场景卡配置      │
│  - 询盘/RFQ AI 辅助推荐配置                              │
└──────────────────────────┬───────────────────────────────┘
                           │
                           ▼ 人工干预 3 (Live 联调与测试)
               [海外买家即时会话与意图穿透]
```

### 1. Google AI Studio ⟷ IDE 交互机制

- **输入端**：在 Google AI Studio 中加载业务核心上下文与 `platform-specs`，批量生成 5 大切片的问答对语料；
- **输出端**：AI Studio 产出的 Markdown 结构化文本拉回本地 IDE 存放于 `09_阿里后台AI知识库/` 目录；
- **人工干预 1**：Cooper 在本地 IDE 审校，清除所有 AI 口癖（`delve`, `testament`, `crucial`, `vibrant`）及未获书面授权的绝对化数字。

### 2. IDE ⟷ Max 评审机制

- **载体**：以本地生成的标准化表格或 Markdown 文档呈现；
- **人工干预 2**：由 Max 针对“贸易商合作表述、送仓免运费门槛、质保关闭与备件赠送口径”四个定调截点进行人工拍板与批注。

### 3. IDE ⟶ 阿里国际站后台机制

- **录入操作**：通过阿里卖家后台【客户业务 - 智能接待 - 知识库管理】逐条粘贴结构化问答或上传标准化表格；
- **人工干预 3**：Cooper 切换国际站买家端视角，使用欧洲/北美测试账号模拟 5 种典型工况进线测试，检验意图命中率与单气泡回复表现。

---

## 三、 知识库架构与落地语料资产（五大切片全量定义）

### 切片 1：主体资质与实力底牌库 (Company Profile & Credibility)

- **主体唯一规范**：`ATS INTERNATIONAL TRADING`（中文：武汉艾特斯进出口贸易有限公司），严禁后缀混入 `Co., Ltd.`；品牌 `ATS`，省份 `Hubei`。
- **对外角色定位**：高确定性重工与仓储设备出海服务商、工程交付与合规品控操盘方。工厂端严格采用 **`contracted manufacturing partner`**（合作主机制造基地），严禁出现“自有工厂”、“自营产线”。
- **背书权重**：平台认证 **EU top-seller**、多年深耕欧洲工业市场、完备的出口商检与商会认证单证链。

#### 【落地语料示例 1-1】主体介绍（买家问及公司性质）

> **Q**: Where are you based, and what does ATS INTERNATIONAL TRADING do?  
> **A**: ATS INTERNATIONAL TRADING is based in Hubei, China. As a verified EU top-seller on Alibaba, we specialize in warehouse material handling equipment, electric stackers, and industrial accessories. We work directly with contracted manufacturing partners to provide CE-compliant engineering, strict pre-shipment inspection, export packing reinforcement, and seamless ocean freight dispatch for overseas distributors and plant operators.

---

### 切片 2：产品矩阵与工况选型知识库 (Product Lines & Engineering)

- **核心设备大类**：
  1. 仓储堆高车、全电动/半电动搬运叉车；
  2. 剪叉式升降平台、固定导轨式货梯；
  3. 环链电动葫芦及起重配件；
  4. 仓储物流载具（塑料托盘、单面九脚网格托盘、重载周转箱、仓储货架）；
  5. 核心备件与动力单元（液压齿轮泵、花键轴、脚轮、动力蓄电池）。
- **技术标准**：工业车辆参数全面采用 **VDI 2198** 国际标准物理符号（Q 额定载荷、h₁ 门架缩回高度、h₃ 起升高度、Ast 工作通道宽度、Wa 转弯半径、c 载荷中心距）。
- **真值约束（P0）**：承重、载荷、电池循环寿命类数据，无第三方型式试验报告依据的一律定性表述（如“Engineered for evenly distributed floor loads”），严禁直接写死未证极限数据。

#### 【落地语料示例 2-1】工况选型问答（堆高车/托盘搬运）

> **Q**: How do I choose between an electric stacker and a reach truck for my warehouse?  
> **A**: It depends on your rack height and aisle width (Ast). For standard pallet racking up to 3.5m with aisles over 2.2m, a walkie electric stacker is the most cost-effective solution. If you operate narrow aisles or require lifting beyond 4.5m with higher residual capacity (Q), a reach truck with moving mast is recommended. Send us your floor layout and pallet size, and our sales team will map the exact turning radius for you.

---

### 切片 3：商业条件与履约规则库 (Commercial Terms & Logistics)

- **基础定价公式**：

  ```
  FOB USD 价格 = 含税出厂价 (RMB) ÷ 实时美元汇率 × 加价系数
  ```

  - 加价系数规范：散单/样品（1~2 件）`1.26 ~ 1.30`；小批量（3~9 件）`1.18 ~ 1.20`；整柜/大宗（≥10 件）`1.10 ~ 1.15`。
  - 数字形态铁律：尾数强制锁定 2, 5, 6, 8，美分形态必须落在精算池（`.15`, `.18`, `.25`, `.28`, `.35`, `.42`, `.48`, `.65`, `.72`, `.85`, `.95`），严禁 `.00` 或 `.99`。
- **物流重货防呆策略**：
  - 设备毛重 ≥ 500 kg：100% 勾选【买卖双方协商物流】，彻底封死系统智能运费模板测算超限诱发的“0 运力”死循环报错。
  - **运费倒挂与国内送仓策略**：工业散件海运费逼近货值时，主动向买家推送“在华拼柜同城免运费送仓”（针对佛山、水头、义乌、宁波等指定集运仓免收国内短驳费）。
  - **发货期（Lead Time）明细口径**：锁死为“工厂排产进起运港监管仓周期”（通常现货 7~8 天，定制 15~25 天），严禁买家混淆为海上航行时间。

#### 【落地语料示例 3-1】运费过高破局（买家吐槽海运费贵）

> **Q**: Ocean shipping to my door is too expensive, almost higher than the item value!  
> **A**: For heavy industrial equipment and small orders, direct LCL sea freight to door carries fixed handling charges. Two proven ways to save:  
> 1) **Container Consolidation (Best value)**: If you buy other goods from China, we offer **free domestic delivery** to your loading warehouse in Foshan, Shuitou, Yiwu, or Ningbo to share container space.  
> 2) **CIF to Main Seaport**: Clear customs locally and arrange truck pickup to bypass high door-to-door courier surcharges.

---

### 切片 4：自动化接待话术与去 AI 味策略库 (Humanized Native Texting)

- **GitHub Humanize 三大军规**：
  1. **杜绝 AI 公关词**：坚决弃用 `delve`, `testament`, `crucial`, `vibrant`, `landscape`, `I hope this message finds you well`；
  2. **移动端单气泡原则**：阿里卖家 App 回复控制在 1~3 短句、20~30 词以内，首屏秒读完；
  3. **禁用 Emoji**：知识库语料一律不使用 emoji（2026-10-15 用户裁定：防干扰 RAG 解析、防止平台滥用）。原「极简功能 Emoji：至多保留 1 个 👍」条款作废，移动端短气泡改用标点断句。
- **买家画像三档语域调频**：
  - **A 档（公事公办 / 技术高知型，北欧/德美工程师/工厂主）**：0 句客套，直接对齐技术指标与工况方案，数据加粗，PC 端列表序列化；
  - **B 档（标准商务 / 中小批量采购，已多次交互）**：1 句轻客套，结论先行，附带透明 FOB 阶梯与装箱毛重参数；
  - **C 档（人情世故 / 距离近型，南欧意西葡/拉美家族工坊老手）**：1~2 句时区或生活问候（天气、周末），用朋友姿态替客户算细账、省运费，首单破冰撬动全厂易损耗材复购。

#### 【落地语料示例 4-1】移动端极简短气泡（即时互动）

> **[买家]**: interested in this pallet truck, need price to Italy  
> **[AI建议回复]**: ciao! around $248 FOB based on standard spec. if you have a shared container loading in China, we can send it to your agent warehouse for free 👍 let me know your fork size?  
> **[中文含义]**: 你好！标准配置约 $248 FOB。如果你在中国有拼柜集运，我们可以免费送到你货代仓库 👍 告诉我你需要的货叉尺寸？

---

### 切片 5：高频异议攻防与风控 FAQ 库 (Risk-Control & Objection Handling)

- **异议 1：工厂还是贸易公司？（纠偏干瘪自证）**
  - *严禁反例*：`We are a trading company.`（人设崩塌，坐实二道贩子）；
  - *标准纠偏*：采用“主体角色 + 合作制造基地 + 负责品控加固与单证”三段式作答。
- **异议 2：能否提供 3~5 年免费质保？**
  - *底线口径*：非机械消耗品（塑料托盘、周转箱）直接关闭质保选项；工业机械设备标准配置“出厂易损件备品包 + 核心主件 12 个月远程零配件支持与终身视频指导”，严禁口头承诺无依据的包赔、免费上门换新。
- **异议 3：能否做双清包税到门（DDP）并保证零关税？**
  - *底线口径*：工业大件海关关税取决于买家本国海关 HS 编码税则（如美国 Section 301 关税叠加）；ATS 提供商业发票、装箱单、原产地证（CO / Form E / Form F）协助合规清关，海关动态税率与查验费用不予打包兜底。

#### 【落地语料示例 5-1】贸易商身份化解标准 FAQ

> **Q**: Are you a manufacturer or a trading company? Can I visit your workshop?  
> **A**: We are ATS INTERNATIONAL TRADING, the export operations company working directly with long-term contracted manufacturing plants in Hubei and Jiangsu. Our setup combines competitive factory gate pricing with dedicated international trade execution: our engineering team manages technical specifications and on-site QC inspection before packing, while our logistics desk handles seaworthy palletizing, export customs clearance, and global ocean booking. Factory audits and video calls with production lines are welcomed upon scheduled order review.

---

## 四、 推进实施时间表与详细里程碑 (Milestones)

| 阶段代码 | 阶段任务 | 执行动作与输出产物 | 责任人 | 截止时间 (北京时间) |
| :---: | :--- | :--- | :---: | :---: |
| **M1** | 方案正本落盘 | 在本地 IDE 建立 `09_阿里后台AI知识库/04_内部治理/plan.md`，执行 Git 提交留痕 | Cooper | **10-14 16:30** |
| **M2** | 语料资产结构化 | 使用 Google AI Studio 基于本方案生成 30 组标准问答对，本地完成 UTF-8 校验 | Cooper | **10-14 18:30** |
| **M3** | Max 方案终审会 | 提交 4 项定调截点与免责条款，获取 Max 签字/确认批复 | Cooper ⟷ Max | **10-14 20:30** |
| **M4** | 语料终稿清洗 | 根据 Max 批复意见修正语料，生成后台录入专用表格/文本包 | Cooper | **10-14 22:30** |
| **M5** | 阿里后台实机配置 | 登录 `ats202505`，完成商家知识库录入、意图配置与自动接待开启 | Cooper | **10-15 09:30 前** |
| **M6** | 线上闭环拨测 | 使用海外买家测试号多时区多意图进线压测，输出调测日志 | Cooper / Max | **10-15 11:30 前** |

---

## 五、 与 Max 对齐与汇报提纲 (Ready-to-Report)

在 10-14 晚间与 Max 沟通时，无需复读长篇文档，直接按以下结构化提纲汇报拍板：

```text
Max 您好，针对 2026-10-14 手写便签部署的【阿里国际站后台 AI 知识库构建】，实施方案已在本地 IDE 落盘 (v1.2)。
整体规划分 5 大知识切片，目前需要您最终确认以下 4 个商务与风控底牌：

1. 贸易商表述口径：全线统一采用“ATS 出口服务商 + 合同制造主机基地 (Contracted Manufacturing Partner)”，坚决杜绝“自营装配产线”字样，防止虚假陈述与验厂穿帮。
2. 运费倒挂让步权限：买家嫌散单海运费贵时，AI 自动推荐“国内集运免运费送仓”，建议门槛设为“采购金额 ≥ $800 且送仓地址在佛山/水头/义乌/宁波”。
3. 质保与售后红线：塑料托盘/耗材全线关闭一年远程质保（防恶意索赔）；机械整机统一配置“出厂赠送易损备品包 + 12 个月零件远程支持”，严禁口头承诺无依据担保。
4. 多语种接待策略：针对南欧（意/西）买家，采用“母语轻度问候破冰 + 专业英文参数推进”，既接地气又确保技术责任明确。

如上述 4 点无异议，今晚将完成全量语料生成与本地质检，明早 09:30 前完成 ats202505 后台录入与机器人上线。
```

---

## 六、 本地 IDE 工程审计与实施命令 (Engineering Ops)

在本地 IDE 中流转与处理语料文件时，严格遵守以下操作指令，防止 GBK 乱码与敏感信息泄露：

### 1. 方案落盘与 Git 留痕

```powershell
# 切换至外贸业务工程主目录
cd "D:\MyData\projects\01-活跃项目\07_外贸业务"

# 检查当前状态并创建/覆盖 plan.md
git status
git add 09_阿里后台AI知识库/04_内部治理/plan.md
git commit -m "docs: 升级阿里国际站知识库实施方案 plan.md 至 v1.1 全量定稿版"
```

### 2. 敏感信息与合规扫描（工程铁律）

在向后台录入任何知识库文本前，必须在 IDE 运行扫描，确认零敏感信息泄漏：

```powershell
# 检查是否误入私人手机号（仅允许 Cooper 对外号 152****1307，严禁 159****4010 等私人号入库）
git grep --cached -I -n -E "1[3-9][0-9]{9}"

# 检查是否存在违规自称自有工厂的表述
git grep --cached -I -n -E "our own factory|assembly line|manufacturing base"
```

---

## 七、 法律与技术免责声明专区 (Disclaimers)

1. **资质与制造主体免责声明**：  
   武汉艾特斯进出口贸易有限公司（ATS INTERNATIONAL TRADING）系独立进出口商业实体。方案及知识库中涉及的所有制造产能、工程车间与产线描述，均指代本公司长期签约之制造供应链合作方（Contracted Manufacturing Partners），本知识库任何表述均不构成 ATS 拥有重工制造车间物理产权之证明。
2. **结构承重与工况安全免责声明**：  
   知识库中提及的机械吨位、起升高度、托盘动静载荷及适配工况数据，系基于标准工业测试环境之理论参考值。实际承载性能受地面平整度、重心偏移度、操作温度及车载绑扎规范影响。实际工况承重要求必须以正式合同签署的技术协议及出厂铭牌为准，ATS 不承担买方因超载、偏载或违规操作导致的人身或财产衍生损害赔偿责任。
3. **动态运费与汇率报价有效期声明**：  
   自动接待机器人与 AI 推荐生成的所有 FOB/CIF 单价及运费测算，均属基准参考指示价（Indicative Price），单据有效期默认为 7 天。国际海运燃油附加费（BAF）、危险品附加费（DG Surcharge）及实时汇率波动超出安全缓冲范围时，ATS 保留随时调整最终成交开票价格的权利。
4. **海关税则与准入合规免责声明**：  
   关于进口国关税、HS 编码归类（如 8427/7616 系）、增值税及特殊清关认证（如 CE/UL/EPA）之解答仅供商业参考，买方作为目的国进口人（Importer of Record）须自行承担核实当地最终海关归类与缴税义务。

---

## 变更摘要 (Version History)

- **v1.0 (2026-10-14 15:36)**：初审提报稿。完成实施大纲五大模块初步梳理、手绘链路映射与四项待确认事项拟定。
- **v1.1 (2026-10-14 15:46)**：全量深化实施方案定稿。
  1. 细化 `Google AI Studio ⟷ 本地 IDE (人工干预) ⟶ 阿里国际站` 三级协同执行架构；
  2. 新增五大切片可直接落地的**中英双语标准语料示例**（涵盖主体介绍、选型对比、运费破局、短气泡网聊、贸易商身份化解）；
  3. 细化小时级实施里程碑（M1~M6），锁定 10-15 早间上线；
  4. 拟定 Cooper 直接提交 Max 的结构化汇报话术提纲；
  5. 补齐本地 IDE PowerShell 工程审计与敏感词过滤指令；
  6. 全面扩充并固化《法律与技术免责声明专区》。
- **v1.2 (2026-10-15)**：后台物理对齐修订，只改口径与机制描述，不动架构。
  1. 英文全称统一为 `ATS INTERNATIONAL TRADING`（Max 2026-10-15 裁定：无后缀、不中译英），正文、示例语料与免责声明共5 处同步；
  2. 切片 4 原「极简功能 Emoji：至多保留 1 个 👍」条款改为**全面禁用 emoji**，短气泡改用标点断句；
  3. 补记真实后台机制：知识库为**文档型 RAG**（上传 PDF / Word / Markdown / Excel 解析，非逐条 Q&A 表单），分商品信息 / 公司信息 / 沟通技巧三大库，每库可分别设置私域可用与公域可用；
  4. 补记官方模板铁律三条：内容零英文双引号、禁写死产品单价与 MOQ、正文 100% 优先全英文。
- **v1.3 (2026-10-27)**：扩充工业配件精准问诊体系（切片六并入）。
  1. 引入五维物理真值漏斗（D1宿主整机/D2配件标识/D3机械接口/D4电气介质/D5失效策略）；
  2. 落地 `05_spare_parts_diagnostic_kb.md` 与 `06_spare_parts_inquiry_templates_kb.md`；
  3. 扩充 Q31~Q35 配件诊断、引脚核验、无卡尺视觉测绘与客单价捍卫问答对；
  4. 严守全量脱敏红线（0 个人 PII，统一 ATS 实体）。
- **v1.4 (2026-10-27)**：知识库全场景矩阵全面扩充（07~10 落地）。
  1. 落地 `07_freight_and_consolidation_kb.md`（海运拼箱破局与国内四大集运仓免运费送仓政策）；
  2. 落地 `08_compliance_and_certifications_kb.md`（CE机械指令、海关HS编码目录、品控全检与原产地证）；
  3. 落地 `09_after_sales_warranty_and_maintenance_kb.md`（整机12个月保修、随机易损备件包、远程排障与免责边界）；
  4. 落地 `10_customization_and_oem_engineering_kb.md`（非标尺寸/动力定制、品牌贴牌OEM、CAD签字打样闭环与MOQ梯队）；
  5. 形成覆盖买家全生命周期的 10 大生产级 RAG 知识库正本矩阵。


