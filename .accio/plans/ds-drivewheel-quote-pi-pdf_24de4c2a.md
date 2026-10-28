---
name: ds-drivewheel-quote-pi-pdf
overview: 用 reportlab 生成 D&S 洗车机驱动轮（ATS-DW100-280）双轨 PDF——正式报价单 + 形式发票 PI，按 trade-doc_rules R1-R15 与房屋单证版式修正阻断项后落盘 05_单据，并做渲染目检。
todos:
  - id: setup-env
    content: 按 [skill:engineering-ops] 规范安装 reportlab 并准备输出目录
    status: completed
---

# D&S 驱动轮双轨 PDF（正式报价单 + PI）生成与门禁核验

## User Requirements

1. 用 Python `reportlab` 生成两份对外商务 PDF（Letter 幅面、纯英文）：

- 正式报价单：`ATS_Formal_Quote_Drive_Wheel_DS.pdf`（打样/量产两档阶梯价 + 技术合规声明 + 授权签字）
- 形式发票：`ATS_PI_20261019_DS01.pdf`（模具费 + 8 件打样明细、总价、大写金额、交易条款、双方签署区）

2. 【严格法定红线】公司抬头必须严格为 `ATS INTERNATIONAL TRADING`，绝不出现 `CO.` 或 `LTD.`。
3. **用户终审覆盖项（2026-10-19，优先级高于内部规则）**：

- **术语锁死**：报价单与 PI 两份的 Trade Term 100% 一致，均严格写 `FOB Shanghai / Ningbo, China`，任何地方不得出现 FCA。理由：10-16 官方长邮件与旺旺留言已书面锁定 FOB，跨单据术语必须一致，不挑战买家既有认知；运费栏注明快递安排即可。
- **纯英文表头**：面向美国高管，表头仅 `ATS INTERNATIONAL TRADING` + 部门行 + 英文地址/联系，不附中文法定名。
- **`$285.00` 保留 `.00`**：允许违去零规则，与旺旺已发报价精确匹配。

4. 既定商务内容（用户脚本）：买方 Gerald L. Canfield (CIO)，D&S Car Wash Equipment Company，4200 Brandi Lane, High Ridge, MO USA 63049（Jerry 于 2026-10-19 04:53 阿里 TradeMessenger 逐字发送，电话 +1 636-253-1182 同源，来源已确认）；8 件打样 $42.65/pc + 一次性双腔模具 $285.00（累计 500 pcs 退还）= $626.20；100 件量产 $34.85/pc；Tier1 15-18 天 / Tier2 20-25 天；付款 100% T/T Advance 或阿里信保；运费快递到 High Ridge, MO（待买家快递账号或实报）。
5. 产出落位：`05_单据/`（单证主本）与 `04_对外交付/D&S_DriveWheel_ATS-DW100-280/`（交付副本）。

## 已核实事实基线（均有库内出处）

- 买家=Gerald L. "Jerry" Canfield，名片证实公司写法 `D&S Car Wash Equipment Company`；价格 $42.65/$34.85/$285.00 为已投阿里 RFQ + 直达邮件口径（`03_distilled/ATS业务交接档案/04_...:48-70,161`）。
- 技术条款出自 ATS 重绘图 `ATS-DW100-280_Carriage_Drive_Wheel_Specification.pdf`（16WHL001 Rev 001）：Note 7=首件粘接试样 + 硬度 + 尺寸报告；Note 2/11 要求注明 compound/grade、adhesive、core material；Note 9=stub 遮蔽加套管件包装；PU 70±5 Shore A 禁聚酯型、316/316L SS、ASTM A967、Chemlok 213/219、ASTM D429 Method B 'R' failure；Ø100±0.25 × 280 总长 × 180 stub、4.1 lbs。
- 银行四要素（`03_distilled/01_主体_公司与团队.md:16`）：户名 `ATS INTERNATIONAL TRADING`｜账号 `127923485732000`｜`CHINA MERCHANTS BANK, HEAD OFFICE, SHENZHEN, P.R.CHINA`｜SWIFT `CMBCCNBSXXX`。
- 房屋单证版式真源：`05_单据/PI-ATS-20261013-CO01-R1_*.html`（主色 `#1f3864`、有效期 15 日历天、SAY 大写、Beneficiary 区、双方签署区 `_assets/ATS_signature.png` + `Shujun Tan (Max Tan) -- CEO`）。

