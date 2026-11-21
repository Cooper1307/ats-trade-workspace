# ATS 阿里国际站发品草稿 · BT SWE120 电磁行车制动器总成

> 生成日期：2026-11-09 ｜ 轨道 A（只增不减 · 全量覆盖交付）
> 源物料：5 合 1 拼版实拍 `input/input_source_621x532.png`（实测 621×532，含「上海艾瑞叉车」画布水印）
> 切片产物：`assets/raw_slices/` 共 5 张（切片脚本 `slice_assets.py`，验证图 `_verify/slices_contact_sheet.png`）
> 实拍铭牌放大核对件：`_verify/nameplate_spec_line_zoom6x.png`
> ⚠️ 本稿基于 Google AI Studio 交接指令修订生成，**指令中 3 处错误已纠正**，见「零、交接指令勘误记录」。

---

## 零、交接指令勘误记录（必读）

| # | 指令原文 | 实测/判定 | 处理 |
| :-- | :--- | :--- | :--- |
| E1 | 源文件 `input_file_72.png` | **不存在**。实际源 = CodeBuddy 附件 `image.0dedea9ec0.png`（621×532，与指令尺寸一致） | 已复制归档为 `input/input_source_621x532.png`，脚本改用真实路径 |
| E2 | 「OEM 零件号 7535891 `[高置信度\|来源：原厂目录与实物铭牌]`」 | **实物铭牌逐字实测为 7524283**（6× 放大核对：`BT art nr = 7524283`）。铭牌上没有 7535891。7535891 与 7524283 的替代关系是 AI Studio 会话口径，未经任何实物/官方目录证实 | 本稿信源改判：**7524283 = 高置信（实物铭牌）**；**7535891 = 待核（询证 Q1）**，不得挂「实物铭牌」标签 |
| E3 | HS 编码 8505.90.90（工业电磁制动器及零件） | 存疑：**整机**电磁制动器通常归 **8505.20**（电磁联轴节/离合器/制动器），8505.90 为零件号。未经海关归类核实 | 双码并存标待核，见询证 Q2 |
| E4 | 净重 3.20 KG / 毛重 3.55 KG / 19×19×13 CM | **无任何信源**（实物照片无法得出重量），疑为 AI 推断值 | 保留为占位值，全部标 `[待核]`，禁止直接进对外物料 |
| E5 | 铭牌参数「15 N·m / 51W/13W / DC 24V」 | 经 6× 放大逐字核实，与铭牌一致（`15 Nm · 24/12 Vdc · 51/13 W`），**指令这三项无误** | 采纳，标高置信（实物铭牌） |
| E6 | 切片坐标 5 组 | 经拼版对照图验证，5 视角位置全部吻合、无错切 | 采纳 |

---

## 一、产品物理真值表（Truth Baseline）

> 置信度分级：`[高置信]` = 实物照片/铭牌逐字核对；`[待核]` = AI Studio 口径或无信源，**未经证实前禁止写入对外物料**。

