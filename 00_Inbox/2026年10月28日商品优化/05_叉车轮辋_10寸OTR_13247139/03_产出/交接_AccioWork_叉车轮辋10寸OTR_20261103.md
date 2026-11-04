# 交接 · AccioWork · 叉车钢制轮辋 10 寸 · 图片生成 + 批量上品

> **移交对象**：AccioWork ｜ **移交日期**：2026-11-03 ｜ **工作区**：`D:\MyData\projects\01-活跃项目\07_外贸业务`
> **商品目录**：`00_Inbox/2026年10月28日商品优化/05_叉车轮辋_10寸OTR_13247139/`
> **出口主体**：ATS INTERNATIONAL TRADING ｜ **业务**：Cooper Chen
> **配套文件**：
> - `03_产出/批量上品_叉车轮辋10寸OTR_20261103.xlsx`（4 个 sheet：填报卡 / 批量导入 / 图片清单 / 待核清单）
> - `03_产出/方案_叉车轮辋10寸OTR_后台优化_20261103.md`（逐字段正本）
> - `03_产出/清单_叉车轮辋10寸OTR_图位与改图指令_20261103.md`（图位与拍摄清单）
> - `03_产出/核验表_叉车轮辋10寸OTR_13247139_20261103.md`（事实边界）

---

## 0. 一页总览

| 项 | 内容 |
| :--- | :--- |
| 任务 | 产出 **6 张主图 + 5 张详情图**（11 个图位），每图位 1–3 个变体 |
| 对象 | 叉车钢制轮辋，10 英寸，轮辋规格 `5.00-10` 与 `6.50-10` 两个 |
| **当前硬阻塞** | **平台侧 0 张图，且我方无任何实拍原图** |
| 唯一现在就能交付的图位 | **D1 参数图**（参数已锁定，不依赖实拍） |
| 核心约束 | 产品本体只能来自实拍；AI 只做抠白底、除尘、抹标、排版，**不许生成轮辋本体** |
| 交付目录 | `03_产出/图位/` |
| 命名 | 见 §6，严格照用，Excel「03_图片清单」里已列目标文件名 |

### 0.1 今天就能做的（不依赖任何新素材）

1. **D1 参数图**（用 §5.7 的指令，参数值已定）；
2. **D1 / D2 / D3 三套版式模板**（后续品直接套，见 §5.8）；
3. **图片命名与目录骨架**（§6）。

### 0.2 必须等用户给素材才能做的

M1–M6 全部、D3–D5。原因：**没有实拍原图**，任何「生成」都会造成买家收到实物时图文不符。

---

## 1. 真值分层（写死，不许越线）

| 级别 | 内容 | AccioWork 能不能用 |
| :--- | :--- | :--- |
| 已证实（快照原文） | 钢制轮辋；10 英寸；规格 `5.00-10`、`6.5-10`；载荷 1000 kg（采集值）；按件卖；产地山东 | 可用于画面与参数图 |
| 待实测 | 单只净重、带包装毛重、三边、螺栓孔中心距、孔数、轮辋宽度 | **不得在图上标数字** |
| 未证实 | 硬度、材质牌号、表面处理工艺、是否含轴承、适配吨位 | **不得出现在任何图上** |
| **禁止使用** | ① 定招主题原图（平台明文禁止）② 上游工厂名 `HUA MEI` ③ 任何别款轮辋的照片 ④ AI 生成的轮辋本体 | **一律不得出现在交付物里** |

**一句话**：能画结构，不能标数字；数字等实测。厂名与主题图一个字、一个像素都不许带。

---

## 2. 需要用户先给的三样

| # | 素材 | 规格 | 对应图位 |
| :-: | :--- | :--- | :--- |
| 1 | **轮辋实拍原图 ≥6 张** | 手机拍即可，纯白墙做背景；正俯、45°、螺栓孔正对、焊缝微距、两只同框、包装 | M1–M6、D3–D5 |
| 2 | **卡尺与卷尺读数照 3 张** | 轮辋直径、轮辋宽度、螺栓孔中心距，读数入镜 | D2 |
| 3 | **两个规格各一只实物** | `5.00-10` 与 `6.50-10` 若是两个 SKU，需分别拍 | M5 |

> 只有第 1 样时，可完成 M1–M6 + D3–D5，D2 仍缺数字。
> 三样全无时，只交付 D1 与模板。

