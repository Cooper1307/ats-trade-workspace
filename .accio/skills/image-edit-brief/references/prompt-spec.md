# 英文 image editing prompt 规范（prompt-spec）

> 本文件是英文 prompt 的**唯一格式与句式真源**。SKILL.md 只做路由，细颗粒度措辞在此。

## 1. 必备块顺序（严格照此排列）

```text
1  Task & source        —— 做什么 + 哪张图是底图
2  Region               —— 位置词 + 相对范围
3  Original text        —— 原文照抄（引号）
4  Replacement text     —— 目标文字（引号，含大小写与标点）
5  Typography           —— 字体 / 字号 / 字重 / 颜色 HEX / 对齐 / 行距
6  Treatment            —— 背景修补 / 留白 / 阴影 / 描边 / 融合
7  Preservation         —— Do not alter …
8  Overall quality      —— 全局美观与清晰度条款（canonical 块，整段复用）
9  Output constraint    —— 尺寸 / 比例 / 无截断 / 无鬼字
```

> 多区域合并规则：**同一图内区域相邻或连续** → 合并为一段，用 `Region A / Region B` 分段列；**图不同或区域分散** → 每图 / 每区独立成段。

## 2. 各块句式模板

### 2.1 Task & source

```text
Edit the provided image. Use <base_image_filename> as the base image; use <other_filename> only as a reference for the product, not as the canvas.
```

单图时：

```text
Edit the provided image directly — keep its original composition as the canvas.
```

### 2.2 Region

位置词（自上而下、自左而右选最近的组合）：

| 位置     | 英文                            |
| :------- | :------------------------------ |
| 左上     | upper-left corner               |
| 顶部居中 | top-center                      |
| 右上     | upper-right corner              |
| 左侧居中 | middle-left                     |
| 居中     | centered / center of the canvas |
| 右侧居中 | middle-right                    |
| 左下     | lower-left corner               |
| 底部居中 | bottom-center                   |
| 右下     | lower-right corner              |

相对范围三种写法（择一，**优先百分比**）：

```text
The region spans approximately the left 35% of the canvas width and the top 15% of the canvas height (x: 8%–42%, y: 6%–18% of the canvas).
```

```text
The region occupies the horizontal band from 60% to 95% of the canvas width, at 78%–92% of the canvas height.
```

```text
The region is centered at roughly (0.5 W, 0.12 H) with a width of about 30% and a height of about 8% of the canvas.
```

### 2.3 Original text

```text
The original text in this region reads: "<原文照抄>".
```

多处时逐条编号：

```text
Three text elements are present — (1) "<a>", (2) "<b>", (3) "<c>".
```

### 2.4 Replacement text

```text
Replace it with exactly: "<目标文字>". Preserve the exact capitalization and punctuation shown above — no added or dropped characters.
```

保留原文时：

```text
Keep the text exactly as: "<原文>". Do not translate, restyle, or re-typeset it.
```

### 2.5 Typography

```text
Typeset the new text in a <font_style> typeface — <weight>, <size>, <tracking/leading>, color <#HEX>, aligned <left|center|right>, with line spacing of <1.2×> the cap height.
```

词汇表：

| 维度     | 可用值（英文）                                                                                                                    |
| :------- | :-------------------------------------------------------------------------------------------------------------------------------- |
| 字体风格 | clean geometric sans-serif / grotesque sans-serif / humanist sans-serif / condensed industrial sans-serif / neo-grotesque / serif |
| 字重     | Light (300) · Regular (400) · Medium (500) · SemiBold (600) · Bold (700) · Black (900)                                       |
| 字号     | `~48 px`、`about 4.8% of the canvas width`、`equal to the original text size (≈<n> px)`                                    |
| 颜色     | `#RRGGBB`（主色）+ `#RRGGBB`（辅色 / 描边）                                                                                   |
| 对齐     | left-aligned / center-aligned / right-aligned / justified                                                                         |
| 行距     | `line spacing of 1.15–1.3×`；`tight leading (0.95×)` 用于大标题                                                            |
| 字距     | `normal tracking` / `slightly tightened tracking (-1%)` / `wide tracking for small caps (+8%)`                              |

> 原样照抄缺参时：**不要编造 HEX**。写 `match the original text's color sampled from the artwork (【待确认: provide HEX】)`。

### 2.6 Treatment

```text
Fill the vacated area by inpainting from the surrounding background so no ghosting, halo, or residue of the old text remains; keep the surrounding background texture and gradient continuous.
```

```text
Leave a clear margin of at least <n> px (about <n>% of the canvas) around the new text block; do not crowd it against the canvas edge or the product silhouette.
```

```text
Add a subtle drop shadow (0–2 px offset, 12–20% opacity, soft 3–6 px blur) consistent with the scene's light direction, so the text separates from the background without looking pasted on.
```

```text
For legibility over a busy background, add a 1–2 px stroke in <#HEX> (or a soft translucent plate in <#HEX> at 60–80% opacity) behind the text.
```

### 2.7 Preservation

```text
Do not alter anything outside the specified region(s): the product's geometry, proportions, materials, color, on-product nameplate text, model numbers, panel labels, the background, the lighting, and all other text must remain pixel-faithful to the source.
```

```text
Do not crop, rotate, stretch, or rescale the image.
```

### 2.8 Overall quality（canonical 块 — 整段原样复用）

