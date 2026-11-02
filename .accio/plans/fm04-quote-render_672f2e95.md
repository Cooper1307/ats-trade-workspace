---
name: fm04-quote-render
overview: 按用户提供的全量规范，克隆 FM03 调优好的单页 CSS，生成 ATS-CO-20261019-FM04（巴兰基亚公立学校蒂森克虏伯 325kg 残障液压升降平台改造急修包）正式商业报价单：单页 A4 HTML 源 + PDF 落盘 11_单据/，并在 export_pi_pdf.py 增加 fm04 校验档，交付前跑数值复算、R1-R15 审核与整页渲染目检。
todos:
  - id: build-html
    content: 克隆 FM03 骨架生成 FM04 单页 HTML，逐字注入规范内容并内嵌 logo/签名
    status: completed
  - id: add-profile
    content: 在 export_pi_pdf.py 增加 fm04 校验档哨兵，不动现有 profile
    status: completed
  - id: export-verify
    content: 导出 PDF 并跑 fm04 校验，迭代至单页、missing/residue 为空
    status: completed
    dependencies:
      - build-html
      - add-profile
  - id: trade-review
    content: 用 [subagent:trade-reviewer] 执行 R1-R15 字段级审核与反幻觉三查并落地修正
    status: completed
    dependencies:
      - export-verify
  - id: render-qc
    content: 整页渲染目检：PDF 转 PNG 入 _qc/FM04_20261019，确认无账本泄漏与版式溢出
    status: completed
    dependencies:
      - export-verify
  - id: update-index
    content: 索引 00_索引_20261018.md 补登 FM04 条目（只增不减）
    status: completed
    dependencies:
      - trade-review
      - render-qc
---

## User Requirements

用户（Cooper）交付了 FM04 报价单的完整规范，要求 IDE 按规范渲染并落盘单页版正式商业报价单 `ATS-CO-20261019-FM04`（巴兰基亚市直属公立学校 · 蒂森克虏伯 325kg 残障液压升降平台改造急修包，买方 ASCENDER INGENIERIA & ELEVADORES SAS / Fabián）。

核心要求：

- **报价依据（第一部分，对内账本）仅作上下文**：硬件底价合计 ￥1,545.00 + 空运实付 ￥945 = 总支出 ￥2,490（约 $372.20）；汇率口径 1 USD = 6.69 CNY（买家承诺口径）。**严禁进入任何对外文件**。
- **内容以第三部分 1:1 单页版渲染文本为权威源，逐字注入**：抬头（ATS INTERNATIONAL TRADING + 中文法定名 + Cooper 联系方式）、单据参数（ATS-CO-20261019-FM04 / 19 Oct 2026 / 15 días calendario / vence 03 Nov 2026）、买卖双方双栏（NIT 901318254-9、Usuario aduanero 22 / 23、CR 13 15 A 05 Barranquilla CP 080001）、6 行明细（KD700-2T-4.0GB 变频器 $195.85 / 3 层控制板 $58.25 / 3 套带钥匙 LOP $24.85×3=$74.55 / COP $42.25 / CHINT 接触器包 $51.80 / 国际空运 $194.15，HS CODE 列照录 `(for ref.)`）、TOTAL 616.85、SAY 大写、4 条技术与法律条款、PAGO 区块、双签区（ATS 侧 Shujun Tan -- CEO）、DIAN 免责 footer。
- **落盘指引**：`tools/export_pi_pdf.py` 增加 `--profile=fm04`，克隆此前调优好的单页 CSS；生成 `11_单据/ATS-CO-20261019-FM04_Ascender_Colegio_Kit.pdf`（单页 A4，约 160KB）；闭环核验合计 $616.85、签名栏、买方地址逐字。

## Product Overview

