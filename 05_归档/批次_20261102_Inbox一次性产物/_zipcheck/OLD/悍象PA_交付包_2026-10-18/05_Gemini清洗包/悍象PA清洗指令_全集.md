# 悍象 PA 电动葫芦 · 供应商原图清洗指令（img2img · 英文，逐图）

> **用途**：把 11 张供应商 1688 原图投喂给**支持图生图/局部重绘**的模型（Google AI Studio Edit 模式首选 / 通义万相 Qwen-Image / 即梦 Seedream / gpt-image-1），执行「去品牌 / 去水印 / 去工厂敏感信息 / 去冗余叠加」的清洗。**每张底图单独投喂 + 对应一条指令**，不要批量。
> **铁律**：用 **Edit**（图生图编辑）不用 **Generate**（纯文生图——会把产品结构画错）。input_fidelity / 相似度调到最高。
> **投喂对象**：`README.md` 里登记的 `底图_<槽位>_*.jpg`，一张一次。
> **通用清理目标（每张都要做）**：
> 1. 画布上所有**中文**（标题 / 卖点 / 批注 / 标签 / 角标 / 参数行 / 引线标注）→ 用周围背景自然修补（inpaint），不写字。
> 2. 所有**非 ATS 品牌标识**：悍象 logo（大象图形）、`悍象` 字标、`HAN XIANG`、`河北悍象起重机械有限公司` 及任何厂商名 / 厂牌 / 车间标牌。
> 3. 任何**水印**（含半透明水印）、店铺名、网址、二维码、平台角标。
> 4. 任何**泄露源头工厂 / 产地**的文字与标识（厂名、地址、产线标签、证书抬头等）。
> 5. 其他**冗余叠加元素**（装饰徽章、促销飘带、干扰标记）。
>
> **通用保底条款（每条 prompt 末尾已内嵌，review 时逐张核对）**：主体产品 / 构图 / 背景 / 风格**原样不动**，只对点名区域自然填充修复，边缘过渡平滑、无修改痕迹、不引入任何新元素；输出保持源图像素尺寸与比例、不裁不拉。
>
> **产品本体铭牌**（机身上的型号 `PA600`、参数、按钮文字）属产品本身，**保留不动**（见下方逐图说明）。
>
> **验收铁律**：图生图结果**必须逐项人工比对**——产品本体结构 / 比例 / 孔位 / 配件数量不得漂移，中文与品牌无残留；一旦漂移即退回重出或转人工精修。

---

## 指令 01 · 底图 `底图_main-01_白底主机PA600.jpg`（源 800×800）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
Remove, and only remove, the following from the canvas:

Region A - black specification label on the red motor housing, upper area of the body
(roughly x 49%-77%, y 12%-24% of the 800x800 canvas): this whole black label contains an
elephant-shaped brand logo, the Chinese wordmark 悍象, the Chinese title PA600 微型电动葫芦,
a block of small Chinese specification rows, and the manufacturer line 河北悍象起重机械有限公司.
Erase the entire black label block and inpaint it with the same red as the surrounding housing,
matching colour, shade, gradient and surface sheen so the repair is invisible. No text, no logo
and no border may remain.

Region B - top-left corner: the 悍象 brand logo and any HAN XIANG wordmark or semi-transparent
watermark; inpaint to match the pure white background.

Preservation: keep the large white model marking "PA600" on the red housing unchanged in position,
size, font, weight and colour. Do not alter the motor housing, aluminium gear housing, rope drum,
electrical cable, the yellow pendant controller, the spring, the load hook, or the pure white
background. Do not add any text, logo, watermark, badge, border or new element anywhere.

