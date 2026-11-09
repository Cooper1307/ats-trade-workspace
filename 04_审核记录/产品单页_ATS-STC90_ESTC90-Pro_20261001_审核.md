# 产品单页审核 · ATS-STC90 / ATS-ESTC90-Pro Scheda Prodotto IT-EN

> 审核日期口径：以素材批次日 20261001 计（依据 PDF 元数据 CreationDate 2026-10-01 与文件名，非模型推断）。
> 对象：
> 1. `01_原始素材/产品发布素材/2026年9月27日/处理后/ATS-STC90/ATS-STC90_Scheda_Prodotto_IT-EN_20261001.pdf`
> 2. `01_原始素材/产品发布素材/2026年9月27日/处理后/ATS-ESTC90-Pro/ATS-ESTC90-Pro_Scheda_Prodotto_IT-EN_20261001.pdf`
> 审核方式：pdftotext 全文本层提取 + pdftoppm 150dpi 全页目视 + 300dpi 局部复核 + pdfinfo 元数据检查。只审不改。
> 审核基准：用户白名单（数值）、`04_审核记录/05_经营与发品/01_联网核查/联网核查记录_20261001.md`（意语术语）、`rules/project_rules.md` F1~F3、`rules/trade-doc_rules.md` R6~R9。

## 一、结论

**需修改，暂不放行。** 无 P0 清关/结汇类硬伤（本物料不涉单证），但存在 **5 项 [!] 待核**（数值修饰符、超白名单数值、合规声明、公司英文名、WhatsApp 号码）须先闭环；另有若干意语地道度与 IT/EN 对称性问题（P1~P3 [建议]）。

## 二、反幻觉三查结论

| 断言类型 | 校验过程 | 结论 |
|---|---|---|
| 时间类 | PDF 元数据 CreationDate/ModDate = 2026-10-01（CST）；落款 `ATS-STC90 · 2026`、`ATS-ESTC90-Pro · 2026`；文件名 `_20261001`。三者互证。 | ✅ 通过 |
| 数值类 | STC90 数值全部提取比对：500 kg（×2 处）、82 kg、130 kg、2200×530×1730 mm、90° —— 均在白名单内；**45°（图注）不在白名单**；**"≈130 kg" 的 ≈ 为白名单外修饰符**。ESTC90 全文无任何 kg/伏特数值，仅 90°；`Portata · Alimentazione: Su richiesta` ✅。无金额/税率（无复算项）。 | ⚠️ 2 项待核 |
| 法规类 | `ISPM 15`（木箱检疫处理标准）为唯一法规性断言，本次无工厂熏蒸/热处理证明实证。 | ⚠️ [!] 待核 |

## 三、[!] 待核清单（放行前必须闭环）

| # | 级别 | 对象 | 原文锚点 | 问题 | 需要的动作 |
|---|---|---|---|---|---|
| 1 | P1 | STC90 | Imballo 行：`peso lordo ≈130 kg`（意/英两处） | 工厂实证为定值 130 kg，`≈` 为新增限定，按 F3 原值不动应删；若确为约数须经工厂确认 | 与工厂二选一：删 ≈，或确认后保留 |
| 2 | P1 | STC90 | 图注：`Ribaltamento assistito a 45° / Assisted tilting at 45°` | 45° 不在允许数值清单（白名单仅 90°） | 向工厂核实辅助翻转角度；若属实补入白名单，否则改文案 |
| 3 | P1 | STC90 | Imballo 行：`· ISPM 15` | 法规性合规声明，无实证不得对外宣称（编造认证零容忍） | 取得工厂 ISPM 15 处理证明后保留，否则删除 |
| 4 | P1 | 两份页脚 | `ATS International Trading Co., Ltd.` | 主数据英文名为 `ATS INTERNATIONAL TRADING`（无 Co., Ltd.），F1 逐字不一致 | 确认对外物料是否加 Co., Ltd.；确认后同步主数据，或改回主数据写法 |
| 5 | P1 | 两份页脚 | `WhatsApp (Italia) +39 328 931 5679`（且为二维码落点） | 该号为主数据中标注"旧号、待确认是否同一线路"的号码；官网当前号为 +39 393 980 8888。区号格式本身合规（R9 ✅） | **先定号，再实际扫码验证 QR 指向**；发布后不可改 |