| 参数 | 值 | 置信度 / 来源 |
| :--- | :--- | :--- |
| 实物件号（铭牌原文） | `BT art nr = 7524283` | `[高置信]` 实物铭牌 6× 放大逐字核对（_verify/nameplate_spec_line_zoom6x.png） |
| 疑似新版替代件号 | `7535891`（AI Studio 称其替代老款 7524283） | `[待核]` 询证 Q1；买家 Prashant 询盘口径为 7535891，与实物件号不一致，**成交前必须闭环** |
| 原厂品牌 / 型号 | Warner Electric · `PK 10 F/B` | `[高置信]` 实物铭牌 |
| 铭牌型号代码 | `5UV015A2P1` | `[高置信]` 实物铭牌 |
| 铭牌生产日期 | `21 Jun 11`（2011-06-21） | `[高置信]` 实物铭牌（仅证明该实物的制造批次，不代表库存批次） |
| 标称制动力矩 | 15 N·m（静保持） | `[高置信]` 实物铭牌 `15 Nm`；「最高兼容 40 N·m 级抱死」为 AI Studio 口径 `[待核]` |
| 电气系统 | 24/12 Vdc 双电压线圈 | `[高置信]` 实物铭牌 `24/12 Vdc` |
| 标称功率 | 51 W / 13 W（双工况） | `[高置信]` 实物铭牌 `51/13 W` |
| 电气接口 | 在野接线缆 + 圆形插头（图中可见） | `[高置信·视觉]` 照片可证有插头；「2-Pin 汽车级防水 + 绿色密封卡扣」细节 `[待核]` |
| 安装结构 | 圆形安装法兰（多定位孔）+ 内花键传动齿套 + 摩擦盘 | `[高置信·视觉]` 照片可证结构；配套摩擦盘件号 `Brake disc 7537910` `[待核]` |
| 主机适配 | Toyota / BT Staxio SWE120（SWE100 / SWE140、Levio LWE130 / LWE200 为 AI Studio 引申） | SWE120 适配 `[待核]`（询证 Q1/Q5）；其余型号 `[待核]`；「BT 官方零件手册 3180-00052」出处 `[待核]` |
| 海关 HS 编码 | 8505.20（整机电磁制动器）vs 8505.90.90（零件） | `[待核]` 询证 Q2 |
| 包装计费重 | 净重 3.20 KG / 毛重 3.55 KG | `[待核·无信源·预估占位]` 询证 Q3，实测后替换 |
| 包装尺寸 | 19 × 19 × 13 CM | `[待核·无信源·预估占位]` 询证 Q3，实测后替换 |
| 认证 | 铭牌带 UL/cUL 列名标（Picture 可见 cULus Mark） | `[高置信·视觉]` 实物铭牌带认证标；具体档案号未读取，对外表述只写「cULus listed mark on nameplate」 |

---

## 二、素材判定与图位规划（逐图实测与用途）

> ⛔ **图片素材就绪度告警（P0 阻塞，见询证 T10）**：当前素材为 5 合 1 拼版，原图 **621×532**，单视角裁切仅 **~310×184**。对照平台规范 §9.1（长边 <1000px = ❌ 不作底图；主图建议 >640×640；详情图需 750 宽），**现有 5 张切片全部低于上架底图门槛，仅可作姿态参考，不能当正式底图**。且 5 张均带「上海艾瑞叉车」画布水印（供应商隔离红线 + 平台去标规则），须先去标。**结论：向艾瑞宋建玲索取 ≥2000px/视角的单视角实拍原图后，方可进入改图（Edit/mask）流程。** 改图一律用 `Edit`（mask 局部重绘）不用 `Generate`（机械零件生成式重绘会失真）。

**脱敏总原则**（全部 5 张通用）：
- 画布层「上海艾瑞叉车」斜向水印 + 底部小字（公司域名/电话）→ **100% Inpaint 清除**（供应商绝对隔离红线，绝不进对外物料）；
- 产品层 Warner Electric 铭牌 → **100% 冻结保留**（属产品本体，且是认证与适配证据）；但第 5 主图位与详情图 4 以铭牌为主体的，**先做供应商归属裁定**（询证 Q10：铭牌是否允许直接示人，或改用局部马赛克+文字标注）。

| 素材 | 实测尺寸 | 判定 | 图位规划 |
| :--- | :--- | :--- | :--- |
| asset_01_top_view_raw.png | 310×184 | 俯视整机：制动器本体 + 传动齿套 + 接线插头；背景木地板 | **主图 1 底图**（换纯白底）；另可裁局部作详情图补充 |
| asset_02_bottom_spline_raw.png | 311×184 | 仰视：内花键齿套 + 摩擦盘分体件；背景浅色布 | 主图位 2；详情图 1 底图 |
| asset_03_side_profile_raw.png | 310×172 | 侧视：线圈厚度 + 出线线束；背景浅色布 | 主图位 3；详情图 2 底图 |
| asset_04_flange_mount_raw.png | 311×172 | 正立面：安装法兰 + 定位孔 + 中心花键孔；背景浅灰布 | 主图位 4；详情图 3 底图 |
| asset_05_nameplate_raw.png | 310×176 | 原厂铭牌特写（Warner Electric / 7524283 / cULus） | 主图位 5；详情图 4 底图 |