Overall quality requirements: the result must look like a clean original studio photograph, with no
visible inpainting seams, no blurred patches, no residual glyphs, no ghost text, no duplicated edges
and no invented detail. Output at 800 x 800 pixels, 1:1, pure white background.
```

**参考**：此图即后台主图位（MAIN 1）的原始底图；之前已用 AI 去过一次黑铭牌（成品 `01_主图/悍象-PA电动葫芦-主图-白底正面-ATS-01.jpg`），本指令产出的干净底图用于资产库留存与新版本主图复用。

---

## 指令 02 · 底图 `底图_detail-02_场景图.jpg`（源 800×800）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
Remove, and only remove, the following from the canvas:

1. Top-left corner: the 悍象 elephant logo plus "悍象" / "HAN XIANG" wordmark.
2. Top-center title text: 高楼层重物移动好帮手.
3. The black specification label on the red hoist housing (contains 悍象 logo, PA600 微型电动葫芦,
   Chinese spec rows and 河北悍象起重机械有限公司) - erase the whole black label block and inpaint
   with the matching red housing surface.
4. Bottom tag row: 装修吊运 / 粮食吊运 / 窗口吊运 (and any accompanying small hoist inset strip).
5. Any semi-transparent watermark, shop name, URL or QR code anywhere on the canvas.

Inpaint every removed area with the local background (white or surrounding surface colour/texture)
so no trace of text or logo remains and edges blend smoothly.

Preservation: keep the hoist unit, its mounting, the cable, pendant controller, hooks, the scene and
the overall composition exactly unchanged. Keep the white "PA600" model marking on the housing.
Do not add any new text, logo, mark or element.

Overall quality requirements: clean original photograph look, no seams, no ghost text, no
duplicated edges, no invented detail. Output at 800 x 800 pixels, 1:1 aspect ratio.
```

---

## 指令 03 · 底图 `底图_detail-04_定制图.jpg`（源 750×730）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
Remove, and only remove, the following overlay text and marks; inpaint each removed area with the
local background so nothing remains:

1. Top red header banner text: 本款产品型号齐全 and 电压、插头可定制 and the voltage line
   电压：110V - 220V - 380V - 440V. After removing the wording, do not re-add any text.
2. The five small Chinese badges attached to the plug photos: 国标, 澳标, 英标, 美标, 欧标.
3. Any Chinese labels on the plug-outline diagram shapes.
4. Any brand logo, watermark, shop name or QR code anywhere on the canvas.

Preservation: keep the five plug photographs (the GB / AU / UK / US / EU plug bodies), the plug-outline
diagram shapes, their positions, colours and the overall layout and background unchanged. Do not alter,
reposition or remove any plug. Do not add any new text or element.

Overall quality requirements: clean look, smooth edges, no residual glyphs, no ghost text, no seams,
no invented detail. Output at 750 x 730 pixels, same aspect ratio as the source.
```

---

## 指令 04 · 底图 `底图_detail-07_多角度细节图.jpg`（源 790×2472，四格竖条）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
This is a four-panel vertical strip of hoist product photos. Remove, and only remove, any overlay
text and marks on the canvas:

1. All Chinese text of any size across the four panels (titles, captions, callouts, dimension notes).
2. Any 悍象 logo / HAN XIANG wordmark / third-party brand mark / manufacturer text.
3. Any semi-transparent watermark, shop name, URL or QR code on the strip or its dividers.

Inpaint each removed area with the local background so no text or logo trace remains.

Preservation: keep the four hoist-angle photographs, their arrangement, the dark divider bars and the
overall canvas layout exactly unchanged. Do not redraw or merge panels, do not change the canvas size
(790 x 2472). Do not add any new element.

Overall quality requirements: clean product-photo look, no seams, no ghost text, no duplicated edges.
Output at 790 x 2472 pixels, same aspect ratio.
```

---

## 指令 05 · 底图 `底图_detail-09_搭配图.jpg`（源 790×2252）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
Remove, and only remove, the following; inpaint each removed area with the local background:

1. Top red header banner text: 可搭配各种吊运机.
2. The four black Chinese pill badges on the combination photos: 搭配 墙壁支架, 搭配 单立柱,
   搭配 室外吊运机, 搭配 龙门吊.
3. The bottom section header: 产品实拍.
4. Any brand logo / wordmark / watermark / shop name / QR code anywhere on the canvas, including any
   small brand marks on the hoist bodies or brackets.

Preservation: keep the four combination setups (wall bracket, single column, outdoor crane, gantry
crane) and the three bottom "actual product" photos unchanged - same equipment, proportions, positions,
lighting and layout. Do not add any new text, logo or element.

Overall quality requirements: clean look, smooth edges, no residual glyphs, no ghost text, no seams,
no invented detail. Output at 790 x 2252 pixels, same aspect ratio.
```

---

## 指令 06 · 底图 `底图_detail-12_选型图.jpg`（源 790×1903）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
Remove, and only remove, the following; inpaint each removed area with the local background:

1. Dark top header: 吊装利器 工业小吊机 and the three feature pills CE认证 / 动力强劲 / 持久续航 / 质量无忧.
   Remove the "CE认证" pill completely - it is an unsupported compliance claim and must not appear.
2. The line 专业品质 良好体验.
3. The white bottom section header: 选择适合您的电动葫芦.
4. The four category labels and their Chinese spec lines: 家用型 / 家装型 / 工厂装修型 / 建筑施工型
   together with the Chinese use-case and duty text beside each model row.
5. Any brand logo, wordmark, watermark, shop name or QR code anywhere on the canvas.

Preservation: keep the hoist product photos and the overall layout unchanged. Do not add any new text
or element.

Overall quality requirements: clean look, smooth edges, no residual glyphs, no ghost text, no seams,
no invented detail. Output at 790 x 1903 pixels, same aspect ratio.
```

