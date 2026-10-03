# 完整样例（英文 prompt + 中文对照表）

> 示例为**虚构演示**，其中所有数值、文字均为占位，实际执行时以用户原话与图片实测为准。

## 0. 场景

用户上传 2 张图，附需求：

> "图1 是主图底图，左上角那个中文标题改掉，换成英文。图2 详情图右下角有个别人家的水印，去掉。两张都要出指令。"

## 1. S0 图源受理

| # | 文件名 | 用途 | 实测像素 | 可读性 |
| :-- | :--- | :--- | :--- | :--- |
| 1 | `FBYS-HA_主图_v1.jpg` | 主图底图 | 1000×1000 | 正常 |
| 2 | `FBYS-HA_详情_0X.jpg` | 详情图 | 1200×1600 | 右下角有第三方水印 |

## 2. S1 逐图盘点

**图 1**
- 修改项 1：左上角中文标题 `翻板运输车 电动款`（x 约 6%–44%，y 约 5%–13% of canvas）。
- 画布层：无 logo / 水印。
- 产品层：车身铭牌（保留，不处理）。

**图 2**
- 修改项 1：右下水印，位置 x 约 72%–96%，y 约 91%–96%。
- 无其他文字需改。

## 3. S2 缺口清单（本次示例）

1. 图 1 新标题的**确切英文字符串**（含大小写与标点）请给；是否保留"电动款"这一信息？
2. 图 1 新标题配色：沿用原黑底白字，还是改为品牌色？若用品牌色请给 HEX。
3. 图 2 水印确认**去除**（而非保留）？

## 4. S3 英文任务描述

**Image 1 — `FBYS-HA_主图_v1.jpg`**

```text
Edit the provided image directly — keep its original composition as the canvas.

Replace the text in the upper-left corner (x: 6%–44%, y: 5%–13% of the canvas).
The original text in this region reads: "翻板运输车 电动款".
Replace it with exactly: "Electric Flip-Bin Transporter". Preserve the exact capitalization and punctuation shown above — no added or dropped characters.
Typeset it in a condensed industrial sans-serif typeface — SemiBold (600), size equal to the original text height (≈44 px, about 4.4% of the canvas width), left-aligned, line spacing 1.15×, color #FFFFFF.

Fill the vacated area by inpainting from the surrounding background so no ghosting, halo, or residue of the old characters remains; keep the background gradient continuous.
Leave a clear margin of at least 24 px (about 2.4% of the canvas) between the text block and the canvas edge.
Add a subtle drop shadow (1 px offset, 15% opacity, 4 px soft blur) consistent with the scene's light direction so the text separates from the background without looking pasted on.

Do not alter anything outside the specified region: the machine's geometry, proportions, materials, color, on-product nameplate and model text, the background, the lighting, and all other text must remain pixel-faithful to the source. Do not crop, rotate, stretch, or rescale the image.

Overall quality requirements:
- Keep the layout balanced and the visual hierarchy clear; align the edited block to the existing grid and margins of the layout.
- Keep the color palette consistent with the image's dominant tone; sample supporting colors from the existing artwork instead of introducing new hues.
- Ensure no text truncation, clipping, overlap, or collision with other elements, and no text running into the canvas edge.
- Preserve the original resolution, aspect ratio, and sharpness — do not crop, stretch, upscale-blur, or add compression noise.
- If the subject is not sharp enough, restore clarity; if sharpening would introduce artifacts, halo, or garbled/gibberish characters (AI "ghost text"), then instead apply shallow depth of field, a soft defocus, or a clean erasure over that area so the flaw is not visible.
- Produce no garbled characters, wrong glyphs, mirrored letters, or typos; every glyph must be legible and orthographically correct.
- Keep the result photorealistic and consistent with the original scene's lighting, perspective, and material rendering.

Output at the source image's exact aspect ratio and pixel dimensions (1000×1000); return a single image, not a collage or a side-by-side.
```

**Image 2 — `FBYS-HA_详情_0X.jpg`**

```text
Edit the provided image directly — keep its original composition as the canvas.

Remove the watermark in the lower-right corner (x: 72%–96%, y: 91%–96% of the canvas). Inpaint the area seamlessly from the surrounding background so no residue, halo, or color-block patch remains, and rebuild the underlying texture exactly as it continues around it.
Do not replace the watermark with any other logo, text, or graphic — leave the cleaned area empty.

Do not alter anything outside the specified region: the product, its on-product nameplate and model text, all other text, the background, and the lighting must remain pixel-faithful to the source. Do not crop, rotate, stretch, or rescale the image.

Overall quality requirements:
- Keep the layout balanced and the visual hierarchy clear; align the edited block to the existing grid and margins of the layout.
- Keep the color palette consistent with the image's dominant tone; sample supporting colors from the existing artwork instead of introducing new hues.
- Ensure no text truncation, clipping, overlap, or collision with other elements, and no text running into the canvas edge.
- Preserve the original resolution, aspect ratio, and sharpness — do not crop, stretch, upscale-blur, or add compression noise.
- If the subject is not sharp enough, restore clarity; if sharpening would introduce artifacts, halo, or garbled/gibberish characters (AI "ghost text"), then instead apply shallow depth of field, a soft defocus, or a clean erasure over that area so the flaw is not visible.
- Produce no garbled characters, wrong glyphs, mirrored letters, or typos; every glyph must be legible and orthographically correct.
- Keep the result photorealistic and consistent with the original scene's lighting, perspective, and material rendering.

Output at the source image's exact aspect ratio and pixel dimensions (1200×1600); return a single image, not a collage or a side-by-side.
```

## 5. S4 中文要点对照表

| # | 图 | 位置 | 原文（照抄） | 新文字 | 字体/字号/字重 | 颜色(HEX) | 对齐/行距 | 其他调整 |
| :-- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 图1 主图 | 左上 (x 6%–44%, y 5%–13%) | `翻板运输车 电动款` | `Electric Flip-Bin Transporter`（【待确认】确切字符串） | 工业窄体无衬线 / ≈44px（4.4% 画布宽）/ SemiBold 600 | `#FFFFFF`（沿用原型；品牌色待定） | 左对齐 / 1.15× | 背景 inpaint 补白；留白 ≥24px；加 1px/15% 轻投影 |
| 2 | 图2 详情 | 右下 (x 72%–96%, y 91%–96%) | 第三方水印（视觉占位） | 无（**仅去除，不替换**） | — | — | — | 背景无缝 inpaint、还原纹理；禁止色块覆盖；【待确认】确认去除 |

## 6. 交付自检

- [x] 2 张图各自成段，无漏图
- [x] 每条含 region / 原文照抄 / 新文字 / 字体规格 / 处理细节
- [x] 每条含 preservation clause + 全局美观条款 + 输出约束
- [x] 源图实测尺寸已写入（1000×1000 / 1200×1600）
- [x] 画布水印处理已提问、不擅自决定
- [ ] 图1 新标题确切字符串与配色 —— **待用户回复后定稿**
