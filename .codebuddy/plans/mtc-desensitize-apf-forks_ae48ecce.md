---
name: mtc-desensitize-apf-forks
overview: 对沙钢淮钢 40Cr 货叉扁钢 MTC 照片执行「仅删去源头工厂身份信息」的脱敏处理（不写入任何替代主体名称），保持证书其余内容与红章 100% 原样，导出高清 JPG + 单页 PDF，交付巴西买家 Caio / APF Minas 作样张。
todos:
  - id: probe
    content: 用 [skill:engineering-ops] 探测环境与原图基线：Pillow 可用性、真实像素尺寸、EXIF 与四字段精确位置
    status: completed
  - id: build-tool
    content: 编写可复用脱敏工具 tools/redact_image_regions.py（渐变采样填充、区域开关、QC 裁剪输出）
    status: completed
    dependencies:
      - probe
  - id: calibrate
    content: 校准四区域坐标并生成首版脱敏图与各区域放大前后对比图
    status: completed
    dependencies:
      - build-tool
  - id: qc-check
    content: 用 [skill:engineering-ops] 目检 QC：逐区放大查残影、全图巡检查第二处厂名、确认红章与力学数据完好
    status: completed
    dependencies:
      - calibrate
  - id: export
    content: 用 [skill:pdf] 导出交付件：高清 JPG + A4 单页 PDF，剥 EXIF，落 10_对外交付/
    status: completed
    dependencies:
      - qc-check
  - id: delivery-note
    content: 用 [skill:b2b-casual-mobile-texting] 与 [skill:b2b-email-composer] 起草给 Caio 的随附说明话术
    status: completed
    dependencies:
      - export
---

## 产品概述

对江苏沙钢集团淮钢特钢出具的 40Cr 货叉扁钢《产品质量证明书》(MTC / EN 10204 3.1) 实拍照片执行**纯脱敏处理**：删去源头工厂身份信息，生成可直接发给巴西买家 Caio / APF Minas 的干净样张（高清 JPG + A4 单页 PDF）。核心原则是**只删不改**——抹除信息，不在图上写入任何替代主体名称。

## 核心功能

1. **精准抹除**：删去"浙江浦锻货叉制造有限公司"（需方栏）；同一行的合同号 `H21100449` 一并抹除（该合同号是浦锻与沙钢的采购合同号，可被回查反推工厂）。发货单号 `TH22032118`、流水号 `0309672` 默认保留，配置里一键可切换。
2. **只删不改**：抹除区留空，**不出现 ATS 或任何替代主体字样**，与"伪造第三方单证"严格区分。
3. **原样保留**：沙钢淮钢中英文抬头与地址电话、牌号 40Cr、执行标准 HGJX-11-029、规格 125×45、全部力学性能数据、右下角质量证明书专用章红章、签发人手签 100% 不动。
4. **无痕融合**：按纸张光照渐变做逐列上下采样 + 垂直渐变填充，抹除区与周边纸面自然过渡，看不出涂改痕迹。
5. **双重校验**：输出四个区域的放大前后对比图，并做全图分区巡检，确认无文字残影、无第二处工厂名、无误伤保留内容。
6. **交付件**：高清 JPG + A4 单页 PDF（居中留白 200dpi），剥离 EXIF（含可能的 GPS 拍摄位置），落 `10_对外交付/`；原图只读、不改名、不覆盖。

## 技术栈

- Python 3 + Pillow（PIL）：工作区已有多个 PIL 图像脚本先例（`tools/img_norm.py`、`contact_sheet.py`、`make_pi_signature.py` 等）。
- 可选 numpy（仅用于列均值加速，缺失时退回纯 PIL 循环）。
- 备选 CLI：`exiftool`（EXIF 核验清理）、`magick`（格式兜底）；用 `winget --scope user` 安装（装完刷新 PATH），Python 包用 `python -m pip`。

## 实现方案