---

## 指令 07 · 底图 `底图_detail-13_试拉细节图.jpg`（源 790×2206）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
Remove, and only remove, the following; inpaint each removed area with the local background:

1. Title 每一台都经过超载试拉 and its subtitle 试拉台，每一台都测试出厂 确保产品达到您的要求.
2. The blue workshop sign 试拉区 in the scene.
3. The section header 更多细节展示.
4. The four detail captions: 可配无线遥控器, 限位装置 到顶自动断电, 优质配件, 控制器防泼溅设计
   (and any small Chinese sub-notes beside them).
5. Any brand logo, wordmark, watermark, shop name or QR code anywhere on the canvas.

Preservation: keep the overload test-bench scene, the 200 kg weights, the rig, and the four detail
photos (wireless remote, limit device, fittings, pendant controller) unchanged - same objects,
positions, proportions, lighting. Do not add any new text or element.

Overall quality requirements: clean look, smooth edges, no residual glyphs, no ghost text, no seams,
no invented detail. Output at 790 x 2206 pixels, same aspect ratio.
```

---

## 指令 08 · 底图 `底图_detail-14_齿轮铝壳图.jpg`（源 790×2219）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
Remove, and only remove, the following overlay text; inpaint each removed area with the local
background so nothing remains:

1. 高温淬火齿轮 and its tagline 高精齿轮不易损坏，无惧重物.
2. 航空铝外壳 and its tagline 加大出风口，高速8页强力散热，整体降温.
3. The two bottom captions: 8页风扇 - 快速流通空气 散热效率更高 and 航空铝合金金外壳 - 导热迅速 减少热量停留.
4. Any brand logo, wordmark, watermark, shop name or QR code anywhere on the canvas.

Preservation: keep the heat-treated gear-set photograph, the red hoist-with-fan cutaway illustration,
the fan close-up photo and the aluminium-housing photo unchanged - same objects, proportions,
positions and layout. Do not add any new text or element.

Overall quality requirements: clean look, smooth edges, no residual glyphs, no ghost text, no seams,
no invented detail. Output at 790 x 2219 pixels, same aspect ratio.
```

---

## 指令 09 · 底图 `底图_detail-15_复绕电机图.jpg`（源 790×1885）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
This image is text-heavy. Remove, and only remove, all of the following; inpaint each removed area
with the local background so nothing remains:

1. Header 我们的产品优势.
2. The six advantage labels around the circular hoist photo: 大功率电机, 双重散热不烧机,
   双速调节 单吊/双吊, 航空铝壳, 强力风扇, 上升限位急停.
3. Header 复绕电机 and its subtitle 新一代技术升级 / 复绕电机 动力更强 寿命更长久.
4. All six exploded-view callout labels: 热处理锻钢齿轮, 航空铝扇热外壳, 硅钢精密转子, 定子绕组,
   高强度摩擦片, 8页全尺寸散热风扇.
5. Any brand logo, wordmark, watermark, shop name or QR code anywhere on the canvas.

Preservation: keep the circular hoist photo, the exploded rewind-motor photograph and the callout
leader lines / component parts unchanged in position and structure - only delete the Chinese text at
the ends of the callouts and inpaint cleanly. Do not add any new text, number, logo or element.

Overall quality requirements: clean look, smooth edges, no residual glyphs, no ghost text, no seams,
no invented detail. Output at 790 x 1885 pixels, same aspect ratio.
```

---

## 指令 10 · 底图 `底图_partner-08_工厂图.jpg`（源 790×1877，合作工厂车间）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
This is partner-factory material. Remove, and only remove, the following; inpaint each removed area
with the local background:

1. Any factory name, company name, brand wordmark, address or signage on walls, boards, equipment or
   uniforms (for example 河北悍象起重机械有限公司 or any 悍象 / HAN XIANG mark, certificate nameplates,
   production-line tags).
2. Any watermark, shop name, URL or QR code.
3. Blur the faces of any identifiable workers for privacy (soft gaussian blur, keep natural).

Preservation: keep the workshop scene, machines, workbenches, layout, lighting and overall industrial
style unchanged. This material may only be presented as a "partner factory" - do NOT add any text
claiming it is an ATS-owned manufacturing or assembly base. Do not add any new element other than the
face blur.

Overall quality requirements: natural photograph look, no seams, no visible reconstruction artefacts,
no residual glyphs or ghost text. Output at 790 x 1877 pixels, same aspect ratio.
```

