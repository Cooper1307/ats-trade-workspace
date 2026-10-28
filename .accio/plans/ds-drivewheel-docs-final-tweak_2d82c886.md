---
name: ds-drivewheel-docs-final-tweak
overview: 对 gen_ds_drivewheel_docs.py 做 4 处外科手术级微调（PI 签署人降维为 Cooper + 纯文本签名线、删 SWIFT 行、SAY 下方增加胶材质法务脚注、有效期对齐验证），重新覆盖生成两份 PDF 并复跑断言与目检。
todos:
  - id: edit-script
    content: 改 gen_ds_drivewheel_docs.py：PI 签署区文本线化、Beneficiary 删 SWIFT、SAY 下插材质脚注、清理贴图 import 与 --sig 链路
    status: completed
  - id: regen-verify
    content: 重新生成两份 PDF 并跑 20 项事实断言（含 6 项定向断言与 14 项既有断言）
    status: completed
    dependencies:
      - edit-script
  - id: render-qc
    content: PyMuPDF 刷新 4 张目检图并整页目检（签署区无贴图、脚注位置、银行三行、无溢出）
    status: completed
    dependencies:
      - regen-verify
  - id: trade-review
    content: 用 [subagent:trade-reviewer] 做 R1-R15 回归审核并按报告落地
    status: completed
    dependencies:
      - render-qc
  - id: sync-finalize
    content: 副本覆盖同步 D&S 目录、索引第八节描述同步、补充记忆判例、清理临时文件
    status: completed
    dependencies:
      - trade-review
---

## 产品概述

对已交付的 D&S 洗车机驱动轮双单证（正式报价单 + PI-ATS-20261019-DS01）执行 4 条外科手术级微调，重新覆盖生成两份 PDF，确保「工程对口签署、支付低阻力、材质法务固化、有效期一致」四项终审要求 100% 落地，不改动任何价格与计算逻辑。

## 核心功能

1. **PI 签署人降维对齐**：签署人由 `Shujun Tan (Max Tan) -- CEO` 改为 `Cooper Chen -- Technical Sales Director`，取消 `ATS_signature.png` 贴图，改为纯文本签名横线（与报价单签署区样式天然统一，两个技术高管 Peer-to-peer 对口）。
2. **银行信息去信用证感**：PI `Payment / Beneficiary` 区删除 `SWIFT Code: CMBCCNBSXXX` 行，仅保留 `Beneficiary Name`、`Bank`、`Account No.` 三行（本单走阿里信保/信用卡，避免买家误判须赴银行办跨国电汇）。
3. **包胶材质法务脚注**：在 PI 的 `SAY: ...` 大写金额行正下方新增小号灰色斜体一行：`* Note: Polyester-based polyurethane strictly excluded to prevent hydrolysis. All bonding executed per ASTM D429.`
4. **有效期统一验证**：报价单与 PI 表头有效期 100% 一致显示 `15 calendar days (expires 03 Nov 2026)`（两单共用同一 CFG 配置，实为断言验证项）。

## 不可回退的既有红线

- Trade Term 两单一致 `FOB Shanghai / Ningbo, China (Incoterms 2020)`，全文禁 FCA；
- 表头纯英文 `ATS INTERNATIONAL TRADING`，无中文法定名、无 CO./LTD.；
- 模具费 `$285.00` 保留原小数格式；合计 `$626.20 = $285.00 + 8 × $42.65` 不回退。

## 交付效果

两份 PDF 重新覆盖落盘（05_单据 主本 + D&S 交付目录副本），PI 签署区为纯文本横线（无贴图）、银行区仅三行、SAY 行下带材质法务脚注；索引第八节描述同步；全量事实断言 + 整页渲染目检通过后交付。

## 技术栈

- 生成引擎：Python 3 + reportlab 5.0.1（platypus，已装）；脚本 `tools/gen_ds_drivewheel_docs.py` 参数化结构不变
- 目检工具：PyMuPDF（fitz，已装）渲染整页 PNG
- 审核：`[subagent:trade-reviewer]` 对改后两单做 R1-R15 回归（重点验 R2 签署/R3 银行/数值复算三项改动波及面）
- 版式基线：房屋单证实源 `05_单据/PI-ATS-20261013-CO01-R1_Ascender_Ingenieria.html`（品牌色 #1F3864），沿用现有脚本样式体系

## 实现方案

**策略**：只改 `build_pi()` 的呈现层与 import/main 清理，零触碰 CFG 价格数据与 `check_numbers()` 断言链；改后跑「生成 → 断言 → 渲染 → 目检 → 回归审核」五步闭环。

