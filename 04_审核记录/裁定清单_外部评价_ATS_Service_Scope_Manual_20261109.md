# 外部评价逐条裁定清单 · ATS Service Scope Manual

> 日期：2026-11-09　对象：外部 AI 通读评价（英文手册）+ 随附中文回译稿
> 本轮性质：**只裁定、不改写**。不重出 docx/PDF，不改章节标题、不改清洗表。
> 裁定原则：按术语准确性、履约风险、企业主体门禁、供应商隔离四类依据逐条判；外部回流建议不照单全收（记忆 ID 26128051）。

## 〇、只读实测基线

| 项 | 实测结果 |
|---|---|
| 8 条点名词组 | 英文成品 PDF 中**全部命中**，且多为 Heading 3 章节标题；建议替换词全部 0 命中 |
| `CE` 字样 | 英文成品 `\bCE\b` 精确匹配 **0 命中**（审校第 3 条是「联想风险」，不是已有宣称） |
| 付款条款现状 | 成品已清洗为「付款节点以已确认 PI/合同为准 + 支持信保 + 整柜可接受 L/C」，**不再是源文的 30/70 T/T** |
| `copy_lint.py` 英文 | 3084 词 / 190 句 / 句均 **16.2 词**；5 条超长句 WARN；1 条「术语混用」FAIL |
| `copy_lint.py` 中文 | 6234 字 / 185 句 / 句均 **33.7 字**；5 条超长句 WARN；2 条 FAIL（禁用词 `全方位`、术语混用） |
| 英文缩写 | `LCL`1 `HS`1 `RAL`1 `LED`2 `EUR`1 `UTC`1 `FOB`1 `CIF`2 `CFR`1 `DDP`1 `DAP`1；`PI`/`L/C`/`CFS`/`CAD`/`VCI`/`SKU` 均 **0 命中** |
| 回译稿 | 141 段 / 0 表 / 1 节 / 无图片 / 页眉空 / 仅一行页脚 / **无只读保护** / 无权限锁 |

**两条体检 FAIL 的定性**：`CIF / DAP / DDP / FOB` 术语混用来自成品 `Incoterms: we quote FOB Chinese ports, CIF or CFR..., and DDP or DAP...`，是**列举可报贸易术语**，不是同一单据混用术语。该规则面向单页 PI，对手册属假阳性，不作改动依据。英文 5 条超长句 WARN 中 3 条是 PDF 抽取把「标题+正文」粘连造成的假阳性（如 `3 Seaworthy Export Packing Heavy machines...`）；中文 5 条同理，多为列表粘连。

---

## 一、8 条英文替换建议裁定

