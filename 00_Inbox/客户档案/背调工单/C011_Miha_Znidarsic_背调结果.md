# C011 · Miha Žnidaršič（平台显示名）；公司名「inport, export（斯洛文尼亚）联网背调结果

> 背调日期：2026-12-07 · 工具：osint_lookup.py（官方 registry 直查）· 名单来源：CRM 背调工单 B01
> 用途：内部判断；OSINT 结论不得写入对外话术（customer-profile-standard S2 硬规则）。

## 一、结论

- **verdict：未命中**
- 平台显示名：`Miha Žnidaršič（平台显示名）；公司名「inport, export`（照录原值，不翻译不纠正）
- 法定主体名：未查到[待核] —— 平台显示名≠法定主体名，分栏不合并
- 注册号：未查到[待核]
- 登记状态：未查到[待核]。PIRS 返回的同名 s.p. 记录未给出存续/注销状态字段。
- 注册地址：未查到[待核]。同名候选地址 Ulica mladinskih brigad 6, 4000 Kranj 与 Gasparijeva ulica 17, 1380 Cerknica 不能归属该买家。
- 行业：未查到[待核]。同名候选分别为体育培训（Q 85.510）与工程设计咨询（N 71.129），均非进出口，不能作为买家行业。
- 国家匹配：未见与斯洛文尼亚冲突的信息：PIRS 中两个同名 s.p. 均登记在斯洛文尼亚（Kranj / Cerknica）。但无「inport, export」同名主体命中，国别与主体无法对应确认。

## 二、证据与来源

| # | 来源 URL |
|---|---|
| 1 | https://www.pirs.si/api/search?q=inport%2C%20export |
| 2 | https://www.pirs.si/api/search?q=inport |
| 3 | https://www.pirs.si/api/search?q=Miha%20%C5%BDnidar%C5%A1i%C4%8D |
| 4 | https://www.pirs.si/api/podjetje/nogometni-trener-miha-znidarsic-kranj |
| 5 | https://www.pirs.si/api/podjetje/projektiranje-in-inzeniring-miha-znidarsic-cerknica |
| 6 | https://www.pirs.si/iskanje |

## 三、同名/歧义处理

并列登记、不择一（仅内部背调，禁止进对外话术）：候选1「Nogometni trener, Miha Žnidaršič s.p.」，注册号 7570058，税号 90679652，Ulica mladinskih brigad 6, 4000 Kranj，登记日 2026-09-01，行业体育培训；候选2「Projektiranje in inženiring, Miha Žnidaršič s.p.」，注册号 8595453，税号 36441503，Gasparijeva ulica 17, 1380 Cerknica，登记日 2020-02-01，行业工程设计。两者名称与经营范围都不含 import/export，无法判定哪个（如果有）是阿里国际站买家；两条均为 s.p. 且注册号、税号不同，可能是同名不同人或历史重复记录，需人工凭买家提供的公司全称/税号/地址核验。另：检索「inport」唯一命中「NK INPORT, gradbene storitve, Nikola Kovačević s.p.」（注册号 7518862，建筑业，业主 Nikola Kovačević），与本人无关，不可混同。

## 四、原始返回片段（便于复核）

```text
工具异常：按指定命令 `python -X utf8 osint_lookup.py registry si "inport, export"` 返回 HTTP 404（脚本用 https://www.pirs.si/iskanje/rezultati?query= 路径已失效），改直接调用 PIRS 官方 JSON API https://www.pirs.si/api/search?q= 。原始返回片段：
Q1 q=inport, export → total=242（模糊命中，含 inport/import/transport 等切词），前几条为 ABBI trgovsko in storitveno podjetje d.o.o.(reg 5765633, 公路货运)、AG...(reg 5321204)、AGRO MOBIL(reg 5949238) 等，无任何名为「inport, export」的主体。
Q2 q=inport → total=1, totalExact=True，唯一命中 `NK INPORT, gradbene storitve, Nikola Kovačević s.p.` | reg=7518862 | tax=42818044 | slug=nk-inport-gradbene-storitve-nikola-kovacevic-ljubljana | activity=DRUGA ZAKLJUČNA GRADBENA DELA（其他建筑收尾工程）——业主姓名不符、行业不符，排除。
Q3 q=Miha Žnidaršič → total=2, totalExact=True：
  (1) reg=7570058 tax=90679652 `Nogometni trener, Miha Žnidaršič s.p.` slug=nogometni-trener-miha-znidarsic-kranj | activity=IZOBRAŽEVANJE, IZPOPOLNJEVANJE IN USPOSABLJANJE NA PODROČJU ŠPORTA IN REKREACIJE | address=Ulica mladinskih brigad 6, 4000 Kranj | registeredAt=2026-09-01 | official.registryNumber=Številka: 316-10-02254-2026, 01. 09. 2026 | representatives=[] | legalForm=Samostojni podjetnik posameznik (s.p.)。
  (2) reg=8595453 tax=36441503 `Projektiranje in inženiring, Miha Žnidaršič s.p.` slug=projektiranje-in-inzeniring-miha-znidarsic-cerknica | activity=DRUGE INŽENIRSKE DEJAVNOSTI IN TEHNIČNO SVETOVANJE (N 71.129) | address=Gasparijeva ulica 17, 1380 Cerknica | registeredAt=2020-02-01 | official.registryNumber=Številka: 316-13-00437-2021, 01. 02. 2020 | representatives=[]。
两命中均不含 import/export 字样，PIRS 官方记录无董事/representatives 数据。姓名倒查 q=Žnidaršič 首屏 12 条均无 Miha（API 分页只回 12 条，total=109），说明同名主体需按全名查才出。Bing 两次检索（"Miha Žnidaršič" import export Slovenia / "Miha Žnidaršič" Slovenija podjetje）返回完全无关的 Sign Language、Instagram 等结果，无佐证价值，不采信。结论：法定主体名、注册号、地址、董事、行业、状态全部未查到[待核]；两个同名 s.p. 仅作并列候选，不得择一认定为买家。
```

## 五、风险与待核

- 本档案只做内部线索判断；未查到的字段一律留 [待核]，不得凭行业常识补全。
- 平台显示名与法定主体名分栏；主体冲突并列登记不择一。
- 标签待跟进后定：现有证据不足以判定客户类型/决策风格/需求状态，不硬贴。

## 六、实际使用的查询词

① osint_lookup.py registry si "inport, export"（脚本 404，失效路径）→ ② PIRS API q=inport, export（242 条模糊）→ ③ PIRS API q=inport（1 条精确：NK INPORT 建筑业）→ ④ PIRS API q=Miha Žnidaršič（2 条同名 s.p.）→ ⑤ PIRS API q=Žnidaršič（109 条，首屏 12 条）→ ⑥ PIRS API /api/podjetje/ 两个 slug 详情 → ⑦ Bing 两次姓名+公司检索（无有效结果）。

## 七、跟进建议

- 首触前先由业务员核对后台公司名/邮箱域名；未确认主体前不用任何 registry 名称称呼对方。
- 下一步：TM 轻量问候 + 确认行业/采购方向，拿到公司全称或邮箱域名后再补一次 registry 精确查询。