关键决策与理由：

1. **签署区重构为文本线**：删除 `sign_left` 中的 `Image`/`Spacer` 组件与 `Shujun Tan (Max Tan) -- CEO`，改为 `[CONFIRMED BY ATS 标题, ATS INTERNATIONAL TRADING, Spacer, 下划线横线, Cooper Chen -- Technical Sales Director, Date: 19 Oct 2026]`；买家侧 `sign_right` 的 `Spacer(1, sig_h + 6)` 改为固定 `Spacer(1, 26)`（原高度依赖图片纵横比）。同时清理 `Image`/`ImageReader` import 与 `main()` 中 `--sig` 参数及资产存在性检查（贴图链路整体退役，避免死代码）。
2. **SWIFT 行删除而非留空**：Beneficiary kv_table 由 4 行改 3 行，彻底移除 SWIFT 字符串，防止任何渲染路径残留；R3 合规口径在交付说明中报备（信保为主通道，T/T 场景 SWIFT 邮件另行提供）。
3. **脚注定位在 SAY 行之后、Trade Terms h2 之前**：复用现有 `note` 样式（Helvetica-Oblique 8.2pt 灰），在 story 列表中插入于 SAY Paragraph 之后，确保视觉动线「金额 → 法务脚注 → 条款」。
4. **有效期零改动**：两单共用 `CFG["validity"]`，第 4 条通过断言 `'15 calendar days (expires 03 Nov 2026)' in quote_text and in pi_text` 验证，不引入新配置。
5. **防回归**：保留 `check_numbers()` 全部断言；新增 6 项定向断言（无 CMBCCNBSXXX / 无 Shujun Tan / 含 Cooper Chen -- Technical Sales Director / 脚注句存在且位于 SAY 之后 / 两单有效期一致 / 银行三要素在），与原有 14 项断言合并为 20 项一次跑完。

性能与复杂度：两份 PDF 生成 <1s，无热路径；渲染目检 4 页；脚本改动约 30 行，blast radius 限于 PI 呈现层。

## 执行细节（防回归）

- 报价单签署区本就是文本线样式，本次不动，天然与 PI 统一；
- 删除贴图后 `_qc` 渲染图中 PI 签署区不得再出现任何签名图片残影；
- md 类文件（索引、记忆）按项目铁律用 replace_in_file，禁脚本编辑；
- 临时文件（TEMP 抽取文本）用完即清；
- `05_单据/00_索引_20261018.md` 第八节两处描述同步：「ATS / Buyer 双签区」→「Cooper 文本签名线 + Buyer 签署线」；「招行 USD 四要素」→「招行 USD 三要素（户名/账号/银行）」；
- 记忆 `feedback_title_and_signature.md` 先读后补：小额试单 PI 签署人判例。

## 目录结构

```
tools/gen_ds_drivewheel_docs.py          # [MODIFY] build_pi() 签署区重构、Beneficiary 3 行、SAY 后插脚注；清理 Image/ImageReader import 与 --sig 链路
05_单据/ATS_Formal_Quote_Drive_Wheel_DS.pdf   # [REGEN] 覆盖重生成（主本）
05_单据/ATS_PI_20261019_DS01.pdf              # [REGEN] 覆盖重生成（主本，4 处微调全部落此单）
04_对外交付/D&S_DriveWheel_ATS-DW100-280/     # [REGEN] 两份副本同步覆盖
05_单据/_qc/DS_20261019/*.png                 # [REGEN] 4 张目检图刷新
05_单据/00_索引_20261018.md                   # [MODIFY] 第八节签署区/银行描述同步
memory/feedback_title_and_signature.md       # [MODIFY] 补充小额试单签署判例（先读后改）
```

## SubAgent

- **trade-reviewer**
- Purpose：改后对两份 PDF 做 R1-R15 回归审核——R2 签署（文本线+ Cooper 头衔）、R3 银行（删 SWIFT 后的合规口径登记）、数值复算（$626.20 不回退）、R5 术语（FOB 一致禁 FCA）、R6-R10 拼写/区号/版本，外加脚注英文质量与位置审校。
- Expected outcome：产出回归审核结论；P0/P1 清零后方可覆盖交付；若有阻断项，回脚本修复后复跑。

## Skill

- **engineering-ops**
- Purpose：python -m pip 环境确认、PowerShell/命令行中文路径防乱码（`python -X utf8` + unicode 转义）、临时文件清理规范。
- Expected outcome：命令一次成功，无编码/路径坑，TEMP 无残留。