| 编号 | 外部建议原文 | 裁定 | 理由 | 精确锚点 | 门禁依据 | 若采纳的后续动作 |
|---|---|---|---|---|---|---|
| E-01 | `Contracted Manufacturing Network` → `Manufacturing Partner Network` | **驳回** | 两者同为 3 词、语义等价，可读性无实质提升；`Partner` 反把「合约制造关系」弱化成模糊合作。且描述制造关系的措辞正属待拍板口径（§四），拍板前不动 | EN 源 P-18（Heading 3 `2.1`）；成品 §2.1；CN 成品 `2.1 战略签约制造网络` | supplier-anonymity-guard §3 中性主体；跨单据术语一致性（ID 12027763）；改动可回滚（ID 14304535） | 若日后统一身份口径，中英两版 2.1 标题+正文一起改，并同步 `CLEAN_RULES`/`CLEAN_RULES_CN` 新增 P-18 |
| E-02 | `Export-Grade Quality Control` → `Quality Inspection Before Shipment` | **驳回** | 替换后把检验写成**无条件默认动作**，抹掉成品 P-21 的 `Where pre-shipment inspection is included in the confirmed order`；与审校自己信任细节第 2 条「建议保留条件表达」直接冲突 | EN 源 P-20（Heading 3 `2.2`）、P-21 条件句；成品 §2.2；CN `2.2 出口级品控检验体系` | commitment-guard 不替公司承诺；fulfillment-risk-hedging-guard 条件限定；plain-idiomatic-copy §0 信息不减 | 如仅要降低 `Export-Grade` 抽象度，可用 `Quality Checks Before Shipment (when included)`，必须保留条件词；本轮不动 |
| E-03 | `Seaworthy Export Packing` → `Export Packing for Sea Transport` | **采纳** | `Seaworthy` 是航运专业词，非母语读者不易懂；替换后语义等价、无承诺增量、无主体风险、无术语精度损失 | EN 源 P-26（Heading 3 `2.3`）；成品 §2.3；CN `2.3 耐海运适航出口包装` | plain-idiomatic-copy 常用词优先 / 风格不突变；copy_lint 无该词禁用命中 | 中英两版 2.3 标题同步（CN 可改 `海运出口包装`），清洗表各增 P-26，重出两版并目检 |
| E-04 | `Container Consolidation and Freight Rescue` → `Container Consolidation and Shipping Cost Solutions` | **采纳** | 审校指出的唯一实质措辞问题：`Freight Rescue` 不是货运行业服务名，易被读成「货运救险/理赔」。替换不新增承诺、不引认证或质保暗示。注意沿用 `and` 不改用 `&` | EN 源 P-31（Heading 3 `2.4`）；成品 §2.4；CN `2.4 集装箱拼柜集运与运费破局` | plain-idiomatic-copy 术语统一 / 风格不突变；supplier-anonymity-guard 不暴露上游 | 中英两版 2.4 标题同步（CN 改 `集装箱拼柜与运费方案`）；清洗表各增 P-31 |
| E-05 | `Importer of Record` → `The Buyer Responsible for Import Customs Clearance` | **部分采纳** | 采纳「非母语读者难懂」的判断，**驳回替换**：`Importer of Record` 是海关/单证法定主体术语，换成长句会丢法律精度且变成超长名词短语。成品中仅出现 1 次，补一次括注即可 | EN 源 P-34 末句；成品 §2.5 段末 `As the importer of record, the buyer remains responsible...`；CN `作为进口申报主体…` | trade-doc_rules 字段逐字保真；plain-idiomatic-copy §4 术语一一对应；对外单证语域 | 仅 1 处：改为 `As the importer of record (the party responsible for import clearance), ...`，CN 同步加括注 |
| E-06 | `Hydraulic Pressure Holding Test` → `Hydraulic Pressure Test` | **驳回** | `Holding` 是技术要点（额定载荷下**保压**/密封保持），删掉把检验项降格成普通压力测试，属实质信息减损。中文源对应写「额定载荷下的**保压密封**测试」，证明该词有独立含义 | EN 源 P-22（Compact 列表首项）；成品 §2.2 检验清单；CN `液压系统在额定载荷下的保压密封测试` | project_rules 保真红线；plain-idiomatic-copy §0 信息不减 / 术语三语对应 | 若要提可读性，在该条目后补一句通俗解释，**不删词** |
| E-07 | `Irrevocable Letters of Credit at Sight` → `Irrevocable Sight Letter of Credit (L/C)` | **驳回** | 词序不地道：行业通用是 `irrevocable L/C at sight` / `irrevocable letter of credit at sight`。中文源 P-56 本就写「不可撤销即期信用证（**L/C at sight**）」，正确写法与缩写全称已在体系内。且审校看到的是**清洗后**付款条款，不是源文 30/70 T/T | EN 源 P-56；成品 §4 `Payment terms`；中文源 P-56；CN 成品「整柜批量订单可接受即期不可撤销信用证」 | trade-doc_rules 单证术语保真；跨单据一致性（ID 12027763）；enterprise-entity-guard | 后续若统一付款措辞，以 `irrevocable L/C at sight` 为准并中英同步；本轮不动 |
| E-08 | `Technical Export Communication` → `Technical Support for Export Orders` | **驳回** | 审校锚点误判：该词组**不是标题**，是 EN 源 P-15 正文 `ATS coordinates technical export communication, documentation and...` 里的一串并列宾语。改成 `Technical Support` 语义从「协调」扩成「提供支持」，是承诺增量，且破坏与 `documentation / pre-shipment checks / export packing` 的并列结构 | EN 源 P-15（First Paragraph 第 3 句）；成品 §1.2；CN 成品 P-15 `…协调技术出口沟通、单证…` | commitment-guard 不替公司承诺服务范围；project_rules 保真；supplier-anonymity-guard §3 | 若要提可读性，仅把 `communication` 换 `coordination`，不动 `technical export` 定语；且须先过 §四 身份拍板 |