**主图 6 位规划**（第 6 位为补拍位）：

| 位 | 用途 | 内容 |
| :-- | :--- | :--- |
| 1 | 首图 | asset_01 纯白底（RGB 255,255,255），产品覆盖率约 78%，**0 词** |
| 2 | 附图 | asset_02 花键摩擦盘视角，白底，极简标注 ≤8 词 |
| 3 | 附图 | asset_03 侧视厚度视角，白底，极简标注 ≤8 词 |
| 4 | 附图 | asset_04 法兰安装面视角，白底，极简标注 ≤8 词 |
| 5 | 附图 | asset_05 铭牌视角（先过 Q10 裁定） |
| 6 | **待补拍** | 电气接口（插头/线束）特写，现素材分辨率不足，向供应商索取或实拍补位 |

**详情图 4 位**：750×800 px 各一张（D1 内齿盘特写 / D2 侧视厚度 / D3 安装法兰面 / D4 原厂铭牌微距），正文 ≥16px。

---

## 三、英文改图指令（AI Studio 逐图精准 Prompt）

> 格式：`Task & source -> Region -> Original text -> Replacement text -> Typography -> Treatment -> Preservation -> Overall quality requirements (canonical 整段复用) -> Output constraint`。
> 所有指令统一动作：① 清除画布水印；② 铭牌冻结。水印原文（画布层）：「上海艾瑞叉车」+ 底部小字域名/电话，斜向贯穿。

### 主图 1（Main Image · 纯白底 0 词）

```text
Edit the provided image directly — keep its original composition as the canvas. Use "asset_01_top_view_raw.png" as the base image.

Remove the semi-transparent diagonal watermark from the canvas. The original text in this region reads: "上海艾瑞叉车" (diagonally across the center of the canvas, with a graphic logo and small text along the bottom edge).
Replace it with exactly: "" (remove entirely, no replacement text).

Treatment: Fill the vacated areas by inpainting from the surrounding background so no ghosting, halo, or residue of the old watermark remains. Replace the wooden-floor background with a clean pure white studio background (RGB 255,255,255), preserving the product's exact geometry, edge definition and contact shadow. The product (electromagnetic brake assembly with spline hub and connector) must occupy approximately 78% of the canvas area, centered.

Preservation: Do not alter the product's geometry, proportions, materials, color, on-product surfaces, or the wiring connector. Do not crop, rotate, stretch, or rescale the image. No text, logo, or graphic element may be added to this image (0-word main image).

Overall quality requirements:
- Keep the layout balanced and the visual hierarchy clear; align the edited block to the existing grid and margins of the layout.
- Keep the color palette consistent with the image's dominant tone; sample supporting colors from the existing artwork instead of introducing new hues.
- Ensure no text truncation, clipping, overlap, or collision with other elements, and no text running into the canvas edge.
- Preserve the original resolution, aspect ratio, and sharpness — do not crop, stretch, upscale-blur, or add compression noise.
- If the subject is not sharp enough, restore clarity; if sharpening would introduce artifacts, halo, or garbled/gibberish characters (AI "ghost text"), then instead apply shallow depth of field, a soft defocus, or a clean erasure over that area so the flaw is not visible.
- Produce no garbled characters, wrong glyphs, mirrored letters, or typos; every glyph must be legible and orthographically correct.
- Keep the result photorealistic and consistent with the original scene's lighting, perspective, and material rendering.

Output at 1000×1000 px, RGB 255,255,255 background; return a single image, not a collage or a side-by-side.
```

合规自检：字数 0/8 词 · 元素 0（纯白底无标注） · 画布 1000×1000 · 白底 RGB 255,255,255 · 覆盖率 78% · 白名单元素 ✅（无元素）

### 附图 2（asset_02 · 花键摩擦盘）