一份单页 A4 西班牙语正式商业报价单（Cotización Formal / Proforma Invoice），供 Fabián 拿去公立学校投标。视觉上复用 FM03 已调优的单据版式：品牌蓝 #132442 抬头、双栏信息区、细边框明细表、条款/付款区、左右双签栏，整体紧凑专业、一页容纳全部 6 个明细行与全部条款，无任何内部成本数据暴露。

## Core Features

- 克隆 FM03 单页 CSS 骨架，逐字注入 FM04 规范内容（零度忠实，F1-F4 保真）
- logo 与手写签名 base64 内嵌，Chrome headless 导出单页 A4 PDF
- export_pi_pdf.py 新增 fm04 校验档（关键字段 MUST_HAVE + 跨单据残留/内部账本 MUST_NOT 哨兵）
- 交付前质量门禁：金额独立复算、R1-R15 字段级审核、PDF vs HTML 二次比对、整页渲染目检
- 单证索引只增不减补登

## Tech Stack Selection

- **渲染载体**：静态单页 HTML（克隆 `11_单据/ATS-CO-20261013-FM03_Ascender_Makro_SJEC.html` 的 `@page A4` + `zoom: .90` 调优 CSS），不引入新框架
- **PDF 导出**：`tools/export_pi_pdf.py`（Chrome headless `--print-to-pdf`，每次全新临时 profile 防缓存），零新增依赖
- **校验**：PyMuPDF（fitz）页数/文本哨兵/图像渲染尺寸检查；`--profile=fm04` 复用现有 PROFILES 机制
- **资产**：`11_单据/_assets/ATS_logo.png`、`ATS_signature.png`（base64 内嵌，与 FM03 同款 data URI）

## Implementation Approach

**策略**：完全复用既有「FM03 调优 HTML → export_pi_pdf.py profile 校验」成熟链路，只做三件事——克隆替换内容、扩展一个校验档、跑既定质量门禁。不新建渲染管线、不改动 pi/pi_r1/fm02/fm03 现有档，blast radius 控制在 2 个新文件 + 1 个脚本增量 + 1 处索引补登。

**关键决策**：

- 走 HTML 链路而非 reportlab：FM01-FM03 四份同客户单据均为此链，CSS 已针对「6 明细行 + 条款 + 双签」单页密度调优，复用即最低风险
- 哨兵双清单：MUST_HAVE 锚定本单关键字段；MUST_NOT 同时防「同客户其他单据残留」（FM01/FM02/FM03、PI 单号、历史金额）与「对内账本泄漏」（￥/1,545/2,490/230.94/372.20/244.65），后者直接回应敏感数据红线
- 版式不达标时只调 zoom/行距/字号（≥8px），内容只增不减（cooper_ops_persona 铁律）

**性能与可靠性**：导出一次约 1-2 秒；校验为单页文本平面化匹配，O(n) 无瓶颈；无网络依赖、无运行时状态。

## Implementation Notes

- 金额已独立复算：195.85 + 58.25 + 74.55 + 42.25 + 51.80 + 194.15 = 616.85（硬件 FOB 小计 422.70）；19 Oct 2026 + 15 días = 03 Nov 2026，与规范一致
- 单页密度风险：FM04 有 6 个明细行且 sub-line 较多，先按 FM03 基线 zoom .90 导出实测填充率，再按 `check()` 输出的 content bottom / page fill 决定微调量
- 敏感数据：对内账本（采购底价/成本/毛利/￥符号）仅存在于对话与本次计划，不得写入 HTML/PDF/索引/审核报告落盘件中
- 导出后必须做 PDF 文本 vs HTML 源二次比对（R10 版本一致性），防 Chrome 缓存旧版

## Architecture Design

```mermaid
graph LR
    A[FM03 HTML 母版] -->|克隆骨架| B[FM04 HTML 源<br/>逐字注入规范第三部分]
    B -->|base64 注入 logo/签名| B
    B --> C[export_pi_pdf.py<br/>--profile=fm04]
    D[fmn4 哨兵清单<br/>MUST_HAVE/MUST_NOT] --> C
    C --> E[FM04 PDF<br/>单页 A4 ~160KB]
    E --> F[质量门禁<br/>复算+R1-R15+R10+目检]
    F --> G[_qc/FM04_20261019/*.png]
    F --> H[索引补登]
```

