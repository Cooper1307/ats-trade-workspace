# 交接 · AccioWork · PU 承载轮主图与详情图

> 移交对象：AccioWork ｜ 移交日期：2026-11-03 ｜ 工作区：`D:\MyData\projects\01-活跃项目\07_外贸业务`
> 对象：`00_Inbox/2026年10月28日商品优化/03_PU承载轮_80x75-6204/`
> 出口主体：ATS INTERNATIONAL TRADING ｜ 业务：Cooper Chen

---

## 0. 一页总览

| 项 | 内容 |
| :--- | :--- |
| 任务 | 产出 6 张主图 + 5 张详情图（共 11 个图位），每个图位 2–3 个变体 |
| 核心约束 | **产品本体必须来自实拍原图**；AI 只做抠图、除尘、合成、排版，**不许凭空生成轮子** |
| 当前卡点 | 只有供应商白底图（带 `PEPSEN` 刻印），无自己实拍；三个尺寸未卡尺实测 |
| 交付目录 | `03_产出/图位/`（新建），按 §7 命名 |
| 验收 | §8 八条，逐条可复跑 |

## 1. 真值分层（写死，不许越线）

| 级别 | 内容 | AccioWork 能不能用 |
| :--- | :--- | :--- |
| 已证实 | 钢套 + PU 外圈结构；适配 6204 轴承位；用于电动托盘车/堆高车 | 可用于画面 |
| 待实测 | 外径 80 / 宽 75 / 内孔 47（草稿值，未卡尺） | **不得在图上标数字** |
| 未证实 | 硬度 95A；工作温度；芯材 45# 或 QT450-10 | **不得出现在任何图上** |
| 禁止 | 博盛官网参数、¥220 那款半导设备轮、任何别款轮的照片 | **不得用作素材** |

**一句话**：图里能画结构，不能标数字；数字等实测。

## 2. 需要你（用户）先给的三样

1. **实物原图 ≥6 张**：正面、45°、内孔正对、轮面纹理、成对、包装（手机拍即可，白墙做背景）
2. **卡尺读数照片 3 张**：外径、宽度、内孔，读数入镜
3. **供应商原图**（若有）：单独放 `02_素材/供应商原图/`，未去标不得外发

> 只有第 3 样时，先做 M1 去标；M2–M6 与 D2 尺寸图无法完成。

## 3. 图位矩阵（11 位）

| 位 | 内容 | 生成方式 | 变体 |
| :-: | :--- | :--- | :-: |
| M1 | 白底正面整轮 | 实拍 → 抠白底 | 3（正视 / 微俯 / 微仰） |
| M2 | 45° 侧视（显宽度） | 实拍 → 抠白底 | 2（左前 45° / 右前 45°） |
| M3 | 钢套内孔特写 | 实拍 | 2（正对孔口 / 斜 15°） |
| M4 | 轮面纹理特写 | 实拍 | 2（侧光 / 顶光） |
| M5 | 成对展示 | 实拍合成 | 2（并排 / 前后错位） |
| M6 | 包装（单只 + 整箱） | 实拍 | 2（开箱 / 合箱） |
| D1 | 参数图 Specifications | 矢量排版（PIL） | 1 |
| D2 | 尺寸图（外径/宽度/内孔三标线） | 矢量排版 | 1（**待实测**） |
| D3 | 细节图（轮芯结合面、倒角） | 实拍微距 | 2 |
| D4 | 场景图（装在电动托盘车上） | 实拍 + 合成 | 2（仓内 / 月台） |
| D5 | 包装与装箱图 | 实拍 | 1 |

合计：主图 13 个变体 + 详情 8 个 = **21 张候选**，挑 11 张交付。

## 4. 要「更多素材」的正确问法（变体矩阵）

不要写「多给我几张」，要按维度下组合。每个组合只改一个变量，模型才不会改形。

| 维度 | 取值 | 说明 |
| :--- | :--- | :--- |
| 角度 | 正视 / 45° / 15° 俯 / 内孔正对 | 一次只换角度 |
| 背景 | 纯白 / 浅灰渐变 / 仓储虚景 / 木质台面 | 主图只用纯白，场景图可用后两者 |
| 组合 | 单只 / 成对 / 与轴承并排 / 与旧轮对比 | 「与旧轮对比」需买家提供旧轮图 |
| 信息层 | 无字 / 尺寸标线 / 参数条 | 主图必须无字；信息层只进详情图 |

**规则**：一次投喂一张原图 + 一条指令；改两个变量以上，形变概率翻倍。

## 5. 逐图英文指令（复制即用）

### M1 白底正面

```
Edit the uploaded photo of a polyurethane band wheel.
Remove the background and place the wheel on pure white (#FFFFFF), seamless, no horizon line.
Keep the wheel shape, bore, tread pattern, colour and surface texture exactly as photographed.
Add only a soft contact shadow. Do not add text, logo, watermark, border or extra objects.
Do not change proportions. Output 1:1, 2000 x 2000 px, sRGB, PNG.
```

### M2 45° 侧视

```
Same wheel, same lighting. Rotate the point of view to a 45-degree front-side angle so the width of the wheel is clearly visible.
Keep the wheel identical: same bore, same tread, same colour, no added or removed features.
Pure white background, soft contact shadow only. No text, no logo. Output 1:1, 2000 x 2000 px.
```

### M3 内孔特写

```
Crop to the steel hub bore and fill the frame with it, showing the machined inner surface and the chamfer.
Keep the bore diameter proportion exactly as in the original photo. Do not straighten or enlarge the bore.
Neutral white background, soft even light. No text, no dimensions, no arrows. Output 1:1, 2000 x 2000 px.
```