## 四、意语逐句问题清单

**ATS-STC90**

| 原文锚点 | 问题 | 建议 | 级别 |
|---|---|---|---|
| `imballo ottimizzato per spedizioni mare` | 非地道，行业写法为 spedizioni marittime | `imballo ottimizzato per le spedizioni marittime` | P1 |
| `Cassa di legno` vs EN `Plywood crate` | 术语不对应：legno 泛指木材，plywood=compensato；两者取一 | IT `cassa in legno` + EN `wooden crate`；若实为胶合板则 IT 改 `cassa in compensato`（与工厂确认材质） | P2 |
| 栏目标题 `Pronto alla consegna · In stock` + 正文 `Disponibile in pronta consegna` | 同栏语义重复 | 正文直接切入运费卖点，如 `Imballo ottimizzato per le spedizioni marittime.` | P3 |
| `Sicurezza & Ergonomia` | 意语正文惯用连词 e，& 属英文排版习惯 | `Sicurezza ed Ergonomia` | P3 |
| `Scansiona per WhatsApp` | 生硬 | `Inquadra il codice per scrivere su WhatsApp` 或 `Contattaci su WhatsApp` | P3 |
| 图注 `Caricamento in verticale` | 已核为单数（文本层 bbox 确认），用法正确 | 无需修改 | ✅ |

**ATS-ESTC90-Pro**

| 原文锚点 | 问题 | 建议 | 级别 |
|---|---|---|---|
| `Stabilizzatori a vite per un blocco solido durante taglio e lucidatura` | ① `un blocco solido` 系英语 "solid lock" 直译，不地道；② `durante taglio e lucidatura` 缺冠词 | `per un bloccaggio saldo durante il taglio e la lucidatura` 或 `che bloccano saldamente il banco durante il taglio e la lucidatura` | P1 |
| 栏目标题 `Qualità da salone` | 歧义风险：`da salone` 在意语常联想美发/美容或家具（mobile da salone），石材机械语境易误读 | `Qualità da fiera` 或 `Livello professionale` | P3（用户裁定） |
| 图注 `Banco orizzontale` | 与 STC90 图注 `Banco di lavoro orizzontale` 不一致（同系列产品应统一） | 统一为 `Banco di lavoro orizzontale` | P3 |
| `Stabilizzatori a vite anti-ribaltamento`、`Profili in gomma bianca anti-traccia` | 硬件断言（防倾螺杆支腿、防痕胶条）不在已核查术语清单，未见工厂实证文件 | 与工厂确认一次配置描述属实 | P1 [建议] |
| `Fotografato presso una fiera internazionale di settore` | 事实性断言。照片背景可见 "Coverings / FABRICATOR STAGE" 展会标识，与表述自洽；但需确认：①照片确为实拍非渲染；②照片含第三方展会商标/展位设计，对外商用是否需授权 | 实拍证据 + 必要时取得展会方许可 | P1 [!] 待核 |
| 标题 `Carrello Ribaltabile Elettrico per Lastre` | 与联网核查记录定名一致 ✅；`attuatore lineare elettrico` 实证词 ✅ | 无需修改 | ✅ |

## 五、英语逐句问题清单

**两份共有**

| 原文锚点 | 问题 | 建议 | 级别 |
|---|---|---|---|
| 页脚公司名（同待核 #4） | 见上 | — | P1 |
| `Max Tan +86 159 2720 4010 · WhatsApp (Italia) +39 328 931 5679` | 号码待核（同上 #5）；格式/区号合规 | — | P1 |
| `Scan for WhatsApp` | 可接受；若意语侧改写需同步 | `Scan to chat on WhatsApp` | P3 |

**ATS-STC90**