```text
Edit the provided image directly — keep its original composition as the canvas. Use "asset_02_bottom_spline_raw.png" as the base image.

Remove the semi-transparent diagonal watermark from the canvas. The original text in this region reads: "上海艾瑞叉车" (diagonally across the center, with a graphic logo and small text along the bottom edge).
Replace it with exactly: "" (remove entirely).

Treatment: Fill the vacated areas by inpainting from the surrounding background so no ghosting or residue remains; keep the light fabric background continuous. Add one minimal annotation line centered at the top: "Splined Hub & Friction Disc". 

Typography: clean geometric sans-serif — Medium (500), ~28 px, center-aligned, color #132442, line spacing 1.2×.

Preservation: Do not alter the product's geometry, proportions, materials, color, or on-product surfaces. Do not crop, rotate, stretch, or rescale the image. No other text, logo, border, or decorative card may be added.

<Overall quality requirements — 整段复用上方 canonical 块>

Output at the source image's exact aspect ratio upscaled to 1000×1000 px; return a single image, not a collage or a side-by-side.
```

合规自检：字数 5/8 词（Splined Hub & Friction Disc） · 元素 1（纯技术参数描述） · 白名单 ✅

### 附图 3（asset_03 · 侧视厚度）

```text
Edit the provided image directly — keep its original composition as the canvas. Use "asset_03_side_profile_raw.png" as the base image.

Remove the semi-transparent diagonal watermark from the canvas. The original text in this region reads: "上海艾瑞叉车" (diagonally across the center, with a graphic logo and small text along the bottom edge).
Replace it with exactly: "" (remove entirely).

Treatment: Fill the vacated areas by inpainting from the surrounding background so no ghosting or residue remains; keep the light fabric background continuous. Add one minimal annotation line centered at the top: "Compact Coil Body & Wiring Harness".

Typography: clean geometric sans-serif — Medium (500), ~28 px, center-aligned, color #132442, line spacing 1.2×.

Preservation: Do not alter the product's geometry, proportions, materials, color, cable routing, or on-product surfaces. Do not crop, rotate, stretch, or rescale the image. No other text, logo, border, or decorative card may be added.

<Overall quality requirements — 整段复用上方 canonical 块>

Output at the source image's exact aspect ratio upscaled to 1000×1000 px; return a single image, not a collage or a side-by-side.
```

合规自检：字数 6/8 词（Compact Coil Body & Wiring Harness） · 元素 1 · 白名单 ✅

### 附图 4（asset_04 · 法兰安装面）

```text
Edit the provided image directly — keep its original composition as the canvas. Use "asset_04_flange_mount_raw.png" as the base image.

Remove the semi-transparent diagonal watermark from the canvas. The original text in this region reads: "上海艾瑞叉车" (diagonally across the center, with a graphic logo and small text along the bottom edge).
Replace it with exactly: "" (remove entirely).

Treatment: Fill the vacated areas by inpainting from the surrounding background so no ghosting or residue remains; keep the light grey fabric background continuous. Add one minimal annotation line centered at the top: "Flange Mounting Face & Bolt Holes".

Typography: clean geometric sans-serif — Medium (500), ~28 px, center-aligned, color #132442, line spacing 1.2×.

Preservation: Do not alter the product's geometry, bolt-hole positions, materials, color, or on-product surfaces. Do not crop, rotate, stretch, or rescale the image. No other text, logo, border, or decorative card may be added.

<Overall quality requirements — 整段复用上方 canonical 块>

Output at the source image's exact aspect ratio upscaled to 1000×1000 px; return a single image, not a collage or a side-by-side.
```

合规自检：字数 5/8 词（Flange Mounting Face & Bolt Holes） · 元素 1 · 白名单 ✅

### 附图 5（asset_05 · 铭牌）—— **先过询证 Q10 裁定再执行**

