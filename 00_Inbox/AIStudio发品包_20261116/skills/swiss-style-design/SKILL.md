---
name: swiss-style-design
description: 瑞士国际主义风格（Swiss Style / International Typographic Style）排版规范与落地套件。当用户说「瑞士风格」「国际主义」「Swiss Style」「要干净 / 有秩序感 / 不像 AI 做的」「按网格排版」「Helvetica 那种感觉」「名片/规格书/详情图重做一版干净的」，或粘贴某期风格拆解课/风格卡要求照做时使用。提供五要素风格卡、可直接复制给 AI 的英文/中文描述、12 栏网格实现要点，以及落到 ATS 对外物料（电子名片、规格书、详情图、邮件 HTML）的具体约束。不与「米白 + 单强调红」冲突的例外只有品牌标识本身的颜色。
---

# 瑞士国际主义风格（Swiss Style）排版规范

> 来源：用户 2026-10-09 提供的风格拆解课「设计风格小课 01｜瑞士风格」风格卡，本文件把它整理成可执行规范。
> 用途：对外物料的**排版语言**。内容事实（参数、公司名、联系方式、头衔）仍以 `project_rules.md` 与记忆口径为准，本技能只管怎么排。

## 一、五要素风格卡

| 项 | 内容 |
| :-- | :--- |
| 名字 | 瑞士风格 Swiss Style / 国际主义平面设计风格 International Typographic Style |
| 一句话 | 用看不见的网格和中性的无衬线字，让信息自己说话 |
| 字体 | 新怪诞无衬线体（Helvetica、Neue Haas Grotesk、Akzidenz-Grotesk、Univers；网页回退 Inter / 系统 Segoe UI），中文用 Noto Sans SC / 微软雅黑 |
| 配色 | 黑、米白，加**一个**高饱和强调色（最常见是红 `#DA291C`） |
| 版面 | 模块网格、左对齐右不齐、不对称、大片留白 |
| 图形 | 黑白照片或简单几何形，**不用**装饰插画 |
| 质感 | 平涂，**无阴影、无渐变、无纹理** |
| 容易混淆 | 极简主义、包豪斯、新野兽派 |

**五个词记住它**：网格、无衬线、左对齐、客观、留白。

## 二、可直接复制给 AI 的描述

> 用瑞士国际主义风格（Swiss Style / International Typographic Style）设计。12 栏模块化网格，所有元素的边缘都对齐到网格线。字体用新怪诞无衬线体（Helvetica、Neue Haas Grotesk 或 Inter），只用常规和粗体两种字重；标题极大、正文很小，形成强烈的大小对比。文字一律左对齐、右边不齐，不要居中，也不要两端对齐。不对称构图，留出大面积空白。配色只用黑、米白和一个强调红（#DA291C），全部平涂，不要阴影、渐变、纹理和装饰插画。需要图片时用黑白照片或简单几何形。用细线分隔区块，用 01、02 这样的编号和小号的年份、地点信息点缀。

## 三、落地铁律（ATS 对外物料）

| # | 规则 | 说明 |
| :-- | :--- | :--- |
| 1 | **网格可见地成立** | 网页实现必须真的是 12 栏 grid（`grid-template-columns: repeat(12,1fr)`），不要靠 margin 凑；排版页最好带一个「显示网格」开关，便于自检与交付 |
| 2 | **只用两个字重** | 400 / 700。不要 500 / 600 / 800 混用（这是最容易被看出「AI 味」的细节之一） |
| 3 | **大小对比要狠** | 标题与正文落差 ≥ 3 倍字号。别把标题做成"稍大一点的正文字" |
| 4 | **左对齐 + 不对齐右边缘** | 禁居中、禁两端对齐；只有独立列内的短信息（如地点、编号）可在各自列内定位 |
| 5 | **一个强调色** | 只允许一个强调色（默认红 `#DA291C`），用量控制在总面积的 5% 以内：小方块、编号、单条标签 |
| 6 | **平涂** | 禁渐变、阴影、光晕、纹理、描边图标、emoji、大圆角（圆角 ≤ 2px，直角亦可） |
| 7 | **细线分区** | 用 1px 黑线（`rgba(0,0,0,.9)`）或浅灰线（`#D8D6D0`）分隔，代替卡片阴影做层级 |
| 8 | **编号与元信息点缀** | 用 `01 / 02` 编号、小号地点·年份信息做节奏，不用装饰插画 |
| 9 | **品牌标识是唯一例外** | 官方 LOGO、平台标识（微信绿 `#07C160`、WhatsApp 绿 `#25D366`）保留品牌原色——它们承担识别与防伪功能，不并入强调色体系 |
| 10 | **事实不因风格变形** | 风格只改排版；公司名、头衔、联系方式、参数一律按既定口径原样排入，不缩写、不改写 |

## 四、实现要点（网页 / HTML）

```css
/* 12 栏网格骨架 */
.card{
  display:grid; grid-template-columns:repeat(12,1fr);
  column-gap:16px; padding:36px 44px; align-content:center;
}
/* 元素按列跨位，绝不居中 */
.brand { grid-area:1/1/2/7; }
.loc   { grid-area:1/7/2/13; }
.rule  { grid-area:2/1/3/13; height:1px; background:rgba(0,0,0,.9); }
.name  { grid-area:3/1/4/8; font-size:40px; font-weight:700; letter-spacing:-1px; }
.qr    { grid-area:3/9/7/13; }
```

- 现成实现：瑞士系列四页 `名片/card_sw_A_platform_safe.html` / `card_sw_B_whatsapp.html` / `card_sw_C_wechat.html` / `card_sw_D_wechat_cn.html`（含 12 栏网格与「显示网格」开关），可复制改造为规格书、详情图、邮件 HTML
- 名片套件结构（2026-10-09 起）：**经典系列** `card_A_platform_safe / card_B_whatsapp / card_C_wechat / card_D_wechat_cn` + **瑞士系列** `card_sw_A / card_sw_B / card_sw_C / card_sw_D`，共用样式表 `card.css`；一版一页（**不要**把多版塞进同一页）；旧文件 `card_E_wechat_cn_swiss.html` 已改为跳转到 `card_sw_D_wechat_cn.html`
- ⚠️ 使用前提：用户 2026-10-09 明确表态**更认可克制的经典体系**，瑞士风格版按其要求补全为与经典四版一一对应的完整系列后，由用户自行选择发送哪套。本风格适合海报 / 规格书 / 落地页这类"要设计感"的物料
- 配套资产：官方 LOGO 透明化 `prep_logo.py`、元素水印 `prep_mark.py`、微信图标 `prep_wechat_mark.py`、二维码生成与自检 `make_qr.py` / `check_qr.py`（均在 `名片/`）

## 五、参考案例与延伸阅读

- 案例：atlason.com、klikkentheke.com、nounagency.com、format.obys.agency（瑞士风格的实验派后代）
- 延伸阅读：约瑟夫·米勒-布罗克曼《平面设计中的网格系统》（Grid Systems in Graphic Design, 1981）
- 与既有口径的关系：本技能细化了记忆 `feedback_visual_style`（浅底 + 单一品牌蓝 + logo 不抢眼、反 AI 味清单）。**若某物料已定「品牌蓝底 + 深蓝文字」体系**，则把"强调色"理解为品牌蓝，不要额外引入红——一个物料里只允许一个强调色。
