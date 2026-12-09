# C049 · mingxing luo（意大利）联网背调结果

> 背调日期：2026-12-07 · 工具：osint_lookup.py（官方 registry 直查）· 名单来源：CRM 背调工单 B01
> 用途：内部判断；OSINT 结论不得写入对外话术（customer-profile-standard S2 硬规则）。

## 一、结论

- **verdict：未命中**
- 平台显示名：`mingxing luo`（照录原值，不翻译不纠正）
- 法定主体名：未查到[待核] —— 平台显示名≠法定主体名，分栏不合并
- 注册号：未查到[待核]
- 登记状态：未查到[待核]
- 注册地址：未查到[待核]
- 行业：未查到[待核]
- 国家匹配：未能确认。查到的同名信息与意大利无关（其一为西南交通大学研究者、其一为 Facebook 个人页且明确显示「Missing: Italy」），不能据此认定本人或本公司在意大利。

## 二、证据与来源

| # | 来源 URL |
|---|---|
| 1 | https://www.registroimprese.it/ricerca-libera-e-acquisto |
| 2 | https://www.bing.com/search?q=%22Mingxing+Luo%22+Italy |
| 3 | https://www.bing.com/search?q=%22Luo+Mingxing%22+Italy |

## 三、同名/歧义处理

「mingxing luo / Luo Mingxing」是常见的中文姓名罗马字写法，平台显示名即姓名，无公司后缀，无法据此锁定唯一工商主体。同名他人（中国高校研究者、Facebook 用户）不得当作本人。意大利官方工商免费查询需要人机验证，脚本通道返回 404，本次未能取得任何官方记录。建议人工在 registroimprese.it 完成验证后按姓氏+名字再查，或向买家索取公司名称/税号后再核。以上仅为内部背调判断，不得进入对外话术。

## 四、原始返回片段（便于复核）

```text
①脚本通道：python -X utf8 osint_lookup.py registry it "mingxing luo" → 原样返回「IT 检索失败: HTTPError HTTP Error 404: 404」；对照词 "ferrari" 同样 404，说明该 IT 通道当前不可用，不是「查无记录」。②官网直连：https://www.registroimprese.it/ 与 /ricerca-libera-e-acquisto 页面可取（约 20 万字符），但免费检索表单含 captchaResp 字段且需人机验证；模拟提交 "MINGXING LUO" 与 "ferrari" 返回同一空表单页（均 211344 字符，输入框 value 为空，无结果条目），未取得任何主体数据。③Bing（脚本 search 及直接请求，多组查询）："Mingxing Luo" Italy 页面标题即带查询词，但结果块为 Duke Blue Devils、Reuters 等无关内容；"Luo Mingxing" Italy 出现「Luo, Mingxing, Southwest Jiaotong University, China」与 Facebook 个人页，摘要含「Missing: Italy」；「"Mingxing Luo" impresa」「"Mingxing Luo" Alibaba」「"Mingxing Luo" srl」「罗明星 意大利」均返回无关页面（公牛队、Gmail、狗名等）。无一条命中意大利企业或可确认的本人。
```

## 五、风险与待核

- 本档案只做内部线索判断；未查到的字段一律留 [待核]，不得凭行业常识补全。
- 平台显示名与法定主体名分栏；主体冲突并列登记不择一。
- 标签待跟进后定：现有证据不足以判定客户类型/决策风格/需求状态，不硬贴。

## 六、实际使用的查询词

registry it "mingxing luo"；对照 registry it "ferrari"；registry it "Luo Mingxing"；search "mingxing luo Italy 意大利 公司"；search '"Mingxing Luo" Italia azienda'；Bing 额外直查 "Mingxing Luo" Italy / Italia / impresa / srl / Alibaba、"Luo Mingxing" Italy、"罗明星 意大利 公司 注册号"

## 七、跟进建议

- 首触前先由业务员核对后台公司名/邮箱域名；未确认主体前不用任何 registry 名称称呼对方。
- 下一步：TM 轻量问候 + 确认行业/采购方向，拿到公司全称或邮箱域名后再补一次 registry 精确查询。
