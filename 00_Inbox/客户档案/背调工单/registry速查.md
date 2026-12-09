# 背调工单 · 各国官方工商登记入口速查

> 建立：2026-12-03 · 最后校验：20261204
> 用途：客户工商背调第一入口。**入口地址属联网前整理，使用前须实测打开一次**（web-verify 规矩）；查到的法定主体/注册号/状态写进档案「工商」段并注日期。
> 规矩：查不到 = 档案写「registry未命中[待核]」，**不得用行业常识脑补法定主体**（S2硬规则）。

## 〇、本机实测的通道状态（2026-12-04，必读）

**通用搜索引擎在本机出口下全部不可用**：Bing / Google / DuckDuckGo / Yandex / Ecosia / Qwant / Swisscows / Startpage / Mojeek / Yep，以及 5 个公共 SearXNG 实例与 4get 元搜索——返回的都是**与查询词无关的随机结果**（出口被缓存污染/劫持），带 cookie、加随机参数、换 UA 均无效。
→ **结论：背调必须走官方 registry 直查，不要依赖搜索引擎。**

**实测可用的官方通道**（`tools/10_通用工具/osint_lookup.py registry <国码> "<公司名>"`）：

| 国码 | 国家 | 通道 | 数据质量 |
|---|---|---|---|
| `uk` | 英国 | Companies House 官方搜索页 | ★★★ 公司号+法定名+状态，免费 |
| `fr` | 法国 | recherche-entreprises.api.gouv.fr | ★★★ SIREN+状态+NAF+地址，JSON |
| `no` | 挪威 | data.brreg.no 开放API | ★★★ 组织号+地址 |
| `fi` | 芬兰 | avoindata.prh.fi 开放API | ★★☆ BusinessID+名称+状态 |
| `it` | 意大利 | registroimprese.it（JS渲染，抓取受限） | ★☆☆ 需人工核 |
| `kr` | 韩国 | DART 官方 | ★★☆ 上市公司为主 |
| `ch` | 瑞士 | Zefix 官方 | ★★☆ |
| `si` | 斯洛文尼亚 | PIRS 官方 | ★★☆ |
| `sg` | 新加坡 | ACRA bizfile（需人工） | ★☆☆ |
| `my` | 马来西亚 | SSM（需人工） | ★☆☆ |
| `us-ca` | 美国加州 | bizfileonline.sos.ca.gov（需人工） | ★☆☆ |

**已实测不可用**（勿再试）：IT impresa.it/registroimprese API、CZ ARES API、DK cvrapi(403)、PL KRS API、NL KVK(403)、ES registro mercantil、US 州库(Sunbiz等 403/EOF)、AU ABN、BR CNPJ 官方、IN MCA、CN gsxt、MX SAT、DE handelsregister、AT firmenbuch、PT ePortugal、RO onrc、HR/BA 商业登记等。

**SSL 报错说明**：`UNEXPECTED_EOF` 多为出口代理中断（重试无效），`CERTIFICATE_VERIFY_FAILED` 已在工具内自动降级为不校验证书。

## 一、各国官方入口（供人工查 / 工具未收录时用）

| 国家/地区 | 免费官方入口 | 查什么 | 备注 |
|---|---|---|---|
| 美国 | 州务卿办公室网站（如 Florida Sunbiz / Texas SOSDirect / NY DOS）+ SAM.gov（联邦实体） | 州注册、存续状态、注册代理人 | 美国无全国统一库，先按州查；个人名无公司先猜州=收货州 |
| 意大利 | registroimprese.it（ chambers of commerce 官方注册局） | 法定主体名、VAT(P.IVA)、地址、法人 | 免费搜索；名册里 Liliana 那条已有税号可直查 |
| 中国 | 国家企业信用信息公示系统 gsxt.gov.cn | 存续、法定代表人、经营范围 | 需滑块验证，浏览器通道正好 |
| 法国 | infogreffe.fr / annuaire-entreprises.api.gouv（数据开放接口 recherche-entreprises.api.gouv.fr） | SIREN/SIRET、法人、NAF码 | API 可直连免登录 |
| 德国 | handelsregister.de（联邦公报网）+ Unternehmensregister | HRB号、州法院、董事 | 搜索免费，详情部分收费 |
| 英国 | find-and-update.company-information.service.gov.uk | Companies House 全套：状态、 officers、SIC | 最好查，免费无验证 |
| 加拿大 | 省级库（安大略 Ontario Business Registry / BC BC Registries）+ MasterData.ca(半官方聚合) | 联邦/省注册号、状态 | 省分治；先按省查 |
| 印度尼西亚 |ahu.go.id（法律部 AHU Online） | PT/CV 主体、董事 | 加载慢；个体户（非PT）可能无记录→标[待核] |
| 新加坡 | bizfile.gov.sg（ACRA） | UEN、主体类型、状态 | 免费搜索，Detail 收 S$5.5 |
| 西班牙 | registro.mercantil.es 免费搜索 + 各商会 | B码、董事 | 深度信息收费 |
| 墨西哥 | SIGER（psm.economia.gob.mx）+ RFC 验证 SAT | 商业公告、RFC | RFC 属税号，查到也只进档案不外发 |
| 波兰 | krs-pobierod.cidg.gov.pl / rejestr.io.gov.pl（免费 KRS API） | KRS号、 zarząd | API 好用 |
| 荷兰 | kvk.nl 搜索（Basic Register 免费条目） | KVK号、活动 | 详情收费，免费层够判存续 |
| 巴西 | cnpj.receita.fazenda 官方 CNPJ 免费查询 | CNPJ、地址、CNAE行业码 | 个体 MEI 也能查 |
| 泰国 | datawarehouse.dbd.go.id（DBD） | 注册号、资本、董事 | 英文界面 |
| 印度 | mca.gov.in MCA21（公司）+ Udyam（小微） | CIN/GST | 个人买家大概率无记录→[待核] |
| 墨西哥/南美西语区 | 见墨西哥行 + 各国 PSE/SII | — | 先企业名后缀（S.A./S.R.L.）判是否有主体 |
| 非洲葡语/法语区（安哥拉/塞内加尔等） | 无稳定免费库 | — | 直接判「registry不可达[待核]」，用平台行为+社媒替代 |

## 替代信号（小国/个体户官方库查不到时，按序降级）
1. 谷歌地图/ Maps 条目 + 官网（域名 whois 年龄）
2. LinkedIn 公司页（人数、行业）
3. Facebook/Instagram 本地商铺页（葡语/法语区常见）
4. 行业目录（门窗类：美国 IFA/IGCC 会员名录；意大利 InfissoSerramento 展商库）
5. 全查无 → 档案标「主体无公开痕迹，个人/极小微 [待核]」，跟进策略降级为小单试单

## 用法
- 每客户档案头部「数据来源」列：`registry名 + 查询日 + 命中/未命中`
- 与平台显示名不一致的法定主体 → 并列登记，进待核清单（S2硬规则）
