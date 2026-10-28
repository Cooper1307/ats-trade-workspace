---
name: canvas-parameter-generator
description: >-
  工业级电商商详参数图、规格表、尺寸标线与包装图的代码矢量排版与生成规范（Python PIL/SVG 引擎）。当需要为商品生成带密集参数表、精准 CAD 尺寸线（如 1000mm 标线、箭头、界线）、包装物流箱规图、四合一细节对比卡片，或防止 AI 扩散模型生图发生文字变形、比例颠倒与乱码时使用。提供开箱即用的高对比度排版模板、网格系统、多语种字体回退与平台 1200x1200 自适应规范。
---

# Canvas Parameter Generator · 工业级商详参数图与尺寸标注矢量排版规范

**核心原则**：
在跨境工业品与重型机械配件（如扶梯梯级、电机、阀门、叉车配件）的上架流程中：
- **纯 AI 扩散生图（Diffusion）** 擅长材质光影与真实场景渲染，但在**高密度表格、公差数字、标点符号及长条形物体的物理方向**上极易产生字母粘连、乱码、数字篡改或比例颠倒；
- **代码矢量排版引擎（Python PIL / SVG）** 具备 100% 像素级对齐、抗锯齿字体渲染、确定性尺寸界线与零差错表格排版能力。

本技能固化“真实产品渲染底图 + 矢量工程排版”的双轨作业标准，杜绝商详图排版混乱。

---

## 1. 适用场景与触发条件
1. 用户要求生成**“参数图 / 规格表 / Specification Sheet”**；
2. 用户要求在产品图上绘制**“精准尺寸标注线 / CAD 标注 / 1000mm 尺寸线”**；
3. 用户要求生成**“包装运输规约图 / 箱规卡片 / 托盘装载规范”**；
4. AI 图生图输出的文字存在错别字、伪拉丁字符、乱码或变形，需要进行高精度矢量重绘与人工校对。

---

## 2. 国际站新版商详图工程排版规格
- **画布尺寸**：统一输出 `1200 × 1200 px`（新版全屏自适应高清规范）或 `1024 × 1536 px`（3:4 竖版立面规范）；
- **色彩网格系统**：
  - 顶栏/主标背景：工业深蓝 `RGB(20, 28, 40)` 或工程藏青 `RGB(0, 75, 145)`；
  - 辅助强调色：工程亮黄 `RGB(245, 175, 25)` 或警告亮红 `RGB(220, 38, 38)`；
  - 模块卡片底色：纯白 `RGB(255, 255, 255)`，圆角 `radius = 10~12px`，边框 `RGB(226, 232, 240)`；
  - 正文字体颜色：主文字 `RGB(30, 41, 59)`，次级标注 `RGB(100, 116, 139)`。
- **字体规范**：
  - 西文主字体：优先调用 Windows 矢量字体 `Segoe UI` (`segoeuib.ttf` 粗体 / `segoeui.ttf` 常规体) 或 `Arial`；
  - 严禁在纯英文外贸图上使用不支持英文 kerning 的中文字体，严禁出现豆腐块乱码（`[]`）；
  - 字号梯度：顶栏标题 36-40pt，卡片标题 22-24pt，参数键 20pt，参数值 18-19pt，微型注释 14-16pt。

---

## 3. 标准尺寸线绘制代码模板 (CAD Dimension Lines)

```python
from PIL import Image, ImageDraw, ImageFont

def draw_dimension_line(draw, x_line, y_top, y_bottom, label_text, font, color=(220, 38, 38), arrow_size=20):
    # 1. 尺寸界线 (Extension lines)
    draw.line([(x_line - 30, y_top), (x_line + 150, y_top)], fill=color, width=3)
    draw.line([(x_line - 30, y_bottom), (x_line + 150, y_bottom)], fill=color, width=3)
    
    # 2. 尺寸线 (Dimension line)
    draw.line([(x_line, y_top), (x_line, y_bottom)], fill=color, width=3)
    
    # 3. 尺寸箭头 (Arrowheads)
    draw.polygon([(x_line, y_top), (x_line - 8, y_top + arrow_size), (x_line + 8, y_top + arrow_size)], fill=color)
    draw.polygon([(x_line, y_bottom), (x_line - 8, y_bottom - arrow_size), (x_line + 8, y_bottom - arrow_size)], fill=color)
    
    # 4. 中间数值标注卡 (Badge)
    mid_y = (y_top + y_bottom) // 2
    draw.rounded_rectangle([(x_line - 90, mid_y - 40), (x_line + 90, mid_y + 40)], radius=8, fill=(255, 255, 255, 250), outline=color, width=2)
    draw.text((x_line - 65, mid_y - 25), label_text, font=font, fill=color)
```

---

## 4. 履约免责合规红线
- 尺寸与重量必须带 `approx.`（约数）修饰词，防止测量公差纠纷；
- 严禁在图面上硬编码 `100% Compatible` 或 `Zero Damage`，一律使用 `Designed to Fit` / `Reinforced Damage Mitigation`；
- 箱规与重量必须与海关申报 HS 编码及对账单结算数据保持严格一致。