```text
Overall quality requirements:
- Keep the layout balanced and the visual hierarchy clear; align the edited block to the existing grid and margins of the layout.
- Keep the color palette consistent with the image's dominant tone; sample supporting colors from the existing artwork instead of introducing new hues.
- Ensure no text truncation, clipping, overlap, or collision with other elements, and no text running into the canvas edge.
- Preserve the original resolution, aspect ratio, and sharpness — do not crop, stretch, upscale-blur, or add compression noise.
- If the subject is not sharp enough, restore clarity; if sharpening would introduce artifacts, halo, or garbled/gibberish characters (AI "ghost text"), then instead apply shallow depth of field, a soft defocus, or a clean erasure over that area so the flaw is not visible.
- Produce no garbled characters, wrong glyphs, mirrored letters, or typos; every glyph must be legible and orthographically correct.
- Keep the result photorealistic and consistent with the original scene's lighting, perspective, and material rendering.
```

### 2.9 Output constraint

```text
Output at the source image's exact aspect ratio and pixel dimensions (<W>×<H>); return a single image, not a collage or a side-by-side.
```

## 3. 单图模板（可直接套用）

```text
Edit the provided image directly — keep its original composition as the canvas.

Replace the text in the <位置> (<相对范围>). The original text in this region reads: "<原文>".
Replace it with exactly: "<新文字>". Preserve the exact capitalization and punctuation shown above.
Typeset it in a <字体风格> typeface — <字重>, <字号>, <对齐>, line spacing <行距>, color <#HEX>.

Fill the vacated area by inpainting from the surrounding background so no ghosting or residue remains.
Leave a clear margin of at least <n> px around the text block.
Add a subtle drop shadow consistent with the scene's light direction.

Do not alter anything outside the specified region: the product, its on-product nameplate and model text, the background, the lighting, and all other text must remain unchanged. Do not crop, rotate, stretch, or rescale the image.

<整段粘贴 2.8 的 Overall quality requirements>

Output at the source image's exact aspect ratio and pixel dimensions (<W>×<H>).
```

## 4. 书写纪律

- **一处一指令**：每个改动点独立可核对（区域 / 原文 / 新文 / 字体 / 处理）。
- **引号内即事实**：`"..."` 里的字符串必须逐字来自用户或图片，不得润色、不得补全。
- **禁用模糊词**：`beautiful` / `professional` / `better` 一律换成可执行描述（字号、颜色、间距、字重）。
- **禁写需看图才能确认的词**：模型不看图时，"这是主图/参数表/细节图"属猜测 → 标 `【待确认】`。
- **数值必须带单位与参照**：`48 px`、`4.8% of canvas width`、`1.2× leading`，不写"大一点"。

### 4.1 技术性禁写清单（违反即返工）

| 禁写                                                     | 原因                                                                           | 改成                                                                                 |
| :------------------------------------------------------- | :----------------------------------------------------------------------------- | :----------------------------------------------------------------------------------- |
| `Generate a new image…` / `Role & Goal: Generate…` | 基于现有照片改图写成 generate，执行方/工具会**直接重绘** → 机械结构失真 | `Edit the provided image directly — keep its original composition as the canvas.` |
| `36pt` / `13pt` 等 `pt` 字号                       | 1000px 画布上 36pt ≈ 48px，与坐标的 px 混用必错                               | 一律 `px`，必要时并列「≈ 画布宽度 4.8%」                                          |
| `300 DPI`                                              | DPI 只在印刷有意义，平台只认像素                                               | 删；或写 `sRGB, for web use`                                                       |
| `A or B` 式二选一（字体、画布尺寸）                    | 交付即卡住                                                                     | 锁死唯一值；画布二选一必须**按最终尺寸重算所有坐标**                           |
| 越界的 bbox 坐标                                         | 违反自己声明的留白                                                             | 坐标与留白自洽（主图 1000×1000 四周留白 ≥80px）                                    |
| 未经列归属确认就「删除原册某格」                         | 量纲只能推断类型，不能证明列归属                                               | 只标注 `[!] 待核`，等高清原册确认                                                  |

### 4.2 最小可读性（详情图尤其注意）

| 画布                                 | 正文字号         | 标题字号 | 说明                                                 |
| :----------------------------------- | :--------------- | :------- | :--------------------------------------------------- |
| 750×800（详情图普通编辑官方建议值） | **≥16px** | ≥28px   | 平台可能缩到 640 容器显示，16px ≈ 13.6px 实际，可读 |
| 1200×800（仅智能编辑模板场景）      | ≥20px           | ≥32px   | 缩到 750 显示时 20px ≈ 12.5px，低于 16px 即读不清   |

> 反面教材：1200px 画布上给 13px 文字 → 平台缩到 750 显示只剩 ~8px。**「详情图多放字」的前提是画布按 750 出、字号相应放大，不是同一张 1200px 图塞更多字。**

### 4.3 主图类需求的额外自检行

产出主图 prompt 时，在中文对照表末尾附一行：

```text
合规自检：字数 6/8 词 · 元素 2/2（logo + 参数） · 画布 1000×1000 · 体积预估 ≤5M · 白名单元素 ✅
```

白名单元素只有三类：**官方 logo（左上角）**、**认证标识（须有效）**、**纯技术参数（数字+单位）**。卖点句 / 促销词 / 边框 / 色块卡片 / 二维码一律不得出现。详见 `platform-image-specs.md`。
