# C012 · Danielle Floyd（意大利）联网背调结果

> 背调日期：2026-12-07 · 工具：osint_lookup.py（官方 registry 直查）· 名单来源：CRM 背调工单 B01
> 用途：内部判断；OSINT 结论不得写入对外话术（customer-profile-standard S2 硬规则）。

## 一、结论

- **verdict：未命中**
- 平台显示名：`Danielle Floyd`（照录原值，不翻译不纠正）
- 法定主体名：未查到[待核] —— 平台显示名≠法定主体名，分栏不合并
- 注册号：未查到[待核]
- 登记状态：未查到[待核]
- 注册地址：未查到[待核]
- 行业：未查到[待核]
- 国家匹配：无命中，无法判定主体与意大利是否一致[待核]。意大利官方企业检索接口在「Foster LLC」上返回 numFound=0；近似「Foster」的10家均为意大利本土企业，名称均非「Foster LLC」，不能替代命中。

## 二、证据与来源

| # | 来源 URL |
|---|---|
| 1 | https://www.registroimprese.it/ |
| 2 | https://risuggester.infocamere.it/raceSuggWeb/suggester?lang=IT&app=RI&q=Foster%20LLC |
| 3 | https://risuggester.infocamere.it/raceSuggWeb/suggester?lang=IT&app=RI&q=Foster |
| 4 | https://risuggester.infocamere.it/raceSuggWeb/suggester?lang=IT&app=RI&q=Danielle%20Floyd |

## 三、同名/歧义处理

官方接口 q=Foster 返回10家：FOSTER & FREEMAN ITALIA S.R.L.、FOSTER + PARTNERS LIMITED、FOSTER - S.P.A.、FOSTER - S.R.L.、FOSTER ALLESTIMENTI S.R.L、FOSTER ANSU、FOSTER APPALTI SOCIETA' A RESPONSABILITA' LIMITATA SEMPLIFICATA、FOSTER ARREDO BAGNO S.R.L.、FOSTER COMPANY DI FOSTER YVONNE、FOSTER DI CAROVANA CARLO——无一是「Foster LLC」，按硬规则不择一、不硬凑。q=Danielle Floyd 在 denom/attivita/declaratorie 三类均 numFound=0。平台显示名是人名样式、公司名是另一名称，按标准分栏并列登记；两者对应关系及真实法定主体未查到[待核]，需人工向买家索取 VAT 号或注册名称再核。另：脚本自带 it 通道 URL 已失效（HTTP 404），本次改从 registroimprese.it 官网源码里取出其自用的官方 suggester 接口查询；Bing/DuckDuckGo 通道均被验证页/无关结果干扰，未采用。

## 四、原始返回片段（便于复核）

```text
原始返回（官方 Infocamere suggester，接口地址从 registroimprese.it 首页 inline JS 直接抄出：url: "https://risuggester.infocamere.it/raceSuggWeb/suggester" + "?lang=IT&app=RI&q="+encodeURIComponent(request.term)）：

q=Foster LLC → {"suggest":{"attivita":{"Foster LLC":{"numFound":0,"suggestions":[]}},"declaratorie":{"Foster LLC":{"numFound":0,"suggestions":[]}},"denom":{"Foster LLC":{"numFound":0,"suggestions":[]}}}}

q=Foster → {"suggest":{"attivita":{"Foster":{"numFound":0,"suggestions":[]}},"declaratorie":{"Foster":{"numFound":0,"suggestions":[]}},"denom":{"Foster":{"numFound":10,"suggestions":[{"term":"FOSTER & FREEMAN ITALIA S.R.L."},{"term":"FOSTER + PARTNERS LIMITED"},{"term":"FOSTER - S.P.A."},{"term":"FOSTER - S.R.L."},{"term":"FOSTER ALLESTIMENTI  S.R.L"},{"term":"FOSTER ANSU"},{"term":"FOSTER APPALTI SOCIETA' A RESPONSABILITA' LIMITATA SEMPLIFICATA"},{"term":"FOSTER ARREDO BAGNO S.R.L."},{"term":"FOSTER COMPANY DI FOSTER YVONNE"},{"term":"FOSTER DI CAROVANA CARLO"}]}}}}

q=Danielle Floyd → {"suggest":{"attivita":{"Danielle Floyd":{"numFound":0,"suggestions":[]}},"declaratorie":{"Danielle Floyd":{"numFound":0,"suggestions":[]}},"denom":{"Danielle Floyd":{"numFound":0,"suggestions":[]}}}}

工具通道情况：osint_lookup.py registry it "Foster LLC" 与 registry it "Foster" 均返回「IT 检索失败: HTTPError HTTP Error 404: 404」，原因是脚本内 https://www.registroimprese.it/ricerca?q= 路径已废弃（实测该精确 URL 404，官网首页可打开）。改用官网源码中正在使用的官方 suggester 接口完成查询。Bing 通道对三组查询均回同一批无关的苏格兰立法网页（代理/搜索污染），DuckDuckGo 与 Mojeek 均返回验证码页，未作为证据。

置信度：高（官方 Infocamere 企业名检索接口原始 JSON，零命中）；结论边界：只能证明「按公司名和显示名在意大利官方企业名库中查不到」，不能证明该买家不存在或与其无关。按 customer-profile-standard 硬规则，本 OSINT 结论仅供内部尽调使用，不得写入对外话术或签署区。
```

## 五、风险与待核

- 本档案只做内部线索判断；未查到的字段一律留 [待核]，不得凭行业常识补全。
- 平台显示名与法定主体名分栏；主体冲突并列登记不择一。
- 标签待跟进后定：现有证据不足以判定客户类型/决策风格/需求状态，不硬贴。

## 六、实际使用的查询词

registry it "Foster LLC" → registry it "Foster"（脚本 404 失效）→ 从 registroimprese.it 官网源码提取官方 suggester 端点 → q=Foster LLC / q=Foster / q=Danielle Floyd

## 七、跟进建议

- 首触前先由业务员核对后台公司名/邮箱域名；未确认主体前不用任何 registry 名称称呼对方。
- 下一步：TM 轻量问候 + 确认行业/采购方向，拿到公司全称或邮箱域名后再补一次 registry 精确查询。