---

## 指令 11 · 底图 `底图_partner-10_仓储图.jpg`（源 790×1919，库存发货实拍）

```
Edit this image as an image-to-image retouch (Edit mode, do not regenerate).
Remove, and only remove, the following; inpaint each removed area with the local background:

1. Any supplier brand, logo, company name or Chinese text on cartons, boxes, labels, walls or vehicles
   (for example 河北悍象起重机械有限公司 or 悍象 / HAN XIANG marks on packaging).
2. Any watermark, shop name, URL or QR code.
3. Blur any identifiable worker faces for privacy.

Preservation: keep the warehouse / stock / shipping scene, shelves, pallets, cartons, layout and
lighting unchanged. Present only as partner inventory, not as an ATS-owned facility. Do not add any
new element other than the face blur.

Overall quality requirements: natural photograph look, no seams, no visible artefacts, no residual
glyphs or ghost text. Output at 790 x 1919 pixels, same aspect ratio.
```

---

## 一页速查（可核对的处置清单）

| # | 底图 | 必删（中文 / 品牌 / 水印 / 工厂敏感） | 保留 |
| :- | :--- | :--- | :--- |
| 01 | main-01 白底主机 | 红壳黑铭牌（悍象 logo+悍象+PA600微型电动葫芦+参数行+河北悍象）、左上品牌、水印 | 白壳 `PA600` 型号字、整机、白底 |
| 02 | detail-02 场景 | 悍象 logo/HAN XIANG、高楼层重物移动好帮手、黑铭牌、装修吊运/粮食吊运/窗口吊运、水印 | 吊装机场景、`PA600` 白字 |
| 03 | detail-04 定制 | 红头本款产品型号齐全/电压插头可定制/电压110-220-380-440V、五角标 国标/澳标/英标/美标/欧标、水印 | 5 个插头照片、插头轮廓图、排版 |
| 04 | detail-07 多角度 | 四格上所有中文、品牌、水印、分隔条文字 | 4 张多角度主机照、暗分隔条、画布布局 |
| 05 | detail-09 搭配 | 可搭配各种吊运机、搭配墙壁支架/单立柱/室外吊运机/龙门吊、产品实拍、机身上品牌、水印 | 4 种搭配场景 + 底部 3 张实拍 |
| 06 | detail-12 选型 | 吊装利器工业小吊机、CE认证/动力强劲/持久续航/质量无忧、专业品质良好体验、选择适合您的电动葫芦、家用型/家装型/工厂装修型/建筑施工型+中文规格 | 主机照片、布局 |
| 07 | detail-13 试拉细节 | 每一台都经过超载试拉+副标、试拉区标牌、更多细节展示、可配无线遥控器/限位装置 到顶自动断电/优质配件/控制器防泼溅设计 | 试拉场景 + 200KG 配重 + 4 张细节照 |
| 08 | detail-14 齿轮铝壳 | 高温淬火齿轮+副标、航空铝外壳+副标、8页风扇…、航空铝合金金外壳…、水印 | 齿轮组照、红色带风扇剖面示意、风扇特写、铝壳照 |
| 09 | detail-15 复绕电机 | 我们的产品优势、6 个优势标签、复绕电机+副标、6 个爆炸图引线标签、水印 | 圆形主机照 + 复绕电机爆炸图 + 引线 |
| 10 | partner-08 工厂 | 厂名/公司名/车间标牌/证书铭牌/悍象·HAN XIANG、水印；**工人人脸打码** | 车间场景、设备、布局 |
| 11 | partner-10 仓储 | 包装/纸箱/车辆上的供应商名·悍象·HAN XIANG、水印；**人脸打码** | 仓储发货场景、货架托盘 |

## 变更摘要（Version History）
- **v1（2026-10-17）**：首版。11 张底图逐条英文 img2img 清洗 prompt（去品牌 / 去水印 / 去工厂敏感 / 去冗余叠加，保构图、自然 inpaint、同尺寸输出）；含一页速查处置清单。