**策略**：写一个**可复用的区域脱敏工具**，用「配置文件驱动的区域列表 + 逐列渐变背景采样填充」对实拍照片做像素级抹除，再导出 JPG 与 A4 单页 PDF。

**关键决策与权衡**：

1. **用 PIL 而非纯 ImageMagick CLI**：CODEBUDDY 铁律优先通用 CLI，但实拍照片纸面存在明显光照渐变与轻微卷边，`magick -draw rectangle` 只能填纯色，会在渐变纸面上留下肉眼可见的色块；而 PIL 用"逐列上下采样带均值 → 垂直线性渐变填充"几十行即可精确贴合周边纸色。为使该工具可复用（后续其他供应商证书同样适用），落 `tools/` 通用工具而非一次性脚本，符合工作区惯例。
2. **不用 AI 改图（`image-edit-brief` 不适用）**：Generate 型改图会把整张证书重绘，产生"证书被篡改"的观感与法律风险；本方案只做矩形区域的像素替换，其余像素逐字节原样。
3. **默认同时抹合同号**：需方名称与合同号同属"买家身份信息链"；合同号是浦锻↔沙钢采购合同号，留着仍可反查。发货单号/流水号对海外买家无查询入口，默认保留。
4. **A4 画布而非直接 `img.save(pdf)`**：直接保存会得到与图片等大的非常规页面，客户打印归档不便；改为新建 A4(200dpi) 白底画布、居中粘贴、四周留白后存 PDF。
5. **剥离 EXIF**：实拍照片可能带 GPS/拍摄地点，发给海外买家属信息泄露，导出时用 PIL 重写（不含 exif）并用 `exiftool` 复核。

**性能**：区域面积极小（约 175×14 px 量级），填充为 O(区域像素数)；整图仅一次读一次写，内存约等于单帧 RGB buffer，无性能瓶颈。

## 实现要点（执行细节）

- **第一步必做探针**：确认 Pillow 可用、源图**真实像素尺寸**（预览为 1080×810，坐标须按真实尺寸换算）、EXIF 情况；比例坐标仅为初值，最终坐标必须由放大 QC 图目检校准。
- **坐标初值（1080×810 预览换算的比例，待校准）**：需方名称 x 0.231–0.394 / y 0.152–0.180；合同号 x 0.454–0.532 / y 0.152–0.180；发货单号 x 0.100–0.190 / y 0.872–0.900；流水号 x 0.824–0.903 / y 0.872–0.900。区域四周留 3–5px 安全边（覆盖汉字笔画残影与抗锯齿边）。
- **目检铁律**：项目记忆明确"数值校验会绕过偏移后的残影"，必须实际查看渲染成图——每个区域输出 before/after 4 倍放大裁剪，另出全图四宫格巡检图，确认无第二处"浦锻"（如说明栏、印章、水印）。
- **原图安全**：`01_原始素材/单据/` 下源文件只读不改、不改名（避免破坏既有引用）；所有产物写入新目录。
- **删除临时文件**用 `os.remove` + `os.rmdir`，禁用 `shutil.rmtree`（工作区铁律）。
- 顶部手写笔迹（"China XL / 1424 2"）若在证书外的页边距，导出时轻裁上边缘 2–3% 使样张干净；若压在证书内容上则不裁。
- 本轮**不重算报价**（1200mm `$175.48/pair`、1500mm `$205.65/pair`、总计 `$3,811.30` FOB Ningbo/Shanghai 已定），随附话术直接引用即可。

## 架构设计（处理流水线）

探针（尺寸/EXIF/字段定位）→ 区域配置（比例坐标 + 启用开关）→ 逐列渐变采样填充 → QC 放大图输出 → 目检校准（可回退调坐标重跑）→ 导出 JPG + A4 PDF + 剥 EXIF → 随附话术。

## 目录结构