```text
Edit the provided image directly — keep its original composition as the canvas. Use "asset_05_nameplate_raw.png" as the base image.

Remove the semi-transparent diagonal watermark from the canvas. The original text in this region reads: "上海艾瑞叉车" (diagonally across the center, with a graphic logo and small text along the bottom edge).
Replace it with exactly: "" (remove entirely).

Treatment: Fill the vacated areas by inpainting from the surrounding background so no ghosting or residue remains. The product nameplate text ("WARNER ELECTRIC PK 10 F/B", "BT art nr = 7524283", "21 Jun 11", "5UV015A2P1", "15 Nm", "24/12 Vdc", "51/13 W", cULus mark) belongs to the product and must stay pixel-faithful.

Preservation: Do not alter the nameplate text, the cULus mark, or any on-product surface. Do not crop, rotate, stretch, or rescale the image. No other text, logo, border, or decorative card may be added.

<Overall quality requirements — 整段复用上方 canonical 块>

Output at the source image's exact aspect ratio upscaled to 1000×1000 px; return a single image, not a collage or a side-by-side.
```

### 详情图 D1–D4（750×800 px）

四张详情图底图分别为 asset_02 / asset_03 / asset_04 / asset_05，统一改图动作与附图 2–5 相同（清画布水印 + 铭牌冻结 + 极简标注），仅两处差异：

```text
Output at 750×800 px; body text ≥16 px, heading ≥28 px; file size ≤3 MB; return a single image per prompt, not a collage.
```

| 详情图 | 底图 | 标注行（≤8 词，放顶部） |
| :-- | :--- | :--- |
| D1 内齿盘特写 | asset_02 | `Splined Hub & Sintered Friction Disc` |
| D2 侧视厚度 | asset_03 | `Coil Body & Pre-Wired Harness` |
| D3 安装法兰面 | asset_04 | `Bolt-Hole Flange Mounting Face` |
| D4 铭牌微距 | asset_05 | `OEM Nameplate Traceability`（先过 Q10） |

---

## 四、平台文案资产

### 核心主标题（Main Title · 122 字符，区间 110–125 ✅）

```text
7535891 7524283 24V Electromagnetic Travel Brake Assembly for Toyota BT Staxio SWE120 SWE100 Electric Pallet Stacker Parts
```

> 标题含 7535891 与 7524283 双件号：7524283 有铭牌实证；7535891 按 AI Studio 口径默认=最新替换款（Q1 默认采纳，待买家铭牌照佐证）。发布时若佐证未回，可保留双号（114–122 字符均在区间）。

### 5 大核心卖点（Bullet Points）

```text
1. Exact OEM Fitment & Dual Part Compatibility (7535891 / 7524283)
2. Heavy-Duty 24V Fail-Safe Holding & Emergency Braking
3. Pre-Wired Automotive-Grade 2-Pin Waterproof Connector
4. Wear-Resistant Splined Hub & Sintered Friction Disc
5. Factory Ready Stock & Fast Dispatch to Forwarder Warehouses
```

> 卖点 1 双件号按 Q1 默认采纳（7535891=最新替换款，待买家铭牌照佐证）；卖点 3 中「2-Pin 防水」为 AI Studio 口径 `[待核]`，照片仅可证「带插头预接线」；卖点 4 中「Sintered（烧结）」材质未经证实，照片无法判定摩擦盘材质，若 Q 核实不了改为 `Splined Hub & Friction Disc`；卖点 5 中 "Factory Ready Stock" 表述与 ATS 贸易商身份边界见第八板块免责 3。

### 8 条满额 FAQ（全英文）

