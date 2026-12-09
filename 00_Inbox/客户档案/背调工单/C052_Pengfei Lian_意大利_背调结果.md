# C052 · Pengfei Lian（意大利）联网背调结果

> 背调日期：2026-12-07 · 工具：osint_lookup.py（官方 registry 直查）· 名单来源：CRM 背调工单 B01
> 用途：内部判断；OSINT 结论不得写入对外话术（customer-profile-standard S2 硬规则）。

## 一、结论

- **verdict：未命中**
- 平台显示名：`Pengfei Lian`（照录原值，不翻译不纠正）
- 法定主体名：未查到[待核] —— 平台显示名≠法定主体名，分栏不合并
- 注册号：未查到[待核]
- 登记状态：未查到[待核]
- 注册地址：未查到[待核]
- 行业：未查到[待核]
- 国家匹配：未能核实[待核]：没有查到可归属于意大利的主体，无法判断与国家是否一致

## 二、证据与来源

| # | 来源 URL |
|---|---|
| 1 | https://www.registroimprese.it/ |
| 2 | https://www.registroimprese.it/ricerca?q=Pengfei%20Lian |
| 3 | https://www.bing.com/search?q=%22Pengfei%20Lian%22%20Italia&count=10 |
| 4 | https://www.bing.com/search?q=%22Pengfei%20Lian%22&count=10 |
| 5 | https://www.bing.com/search?q=Lian%20Pengfei%20Italia&count=10 |
| 6 | https://api.opencorporates.com/v0.4/companies/search?q=Pengfei%20Lian&jurisdiction_code=it |

## 三、同名/歧义处理

平台显示名/公司名均为「Pengfei Lian」，像人名而非完整法定企业名，无法与意大利工商记录对应；未发现可确认属于该买家本人或本公司的主体。不得把搜索命中的同名/近名他人（如 LIAN LI 品牌）当作本人。平台显示名与法定主体名分开登记，法定主体名未查到[待核]。按标准需人工进一步核实（建议用平台注册的公司全称或增值税号/税号再查）。

## 四、原始返回片段（便于复核）

```text
原始返回关键片段：① osint_lookup.py registry it "Pengfei Lian" => "IT 检索失败: HTTPError HTTP Error 404: 404"（脚本内 registroimprese.it/ricerca 路径失效）。② 同脚本 search "Pengfei Lian Italia" 返回 sudoku.com 等无关结果；search "Pengfei Lian Italy company" 返回 math.stackexchange.com 矩阵题；search "Pengfei Lian" 返回 Sawgrass 打印机设置页；search "Lian Pengfei Italia" 返回 lian-li.com 电脑机箱、英文名网页。③ 直接访问 registroimprese.it 首页正常（len=256354），其搜索表单需验证码/POST，无法用现有脚本提交；OpenCorporates API 返回 401 Unauthorized，网页端 403。全部结果无「Pengfei Lian」对应意大利企业、注册号、地址或董事信息；结论为查不到，而非确认不存在。OSINT 结论仅内部使用，不进对外话术。
```

## 五、风险与待核

- 本档案只做内部线索判断；未查到的字段一律留 [待核]，不得凭行业常识补全。
- 平台显示名与法定主体名分栏；主体冲突并列登记不择一。
- 标签待跟进后定：现有证据不足以判定客户类型/决策风格/需求状态，不硬贴。

## 六、实际使用的查询词

registry it "Pengfei Lian"; search "Pengfei Lian Italia"; search "Pengfei Lian Italy company"; search "Pengfei Lian"; search "Lian Pengfei Italia"; 加探 registroimprese.it 首页/表单、OpenCorporates API/网页、Mojeek/DDG/Brave/Google 等备用搜索

## 七、跟进建议

- 首触前先由业务员核对后台公司名/邮箱域名；未确认主体前不用任何 registry 名称称呼对方。
- 下一步：TM 轻量问候 + 确认行业/采购方向，拿到公司全称或邮箱域名后再补一次 registry 精确查询。
