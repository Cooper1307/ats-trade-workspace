# 三语术语对照与禁用词清单

> 用途：写 PI / 报价单 / 邮件 / 商详时逐项照抄，避免同一概念在一份文件里出现两种说法。
> 维护：新增产品线或新客户国别时在本表追加行；改判标准要写进对应单证的断言（哨兵），防止回潮。

## 1. 单证核心字段（EN / ES / 中文）

| 中文 | 英文（EN 件用） | 西语（ES 件用） | 备注 |
| :--- | :--- | :--- | :--- |
| 交货条件 | DAP \<place\> (Incoterms 2020) | DAP \<lugar\> (Incoterms 2020) | 到门写具体地址与邮编；不写"门到门包清关" |
| 关税与增值税 | Duty and VAT: buyer (NIT …) | Aranceles e IVA: comprador (NIT …) | DAP 下必写；不写 "customs clearance included" |
| 空运（门到门） | Air freight, door to door | Flete aéreo puerta a puerta | 不写 "priority expedited dedicated channel" |
| 计费重量 | billed 43 kg | 43 kg facturables | 材积用 "vol." / "volumétrico" |
| 一箱 | one carton | una caja | 不写 "consolidated reinforced bale" |
| 不打木箱 | no wooden crate | sin caja de madera | 加一句 "airline rule" / "regla de la aerolínea" 解释动机 |
| 运费封顶 | Fixed price: no extra freight charge after shipment | Precio cerrado: sin cobros adicionales después del envío | 这是买家最在意的承诺，必须留 |
| 保险费 | all-risk air transit insurance | seguro aéreo todo riesgo | 保费与首单结转要拆明金额 |
| 上单结转 | balance from Order 1 (PI-…) | saldo de la Orden 1 (PI-…) | 不写 "adjustment" 这种含糊词 |
| 交期（出库） | 2–3 working days to dispatch after payment | 2 a 3 días hábiles para despachar tras el pago | 平台窗口另用一句解释防超时 |
| 门到门时效 | about 10–18 working days, subject to flights and customs | unos 10 a 18 días hábiles, sujeto a vuelos y aduana | 必须带限定语 |
| 技术资料 | factory drawings within our current technical scope | planos dentro de nuestro alcance técnico actual | 不给"全套源文件/无限支持" |
| 全检 | inspected before packing | revisado antes del embalaje | 不写 "100% dimensional & alignment verification" 堆叠 |
| 形式发票 | Proforma Invoice (PI) | Factura Proforma | |
| 商业发票 | Commercial Invoice (CI) | Factura Comercial | |
| 报价单 | Quotation | Cotización | |
| 定金 / 尾款 | deposit / balance | anticipo / saldo | |
| 保修 | warranty (12 months) | garantía (12 meses) | 与知识库统一口径一致 |
| HS 编码 | HS Code (for reference) | Partida arancelaria (ref.) | 只作参考标注 |
| 毛重 / 净重 | gross / net weight | peso bruto / neto | |
| 材质 | die-cast aluminum / galvanized steel | aluminio fundido / acero galvanizado | |
| 型号 | model / part no. | modelo / n.º de pieza | 原厂型号敏感时改 ATS 代号（见 `smart-model-desensitization`） |

## 2. 语域与人称

| 场景 | 英文 | 西语 | 中文 |
| :--- | :--- | :--- | :--- |
| PI / 报价单 | 第三人称 + 对客直呼 "your workshop" | 正式 `usted`（`su taller`），不用 `tú` | 「买方」为主，可夹「您」 |
| 商务邮件 | 简洁礼貌，不堆客气话 | `Estimado <nombre>:` + 短段 | 对客不用「尊敬的」开头 |
| WhatsApp / IM | 小写随手体（见 `b2b-casual-mobile-texting`） | 同 | 短句 + 少标点 |
| 商详 / 卖点 | 名词短语 + 具体参数 | 同 | 短句，不写形容词堆 |

## 3. 禁用词（写进断言，回潮即报错）

### 英文
`Consignee` · `statutory` · `pursuant to` · `hereinafter` · `whereas` · `thereof` · `in witness whereof` · `fortified` · `Dispatch Protocol` · `utilize` · `commence` · `terminate` · `prior to` · `in the event that` · `as per` · `kindly` · `robust` · `seamless` · `leverage` · `state-of-the-art` · `best-in-class` · `cutting-edge` · `delve`

### 西语
`consignatario` · `en virtud de` · `por medio de la presente` · `a los efectos de` · `previo a` · `a fin de` · `de cara a` · `con el objetivo de` · `asimismo` · `cabe destacar` · `es importante señalar` · `demarcación` · `guacales` · `Pasarela` · `Peldaño de aleación` · `robusto` · `sinergia`

### 中文
`特此` · `兹` · `鉴于` · `为荷` · `敬请` · `赋能` · `闭环` · `抓手` · `生态位` · `全方位` · `一站式`（非真一站式时） · `极致` · `倾力打造` · `深度融合`

## 4. 允许保留的例外

| 词 | 允许条件 |
| :--- | :--- |
| `100% advance payment` / `100% anticipado` | 付款方式的事实描述 |
| `100% inspection` / `100% revisado` | 确有此检验动作，且不与"零缺陷"等结果承诺连用 |
| `guarantee` | 仅用于我方确实兜底的商务安排（如"运费封顶"），且已过 `commitment-guard` |
| 品牌词 / 客户指定术语 | 客户合同原文用语优先，但需在文中首次出现处给一句解释 |

## 5. 检验方式

- 静态：`scripts/copy_lint.py` 扫禁用词、超长句、术语混用、双语混排；
- 动态：单证导出脚本的 `MUST_NOT` 哨兵（如 `tools/export_pi_pdf.py` 的 `PI_R2_MUST_NOT`）把禁用词写死；
- 交付：`tools/gate_co01_order2.py` 之类的门禁脚本对成品 PDF 再扫一遍。
