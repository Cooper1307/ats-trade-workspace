---
name: supplier-anonymity-guard
description: 对外文件「源头厂家信息隔离」门禁。凡是要发给海外买家的 PDF / Excel / 图片 / 报价表 / 规格书 / PI / 邮件 / 文件名，在交付前必须过此门：文件名、文档标题、PDF 元数据、正文、页眉页脚、Excel 属性一律不得出现上游工厂的厂名（中/英/拼音）、厂址、联系人、电话、微信、源表行号，以及 "our supplier" / "factory price" / "factory list" 这类暴露第三方存在的措辞。触发词：外发文件、发给客户、不要体现厂家、不要出现供应商、脱敏、隔离、匿名化、封装成 skill。同时禁止把贸易商写成工厂（虚假宣传），一律用中性主体表述。
---

# Supplier Anonymity Guard · 源头厂家信息隔离

## 0. 一句宪法

**对外文件里只能出现一个主体：ATS。上游是谁，买家不该知道，也无权知道。**

买家一旦知道我们的上游厂，会发生三件事：绕单直采、拿厂价压我们、把我们的报价当成中间商的加价证据。这不是"怕"，是商业结构的基本隔离。

> 2026-10-29 事件：给摩尔多瓦买家 ALECO 出的型号总表文件名叫 `YEHANG_lift_table_range_20261029.pdf`
> —— **YEHANG 就是"业航"的拼音**。文件名一发出，等于把上游工厂直接递给买家。
> 同一份表的副标题还写着 "taken from **our supplier** price list"，双重暴露。

---

## 1. 七条红线（任一命中即不得外发）

| # | 红线 | 例 |
| :--- | :--- | :--- |
| R1 | 文件名 / 文件夹名含厂名或拼音 | `YEHANG_...pdf`、`业航报价.xlsx`、`yehang_spec` |
| R2 | 正文含 "our supplier" / "supplier price list" / "factory price" / "factory list" / "ex-works from factory" | 暴露存在第三方 |
| R3 | 厂址、厂联系人、厂电话、微信、微信二维码 | 具体街道、手机号、`130xxxxxxxx` |
| R4 | 源表位置编号 | "价格表第 26 行"、"Sheet1 第 52 行" |
| R5 | PDF / Excel / 图片 元数据里的作者、公司、标题 | WPS 默认作者、厂名 |
| R6 | 页眉页脚、水印、图片角标含厂标识 | 厂 logo、厂英文缩写 |
| R7 | 把贸易商写成工厂以规避 R2 | 见 §3 |

---

## 2. 标准替换写法

| 内部写法（禁） | 对外写法（用） |
| :--- | :--- |
| our supplier price list | （删除，不解释数据来源） |
| factory price / EXW factory | our works / our premises |
| confirmed by the factory | confirmed |
| 业航 / YEHANG / 河北某厂 | （完全删除） |
| 出厂价 ¥4,800 | EXW USD 1,248.28 |
| 价格表第 52 行 | （只进内部 manifest 的 `src` 字段） |
| 上海博盛 / 中领 / 柳丰 等 | （完全删除） |

**原则**：数据来源只进**内部真源文件**（manifest 的 `src`、成本表、核价表），一个字都不进对外件。可追溯性靠内部文件保证，不靠对外文件。

---

## 3. 不要为了躲 R2 而把自己写成工厂

很多人被要求"不要体现厂家"之后，下一步就写成 `our factory`、`manufactured in our plant`。
**这是把信息隔离问题换成了虚假宣传问题，更严重。**

| 情形 | 正确写法 |
| :--- | :--- |
| 我司是贸易商 | `our works` / `our warehouse` / `our premises` / `our production partners`（后一个仍偏暴露，尽量不用） |
| 客户问"你们是工厂吗" | 不主动否认也不主动承认，转成能力表述：`we control the specification, the inspection and the export documents` |
| 需要写生产地 | 写到**国家或大区**级：`EXW, China` / `Made for ATS in China` |

贸易商的身份不是弱点，回避它才制造风险。被买家查到"你说的工厂不是你的"，后果比一开始说清楚严重得多。

---

## 4. 外发前五步

```text
① 改文件名     ATS-<品类>-<型号>-<YYYYMMDD>.<ext>
② 清元数据     PDF: 重设 Title/Author；Excel: 作者与公司置空；图片: EXIF 清空
③ 扫正文       跑 scripts/anonymity_lint.py，红线词命中即改
④ 查版式       页眉页脚水印图角标，逐页目检
⑤ 复核         "如果买家拿这份文件去搜，能搜到我们上游吗？"
```

### 命名规范

```text
好：ATS-LT500-3M_Spec_20261029.pdf
    ATS_LiftTable_Range_20261029.pdf
坏：YEHANG_range.pdf / 业航报价_终版.pdf / 液压平台车2026.9月最新价格.xlsx
```

---

## 5. 附带脚本

```powershell
python .codebuddy\skills\supplier-anonymity-guard\scripts\anonymity_lint.py `
  --path "11_单据\<deal>" `
  --terms "业航,YEHANG,博盛,中领,柳丰"
```

- 扫**文件名 + 文本内容（html/md/json/txt/csv）+ PDF 元数据**
- 默认内置通用红线词：`our supplier`、`supplier price`、`factory price`、`factory list`、`ex-works from`、`our factory`、`出厂价`、`供应商`
- 退出码非 0 = 有命中，**不得外发**

---

## 6. 与其他技能的关系

| 技能 | 分工 |
| :--- | :--- |
| `verified-spec-delivery` | 管"数字有没有来源"；本技能管"来源能不能露" |
| `commercial-framing-guard` | 管"别把利润让出去"；本技能管"别把上游交出去" |
| `enterprise-entity-guard` | 管"我方主体写对"；本技能管"他方主体不出现" |
| `commitment-guard` | 管"别乱承诺" |
| `deal-folder-hygiene` | 内部目录可保留厂名，**但外发子目录必须干净** |

---

## 7. 自检四问

1. 文件名念给买家听，会暴露谁？
2. 正文里有没有一句话在暗示"我上面还有人"？
3. 把这份 PDF 拖进搜索引擎，能搜到上游吗？
4. 我有没有为了躲这条规则，把自己说成工厂？
