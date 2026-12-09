# C040 · Antoine Farenc（法国）联网背调结果

> 背调日期：2026-12-07 · 工具：osint_lookup.py（官方 registry 直查）· 名单来源：CRM 背调工单 B01
> 用途：内部判断；OSINT 结论不得写入对外话术（customer-profile-standard S2 硬规则）。

## 一、结论

- **verdict：未命中**
- 平台显示名：`Antoine Farenc`（照录原值，不翻译不纠正）
- 法定主体名：未查到[待核] —— 平台显示名≠法定主体名，分栏不合并
- 注册号：未查到[待核]
- 登记状态：未查到[待核]（无法锁定买家主体）。候选主体在官方库中均标记为 A（在业），但「A」只对候选主体成立，不等于已确认买家状态。
- 注册地址：未查到[待核]。平台未提供地址。候选主体地址：RESIDENCE LE CRISTAL 5417 ROUTE DE MERIBEL 73550 LES ALLUES；12 ALLEE THIBAUD DE CHAMPAGNE 77600 GUERMANTES（多家共用）。均不能归属给平台买家。
- 行业：未查到[待核]。平台未提供经营类目。候选主体 NAF 代码：68.20A、77.39Z、77.29Z、68.20B（本次接口只返回代码，未返回行业中文名，不翻译、不补全）。
- 国家匹配：国别一致但身份未确认[高置信法国库数据 / 低置信身份关联]：法国官方 registry 确实存在名为 Antoine Farenc 的自然人及其关联的法国主体；但平台账号与这些主体之间没有任何平台数据或买家原话作证，不能排除同名他人。按规则「平台显示名≠法定主体名」分栏，不合并。

## 二、证据与来源

| # | 来源 URL |
|---|---|
| 1 | https://recherche-entreprises.api.gouv.fr/search?q=Antoine%20Farenc |
| 2 | https://recherche-entreprises.api.gouv.fr/search?q=Farenc |
| 3 | https://recherche-entreprises.api.gouv.fr/search?q=513905018 |
| 4 | https://recherche-entreprises.api.gouv.fr/search?q=531307064 |
| 5 | https://recherche-entreprises.api.gouv.fr/search?q=898222898 |
| 6 | https://recherche-entreprises.api.gouv.fr/search?q=831165378 |
| 7 | https://recherche-entreprises.api.gouv.fr/search?q=820746006 |
| 8 | https://recherche-entreprises.api.gouv.fr/search?q=905018693 |

## 三、同名/歧义处理

按「主体冲突并列登记、不择一」逐条并列，全部为官方库原始数据：
1) SIREN 513905018｜ANTOINE FARENC (CRISTAL MERIBEL)｜NJ 1000｜NAF 68.20A｜创建 2009-08-01｜状态 A｜地址 RESIDENCE LE CRISTAL 5417 ROUTE DE MERIBEL 73550 LES ALLUES｜负责人 FARENC ANTOINE，1980-03 生，自然人企业（personne physique）。
2) SIREN 531307064｜9CUBE｜NJ 5710｜NAF 77.39Z｜创建 2011-02-16｜状态 A｜地址 12 ALLEE THIBAUD DE CHAMPAGNE 77600 GUERMANTES｜负责人 ANTOINE FARENC（1980），Président de SAS。
3) SIREN 831165378｜CEREMONIES AND CO｜NJ 5710｜NAF 77.29Z｜创建 2017-07-26｜状态 A｜同上地址｜负责人 ANTOINE JEROME FARENC（1980），Président de SAS。
4) SIREN 898222898｜MATHELLE 2｜NJ 6540｜NAF 68.20B｜创建 2021-04-12｜状态 A｜同上地址｜负责人 ANTOINE FARENC（1980，Gérant et associé indéfiniment responsable）＋ AUDE MARIANNE FARENC (ROL-TANGUY)（1979）。
5) SIREN 820746006｜MATHELLE｜NJ 6540｜NAF 68.20B｜创建 2016-05-20｜状态 A｜同上地址｜负责人 ANTOINE JEROME FARENC（1980）＋两名 FARENC ROL-TANGUY 子女。
6) SIREN 905018693｜LES ROUAZES｜NJ 5710｜NAF 68.20A｜创建 2021-11-01｜状态 A｜同上地址｜负责人 ANTOINE JEROME FARENC（1980，Président de SAS）＋ AUDE MARIANNE FARENC (ROL-TANGUY)（Directeur Général）。
注：2/3/5/6 中的「ANTOINE JEROME FARENC（1980）」与 1/2/4 中的「ANTOINE FARENC（1980）」疑似同一人，但接口字段不同，标 [待核]，不自行合并。
明确排除的同姓他人（不得当作本人）：SIREN 521663641 PAUL ANTOINE JEAN FARENC（蒙彼利埃牙科，另库显示 1983 生）、822169975 TERENCE VIRGILE JOSEPH FARENC（1982）、477592828 RICHARD FARENC（1958）、379043672 JEAN CLAUDE FARENC（1959）、480925734 OLIVIER FARENC、449679505 STEPHANIE FARENC CLEVENOT、512386186 BENJAMIN FARENC、913236139 LEO FARENC（1999）、987917689 LUNA FARENC（2002）。
待人工核实：向买家索取公司名或 SIRET/SIREN，或由买家本人确认其任职主体；在此之前上述任一注册信息不得写入对外文件、报价或签署区。

