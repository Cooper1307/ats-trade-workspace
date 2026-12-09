# C072 · chaouki dherifa（意大利）联网背调结果

> 背调日期：2026-12-07 · 工具：osint_lookup.py（官方 registry 直查）· 名单来源：CRM 背调工单 B01
> 用途：内部判断；OSINT 结论不得写入对外话术（customer-profile-standard S2 硬规则）。

## 一、结论

- **verdict：未命中**
- 平台显示名：`chaouki dherifa`（照录原值，不翻译不纠正）
- 法定主体名：未查到[待核] —— 平台显示名≠法定主体名，分栏不合并
- 注册号：未查到[待核]
- 登记状态：未查到[待核]
- 注册地址：未查到[待核]
- 行业：未查到[待核]
- 国家匹配：未确认[待核]：意大利官方工商名称检索无该主体记录，无法证实意大利归属

## 二、证据与来源

| # | 来源 URL |
|---|---|
| 1 | https://www.registroimprese.it/ |
| 2 | https://www.registroimprese.it/ricerca-libera-e-acquisto |
| 3 | https://risuggester.infocamere.it/raceSuggWeb/suggester?lang=IT&app=RI&q=dherifa |
| 4 | https://risuggester.infocamere.it/raceSuggWeb/suggester?lang=IT&app=RI&q=chaouki |
| 5 | https://risuggester.infocamere.it/raceSuggWeb/suggester?lang=IT&app=RI&q=CHAOUKI%20D |
| 6 | https://www.bing.com/search?q=%22chaouki+dherifa%22+Italia |

## 三、同名/歧义处理

平台显示名≠法定主体名，原样分栏留存，不合并、不推断。官方 suggester 返回的其他「CHAOUKI」姓名称谓（如 CHAOUKI DRISS、CHAOUKI ABDELFATTAH 等）为不同主体，不能当成本人。主体冲突时并列登记、不择一，全部进待核清单。[待核]

## 四、原始返回片段（便于复核）

```text
原始返回关键片段（便于复核）：
1) 脚本内置意大利路径实测不可用：`python -X utf8 osint_lookup.py registry it "chaouki_dherifa"` → `IT 检索失败: HTTPError HTTP Error 404: 404`；`registry it "chaouki dherifa"` 同样 404。原因是脚本写死 `https://www.registroimprese.it/ricerca?q=...`，该路径已下线。
2) 改走官网真实路径：打开 https://www.registroimprese.it/ 取到表单（`id=_ricerca_ri_portlet_..._searchFormMob`，含 `inputSearchField`、`captchaResp` 字段），带 cookie 提交关键词 `dherifa` 后跳转 `https://www.registroimprese.it/ricerca-libera-e-acquisto?...pageToken=...`（返回 211358 字节），但结果区由 JS + reCAPTCHA 加载，静态响应里无公司名称记录，页面文本节选仅为 "Ricerca libera e acquisto | Registro Imprese ... TROVA IMPRESA RICERCA ELENCO ..."。
3) 官网同源的 Infocamere 名称建议 API（`Referer: https://www.registroimprese.it/ricerca-libera-e-acquisto`）实测返回：
- `q=dherifa` → `{"suggest":{"attivita":{"dherifa":{"numFound":0,"suggestions":[]}},"declaratorie":{"dherifa":{"numFound":0,"suggestions":[]}},"denom":{"dherifa":{"numFound":0,"suggestions":[]}}}}`
- `q=chaouki` → attivita/declaratorie 均 numFound=0；denom numFound=10，前10项 `CHAOUKI ABDELFATTAH`, `CHAOUKI ABDESSADEK`, `CHAOUKI AHMED`, `CHAOUKI AYOUB`, `CHAOUKI  AZ-EDDINE`, `CHAOUKI AZIZ`, `CHAOUKI BENACHER`, `CHAOUKI BOUZEKRI`, `CHAOUKI CHARAF`, `CHAOUKI DRISS` —— 无 DHERIFA。
- `q=CHAOUKI D` → denom numFound=1，terms `['CHAOUKI DRISS']` —— 无 DHERIFA。
4) Bing 普通搜索与 RSS 对 `"chaouki dherifa" Italia` / `"Dherifa Chaouki"` / `dherifa partita iva` 返回无关结果（Microsoft 首页、单位换算页、Refugee Women's Network 等），判定为搜索引擎串结果，不能当命中；DDG/Brave/Mojeek/Startpage/searx 多引擎均遇验证码或 429，无可用结果。
结论：按「查不到就写未查到[待核]」口径处理。置信度：中等——官方 suggester 只是名称前缀建议接口，不等于完整工商库检索；要彻底确认需人工登录 Registro Imprese 过 reCAPTCHA，或用付费全量接口复核。上述 OSINT 结论仅供内部使用，不得进对外话术。
```

## 五、风险与待核

- 本档案只做内部线索判断；未查到的字段一律留 [待核]，不得凭行业常识补全。
- 平台显示名与法定主体名分栏；主体冲突并列登记不择一。
- 标签待跟进后定：现有证据不足以判定客户类型/决策风格/需求状态，不硬贴。

## 六、实际使用的查询词

① `registry it "chaouki_dherifa"`（脚本内置路径，404）；② `registry it "chaouki dherifa"`（404）；③ 绕开坏路径直连官网表单提交 `dherifa` + 官方 Infocamere suggester API 查 `dherifa`、`chaouki`、`CHAOUKI D`，并用 Bing/RSS 交叉核对。

## 七、跟进建议

- 首触前先由业务员核对后台公司名/邮箱域名；未确认主体前不用任何 registry 名称称呼对方。
- 下一步：TM 轻量问候 + 确认行业/采购方向，拿到公司全称或邮箱域名后再补一次 registry 精确查询。