---

## 3. 图位矩阵（11 位）

| 位 | 内容 | 生成方式 | 变体 | 状态 |
| :-: | :--- | :--- | :-: | :-: |
| M1 | 轮辋正面白底全图 | 实拍 → 抠白底 | 3（正俯 / 微俯 / 微仰） | 待实拍 |
| M2 | 45° 侧视（露轮辋深度） | 实拍 → 抠白底 | 2（左前 / 右前） | 待实拍 |
| M3 | 螺栓孔与安装面特写 | 实拍 → 抠白底 | 2（正对 / 斜 15°） | 待实拍 |
| M4 | 焊缝与涂装特写 | 实拍 → 抠白底 | 2（侧光 / 顶光） | 待实拍 |
| M5 | 两规格同框 | 实拍合成 | 2（并排 / 前后错位） | 待实拍 |
| M6 | 包装状态 | 实拍 → 抠白底 | 2（单只 / 整托） | 待实拍 |
| D1 | 参数图 Specifications | 矢量排版（PIL / SVG） | 1 | **现在可做** |
| D2 | 尺寸图 Dimensions | 矢量排版 | 1 | 待实测 |
| D3 | 细节三宫格 | 实拍 + 排版 | 2 | 待实拍 |
| D4 | 场景图（装车） | 实拍 + 合成 | 2（仓内 / 月台） | 待实拍 |
| D5 | 包装与装箱（三段式） | 实拍 + 排版 | 1 | 待实拍 |

合计候选 20 张，挑 11 张交付。

**M1 是定招判定项**：平台看「首图与主题图商品主体是否相似」。主题是钢制轮辋，首图必须是同结构的轮辋本体，不能放叉车整车、不能放示意图、不能放拼图。

---

## 4. 变体矩阵（要更多素材时的正确问法）

不要写「多给我几张」，要按维度下组合，每次只改一个变量：

| 维度 | 取值 | 说明 |
| :--- | :--- | :--- |
| 角度 | 正俯 / 45° / 15° 俯 / 孔口正对 | 一次只换角度 |
| 背景 | 纯白 / 浅灰渐变 / 仓储虚景 / 木台面 | 主图只用纯白 |
| 组合 | 单只 / 成对 / 与螺栓并排 / 两规格对比 | 对比需两只实物 |
| 信息层 | 无字 / 尺寸标线 / 参数条 | 主图必须无字 |

**规则**：一次一张原图 + 一条指令。改两个变量以上，形变概率翻倍。

---

## 5. 逐图英文指令（复制即用）

### 5.1 通用白底（M1 / M2 / M5 / M6）

```
Clean product photo of a steel forklift rim on a pure white background (#FFFFFF).
Keep the rim exactly as photographed: same shape, same number of bolt holes, same paint finish, no added parts.
Remove the original background completely, including shadows and floor reflections, then add a soft contact shadow only.
Do not redraw, sharpen or stylize the metal surface. Do not add text, logo, watermark or border.
Output 2000x2000 px, 1:1, sRGB, JPEG, under 5 MB.
```

### 5.2 螺栓孔特写（M3）

```
Close-up product photo of the bolt hole circle on a steel forklift rim, pure white background (#FFFFFF).
Show the hole count, the chamfer on each hole and the flat mounting face clearly.
Keep every hole in the photographed position; do not add or move holes.
Even, soft lighting with no blown highlights on the machined surface.
Output 2000x2000 px, 1:1, sRGB, JPEG, under 5 MB.
```

### 5.3 焊缝与涂装（M4）

```
Macro product photo of the weld seam and paint finish on a steel forklift rim, pure white background (#FFFFFF).
Show weld bead regularity and paint coverage honestly; do not smooth the weld or make the paint look thicker than it is.
Side light to reveal surface texture. No colour grading, no HDR.
Output 2000x2000 px, 1:1, sRGB, JPEG, under 5 MB.
```

### 5.4 厂标与钢印抹除（M1–M5 通用，必须逐张执行）

```
Remove the embossed brand mark and any stamped numbers from the steel surface.
Rebuild the surface so it looks like plain painted steel: keep the original curvature, lighting gradient, paint texture and reflections.
Leave no ghost outline, no smudge, no blur patch, no cloned pattern.
Do not alter the rim shape, bolt holes or weld lines.
```

