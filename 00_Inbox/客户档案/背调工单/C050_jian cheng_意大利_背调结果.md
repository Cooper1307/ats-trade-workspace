# C050 · jian cheng（意大利）联网背调结果

> 背调日期：2026-12-07 · 工具：osint_lookup.py（官方 registry 直查）· 名单来源：CRM 背调工单 B01
> 用途：内部判断；OSINT 结论不得写入对外话术（customer-profile-standard S2 硬规则）。

## 一、结论

- **verdict：未命中**
- 平台显示名：`jian cheng`（照录原值，不翻译不纠正）
- 法定主体名：未查到[待核] —— 平台显示名≠法定主体名，分栏不合并
- 注册号：未查到[待核]
- 登记状态：未查到[待核]
- 注册地址：未查到[待核]
- 行业：未查到[待核]
- 国家匹配：未核实[待核]：平台登记国家为意大利，但本次未查到任何意大利注册主体可与「jian cheng」对上

## 二、证据与来源

| # | 来源 URL |
|---|---|
| 1 | https://www.registroimprese.it/ |
| 2 | https://www.bing.com/search?q=%22jian+cheng%22+%22partita+IVA%22 |
| 3 | https://www.bing.com/search?q=%22Jian+Cheng%22+Srl+Italia+registroimprese |
| 4 | https://html.duckduckgo.com/html/?q=%22Jian+Cheng%22+%22partita+IVA%22+Italia |

## 三、同名/歧义处理

平台显示名「jian cheng」与公司名相同，仅两个拼音词，无姓氏/名字区分，无城市、行业、邮编等限定信息，无法缩小到唯一主体。检索中出现的「Jian」相关结果均为中文姓名/剑（兵器）等无关条目，不是该买家，不能据此认定主体。若后续拿到平台留的公司全称、城市、SKU或联系人姓名，再复查。Backdrop: 意大利官方 registroimprese.it 的免费检索路径（/ricerca?q=）返回 HTTP 404，官方 portlet 表单带 captcha 字段，GET 调用返回 403；OpenCorporates 免费 API 返回 401，网页端 403；Bing 与 DuckDuckGo 对「"jian cheng" partita IVA」「"Jian Cheng" Srl Italia registroimprese」等查询无意大利企业命中。结论：查不到主体不等于主体不存在，只是当前公开渠道无法确认，需人工用意大利商会付费 visura 或平台留资进一步核验。

## 四、原始返回片段（便于复核）

```text
注册表查询原文：IT 检索失败: HTTPError HTTP Error 404: 404（osint_lookup.py registry it "jian cheng"，对应 URL https://www.registroimprese.it/ricerca?q=jian+cheng）。备用渠道原文：OpenCorporates API -> HTTP 401 Unauthorized；OpenCorporates 网页 -> HTTP 403 Forbidden；registroimprese.it 官方 portlet action=cerca 带 captchaResp 字段，GET -> HTTP 403 Forbidden；Infocamere suggester (risuggester.infocamere.it/raceSuggWeb/suggester?lang=IT&app=RI&q=jian%20cheng) -> HTTP 400；DuckDuckGo "Jian Cheng" "partita IVA" Italia -> n=0；Bing "jian cheng" partita iva -> 只返回 Jian 百科/剑类商品，无意大利公司；Bing "Jian Cheng" importer Italy motorcycle parts Alibaba -> 无相关主体命中。官方首页可达（len=256354），但结果页无法从工具取回。
```

## 五、风险与待核

- 本档案只做内部线索判断；未查到的字段一律留 [待核]，不得凭行业常识补全。
- 平台显示名与法定主体名分栏；主体冲突并列登记不择一。
- 标签待跟进后定：现有证据不足以判定客户类型/决策风格/需求状态，不硬贴。

## 六、实际使用的查询词

①python -X utf8 tools/10_通用工具/osint_lookup.py registry it "jian cheng"；②registroimprese.it portlet 与 Infocamere suggester 备用查询；③Bing + DuckDuckGo 以 "jian cheng" / "Jian Cheng" + partita IVA / Srl Italia / registroimprese / importer Italy motorcycle parts 组合检索

## 七、跟进建议

- 首触前先由业务员核对后台公司名/邮箱域名；未确认主体前不用任何 registry 名称称呼对方。
- 下一步：TM 轻量问候 + 确认行业/采购方向，拿到公司全称或邮箱域名后再补一次 registry 精确查询。