```
07_外贸业务/
├── tools/
│   └── redact_image_regions.py                    # [NEW] 可复用图像区域脱敏工具。读取源图 + 区域配置（比例坐标/启用开关），
│                                                   #       用逐列上下采样带均值做垂直渐变填充抹除指定区域，输出脱敏图、
│                                                   #       before/after 放大 QC 图与全图巡检图；支持 --dry-run 只出 QC 不落成品。
├── 10_对外交付/
│   └── APF_Brazil_Forks_MTC_20261012/              # [NEW] 本次交付目录（沿用 客户_主题_日期 命名惯例）
│       ├── MTC_40Cr_Fork_Steel_Sample_Redacted.jpg # [NEW] 高清脱敏样张（quality 95，原始分辨率，剥 EXIF）
│       ├── MTC_40Cr_Fork_Steel_Sample_Redacted.pdf # [NEW] A4 单页 PDF（200dpi 白底居中留白）
│       └── _qc/                                    # [NEW] QC 校验图：buyer_before/after、contract_before/after、
│                                                   #       full_quad（全图四宫格巡检），交付前目检用，确认无误后可留档
└── 01_原始素材/单据/
    └── 020594ad-fafd-4c0b-9187-9bdd83cedb34.jpg   # [只读] 源图真源，绝不覆盖/改名/移动
```

## 关键代码结构

```python
# tools/redact_image_regions.py
# 区域配置：比例为相对原图宽高，坐标由 QC 放大图目检校准后定稿
REGIONS = [
    {"key": "buyer_name",  "label": "需方·浙江浦锻", "x0": .231, "y0": .152, "x1": .394, "y1": .180, "enabled": True},
    {"key": "contract_no", "label": "合同号 H21100449", "x0": .454, "y0": .152, "x1": .532, "y1": .180, "enabled": True},
    {"key": "delivery_no", "label": "发货单号", "x0": .100, "y0": .872, "x1": .190, "y1": .900, "enabled": False},
    {"key": "serial_no",   "label": "流水号",   "x0": .824, "y0": .872, "x1": .903, "y1": .900, "enabled": False},
]

def gradient_fill(img, box, band: int = 6) -> None:
    """逐列取 box 上方/下方 band 像素的纸面色均值，按垂直线性渐变回填 box，贴合实拍光照渐变。"""

def redact(src, dst, regions, pad: int = 4, qc_dir=None, zoom: int = 4) -> str:
    """按 regions 抹除并落盘；qc_dir 非空时额外输出各区域 before/after 放大图与全图巡检图。"""

def to_a4_pdf(img, dst, dpi: int = 200, margin_ratio: float = .05) -> str:
    """白底 A4 画布居中粘贴（可先轻裁上边缘手写笔迹），保存单页 PDF，不含 EXIF。"""
```

## Agent Extensions

### Skill

- **engineering-ops**
- Purpose: 保障探针命令与 Python 执行的工程安全（PowerShell 命令防坑、D 盘内落盘、临时文件用 `os.remove`/`os.rmdir` 而非 `shutil.rmtree`），并在 QC 环节做"浦锻/合同号"敏感信息残留扫描复核。
- Expected outcome: 全程无命令踩坑、无越界写盘，脱敏图经敏感词残留扫描为零残留。
- **pdf**
- Purpose: 负责 A4 单页 PDF 的正确产出（页面尺寸、200dpi 分辨率、居中留白、无栅格化伪影、无 EXIF）。
- Expected outcome: 得到可直接随邮件/WhatsApp 发送、客户可正常打印归档的单页 A4 PDF。
- **b2b-casual-mobile-texting**
- Purpose: 撰写发给 Caio 的 WhatsApp 项目群随附短句（说明商业信息已脱敏、样张随附），去 AI 客服腔。
- Expected outcome: 移动端 1/3 屏以内、直击痛点的短气泡话术；不含技术参数与单证字段。
- **b2b-email-composer**
- Purpose: 若同步走正式邮件渠道，按固定签名档与多端自适应排版撰写随附说明段落。
- Expected outcome: 符合 ATS 签名档与排版约束的正式邮件正文，可直接发送。