## 四、原始返回片段（便于复核）

```text
①命令1：`python -X utf8 osint_lookup.py registry fr "Antoine Farenc"` 原始返回：
"SIREN: 513905018 | ANTOINE FARENC (CRISTAL MERIBEL) | 状态: A | 行业: 68.20A | 地址: RESIDENCE LE CRISTAL 5417 ROUTE DE MERIBEL 73550 LES ALLUES"
"SIREN: 531307064 | 9CUBE | 状态: A | 行业: 77.39Z | 地址: 12 ALLEE THIBAUD DE CHAMPAGNE 77600 GUERMANTES"
"SIREN: 831165378 | CEREMONIES AND CO | 状态: A | 行业: 77.29Z | 地址: 12 ALLEE THIBAUD DE CHAMPAGNE 77600 GUERMANTES"
"SIREN: 898222898 | MATHELLE 2 | 状态: A | 行业: 68.20B | 地址: 12 ALLEE THIBAUD DE CHAMPAGNE 77600 GUERMANTES"
"SIREN: 521663641 | PAUL FARENC | 状态: A | 行业: 86.23Z | 地址: CENTRE DENTAIRE LES ARCEAUX 10 RUE PALADILHE 34000 MONTPELLIER"
②命令2（姓氏缩小）：`registry fr "Farenc"` 返回 FARENC 822169975(PEROLS) / 477592828(EYSINES) / 379043672(TOULOUSE) / OLIVIER FARENC 480925734 / STEPHANIE FARENC CLEVENOT 449679505，均为 状态 A。
③详情接口原始片段（recherche-entreprises.api.gouv.fr /search?q=<SIREN>）：
513905018：nom_complet="ANTOINE FARENC (CRISTAL MERIBEL)", nature_juridique=1000, categorie_entreprise=PME, date_creation=2009-08-01, etat_administratif=A, siege.siret=51390501800026, dirigeants=[{'nom':'FARENC','prenoms':'ANTOINE','annee_de_naissance':'1980','date_de_naissance':'1980-03','type_dirigeant':'personne physique'}]。
898222898：nom_complet="MATHELLE 2", nature_juridique=6540, date_creation=2021-04-12, etat=A, dirigeants=[{'nom':'FARENC','prenoms':'ANTOINE','annee_de_naissance':'1980','qualite':'Gérant et associé indéfiniment responsable'},{'nom':'FARENC (ROL-TANGUY)','prenoms':'AUDE MARIANNE','annee_de_naissance':'1979','qualite':'Associé indéfiniment responsable'}]。
531307064(9CUBE) dirigeants=[('ANTOINE','FARENC','1980','Président de SAS')]；831165378(CEREMONIES AND CO) dirigeants=[('ANTOINE JEROME','FARENC','1980','Président de SAS')]；820746006(MATHELLE) dirigeants=[('ANTOINE JEROME','FARENC','1980','Gérant et associé indéfiniment responsable'),...]；905018693(LES ROUAZES) dirigeants=[('ANTOINE JEROME','FARENC','1980','Président de SAS'),('AUDE MARIANNE','FARENC (ROL-TANGUY
```

## 五、风险与待核

- 本档案只做内部线索判断；未查到的字段一律留 [待核]，不得凭行业常识补全。
- 平台显示名与法定主体名分栏；主体冲突并列登记不择一。
- 标签待跟进后定：现有证据不足以判定客户类型/决策风格/需求状态，不硬贴。

## 六、实际使用的查询词

registry fr "Antoine Farenc" → registry fr "Farenc" → 逐个 SIREN 调 https://recherche-entreprises.api.gouv.fr/search?q=<SIREN>&per_page=3 取 dirigeants/nature_juridique/date_creation/etat → per_page=25 全量列举 "Farenc" 与 "Antoine Farenc" → 辅助 Bing 网页检索（结果失真，弃用）。工作目录：d:\MyData\projects\01-活跃项目\07_外贸业务；工具：d:\MyData\projects\01-活跃项目\07_外贸业务\tools\10_通用工具\osint_lookup.py。口径文件：d:\MyData\projects\01-活跃项目\07_外贸业务\.codebuddy\skills\customer-profile-standard\SKILL.md（S2 四类必含 / 平台显示名≠法定主体名分栏 / 主体冲突并列不择一 / OSINT 不外发）。注：用户明确说「启动电机的内容我选择错了你不要被干扰」，本轮未读取或参考任何启动电机相关材料。

## 七、跟进建议

- 首触前先由业务员核对后台公司名/邮箱域名；未确认主体前不用任何 registry 名称称呼对方。
- 下一步：TM 轻量问候 + 确认行业/采购方向，拿到公司全称或邮箱域名后再补一次 registry 精确查询。