## 相对用户脚本的修正项（计划内执行）

R3（P0）补银行四要素；R9 买家电话 `+1 636-253-1182`；日期统一 `19 Oct 2026`；补有效期 `15 calendar days -- expires 03 Nov 2026`；R2 补签署区；版式改房屋色 `#1f3864`、总价深色加粗不用红色；只增不减补尺寸/compound 待确认专业表述/包装条款；`$285.00` 违 E1.8 去零规则但与已投报价一致性优先不改，登记偏差。

## 交付效果

两份 Letter 纯英文 PDF：深蓝表头细线分隔的欧美工业风正式排版，报价单两档阶梯价 + 技术合规脚注 + 授权签字行，PI 明细表 + 深色加粗总价 + SAY 大写 + 银行四要素 + 双方签署区；术语两单一致 FOB Shanghai / Ningbo, China；数值经独立复算、整页渲染目检、R1-R15 审核三道关后交付。

## Tech Stack Selection

- **生成引擎**：Python 3 + `reportlab`（platypus，用户指定；当前未安装，需 `python -m pip install reportlab`）
- **目检工具**：PyMuPDF（`fitz`，已装）渲染整页 PNG
- **审核**：`[subagent:trade-reviewer]`（R1-R15 + 英文质量 + 反幻觉三维）
- **工程规范**：`[skill:engineering-ops]`（pip/文件操作防坑）
- 无新增框架；视觉规范复用房屋单证真源 `05_单据/PI-ATS-20261013-CO01-R1_Ascender_Ingenieria.html`

## Implementation Approach

将用户内联脚本升级为**持久化参数化脚本** `tools/gen_ds_drivewheel_docs.py`：顶部单一配置区（单号/日期/买方/两档价格/条款/银行四要素 dict）驱动两份 PDF 的 story 构建，后续客户可复用。执行链：装依赖 → 写脚本 → 生成 PDF → PyMuPDF 渲染目检 → trade-reviewer 审核 → 登记索引。

关键决策与理由：

1. **reportlab 多行单元格必须包 `Paragraph`**——纯字符串 `\n` 在 Table 中渲染不可靠（截断/变字形）；另用户原脚本 `from reportlab.platypus import HRRule` 实际不存在（会 ImportError），一律改用 `HRFlowable`。
2. **主色 `#1f3864` 取代 `#003366`**——与 05_单据 既有 PI/CO 族一致；总价由红色改深蓝加粗（红色是中式单据习惯，且与视觉反 AI 味记忆冲突）。
3. **银行四要素、公司地址全部取自 `03_distilled/01_主体_公司与团队.md:16-22`**，不凭记忆；R3 规定 T/T 收款单必须四要素齐备。
4. **术语跨单据一致保持 `FOB Shanghai / Ningbo, China`（用户终审否决 FCA）**：10-16 长邮件与旺旺已书面锁定 FOB，Jerry 为核潜艇出身的细节控买家，PI 突改 FCA 会引发条款警觉；内部 R5/空运惯例让位于已发出书面凭证的一致性原则，运费栏注明"快递到门、按买家账号或实报"即可。
5. **Letter 幅面**（美国买方，用户脚本既定）；房屋 HTML 模板是 A4（哥伦比亚线），此处按买家地区用 Letter，版式语言保持一致。
6. **表头纯英文**（用户终审）：不附中文法定名，保持纯粹美资单证视觉。

性能与复杂度：两份 PDF 生成 <1s；无热路径；防技术债：参数化 + 数值在脚本内独立复算断言（qty×unit=line，分项和=total），不靠人工。

