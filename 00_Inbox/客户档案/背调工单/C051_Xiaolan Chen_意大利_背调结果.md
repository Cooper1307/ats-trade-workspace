# C051 · Xiaolan Chen（意大利）联网背调结果

> 背调日期：2026-12-07 · 工具：osint_lookup.py（官方 registry 直查）· 名单来源：CRM 背调工单 B01
> 用途：内部判断；OSINT 结论不得写入对外话术（customer-profile-standard S2 硬规则）。

## 一、结论

- **verdict：未命中**
- 平台显示名：`Xiaolan Chen`（照录原值，不翻译不纠正）
- 法定主体名：未查到[待核] —— 平台显示名≠法定主体名，分栏不合并
- 注册号：未查到[待核]
- 登记状态：未查到[待核]
- 注册地址：未查到[待核]
- 行业：未查到[待核]（不得按行业常识或店铺品类推断）
- 国家匹配：无法确认[待核]：目标国别标意大利，但所有可用查询均未命中与「Xiaolan Chen」对应的意大利登记主体；不能据此判定主体一致，也不能据此改判国别

## 二、证据与来源

| # | 来源 URL |
|---|---|
| 1 | https://api.gleif.org/api/v1/lei-records?filter%5Bentity.legalName%5D=Xiaolan%20Chen |
| 2 | https://api.gleif.org/api/v1/lei-records?filter%5Bentity.legalName%5D=CHEN&filter%5Bentity.legalAddress.country%5D=IT |
| 3 | https://www.registroimprese.it/ |
| 4 | https://www.registroimprese.it/o/ricerca.ri/#/ricerca/imprese?q=Xiaolan%20Chen |

## 三、同名/歧义处理

①按公司名查询：公司名与平台显示名相同，直接用「Xiaolan Chen」查意大利登记通道（registroimprese.it 网页及 API 端点），全部返回 404 或 TLS 错误，无法读取内容。②缩小查询：用姓氏「Chen」与名「Xiaolan」分别再查；GLEIF 官方 LEI 库对「Xiaolan Chen」「XIAOLAN」「CHEN XIAOLAN」「XIAOLAN CHEN」「CHEN XIAO LAN」均返回 total=0；仅「Chen」在意大利返回 23 家（如 CHEN SUZHAO / PESCARA、CHEN XIAOMENG / MILANO、CHEN BAIYOU / MILANO 等），姓名均不匹配，不能当作本人或本公司。③Bing 搜索与 magpie 搜索被代理出口干扰：Bing 返回 Pornhub/Microsoft 等无关结果，RSS 结果同样错乱；DuckDuckGo、Mojeek、Startpage 均触发人机验证；OpenCorporates API 返回 401、HTML 返回 403。④结论：未命中任何可核实的意大利法定主体；「Xiaolan Chen」更像个人姓名而非登记企业名，按硬规则不硬凑、不做常识补全、不把同名他人当本人。需人工用意大利商会官方窗口（infocamere/telemaco 或持码查询）按姓名+已知城市人工核验。

## 四、原始返回片段（便于复核）

```text
① osint_lookup.py registry it "Xiaolan Chen" → "IT 检索失败: HTTPError HTTP Error 404: 404"；registry it "Chen" 同样 404。② GLEIF 官方 API：Xiaolan Chen / XIAOLAN / CHEN XIAOLAN / XIAOLAN CHEN / CHEN XIAO LAN 均 "total=0"。③ GLEIF filter[entity.legalName]=CHEN & filter[entity.legalAddress.country]=IT → "total=23"，样例 "815600F5C2EACA0D4331 | CHEN SUZHAO | PESCARA"、"81560092197242D11D12 | CHEN XIAOMENG | MILANO"、"815600A8EDDAF4B7C290 | CHEN BAIYOU | MILANO"——全部姓名不符，非本人/本公司。④ registroimprese.it 根页可达（标题 "Registro Imprese | I dati Ufficiali della Camera di Commercio"，正文含 "Visura camerale"、"Codice Fiscale, P.IVA, Numero REA"、"Dati sulle persone"），但 /ricerca?q= 与 /api/ricerca?q= 等端点均 404；SPA 哈希路由 #/ricerca/imprese?q=Xiaolan%20Chen 返回空正文。⑤ Osint_lookup search "\"Xiaolan Chen\" Italia ditta OR azienda OR partita IVA OR registroimprese" → 首条 TITLE: Free Porn Videos & Sex Movies - Pornhub；Bing RSS 同批次返回 Microsoft 官网等无关结果，判定代理污染，结果作废。⑥ magpie web_search 两次均 429 Too Many Requests + 备用模型 404，无可用结果。⑦ OpenCorporates API 401 Unauthorized / HTML 403 Forbidden。
```

## 五、风险与待核

- 本档案只做内部线索判断；未查到的字段一律留 [待核]，不得凭行业常识补全。
- 平台显示名与法定主体名分栏；主体冲突并列登记不择一。
- 标签待跟进后定：现有证据不足以判定客户类型/决策风格/需求状态，不硬贴。

## 六、实际使用的查询词

①registry it "Xiaolan Chen" ②registry it "Chen" ③search "Xiaolan Chen" Italia ditta/azienda/partita IVA/registroimprese；补充：GLEIF 官方 API 多次姓名/国别过滤查询、registroimprese.it 端点探测、magpie web search 两次

## 七、跟进建议

- 首触前先由业务员核对后台公司名/邮箱域名；未确认主体前不用任何 registry 名称称呼对方。
- 下一步：TM 轻量问候 + 确认行业/采购方向，拿到公司全称或邮箱域名后再补一次 registry 精确查询。