### 5.5 两规格同框（M5）

```
Two steel forklift rims side by side on a pure white background (#FFFFFF), front view, same camera distance, same lighting.
Both rims stand upright and touch the ground line at the same height.
Keep both rims exactly as photographed; do not stretch or resize either one.
No text, no labels, no arrows, no colour blocks.
Output 2000x2000 px, 1:1, sRGB, JPEG, under 5 MB.
```

### 5.6 场景图（D4）

```
Photo of a steel forklift rim mounted on an electric pallet truck, taken in a warehouse aisle.
The truck must show no brand logo, no nameplate text and no dealer sticker; if the shooting photo has them, remove them completely.
Keep the rim unaltered. Natural light, no heavy colour grading.
Output 2000x1500 px, sRGB, JPEG, under 5 MB.
```

### 5.7 参数图（D1，现在就能做）

```
Create a specification card, 2000x1500 px, pure white background, black text, one thin dividing line.
Title "Specifications" at top left.
Six rows, label left, value right:
Product: Steel Forklift Rim
Rim Diameter: 10 inch
Rim Size: 5.00-10 / 6.50-10
Material: Steel
Rated Load: 1000 kg per rim
Sold As: One piece
Use one sans-serif family, two weights only (regular and bold), all text left aligned, generous white space.
No icons, no gradients, no colour blocks, no decorative shapes, no shadows.
Text must be rendered as real text, not baked into a photo.
```

> 参数值只许用上面六个。**不许加**硬度、温度、材质牌号、适配吨位、孔数、孔距——这些都没实测。

### 5.8 版式模板（一次做好，后续品直接套）

| 模板 | 尺寸 | 结构 | 复用方式 |
| :--- | :--- | :--- | :--- |
| T-SPEC 参数图 | 2000×1500 | 标题 + 6 行两列表 | 换行数与数值即可 |
| T-DIM 尺寸图 | 2000×1500 | 正视线稿 + 三条尺寸线 + 孔距注记 | 换标线位置与数值 |
| T-DETAIL 细节三宫格 | 2000×1500 | 三等分竖版 + 单行说明 | 换三张图与说明 |

三套模板要求：同一字体家族、只用 regular / bold 两字重、全左对齐、细线分隔、无图标无渐变。

---

## 6. 目录与命名（严格照用）

```
03_产出/图位/
├── 01_源图/          用户实拍原片，原样存放，不改不覆盖
├── 02_中间件/        抠白底、抹标后的中间稿
├── 03_成图/
│   ├── M1_rim_white_2000.jpg
│   ├── M2_rim_45deg_2000.jpg
│   ├── M3_rim_bolthole_2000.jpg
│   ├── M4_rim_weld_2000.jpg
│   ├── M5_rim_two_sizes_2000.jpg
│   ├── M6_rim_packing_2000.jpg
│   ├── D1_spec_2000x1500.png
│   ├── D2_dimension_2000x1500.png
│   ├── D3_detail_2000x1500.png
│   ├── D4_scene_2000x1500.jpg
│   └── D5_packing_2000x1500.jpg
└── 04_验收/          验收记录与缩略图拼版
```

命名规则：`位_对象_角度或用途_尺寸.扩展名`。中文名、空格、`(1)`、`副本` 一律不许出现在成图里。

---

## 7. 交付规格

| 项 | 主图 | 详情图 |
| :--- | :--- | :--- |
| 尺寸 | 1000×1000 与 2000×2000 两版 | 宽 ≥1200 px，建议 2000×1500 |
| 比例 | 1:1 | 4:3 或自由 |
| 背景 | 纯白 `#FFFFFF` | 白或极浅灰 |
| 体积 | 单图 ≤5 MB | 单图 ≤5 MB |
| 格式 | JPEG（sRGB） | JPEG / PNG |
| 文字 | **无** | 允许，但必须是原生矢量文本 |
| 水印/边框/角标 | **无** | **无** |

---

## 8. 验收标准（逐条打勾，可复跑）