**汇总**：采纳 2（E-03、E-04）／部分采纳 1（E-05）／驳回 5（E-01、E-02、E-06、E-07、E-08）。
被驳回的 5 条里，3 条（E-02、E-06、E-08）是**信息减损或承诺增量**，1 条（E-07）是术语词序错误，1 条（E-01）是口径待拍板。

---

## 二、5 条客户信任细节裁定

| 编号 | 外部建议 | 裁定 | 理由与依据 | 若采纳的后续动作 |
|---|---|---|---|---|
| T-01 | 公司身份前后一致，避免客户误以为 ATS 是直接制造商 | **采纳判断 · 列入待拍板** | 判断成立，但「改成什么口径」是商业定位决策，不擅自改。EN P-15 / CN P-15 现明写 ATS 为出口工程与供应链管理方、产品由签约制造伙伴生产；印度买家 Prashant 曾质问「你是工厂还是贸易商」，与 Cooper 此前「直接把控供应链」人设有张力。见 §四 | 先裁定口径，再中英两版 P-15 + 2.1 标题/正文一起改，同步清洗表 |
| T-02 | 保留 `Where pre-shipment inspection is included` 等条件表达 | **采纳（保持不动）** | fulfillment-risk-hedging-guard 条件限定；commitment-guard 不替公司承诺免费检验。成品 P-21、P-52 条件句均在位 | 无需动作；后续任何改写不得删条件词（与 E-02 联动） |
| T-03 | `EU-Ready Engineering` 应明确电气配置不等于自动符合欧盟法规 | **部分采纳** | 采纳「标题联想风险」：**驳回「补 CE 免责句」**——成品 `CE` 精确 0 命中，写「不等于 CE 认证」等于把未渲染资质写进对外件，反而制造新合规敞口。且成品 P-36 已有 `Any need for post-delivery modification depends on ... and must be checked before order confirmation`，风险已被条件句覆盖 | 若要降联想，只把标题 `EU-Ready Engineering` 改为不点名认证的中性写法（如 `Engineering for European Power Grids`），**不新增认证字样**；CN `2.6 欧洲电网标准工程适配` 同步 |
| T-04 | 质保及交期条件限定不要为营销删掉 | **采纳（保持不动）** | commitment-guard + 防超期承诺。成品 P-52 质保条件、P-55 已追加 `Lead times are indicative and are confirmed in the written quotation.`，CN 同 | 无需动作；写入回归断言防回潮 |
| T-05 | 信保交易表述保留并适当突出 | **部分采纳** | 「保留」采纳：成品 P-8 官方交易渠道段 + P-56 支持信保均在位，且付款口径已与已发 PI 的 `100% advance via Alibaba Trade Assurance` 对齐。「适当突出」驳回：再突出易变成营销化绝对表述，且会动到已锁的付款口径 | 保留现状，不加修饰语、不重排位置 |

---

## 三、6 条 Plain International Business English 原则裁定