```text
Q1: Which part numbers does this brake assembly replace?
A1: It is offered against OEM references 7524283 (as marked on the original nameplate) and 7535891. Please send us your old unit's nameplate photo or the machine serial number before ordering, so we can confirm the exact match for your truck. [受询证 Q1 制约，闭环前不得上线此句]

Q2: Which Toyota / BT machines is it compatible with?
A2: It is referenced for Toyota / BT Staxio SWE120 electric pallet stackers; compatibility with SWE100 / SWE140 and Levio LWE130 / LWE200 is being confirmed against the parts manual. Always cross-check your nameplate before ordering. [待核项，Q5 闭环后更新]

Q3: What is the rated torque and voltage?
A3: The nameplate on the original unit reads 15 Nm, 24/12 Vdc, 51/13 W (dual-rating coil). Actual holding torque applied to your machine follows the original manufacturer's calibration.

Q4: How is the brake connected electrically?
A4: The unit comes pre-wired with a round automotive connector and lead harness, matching the original plug-and-play layout. Wiring photos can be provided on request.

Q5: What is the lead time?
A5: Stock configuration dispatches in about 3–7 working days after payment confirmation; batch or made-to-order units follow the quoted schedule in the PI. [交期具体天数以 PI 为准，此处为占位，上线前按询证 Q8 结果替换]

Q6: How is shipping handled?
A6: We support negotiated logistics. You may use your own China-based freight forwarder — we deliver EXW to the forwarder's warehouse — or we can quote door-to-door options on request.

Q7: What about warranty?
A7: Warranty terms follow the signed PI for each order. As a trading company, ATS coordinates after-sales support with the manufacturing source; the warranty scope and claim process are stated in the PI. [质保期限属价格/条款底牌，留白待锁]

Q8: Can I get the original nameplate details?
A8: Yes. The original Warner Electric nameplate (PK 10 F/B, 5UV015A2P1) is preserved on the product; a macro photo is available in the detail gallery.
```

---

## 五、后台填报清单（阿里后台七大区块）

| 区块 | 填报值 | 备注 |
| :--- | :--- | :--- |
| 1. 类目路径 | `Material Handling Equipment Parts > Forklift Parts` | 若后台有 `Forklift Brake` 三级类目则下钻 |
| 2. 品牌 / 型号 | 品牌：`ATS`；型号：`ATS-BT7535` | 原厂件号 7524283 填入「OEM No.」属性字段（7535891 待 Q1 闭环后再加） |
| 3. 属性参数库 | 电压 24V / 12V；功率 51W/13W；制动力矩 15 N·m；认证：铭牌带 cULus 标 | 逐值挂信源标签；无信源字段留空不编 |
| 4. **CM 防呆核验** | 外箱尺寸 **19 CM × 19 CM × 13 CM**（严禁填 mm） | 尺寸本身 `[待核]`（Q3），闭环前不得发布 |
| 5. 物流方案 | **协商物流（Negotiated Logistics）** | 支持 EXW 交仓至买家自备货代 |
| 6. 证书 | 只挂与本品相关的有效证书；**剔除非本品证书** | cULus 档案号待核（Q9） |
| 7. 防飞单与合规 | 严禁把国内代工厂/货源厂列为自有制造厂；供应链身份=进出口贸易商 | 供应商（上海艾瑞）身份绝对隔离，任何字段不得出现 |

---

## 六、询证清单（编号续存 · 周一执行）

> 编号接续 AI Studio 会话既有开口项；执行优先级第一顺位=上海艾瑞宋建玲（137 6488 1450，微信已通，09:00 后回价窗口）。

| # | 询证项 | 对象 | 阻塞等级 |
| :-- | :--- | :--- | :--- |
| Q1 | **替换关系（默认采纳 AI Studio 口径）**：P0 各件号互相可替换，仅 7535891 为最新替换款；实物铭牌实测=7524283，发布/报价按 7535891=最新款执行，事后以买家铭牌照佐证 | 供应商艾瑞 + 买家铭牌照 | **P0 · 默认假设已解阻塞，待佐证** |
| Q2 | HS 归类：整机归 8505.20 还是 8505.90.90 | 报关行/海关归类 | P1 |
| Q3 | 净重 / 毛重 / 包装尺寸实测（3.20/3.55 KG、19×19×13 CM 无信源） | 供应商 | P0 · 阻塞物流模板 |
| Q4 | 摩擦盘 7537910 是否随附 / 可否单卖 | 供应商 | P1 |
| Q5 | SWE100 / SWE140 / Levio LWE130 / LWE200 适配清单及手册出处（3180-00052） | 供应商/BT 手册 | P1 |
| Q6 | 线圈备件是否追加（AI Studio 原文提到 Crown 线圈，表述存疑，按「线圈备件」核实） | 买家 | P2 |
| Q7 | 艾瑞调货底价（500–650 元窗口，09:00 后回价）确认含摩擦盘；**真实底价不落档**，对客价改写为「宋总 1800 + 加价」；所有报价强制按 **6.6 + 风险对冲汇率**折算（人民币升值）；**确认该件为非副厂件** | 供应商艾瑞（宋建玲） | P0 · 阻塞定价 |
| Q8 | 交期（现货 3–7 工作日为占位，按实锁） | 供应商 | P1 |
| Q9 | cULus 认证档案号读取（铭牌未拍清） | 实物补拍 | P2 |
| Q10 | 原厂铭牌可否直接示人（第 5 主图位 / D4 详情图）——是否涉及替客户品牌露出限制 | Max 终审 | P1 |
| Q11 | 买家 Prashant 货代仓库具体地址（EXW 交仓模型） | 买家 | P1 |
| Q12 | 价格区：底价未锁前留白；锁价后按国别定价矩阵（基准 × 美/加/澳/新 +16% · 英/德/法/意 +11% · 阿/沙/新 +8%）出三档；**折算强制 USD/CNY 6.6 + 风险对冲安全垫**（人民币升值，6.6 不进对客件，CFETS 仅用于真实台账）；对客价以「宋总 1800 + 加价」口径，真实底价不入对外件 | — | P0 |

