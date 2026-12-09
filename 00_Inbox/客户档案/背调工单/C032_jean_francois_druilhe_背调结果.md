# C032 · jean Francois Druilhe（法国）联网背调结果

> 背调日期：2026-12-04 · 工具：osint_lookup.py（Bing + 法国官方企业 API）· 预算：4 次调用（search×2 + registry×2）
> 用途：内部判断；OSINT 结论不得写入对外话术（S2 硬规则）。

## 一、hit 结论

- **verdict：命中主体**
- 平台显示名：`jean Francois Druilhe`
- 法定主体名：**JEAN FRANCOIS DRUILHE**（人名直接作为企业名登记，法国常见个体企业形式）
- SIREN：**532184694**
- 行政状态：**A**（actif，存续/在营）
- 主营行业代码：**NAF 74.90B**（其他专业、科学与技术服务，具体业务未核实）
- 注册地址：**145 ROUTE DES CONVERS, 74370 ARGONAY, France**（上萨瓦省，靠近阿讷西）
- 国家匹配：是（法国官方 registry 返回）

## 二、证据与来源

| 来源 | 类型 | 内容 | URL |
|---|---|---|---|
| 法国政府企业搜索 API（recherche-entreprises.api.gouv.fr） | 官方 registry | 精确查询 `JEAN FRANCOIS DRUILHE` 返回唯一主体：SIREN 532184694，状态 A，NAF 74.90B，地址 145 ROUTE DES CONVERS 74370 ARGONAY | https://recherche-entreprises.api.gouv.fr/search?q=JEAN%20FRANCOIS%20DRUILHE&per_page=5 |
| 同上（姓氏查询） | 官方 registry | 查 `Druilhe` 返回 5 条同名家族企业，其中唯一含全名 "JEAN FRANCOIS DRUILHE" 的即上述主体；其余为 BRUNO / GILLES / ODILE DRUILHE 及一家 DRUILHE（SIREN 519089171），**均不是本人主体**，并列登记不择一 | https://recherche-entreprises.api.gouv.fr/search?q=Druilhe&per_page=5 |

## 三、未采信的搜索结果与原因

- `search "Jean Francois Druilhe France entreprise"`：Bing 返回 With Jéan、Levi's、牛仔裤词典释义等，全部是 "Jean=牛仔裤" 的无关结果，无有效来源。
- `search "\"Druilhe\" Argonay OR \"Jean-François Druilhe\" France"`：Bing 返回多伦多周末活动页面，明显无关（查询词被污染/误解），无有效来源。

两次 Bing 均未找到该客户的 LinkedIn/社媒/行业目录等个人痕迹。结论以官方 registry 为准。

## 四、风险与待核

- 行业代码 74.90B 是「其他专业技术活动」的兜底类目，与该客户实际经营的汽配业务是否相符**未核实**；需要进一步确认其具体业务/官网。
- 法定主体以个人姓名登记，常见于法国个体企业（entreprise individuelle）或微型企业，是否为企业法人、是否有关联公司，**registry 单次查询未覆盖**，标 [待核]。
- 法国 registry API 不返回法人代表姓名（个人企业即本人），无法交叉验证联系人与主体一一对应，但姓名完全一致，置信度高。
- 以上为内部背调判断；对外沟通不得引用 OSINT 来源（S2 硬规则）。

## 五、实际使用的查询词（query_used）

1. `search "Jean Francois Druilhe France entreprise" 8` —— 无有效结果
2. `registry fr "Druilhe"` —— 返回 5 条家族同名企业，锁定本人主体
3. `search "\"Druilhe\" Argonay OR \"Jean-François Druilhe\" France" 8` —— 无有效结果
4. `registry fr "JEAN FRANCOIS DRUILHE"` —— 精确命中唯一主体