| 编号 | 原则 | 裁定 | 理由与依据 |
|---|---|---|---|
| P-01 | 尽量使用全球通用基础商务词汇 | **部分采纳** | 方向成立，但不得替换已锁定的贸易/法律/技术术语（见 E-05/E-06/E-07 驳回）；不能为通俗牺牲术语精度 |
| P-02 | 保留必要的机械、液压、仓储、物流专业术语 | **采纳** | 与 P-01 互为边界；与项目保真红线一致 |
| P-03 | 一句只表达一个主要意思 | **采纳（现状达标，不全册改）** | 实测英文句均 16.2 词、中文 33.7 字，均低于门禁阈值；不存在全册句式问题 |
| P-04 | 长句拆短，减少复杂从句 | **部分采纳（定点拆）** | 5 条 WARN 里 3 条是 PDF 标题+正文粘连假阳性；真正需拆的是 §3.1 定制范围（75 词）与 §2.2 检验清单（50 词，本身是列表）。是「定点 2 处」不是全册拆 |
| P-05 | 专业缩写首次出现给完整解释 | **采纳（限范围）** | 实测英文 `LCL`/`HS`/`RAL`/`DDP`/`DAP` 首次出现无全称；`PI`/`L/C`/`CFS`/`CAD`/`VCI`/`SKU` 成品 0 命中（已在清洗中消失或本就未用）。只补这 5 个首次全称，**不逐词解释 Incoterms**（会拖长）。中文源 P-56 已有「（L/C at sight）」先例可参照 |
| P-06 | 不夸大制造能力、质保、认证、售后承诺 | **采纳** | 与现行门禁完全一致；成品已整段删除 `ISO 9001` / `Verified EU Top-Seller` 未核实资质 |

### 文风维度补充（`humanize` / `human-texture`）

- **`humanize`**：外部评价本身不含 AI 痕迹问题，但「拆长句 + 换基础词」若一刀切，会引入 `humanizer-en` 的匀速短句与三段式排比，反而更像 AI 改写。结论：**只做定点替换，保留现有长短句交替**；不要为「简明」把每段压成同一长度。
- **`human-texture` 适用性**：该技能管 IM／邮件／社媒，其 L2 篇幅预算（IM ≤30 词、邮件 ≤120 词）**不适用于 10 页手册**；L1 手打痕迹（小写开头、极轻手误、拆 2–3 条补发）严禁用于手册及任何字段级单证。其「去空洞／不画饼／有观点」三条对 P-06「不夸大」有印证作用，但不改变本手册的受控对外件语域。

### 评分表与最终建议裁定

| 项 | 裁定 | 理由 |
|---|---|---|
| 8/10 全球通用英语、非洲拉美「部分句子偏复杂」 | **采纳为诊断，不作改动依据** | 主观分级、无精确锚点；copy_lint 句均 16.2 词已达标，说明「偏复杂」来自少量超长句与术语密度，不是全册问题 |
| 「手机端快速阅读可进一步优化」 | **不纳入本轮** | 属版式／交付形态（分页、字号），plain-idiomatic-copy §0 明确「只改文字不改版式」；本轮不重出文件 |
| 「不推倒重写」 | **采纳** | 与本轮「只出裁定清单」一致 |
| 「下一步做一次英文母语级润色与可读性优化」 | **部分采纳** | 不建议全册铺开；按记忆 ID 26128051，外部回流须逐条实测后**只取采纳项**落地，且每条留裁定痕迹 |

---

## 四、待用户拍板项（不擅自决定）

1. **公司身份口径**（T-01 / E-01 / E-08 的共同前置）：成品 P-15 明写 `ATS is an export engineering and supply chain management specialist. Products are manufactured by our contracted manufacturing partners in China`。发给 Prashant 会坐实贸易商身份，与他此前质问「你是工厂还是贸易商」及 Cooper「直接把控供应链」人设有张力。**改不改、改成什么，需你裁定**；裁定前不动任何描述制造关系的措辞。
2. **采纳项是否落地**：本清单只裁定。E-03 / E-04 / E-05（括注）/ T-03（标题中性化）/ P-04（定点拆 2 处）/ P-05（补 5 个缩写全称）若要落地，需另开一轮，中英两版同步改、重出 docx+PDF、重跑门禁与整页目检。
3. **中文版 `全方位` 禁用词**：中文源 P-25「出厂前录制整机**全方位**高清实拍照片」，`copy_lint` 判 FAIL，审校未提。属我方自有门禁残留，是否一并清掉由你定。

