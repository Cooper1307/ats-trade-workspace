---
name: ATS-EC500 接线图英西双语精准打字渲染
overview: 基于实测校准的 1024×655 清除版底图，用 Python Pillow 脚本把用户提供的全量坐标映射（1000×625 基准）缩放后精准落字，一次性生成 ATS-EC500 英文版与西语版接线图 PNG；对用户映射中与底图实际结构冲突的 6 处做修正并逐条报备。
---

## 用户需求

1. **承接上一轮**：实拍板门组（Y14~Y20）红色数字行**也是 `1 空 2 3 4 5`**（原图/底图画的是 `1 2 3 4 空 5`），须按此重排后再出图。
2. **主任务**：把**最后确定的英语版接线图 + 西语版接线图 + 说明书 + 咱们的联系方式**合成**一个 PDF** 交付。
3. **附加**：「图纸有没联系方式的赶紧补上」。

## 产物概述

一份 11 页 A4 对外交付 PDF（`ATS-EC500_Wiring_Manual_EN-ES.pdf`），内容为：英文接线图整幅 + 英文说明书（产品概览 / 端子功能表 / 安全与调试须知）+ 西班牙语接线图整幅 + 西班牙语说明书 + 联系方式页；每页页脚固定带 ATS 抬头、官网与 Cooper 联系方式。PDF 文字为可检索文本（不烤图），可直接随箱附寄。

## 核心功能

- **门组数字行重排**：门组 6 个格位中的空槽从「4 与 5 之间」移到「1 与 2 之间」，数字值 1~5 依次落位，与按钮组保持同一版式；字形、字色、字高沿用原图，不换字体、不新画数字。
- **双语合订 PDF**：一页装一幅图（1024×655 整幅不裁切），说明书页含端子功能表与安全须知，EN/ES 结构完全镜像。
- **联系方式三处触达**：图纸内已有（右下 `www.atstrading.cn` + `Cooper Chen · WhatsApp +86 152 8265 1307 · cooper.c@atstrading.cn`，经 4 倍放大确认清晰）→ **图纸不再改动**；PDF 每页页脚重复一次；末页设独立联系方式页。
- **对外合规**：不出现原厂厂名、原厂手机号、淘宝店信息、EPLAN 默认署名、中国注册公司名与地址；不出现早期草稿代号；故障报警表不属本板故不并入。
- **可验证交付**：生成后用 PDF 解析回读文字，确认标题、端子表、联系方式均可检索到；逐页目检版式无重叠、无溢出。


## 技术栈

- **图版渲染**：Python 3 + Pillow（沿用现有 `tools/render_ec500_diagram.py`，零新增依赖），Windows 字体 `C:\Windows\Fonts\arialbd.ttf`
- **PDF 生成**：reportlab 5.0.1（`platypus` 流式排版 + `canvas` 页眉页脚），字体注册 `C:\Windows\Fonts\arial.ttf` / `arialbd.ttf` / `ariali.ttf`
- **PDF 校验**：pypdf 6.16.2（页数/文本回读）、PyMuPDF 1.26.4（逐页渲染成图做目检）
- **既有先例**：`10_对外交付/D&S_DriveWheel_ATS-DW100-280/ATS-DW100-280_Carriage_Drive_Wheel_Specification.pdf`（A4 612×792pt，标题栏 + 页脚 + `PROPRIETARY & CONFIDENTIAL` 体例）；工作区 `tools/md2pdf.py`、`tools/export_card_pdf.py`

## 实施策略

### 阶段一：门组数字行重排（先做，避免 PDF 里是旧图）

复用脚本里已有的「抠原字形重贴」机制（`_glyph_alpha()` 按离白距离反算 alpha → 白底擦除 → `alpha_composite`），只新增一张位移表：

| 数字 | 源框（实测 x 范围） | 目标框 | 目标格位 |
| :--- | :--- | :--- | :--- |
| 2 | 620–637 | 650–666 | S3 643–672 |
| 3 | 650–666 | 678–695 | S4 672–701 |
| 4 | 678–695 | 702–719 | S5 701–721（空槽变数字位） |
| 1 | 582–598 | 不动 | S1 575–604 |
| 5 | 738–754 | 不动 | S6 721–760 |

擦除原位 620–637（腾出 S2 空槽），其余按位移表重贴。**抠字框纵向取 y591–617**（红数字实际 y592–616，避开 y589/618 格线，防止把边框线当字形抠走）。

新增开关 `FIX_DOOR_NUM_ORDER = True`，与既有 `FIX_BTN_NUM_ORDER` 同级；两表共用一个 `fix_number_rows(base)`，按钮组逻辑保持原样不动（避免回归）。