### M4 轮面纹理

```
Macro shot of the polyurethane tread surface, raking side light to reveal texture.
Keep the actual surface texture; do not smooth it, do not add grain, do not change colour.
Background white or very light grey. No text. Output 1:1, 2000 x 2000 px.
```

### M5 成对

```
Place two identical wheels in one frame: one upright, one slightly behind and offset.
Both wheels must come from the uploaded photo, unchanged in shape and colour.
Pure white background, soft shadows. No text, no packaging, no logo. Output 1:1, 2000 x 2000 px.
```

### M6 包装

```
Show the packed carton next to one loose wheel, both from the uploaded photos.
Remove or blur any supplier brand, logo, phone number or address printed on the carton.
Neutral background, daylight. No text overlay. Output 1:1, 2000 x 2000 px.
```

### D3 细节

```
Close-up of the joint between the polyurethane tread and the steel core, plus the edge chamfer.
Keep the real surface; do not invent machining marks. White background. No text. 1:1, 2000 x 2000 px.
```

### D4 场景

```
Composite the wheel onto a clean warehouse floor with an electric pallet truck partially visible in the background.
The wheel must stay exactly as photographed. Blur the truck and remove every brand logo and text on it.
Neutral daylight, natural contact shadow. No added text on the image. 1:1, 2000 x 2000 px.
```

### 去标专用（供应商图先过这一步）

```
Remove the embossed "PEPSEN" lettering on the upper-left area of the PU face completely,
rebuilding the surface so no outline, shadow or residue remains.
Remove the "95A" marking on the upper-right area as well.
Keep the wheel shape, hub bore, texture, colour and lighting exactly as photographed.
Do not add text, logo or watermark. Output PNG, 2000 x 2000 px, white background.
```

## 6. 平台与合规硬约束

| 项 | 要求 |
| :--- | :--- |
| 尺寸 | 正方形 1:1，>640×640，建议 1000×1000；单张 ≤5M |
| 主图文字 | **零文字**（机器质检按文字覆盖率降权） |
| 品牌 | 图中不得出现 Heli / Hangcha / EP / Noblelift / PEPSEN 等他人标识 |
| 水印 | 不得有任何水印、二维码、联系方式 |
| 定招要求 | 首图须与主题图商品主体相似（钢套 PU 实心轮），否则征品不过 |
| 背景 | 主图纯白不透明；详情图可用浅灰或场景 |

## 7. 命名与交付结构

```
03_产出/图位/
├── ATS-PUW8075-6204_主图01_白底正面_v1.png
├── ATS-PUW8075-6204_主图02_45度_v1.png
├── ATS-PUW8075-6204_主图03_内孔_v1.png
├── ATS-PUW8075-6204_主图04_轮面_v1.png
├── ATS-PUW8075-6204_主图05_成对_v1.png
├── ATS-PUW8075-6204_主图06_包装_v1.png
├── ATS-PUW8075-6204_详情D1_参数图_v1.png
├── ATS-PUW8075-6204_详情D2_尺寸图_v1.png
├── ATS-PUW8075-6204_详情D3_细节_v1.png
├── ATS-PUW8075-6204_详情D4_场景_v1.png
└── ATS-PUW8075-6204_详情D5_装箱_v1.png
```

每个变体加 `_v1/_v2`，**不要覆盖**。交付时附一张 `图位对照.md`：文件名 → 用了哪张原图 → 做了什么 → 是否改形（必须为「否」）。

## 8. 验收清单（逐条打勾）

- [ ] 1:1，≥1000 px，≤5M
- [ ] 背景纯白无接缝，无硬阴影
- [ ] 图中零文字、零 Logo、零水印
- [ ] 内孔大小与实物一致（拿 M3 与卡尺照比对）
- [ ] 轮缘无磨平、无变形、无「AI 圆」
- [ ] 六张主图同一视角体系、同一色温
- [ ] D2 尺寸图的三个数字**与实测一致**，未实测不出图
- [ ] 场景图里车身无品牌标识

## 9. 分批与回退

1. **第一批只做 M1 三个变体**，验收通过再往下。
2. 每批附对照说明；形变即返工，不接受「看起来差不多」。
3. 原图永不覆盖，产出全部另存。
4. 参数图（D1）与尺寸图（D2）**在三个尺寸实测前不落版**，只做版式模板。

## 10. 可直接粘贴给 AccioWork 的总指令

```
You are producing product images for an Alibaba.com listing of a polyurethane band wheel
(steel hub with 6204 bearing seat, PU tread, for 1.5 ton electric pallet trucks).

Rules, non-negotiable:
1. The wheel itself must come from the uploaded real photo. Never generate a wheel from text.
2. Only one variable per edit: angle, background, composite, or layout. Never two at once.
3. Never add text, logos, watermarks, borders, badges or dimension arrows to any main image.
4. Never change the bore size, the tread pattern, the wheel proportions or the colour.
5. Remove any supplier branding (e.g. PEPSEN) and any hardness marking before delivery.
6. Output square 1:1, 2000 x 2000 px, sRGB, PNG, plus a 1000 x 1000 px version.

Deliver in batches: first M1 (three angle variants), wait for approval, then continue.
For each file report: source photo used, operation performed, and confirm "shape unchanged: yes".
If a required source photo is missing, stop and ask instead of inventing one.
```

中文要点：轮子只能来自原图；一次只改一个变量；主图零文字零 Logo；不改内孔与比例；先去标；先交 M1 三变体验收再往下；缺原图就停下来问。