---

## 五、外部中文回译稿归档与风险摘要

**处置**：归档留证、移出 `10_对外交付`，**只移不删**，按既有 `05_归档/批次_YYYYMMDD_主题/` 约定（实测该命名法，非计划草案里的 `YYYYMMDD_主题`），目标目录 `05_归档/批次_20261109_外部回译中文稿_ATS服务范围手册/`。文件名 URL 编码解码为 `ATS服务范围手册_完整中文翻译.docx`，原始字节不改。同目录 `rename_map.csv` 按既有四列（原路径／新路径／分组／执行时间）登记。

**不可外发原因（风险摘要）**：

| # | 风险 | 依据 |
|---|---|---|
| R1 | 段 22「报价将…及**供应商最新信息**制定」——正是上一轮已从英文版 P-19 修掉的 `current supplier information` 残留，暴露上游第三方存在 | supplier-anonymity-guard R2 |
| R2 | 段 11 注册地址写「世茂十里星河**B区5栋9层2室**」，与锁死口径 `Block B` / B地块 不一致 | enterprise-entity-guard |
| R3 | 无只读保护、无 PDF 权限锁、无 Logo、无页眉，仅一行页脚；不满足受控外发件要求 | 本轮手册交付基线 |
| R4 | 段 57「交货期仅指**工厂组装**」；且全文为**英文成品的回译**（编号 `ATS-SSM-2026-1109`、A 部分、Cooper 署名），非中文权威源 | 供应商措辞 / 中文真源 `ATS_Company_Profile_CN` + `ATS_Product_Catalog_CN` |
| R5 | 客户信任条款与条件限定未对齐全新清洗表；`.docx` 可自由编辑，误发即可被改稿 | commitment-guard / 回流机制 |

**结论**：保留归档作为外部评价的附件留证，**不替换**已交付的 `ATS_Service_Scope_Manual_CN.docx/.pdf`（后者由中文权威源合并、已过门禁、已加权限锁）。

---

## 六、本轮零改动确认

| 文件 | 状态 |
|---|---|
| `ATS_Service_Scope_Manual.docx` / `.pdf` | **零改动**（只读保护 + owner 权限锁保持） |
| `ATS_Service_Scope_Manual_CN.docx` / `.pdf` | **零改动**（同上） |
| `_assets/ats_logo.png` | **零改动** |
| `tools/build_service_scope_manual.py`（`CLEAN_RULES`） | **零改动** |
| `tools/build_service_scope_manual_cn.py`（`CLEAN_RULES_CN`） | **零改动** |
| `tools/docx_to_pdf.py` | **零改动**，本轮未调用 |
| `~$S_Service_Scope_Manual.docx`（WPS 锁文件） | **保留不动**（属用户 WPS 实例） |

**本轮新增 3 个文件**：
1. 本裁定清单 `04_审核记录/裁定清单_外部评价_ATS_Service_Scope_Manual_20261109.md`
2. `05_归档/批次_20261109_外部回译中文稿_ATS服务范围手册/00_归档说明.md`（解码文件名、SHA256、五项不可外发风险）
3. 同目录 `rename_map.csv`（实测该命名法为「每批次目录内一份」，非全局单文件；故为**新建**而非追加，四列沿用既有格式：原路径／新路径／分组／执行时间）

**本轮唯一移动**：外部回译稿 → 归档目录（只移不删，SHA256 `41d011ba…` 前后一致，原始字节未改）。
**本轮零改动终检（实测）**：四件手册产物大小/哈希与复核阶段一致；两个 docx `readOnly` 均为 True；两个 PDF 均 `encrypted=True / 免密可开 / owner 密码 atstrading8888 可解`；三个脚本 mtime 为 17:37 / 17:34 / 16:55，均早于本轮开工；WPS 锁文件保留；交付目录已无回译稿。