## Directory Structure

```
d:/MyData/projects/01-活跃项目/07_外贸业务/
├── 11_单据/
│   ├── ATS-CO-20261019-FM04_Ascender_Colegio_Kit.html   # [NEW] 单页 HTML 源。克隆 FM03 CSS；抬头/右栏参数/双栏/6 行明细表/conditions/pay/双签/footer 全部按规范第三部分逐字注入；logo 与签名 base64 内嵌；严禁出现任何内部账本数字
│   ├── ATS-CO-20261019-FM04_Ascender_Colegio_Kit.pdf    # [NEW] Chrome headless 导出单页 A4，约 160KB
│   ├── _qc/FM04_20261019/*.png                          # [NEW] 交付前整页渲染目检图（数值+版式双查）
│   └── 00_索引_20261018.md                              # [MODIFY] Ascender 客户组补登 FM04 条目（只增不减）
└── tools/
    └── export_pi_pdf.py                                 # [MODIFY] 新增 QUOTE_FM04_MUST_HAVE/MUST_NOT + PROFILES["fm04"]，不改现有档
```

## Key Code Structures

export_pi_pdf.py 增量（接口级，其余不动）：

```python
QUOTE_FM04_MUST_HAVE = [
    "ATS-CO-20261019-FM04", "19 Oct 2026", "03 Nov 2026", "15 días calendario",
    "ASCENDER INGENIERIA & ELEVADORES SAS", "MERCADO TERAN FABIAN ALBERTO",
    "CR 13 15 A 05, Barranquilla, Atlántico, Colombia", "CP 080001",
    "KD700-2T-4.0GB", "13.5 KG", "DAP CR 13 15 A 05",
    "195.85", "58.25", "24.85", "74.55", "42.25", "51.80", "194.15",
    "422.70", "616.85",
    "UNITED STATES DOLLARS SIX HUNDRED SIXTEEN AND 85/100 ONLY",
    "Shujun Tan -- CEO", "cooper.c@atstrading.cn", "www.atstrading.cn",
    "no constituye factura electrónica de venta válida ante la DIAN",
    "Por el cliente / Por el comprador",
]
QUOTE_FM04_MUST_NOT = ["AITESH", "Aitesh", "Company Seal", "CO., LTD.",
    # 同客户其他单据残留
    "ATS-CO-20261009-FM01", "ATS-CO-20261013-FM02", "ATS-CO-20261013-FM03",
    "PI-ATS-20261013-CO01", "PI-ATS-20261005-CO01",
    "682.85", "813.50", "1,160.00", "3,753.85", "4,236.85", "4,316.85",
    "251.50", "188.50", "1,002.85", "2,965.85", "3,245.85", "3,295.85",
    "1,062.85", "626.20", "285.00", "341.20", "6204-2RS", "ISPM",
    # 对内账本泄漏哨兵
    "1,545", "2,490", "230.94", "372.20", "244.65", "1,637", "￥", "¥", "毛利率",
]
PROFILES["fm04"] = (QUOTE_FM04_MUST_HAVE, QUOTE_FM04_MUST_NOT)
```

## Agent Extensions

### SubAgent

- **trade-reviewer**
- Purpose: 对 FM04 报价单执行字段级审核（trade-doc_rules R1-R15：计量单位 SET/LOT、授权签字、DAP 术语与运费行互证、地址逐字、+57/+86 国际区号）与反幻觉三查（日期以系统日期 2026-10-19 核对、金额独立复算），并按审核执行顺序产出可落地修正
- Expected outcome: 审核报告（结论→字段级明细→待核清单→落地记录），确认 P0/P1 项全部通过后方可交付