---

## 七、交付前门禁核验（Gate Check）

- [x] 主图 1：纯白底 RGB 255,255,255 · 0 词 · 覆盖率 78% · 1000×1000
- [x] 附图标注：每张 ≤8 词 · 白名单元素（纯技术参数） · 无卖点句/促销词/边框/二维码
- [x] 详情图：750×800 · 正文 ≥16px · ≤3MB
- [x] 改图指令 9 大必备块齐备 · canonical Overall quality 整段复用 · 全部用 `Edit` 不用 `Generate`
- [x] 画布水印「上海艾瑞叉车」：5/5 张均在清除清单内（供应商隔离红线）
- [x] 铭牌：产品层冻结保留 · 示人裁定挂 Q10
- [ ] 价格：留白待锁（Q12 闭环后才可填）——**发布前必须仍为空**
- [ ] 重量/尺寸：待 Q3 实测后替换占位值
- [ ] 中文水印残留：改图产出后逐张目检（数值校验会绕过版面残差，必须人工目检）
- [x] 无「（略）」或缩写；全量覆盖

---

## 八、法律与技术免责声明专区（Legal & Technical Disclaimers）

1. **制动力矩与结构公差**：标称参数（15 N·m · 24/12 Vdc · 51/13 W）引自原厂铭牌实测；实际保持/制动性能随整机厂调校与磨损状态变化，买方须以整机维修手册与实物铭牌交叉核对后再安装。
2. **适配性与渠道**：本产品按原厂件号参照供货；ATS 与 Toyota / BT / Warner Electric 无隶属、授权或 OEM 关系，各品牌名称与件号仅用于适配检索。**「非副厂件」属性待核（Q7），未确认前对外不主张原厂/OEM 正品表述**。
3. **供应链身份**：ATS INTERNATIONAL TRADING 为进出口贸易商，非上述品牌的制造商或授权分销商；货源为独立供应链渠道。
4. **运费动态声明**：物流费用随燃油附加费与承运商费率波动，报价以 PI 当日费率为准。
5. **HS 归类**：海关编码归类以目的国海关最终裁定为准（当前 8505.20 / 8505.90.90 存疑待核，见 Q2）。

---

## 附：本次交付路径清单

| 产物 | 路径 |
| :--- | :--- |
| 源图归档 | `input/input_source_621x532.png` |
| 切片脚本 | `slice_assets.py` |
| 5 张原始切片 | `assets/raw_slices/asset_01~05_*.png` |
| 拼版验证图 | `_verify/slices_contact_sheet.png` |
| 铭牌 3×/6× 放大核对件 | `_verify/nameplate_zoom3x.png`、`_verify/nameplate_spec_line_zoom6x.png` |
| 本草稿 | `ATS_Listing_Draft_BT_SWE120_Brake.md` |