| 原文锚点 | 问题 | 建议 | 级别 |
|---|---|---|---|
| `Ready to ship in sea-freight optimized crate` | 缺冠词且复合形容词连字符不完整 | `Ready to ship in a sea-freight-optimized crate.` 或 `...in a crate optimized for sea freight.` | P2 |
| `Heavy-duty polyurethane casters` | casters 为美式拼写（英式 castors）；欧洲市场常见英式。两种均正确，但两份物料须统一 | 统一一种拼写（保留美式亦可） | P3 |
| Imballo 行 EN `Plywood crate, gross ≈130 kg` | 与意语侧不对称：缺尺寸 2200×530×1730 mm 与 ISPM 15 | 补齐：`Wooden crate 2200×530×1730 mm · gross weight 130 kg · ISPM 15`（以待核 #1/#3 结论为准） | P2 |

**ATS-ESTC90-Pro**

| 原文锚点 | 问题 | 建议 | 级别 |
|---|---|---|---|
| 栏目标题 `Solo-operator` | 生硬搭配 | `One-person operation` | P2 |
| `Motorized 90° smooth tilting` | 语序欠自然 | `Smooth motorized 90° tilting` | P3 |
| 栏目标题 `Show-grade` | 非标准搭配，且与正文 `Professional grade` 语义重复 | `Trade-show grade` 或将标题改 `Trade-fair quality` 并精简正文 | P3 |
| `White non-marking rubber liners` | liners 与意语 `profili`（profiles）不对应；若实物为胶条垫 liners 成立，若为型材条应作 profiles | 与实物核对后统一 | P3 [建议] |

## 六、敏感信息复核（含易漏维度）

| 维度 | 结果 |
|---|---|
| 文本层（pdftotext 全量 + bbox，含隐藏文字层） | ✅ 仅公司自有联系方式（Max Tan 手机、意 WhatsApp 号，属营销物料应载信息）；无银行/SWIFT/账号/证件/客户数据/成本价命中 |
| PDF 元数据（pdfinfo） | ⚠️ Title 残留源文件名 `scheda_STC90.html` / `scheda_ESTC90.html`——不敏感但不专业，[建议] 发布前设为产品名；无 Custom Metadata / Metadata Stream / JavaScript / 表单 / 加密 ✓ |
| 图片内容（150dpi 全页目视） | ⚠️ 图片不可全扫，注明三项：① 车间照片中工人面部清晰入镜，对外投放前建议确认员工肖像使用授权；② ESTC90 照片含 "Coverings" 展会商标与展位设计（第三方知识产权）；③ QR 码目标 URL 无法从文件内核验，须实际扫码确认落点与定号一致 |
| 附件/注释/表单 | pdfinfo 显示 Form: none、无附件迹象 ✅ |

## 七、保留判定（不改项）

- 型号 `ATS-STC90` / `ATS-ESTC90-Pro`：仅出现允许型号 ✅；日期仅 `2026` ✅
- STC90 数值 500 kg / 82 kg / 2200×530×1730 mm / 90°：逐字与工厂实证一致 ✅
- ESTC90 `Su richiesta`（Portata · Alimentazione）✅，全篇无 kg/伏特数值 ✅
- 意语核心术语 `carrello ribaltabile per lastre` / `portata` / `attuatore lineare elettrico`：与联网核查记录一致 ✅
- 免责声明行（Dati tecnici indicativi…）为双语文全、措辞得体 ✅

## 八、落地清单（经确认后执行，本次未改文件）

1. 定 WhatsApp 号 → 扫码验证 QR → 两份页脚同步
2. `≈130 kg` → `130 kg`（或工厂确认约数）
3. `45°` 图注：工厂确认或改写
4. `ISPM 15`：实证保留 / 删除
5. 公司英文名与主数据统一（含是否 Co., Ltd.）
6. [建议] 批：spedizioni marittime / bloccaggio saldo + 冠词 / sea-freight-optimized crate / Solo-operator→One-person operation / Show-grade→Trade-show grade / IT-EN Imballo 行对称 / Qualità da fiera（用户裁定）/ Banco di lavoro 统一 / Title 元数据
7. 落地后复跑：数值白名单比对 + R6~R10 拼写/区号扫描 + 重新导出后二次比对（R10）

> 落地记录：本次为只审不改，未修改任何对外文件。