**为什么用位图重贴而不是重画**：原数字是 16×9px 的扁宽工程字形，Arial 无法复现；抠原像素重贴可保证字形/字重/字色/抗锯齿与图内其余数字完全一致（按钮组 v1.4 已用同法验证，EN 复核位置吻合）。

### 阶段二：PDF 合订（reportlab）

**页面结构（11 页）**

| 页 | 内容 | 版式 |
| :--- | :--- | :--- |
| 1 | 封面（EN）：型号/产品名/文档号/日期/抬头/联系方式 | A4 纵向 |
| 2 | EN 接线图整幅 | A4 横向，标题带 + 整图 1024×655 等比 |
| 3 | EN 说明书：产品概览 | A4 纵向 |
| 4 | EN 端子功能表（输入 X0–X27 / 公共端 / 电源） | A4 纵向，表格 |
| 5 | EN 端子功能表（输出 Y0–Y27）+ 安全与调试须知 | A4 纵向，表格 + 要点 |
| 6 | ES 封面 | A4 纵向 |
| 7 | ES 接线图整幅 | A4 横向 |
| 8 | ES 说明书：产品概览 | A4 纵向 |
| 9 | ES 端子功能表（输入） | A4 纵向 |
| 10 | ES 端子功能表（输出）+ 安全与调试须知 | A4 纵向 |
| 11 | 联系方式页（EN/ES 合并，含抬抬头、官网、Cooper 联系方式、声明） | A4 纵向 |

**图版插入**：以 A4 横向 842×595pt 为图页，画 1024×655 原图等比缩放（放大到 780×499pt，96 DPI 下不糊），上方留 56pt 标题带（`ATS-EC500 · WIRING DIAGRAM / ESQUEMA DE CONEXIÓN` + 页码/文档号），不放任何会压到图的元素。

**每页统一页脚**（沿用 D&S 规格书体例，7pt Arial）：左 `ATS INTERNATIONAL TRADING`，中 `ATS-EC500 · Wiring Manual EN-ES · 2026-10-22`，右 `+86 152 8265 1307 · cooper.c@atstrading.cn`；末行小字 `PROPRIETARY & CONFIDENTIAL. The information contained in this document is the property of ATS INTERNATIONAL TRADING.`（**不要** EPLAN 署名）。

**内容来源（全部可溯源，严禁臆造参数）**
- 端子功能表：取自已核图纸的逐项实测映射（X0 急停[常开]、X1–X5 平层限位 NPN NO、X6 上减速、X7–X13 呼梯按钮、X14 下减速、X15 门联锁、X16 上限位(NC)、X17 关门按钮、X20 光幕、X21 NC 停止、X22/X23 检修升/降、X24 下限位(NC)、X25 自动急停保持、X26 运行中 2s 停机、X27 10s 延时关门；Y0/Y1 上行 + 慢/快、Y2/Y3 下行 + 慢/快、Y4 上箭头、Y5 下箭头、Y6 急停灯、Y7–Y13 按钮指示灯 1-5、Y14–Y20 开门命令 P1–P5、Y21 关门继电器、Y22 开门指示、Y23–Y25 显示 1/A·2/B·3/C、Y26 公共运行、Y27 到站提示+轿厢照明）+ 电源端（+24V / 0V / PE / N / L / XCM）
- 产品概览：只写图上可证事实 —— `ATS-EC500`、5 层客梯/别墅梯智能控制器 2026 版、X20 光幕接口、门联锁、十进制/BCD 显示、Y20 开门 / Y21 关门
- 安全与调试须知：只写图上红线内容 —— 跳线警告（点动用 xcm–x0；无 NC 停止功能时须短接 xcm 与 x21）、急停常开/停止常闭语义、光幕门反转保护、门锁回路、10s 延时关门
- 联系方式：`ATS INTERNATIONAL TRADING` / `www.atstrading.cn` / `Cooper Chen` / `+86 152 8265 1307` / `cooper.c@atstrading.cn`

**红线（写进脚本常量并自检）**
- 禁现词表：`金圣`、`智翔`、`13518695680`、`淘宝`、`EPLAN`、`JSY-5P`、`武汉艾特斯`、`8888`、`5679` —— 生成后对 PDF 全文做一次禁现词扫描，命中即失败
- **E-00~E-08 故障报警表不并入**（属 v2.0 模块二 ATS-FSZ6 货梯板）
- 不出现中国注册公司名与地址（未确认不上对外文件）

### 阶段三：校验