## Implementation Notes（执行细节）

- 公司抬头三处（报价单/PI/签名区）逐字 `ATS INTERNATIONAL TRADING`；**纯英文表头，不附中文法定名**（用户终审）；地址用主数据英文单证写法（不臆造 Unit 号）。
- 签署区用 `05_单据/_assets/ATS_signature.png` + `Shujun Tan (Max Tan) -- CEO`（房屋 PI 惯例，R2 授权签字）；报价单用文字授权签字行（Cooper Chen, Technical Sales Director）。
- 对外文件零 `[!] 待核`/内部批注；日期全篇 `DD Mon YYYY`；金额两位小数（PI/报价单属会计凭证层，不适用说服层去 .00 记忆）；Paragraph 内 `&` 必须转义 `&amp;`（D&S）。
- E1.8 偏差登记：`$285.00` 保留原值与已投报价一致（用户终审确认）。
- 只增不减：报价单补 Ø100±0.25 × 280 × 180 stub、70±5 Shore A、4.1 lbs、Note 2/11 的 compound/adhesive 以供应商书面确认为准的专业表述、Note 9 包装条款；不改任何已投价格数字。
- 渲染目检 PNG 暂存 `05_单据/_qc/DS_20261019/`；数值目检 + 版式目检（标题/表头/签署区不溢出）双查后才交付。

## Architecture Design

```
配置层（客户/单号/日期/明细/条款/银行 dict，单一数据源）
   ↓
渲染层（platypus：header → meta → parties → table → SAY → terms → beneficiary → sign）
   ↓
输出层（05_单据/ 主本 → 04_对外交付/D&S_.../ 副本）
   ↓
质检层（脚本内复算断言 → PyMuPDF 渲染目检 → trade-reviewer R1-R15 审核）
```

## Directory Structure

```
tools/gen_ds_drivewheel_docs.py                                    # [NEW] 持久化参数化生成脚本
05_单据/ATS_Formal_Quote_Drive_Wheel_DS.pdf                        # [NEW] 正式报价单主本（Letter、纯英文）
05_单据/ATS_PI_20261019_DS01.pdf                                   # [NEW] 形式发票主本（Letter、纯英文）
04_对外交付/D&S_DriveWheel_ATS-DW100-280/                          # [MODIFY] 放入两份 PDF 副本
05_单据/00_索引_20261018.md                                        # [MODIFY] 新增「八、D&S Car Wash（美国）」节；md 用 replace_in_file，禁脚本改文档
05_单据/_qc/DS_20261019/*.png                                      # [NEW-临时] PyMuPDF 渲染目检图
```

## Key Code Structures

配置 dict 字段（pi_no / quote_no / issue_date / validity / buyer{name,title,company,address,phone} / lines[{no,desc,qty,unit,unit_price}] / trade_term / freight_term / payment_term / bank{beneficiary,account,bank,swift}）；`build_quote(cfg)->list[Flowable]` 与 `build_pi(cfg)->list[Flowable]` 两个纯函数；数值断言 `assert abs(qty*unit_price-line_total)<1e-9 and abs(sum(lines)-total)<1e-9` 在 doc.build 前执行。

## Agent Extensions

### SubAgent

- **trade-reviewer**
- Purpose: 两份 PDF 生成并渲染目检后，按 `rules/trade-doc_rules.md` R1-R15 做字段级审核（单位/签署/银行四要素/品名/术语/拼写/区号/版本）+ 商务英文质量审校 + 反幻觉三查（日期/数值/法规）。
- Expected outcome: 产出审核报告（结论 → 字段级明细 → 待核清单 → 落地记录），P0/P1 阻断项清零后才登记索引交付。

### Skill

- **engineering-ops**
- Purpose: pip 安装 reportlab、PowerShell 复制文件、PyMuPDF 渲染等命令的工程防坑（PATH 刷新、编码、删除规范）。
- Expected outcome: 命令一次执行成功，不踩编码/路径/权限坑，无残留临时文件。