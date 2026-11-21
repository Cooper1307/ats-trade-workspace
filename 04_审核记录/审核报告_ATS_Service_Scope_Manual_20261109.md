# 审核报告 · ATS Service Scope Manual（外发受控件）

> 交付日期：2026-11-12　文档编号：ATS-SSM-2026-1109　版本：v1.1（2026-11-12 增补帕尔马海外办事处）
> v1.1 变更：应用户明示（自营独立办事处 / 意大利帕尔马单处 / 尾号 8888 当地联络），在 1.1 节末新增两段；门禁精确放行该号码串，其余隔离词不变。
> 源件：Product Catalog EN v2 20261104 + Company Profile EN v2 20261104（均只读）

## 一、门禁断言

- 合并后正文段落数：148；源文改写字段：16 条（逐条见 §三）
- 企业主体门禁（enterprise-entity-guard）：PASS —— 英文抬头 `ATS INTERNATIONAL TRADING`、中文法定名 `武汉艾特斯进出口贸易有限公司`、注册地址 `Block B` 口径全部锁死
- 署名底层信息：PASS —— Cooper Chen / cooper.c@atstrading.cn / +86 152 8265 1307 / www.atstrading.cn，封面 + 页脚双处
- 供应商隔离（supplier-anonymity-guard）：PASS —— 上游厂名、`our supplier`/`factory price`、知识库口吻、内部人员号码零出现（v1.1 例外：用户 2026-11-12 明示放行的帕尔马办事处当地联络号 `+39 393 980 8888`，其余意大利号与 5679 仍拦）
- 禁用词扫描命中：0
- PDF 权限锁验证：{'encrypted': True, 'opens_without_password': True, 'print': True, 'modify': False, 'extract': False, 'annotate': False}
- docx 只读保护：`w:documentProtection edit=readOnly enforcement=1`
- PDF 体积：183281 字节

## 二、英文交付物关键段落中文对照（内部审核用，不进交付件）

| 英文 | 中文 |
| --- | --- |
| ATS Service Scope Manual | ATS 服务范围手册 |
| Company Introduction / Product Range / Service Baseline | 公司介绍 / 产品范围 / 服务基线 |
| Section A  Company Profile & Business Capabilities | A 部分　公司简介与业务能力 |
| Section B  Product Range | B 部分　产品范围 |
| Controlled copy issued for customer reference. | 受控副本，供客户参考。 |
| For changes to scope, specification, quantity or pricing... please contact the undersigned. | 范围、规格、数量或价格如需变更，请联系下方署名方。 |
| This document must not be edited or redistributed without our written consent. | 未经我方书面同意，不得编辑或再分发本文件。 |
| Export Enquiries: Cooper Chen ... | 出口业务咨询：Cooper Chen 及联系方式 |
| Payment terms: the payment schedule, deposit and balance are stated in the confirmed proforma invoice or contract. | 付款条款：付款节点、定金与尾款以已确认的形式发票或合同为准。 |
| Lead times are indicative and are confirmed in the written quotation. | 交期仅供参考，以书面报价确认为准。 |
| Send us the working condition and we will check the fit before dispatch. | 请提供工况，我方发货前核对适配性。 |
| Current specifications and prices are issued in the written quotation; please send all change requests to the contact above. | 现行规格与价格以书面报价为准，所有变更需求请回流至上述联系人。 |

## 三、源文清洗表（逐条可回滚）

| 源件·段号 | 动作 | 原因 |
| --- | --- | --- |
| P-0 | 改标题为 Section A | 原 Heading 1 带公司名前缀，封面已有，避免重复 |
| P-1 | 补入并列官网 | 新增 `www.atsglobalparts.com`；按用户要求补充，去掉 `internal testing / coming soon` 内部状态与上线预告 |
| P-2 | 简化为 Legal entity | 原句带「Alibaba verification」内部口径注脚 |
| P-5 | 删除 | `Verified EU Top-Seller` 未经核实，P-12 原文明写「应在店铺核对」 |
| P-6 | 整段删除 | ISO 9001 / 证书证据未经核实，去掉内部批注会让「待核实资质」看似已确认，风险倒增；按未确认项不渲染处理 |
| P-7 | 重写 | `on this store` 知识库口吻 → 换成 Cooper 署名底层信息 |
| P-12 | 删末句 | `should be checked in the live store` 内部话术 |
| P-19 | 改写 | 删 `current supplier information`（供应商隔离 R2：暴露上游第三方存在），改为「以已确认订单条件制定报价」 |
| P-32 | 去 `【待核实】` | 中文占位符不可外发，改为以现行报价确认 |
| P-34 | 去 `【待核实】` | 同上 |
| P-55 | 追加一句 | 具体交期后加「仅供参考、以书面报价为准」，防超期承诺 |
| P-56 | 重写 | 原 30% 定金/70% 尾款与已发 PI 的 100% advance 冲突，改为「以 PI/合同为准」 |
| C-0 | 改标题为 Section B | 同上，避免公司名前缀重复 |
| C-2 | 删除 | `For: buyers comparing...` 是知识库元数据 |
| C-86 | 改标题 | `What we do not publish in this knowledge base` 内参标题 |
| C-87 | 重写 | 删除「可能被当作承诺引用」内参措辞，保留对外有价值的信息并挂回流钩子 |
| Normal 空段 | 删除 | 纯排版空行，重建时由段距控制 |

## 四、权限与回流机制

- docx：只读保护（可自由打开，禁止直接编辑）；PDF：owner 密码 `atstrading8888`，无打开密码，允许打印，禁止修改/复制/注解。
- 回流钩子：封面署名区 + 页脚两处写明「变更需求、可编辑版本请求一律联系署名方」，客户无法自行改稿后绕过我方。
- 元数据已重写：作者/最后修改人均为 ATS INTERNATIONAL TRADING，不含本机用户名或第三方。

## 五、已知边界

- PDF 权限位是阅读器层面的约定（Adobe/主流阅读器遵守），不等同于加密防提取；本件配合「书面报价为唯一现行口径」条款使用。
- 源件中 ISO 9001 与 EU Top-Seller 类资质表述已整段删除，不作为认证承诺对外呈现；如后续取得可核验证书，再按新版本补入。
- 交付目录仅含 docx、PDF、`_assets/` Logo；本审核报告存 `04_审核记录/`，不随件外发。
