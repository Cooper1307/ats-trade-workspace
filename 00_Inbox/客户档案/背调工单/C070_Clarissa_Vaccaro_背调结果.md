# C070 · Clarissa Vaccaro（平台显示名；公司名填写同样内容，疑似人名而非企业名）（意大利）联网背调结果

> 背调日期：2026-12-07 · 工具：osint_lookup.py（官方 registry 直查）· 名单来源：CRM 背调工单 B01
> 用途：内部判断；OSINT 结论不得写入对外话术（customer-profile-standard S2 硬规则）。

## 一、结论

- **verdict：未命中**
- 平台显示名：`Clarissa Vaccaro（平台显示名；公司名填写同样内容，疑似人名而非企业名）`（照录原值，不翻译不纠正）
- 法定主体名：未查到[待核] —— 平台显示名≠法定主体名，分栏不合并
- 注册号：未查到[待核]
- 登记状态：未查到[待核]
- 注册地址：未查到[待核]
- 行业：未查到[待核]
- 国家匹配：平台登记国家：意大利。未查到任何意大利工商记录可印证，国家一致性无法确认[待核]。

## 二、证据与来源

| # | 来源 URL |
|---|---|
| 1 | https://www.registroimprese.it/ricerca?q=Clarissa%20Vaccaro |
| 2 | https://www.registroimprese.it/ricerca-libera-e-acquisto |
| 3 | https://www.bing.com/search?q=%22Clarissa%20Vaccaro%22 |
| 4 | https://api.opencorporates.com/v0.4/companies/search?q=Clarissa%20Vaccaro&jurisdiction_code=it |
| 5 | https://html.duckduckgo.com/html/?q=%22Clarissa%20Vaccaro%22 |

## 三、同名/歧义处理

1) 平台显示名≠法定主体名：本次没有任何字段可填入法定主体，二者不得合并，法定主体栏保持「未查到[待核]」。
2) 主体冲突：无。不存在两个候选主体，因此无并列登记项；但也不能据任何搜索片段反推主体。
3) 排除误认：Bing 通道返回的 highhillweddings.com 页面（Clarissa@highhillweddings.com，1800 Bruno Rd, Schulenburg TX, 78956，美国得州）属于同名/同邮箱的境外场所，与意大利买家无关，不得当作本人或本公司。
4) 未命中原因：查询词「Clarissa Vaccaro」是完整人名，作为企业名过于泛化；意大利官方 registry 通道本次不可用（工具硬编码搜索路径 404，真实检索表单需 CAPTCHA/会话令牌，提交后只返回搜索表单页而非结果行）；搜索引擎通道返回重复缓存内容，无法作为证据。属于「通道不可用 + 名称太泛」，不能据此断言公司不存在。
5) 待核动作：需人工在 registroimprese.it 用浏览器完成 CAPTCHA 后按人名+城市/税号检索，或向买家索取 P.IVA（增值税号）再查。
6) 置信度：对「本次未查到可核实法定主体」这一结论为高；对主体不存在为低（未验证）。OSINT 结论仅供内部使用，不得进入对外话术。

## 四、原始返回片段（便于复核）

```text
① osint_lookup.py registry it "Clarissa Vaccaro" 原始返回：「IT 检索失败: HTTPError HTTP Error 404: 404」。用常见姓氏「Vaccaro」复测同样 404，说明是工具内置 URL（https://www.registroimprese.it/ricerca?q=）失效，不是查询无结果。
② 实测 https://www.registroimprese.it/ 首页 200，内含真实搜索表单：form action="https://www.registroimprese.it/home?p_p_id=ricerca_ri_portlet_RiRicercaImpreseGratuitaPortlet_INSTANCE_..._javax.portlet.action=cerca&p_auth=..."，字段含 captchaResp、inputSearchField、filtroInputSearchField、filtroProvincia、soloNonCancellate。改用正确字段提交后返回 200，但正文只有通用表单文案：「Il sistema suggerisce fino a 10 risultati affini alla ricerca Provincia Tutta Italia AGRIGENTO ALESSANDRIA ANCONA...」；全文检索 "Clarissa" 与 "Vaccaro" 均无命中（无结果行），且存在 CAPTCHA 字段——不能据此认定无记录。
③ osint_lookup.py search "\"Clarissa Vaccaro\" Italia" 原始返回均为美国得州场地页面片段：「Clarissa@highhillweddings.com Call/Text: (512) 226-3886 1800 Bruno Rd, Schulenburg TX, 78956」。以乱码串做 Bing 对照查询仍返回同一批结果，判定该通道为重复缓存/降级结果，丢弃不用。
④ DuckDuckGo（html/lite）返回 HTTP 202 且无结果链接；OpenCorporates API 返回 HTTP 401 Unauthorized；Mojeek/Startpage/searx 为验证码页，Brave 429；visura.camera.it SSL EOF。均不可作为证据。
⑤ 全程未取得任何注册号、法定名称、地址、董事或存续状态字段，全部保持「未查到[待核]」，未做任何行业常识补全。
```

## 五、风险与待核

- 本档案只做内部线索判断；未查到的字段一律留 [待核]，不得凭行业常识补全。
- 平台显示名与法定主体名分栏；主体冲突并列登记不择一。
- 标签待跟进后定：现有证据不足以判定客户类型/决策风格/需求状态，不硬贴。

## 六、实际使用的查询词

["registry it \"Clarissa Vaccaro\"（工具内置路径，404）", "registry it \"Vaccaro\"（通道复测，404）", "search \"Clarissa Vaccaro\" Italia / \"Clarissa Vaccaro\" azienda / \"Vaccaro Clarissa\" partita iva / \"Clarissa Vaccaro\" impresa Italia partita IVA（Bing 通道返回重复缓存）", "registroimprese.it 真实 Liferay 搜索表单提交（Clarissa Vaccaro、Vaccaro，需 CAPTCHA，未见结果行）", "OpenCorporates API（jurisdiction_code=it，401）", "DuckDuckGo html/lite（202 拦截）"]

## 七、跟进建议

- 首触前先由业务员核对后台公司名/邮箱域名；未确认主体前不用任何 registry 名称称呼对方。
- 下一步：TM 轻量问候 + 确认行业/采购方向，拿到公司全称或邮箱域名后再补一次 registry 精确查询。