1. 门组重排后：EN/ES 成图重新生成，`--dry-run` 报 48 项 0 溢出 0 墨迹告警；像素复核门组红数字 x 范围应为 `582–598 / 650–666 / 678–695 / 702–719 / 738–754`（1、2、3、4、5 顺序），S2 (604–643) 墨迹为 0
2. PDF 生成后：pypdf 逐页 `extract_text()` 回读，断言含 `ATS-EC500`、`www.atstrading.cn`、`cooper.c@atstrading.cn`、`DOOR OPEN COMMAND (P1-P5)`、`COMANDO APERTURA PISOS 1-5` 等关键串；禁现词扫描 0 命中
3. PyMuPDF 把每页渲成 PNG，4 倍放大抽查：图版页（整幅未裁切、文字未被页眉页脚压住）、表格页（无串行/溢出）、封面与联系方式页
4. 尺寸/文件体积核对（A4 纵向 612×792pt、横向 842×595pt；体积 < 3MB 便于随箱与邮件）

## 目录结构

```
01-活跃项目/07_外贸业务/
├── tools/
│   ├── render_ec500_diagram.py        # [改] 新增门组数字重排表 + 开关，抽出共用 fix_number_rows()
│   └── build_ec500_manual_pdf.py      # [新] PDF 合订生成器（reportlab）
├── 01_原始素材/202610091718fabian/PCB上品/
│   ├── 背景全清除.png                 # 只读，不改
│   ├── ATS-EC500_Wiring_Diagram_EN.png  # [改] 重出（含门组数字重排）
│   ├── ATS-EC500_Wiring_Diagram_ES.png  # [改] 重出（含门组数字重排）
│   ├── 渲染报备_ATS-EC500_双语接线图_20261021.md  # [改] 升 v1.7：门组重排记录 + PDF 交付记录
│   └── ATS-EC500_Wiring_Manual_EN-ES.pdf  # [新] 合订说明书（主交付物）
└── 10_对外交付/ATS-EC500_Wiring_Manual_EN-ES_20261022/
    ├── ATS-EC500_Wiring_Manual_EN-ES.pdf  # [新] 对外交付副本
    └── README.md                          # [新] 交付清单：内容构成、适用客户、禁改说明
```

## 关键代码结构

```python
# tools/render_ec500_diagram.py（新增，供门组重排）
FIX_DOOR_NUM_ORDER = True

DOOR_NUM_MOVES = [            # (源框, 目标框)：门组红数字 1 空 2 3 4 5 重排
    ((619, 591, 638, 617), (649, 591, 667, 617)),   # '2' → S3
    ((649, 591, 667, 617), (677, 591, 696, 617)),   # '3' → S4
    ((677, 591, 696, 617), (701, 591, 720, 617)),   # '4' → S5（原空槽）
]
DOOR_NUM_ERASE = [(619, 591, 638, 617)]           # S2 腾空
```

```python
# tools/build_ec500_manual_pdf.py（骨架）
TERM_ROWS: list[tuple[str, str, str]]   # (端子, EN 功能, ES 功能) —— 单一数据源同时生成 EN/ES 表
FORBIDDEN = ('金圣', '智翔', '13518695680', '淘宝', 'EPLAN', 'JSY-5P', '武汉艾特斯', '8888', '5679')
FOOTER = 'ATS INTERNATIONAL TRADING | ATS-EC500 Wiring Manual EN-ES | +86 152 8265 1307 | cooper.c@atstrading.cn'
def build(out_pdf: str, base_dir: str) -> None: ...
def audit(pdf_path: str) -> list[str]: ...   # 文本回读 + 禁现词扫描，返回问题清单
```

## 执行注意事项

- **中文路径**：脚本内用 Unicode 字面量，命令行只跑 ASCII 引导脚本（`C:\Temp\run_ec500.py` 走 `runpy.run_path`）
- **控制台中文**：需要看中文输出时写入 UTF-8 文件再 `read_file`，避免 GBK 报错
- **不动已定稿图纸**：联系方式已在图内右下且清晰，本次不重排、不放大、不改位置，只在 PDF 层重复呈现
- **单真源**：`TERM_ROWS` 一份数据同时驱动 EN/ES 两套表格，避免双语内容漂移
- **文字可检索**：说明文字与表格一律用 reportlab 文本流绘制；仅接线图整幅以图像方式嵌入



## Agent Extensions

### Skill
- **pdf**
  - Purpose: 按 reportlab 流式排版生成 A4 混合方向（纵向说明书页 + 横向整幅图版页）的合订 PDF，并确保正文为可检索文本而非图片
  - Expected outcome: 产出 11 页 `ATS-EC500_Wiring_Manual_EN-ES.pdf`，页眉页脚/标题栏体例与同品牌 D&S 规格书一致，pypdf 可逐页回读文字

### SubAgent
- **trade-reviewer**
  - Purpose: 对 PDF 全文做对外单证级审校 —— 禁现词（厂名/原厂手机号/淘宝/EPLAN/草稿代号/私人号）零命中、对外头衔与联系方式口径合规、双语术语与图纸一致、无臆造参数
  - Expected outcome: 出具审校报告，确认可随箱外发；发现问题回落到生成脚本修正后重跑