- [ ] 主图 ≥4 张，全部 1:1、纯白底、主体占比一致
- [ ] 无厂标、无钢印、无批次号、无水印、无二维码、无「SALE/HOT」角标
- [ ] 两个规格各自有图，不混用、不张冠李戴
- [ ] 尺寸图数值与实测一致；**未实测的图位不出图**
- [ ] 场景图内无他人品牌车标与铭牌
- [ ] 单图 ≤5 MB，主图长边 ≥1000 px
- [ ] 成图文件名与 Excel「03_图片清单」逐字一致
- [ ] 图片主体与标题、属性三处口径一致（同一只轮辋、同一规格）

---

## 9. 五条禁止（违反即退回）

1. **不许用定招主题原图**——平台明文禁止，且主题图带他人水印与刻印。
2. **不许用 AI 生成轮辋本体**——孔位、焊缝、涂装一旦变形，买家收货即投诉图文不符。
3. **不许把未实测尺寸画进图里**——画上去就是对外承诺，偏差会成「货不对板」证据。
4. **不许出现 `HUA MEI` 或任何上游工厂标识**——连残影都不许。
5. **不许改标题与参数口径**——文案已定稿并过门禁，图片只能跟随，不能反向影响文案。

---

## 10. 批量上品表怎么用

文件：`03_产出/批量上品_叉车轮辋10寸OTR_20261103.xlsx`

| Sheet | 给谁看 | 用法 |
| :--- | :--- | :--- |
| `01_填报卡` | 人 | 37 个字段逐行照抄；绿=可填、黄=待核、红=待实测/待裁定 |
| `02_批量导入` | 机器 | 一行一商品、一列一字段，供批量发布或脚本导入；表头须与平台模板核对后再导 |
| `03_图片清单` | AccioWork | 11 个图位的目标文件名与规格，成图按此命名 |
| `04_待核清单` | 用户 / 供应商 | 12 项阻塞，拿到才填 |

**纪律**：`02_批量导入` 里所有 `[待...]` 方括号占位**不得替换成猜的数字**。导入前先与平台模板表头逐列核对，列名不一致以平台为准。

---

## 11. 后续品处理顺序（一个一个来）

用户要求「先一个一个品处理」。按此顺序，**每品走完 §11.1 五步才开下一个**：

| 序 | 商品 | 目录 | 当前状态 | 主要缺口 |
| :-: | :--- | :--- | :--- | :--- |
| **1（本轮）** | 叉车钢制轮辋 10 寸 | `05_叉车轮辋_10寸OTR_13247139/` | 文案已定稿、Excel 已出、交接件即本文件 | 实拍原图、实测尺寸、证书、底价 |
| 2 | 电梯控制板 ATS-EC500 / FSZ | `01_控制板_ATS-EC500/` | 已有 5 份产出与部分实拍 | FSZ 接线图正本、毛重箱规、斜 45° 图 |
| 3 | 电动滑板车真空胎 9.5-2.50 | `02_滑板车胎_9.5-250/` | 已有后台优化方案 | ≥1000×1000 产品实拍原图 |
| 4 | 叉车 PU 承载轮 80×75 | `03_PU承载轮_80x75-6204/` | 已有 11 图位，T4 四张待放行 | 尺寸卡尺实测、底价 |
| 5 | 塞尔多瓦客户询盘商品 | `04_塞尔多瓦客户询盘/` | 未启动 | 是否纳入优化（待用户定） |

### 11.1 每品五步（固定动作）

1. **核事实**：读该品 `03_产出/核验表_*`，把「待核」逐条列进 Excel `04_待核清单`；
2. **填 Excel**：新建 `批量上品_<品名>_YYYYMMDD.xlsx`，复制本品的 4 个 sheet 结构；
3. **出图位**：套 T-SPEC / T-DIM / T-DETAIL 三套模板，只做参数已锁定的图；
4. **过门禁**：跑该品 `gate_copy.py`（无则从 05 复制改常量），全绿才交；
5. **写交接**：按本文件结构出 `交接_AccioWork_<品名>_YYYYMMDD.md`。

> **不要跨品并行**。每品都有各自的真值边界与禁用来源，混着做最容易把 A 品的参数写进 B 品的图。

---

## 12. 停在这里也要交代清楚

- 交付物落 `03_产出/图位/`，验收记录落 `04_验收/`。
- 每交付一批，同步 `05_叉车轮辋_10寸OTR_13247139/00_索引.md` 的产出列表。
- 任何图位因缺素材做不了，**在验收记录里写明缺什么、需要谁给**，不要用生成图顶上。
