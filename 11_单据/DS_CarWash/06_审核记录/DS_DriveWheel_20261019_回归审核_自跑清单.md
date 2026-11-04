# D&S 双单证回归审核 · 自跑清单（v1.1）

- 对象：`ATS_Formal_Quote_Drive_Wheel_DS.pdf`、`ATS_PI_20261019_DS01.pdf`
- 结算架构：v1.2 DAP 到门双轨（预付 $921.20 / Collect 扣除回 $626.20）
- 生成脚本断言：`tools/gen_ds_drivewheel_docs.py`（21 既有 + 21 版式 + 10 结算）
- 本清单：`DS_DriveWheel_20261019_回归审核_自跑清单.md`（自跑，不经 subagent）
- 结论：全部通过（51/51）

| # | 组 | 检查项 | 结果 |
|---|---|---|---|
| N1 | NUM | PI 行1 模具 1 Set x $285.00 = $285.00 | PASS |
| N2 | NUM | PI 行2 打样轮 8 x $42.65 = $341.20（复算） | PASS |
| N3 | NUM | PI 行3 到门空运 1 Lot x $294.80 = $294.80 | PASS |
| N4 | NUM | PI DAP 总额 285.00+341.20+294.80 = $921.00（复算，总额锁定整数） | PASS |
| N5 | NUM | Collect 路线回退 921.00-294.80 = $626.20（复算） | PASS |
| N6 | NUM | SAY 大写 NINE HUNDRED TWENTY-ONE AND 00/100 = 复算 $921.00 | PASS |
| N6B | NUM | 禁忌数字哨兵：总额/运费不得出现 911（美国报警电话） | PASS |
| N7 | NUM | 阶梯递减成立：300+ $34.85 < 100 $36.98 < 打样 $42.65 | PASS |
| N8 | NUM | 全文金额白名单：[34.85, 36.98, 42.65, 285.0, 294.8, 341.2, 626.2, 921.0] | PASS |
| N9 | NUM | 交期复算：开模+数控车削 10-12 工作日 + 包胶/后固化/外圆精磨 5-6 工作日 → 承诺 16-18 工作日 | PASS |
| N10 | NUM | 交期自然日换算 16-18 工作日 ≈ 22-25 自然日，两单一致 | PASS |
| R1 | FIELD | 计量单位齐备（1 Set / 8 Pcs / 1 Lot / 100 pcs / 300 pcs 档位） | PASS |
| R2 | FIELD | 授权签字：两单均 Shujun Tan (Max Tan) -- CEO，纯文本横线，无签名贴图 | PASS |
| R3 | FIELD | 银行三要素齐备（户名/账号/银行），无 SWIFT | PASS |
| R4 | FIELD | 品名型号锚定图纸：ATS-DW100-280 / 16WHL001 Rev 001 | PASS |
| R5 | FIELD | 贸易术语与运费互证：DAP 为主术语，运费内含为明细行3，免责区锁定 294.80 | PASS |
| R6 | FIELD | 词性对称 / 无 Freight and Insure 类错误 | PASS |
| R7 | FIELD | 买方块：Jerry Canfield + 公司 + 地址逐字，**不写头衔**（CIO/CTO 均无据） | PASS |
| R8 | FIELD | 拼写哨兵：AITESH / Aaddress / CO., LTD. 零命中 | PASS |
| R9 | FIELD | 联系方式按阿里档案：买方座机（买方）/ +86 152 8265 1307（我方） | PASS |
| R10 | FIELD | 版本一致：两单均 v1.1 (Final Commercial Binding)，签发日 19 Oct 2026 | PASS |
| R11 | FIELD | 有效期一致：15 calendar days (expires 03 Nov 2026) | PASS |
| R12 | FIELD | 单据性质声明：非税务发票 / 仅为商务与海关参考 | PASS |
| R16 | FIELD | 空运在途 5-8 天（货代口径，非 working days） | PASS |
| R13 | FIELD | 包装与试件条款齐备（Note 9 包装 / Note 7 粘接试样 / MTR + A967 证书） | PASS |
| R14 | FIELD | 免责专区 4 条带标题（运费附加费 / 清关 / 单据性质 / 汇率） | PASS |
| R15 | FIELD | 法律页脚：目的地税费排除 + DAP 术语复述 | PASS |
| K1 | REDLINE | 主术语锁 DAP High Ridge，全文禁 FCA | PASS |
| K2 | REDLINE | 表头纯英文 ATS INTERNATIONAL TRADING，无中文法定名（零 CJK） | PASS |
| K3 | REDLINE | $285.00 保留 .00（与已发报价精确匹配，登记违去零规则偏差） | PASS |
| K4 | REDLINE | 签署人 Shujun Tan (Max Tan) -- CEO（用户 2026-10-19 裁定改回 Max 留名） | PASS |
| K5 | REDLINE | PI 银行区无 SWIFT（阿里信保通道） | PASS |
| K6 | REDLINE | 汇率基准行锁定 + ±2.0% 走廊 (6.5864 - 6.8552) | PASS |
| K7 | REDLINE | 全英文（无 CJK 串漏） | PASS |
| K8 | REDLINE | 旧交期零回潮（13 working days / 17-21 / 15-18 calendar days） | PASS |
| K9 | REDLINE | 旧总额零回潮：$626.20 不得再作为 PI 总额（仅可作 Collect 调整净额） | PASS |
| K10 | REDLINE | 500 pcs 门槛保留，但零 '100% refundable' 承诺（用户 2026-10-19 裁定：工厂未确认） | PASS |
| V1 | LAYOUT | 报价单单页 + PI≤2 页，每页正文不越界（正文底 ≤ 页高−24pt） | PASS |
| V5 | LAYOUT | 报价单量产档为「仅供参考」双档：100 pcs $36.98 / 300+ pcs $34.85 | PASS |
| V6 | LAYOUT | PI 不含量产阶梯价（$34.85/$36.98 不得出现在收款凭证上） | PASS |
| V7 | LAYOUT | IP 条款 + 超 $800 de minimis 按正式入境（Section 321 免税卖点已撤） | PASS |
| V2 | LAYOUT | 签署区左右横线同高且未被分页腰斩 | PASS |
| V3 | LAYOUT | 条件双栏中缝细线居中 | PASS |
| C1 | COPY | 交付副本 ATS_Formal_Quote_Drive_Wheel_DS.pdf 文本逐字一致 | PASS |
| C2 | COPY | 交付副本 ATS_Formal_Quote_Drive_Wheel_DS.pdf 语义指纹一致（文本+页面几何+矢量图元） | PASS |
| C1 | COPY | 交付副本 ATS_PI_20261019_DS01.pdf 文本逐字一致 | PASS |
| C2 | COPY | 交付副本 ATS_PI_20261019_DS01.pdf 语义指纹一致（文本+页面几何+矢量图元） | PASS |
| H1 | ANTI | 日期：签发日 19 Oct 2026 = 系统日期；+15 日 = 03 Nov 2026 | PASS |
| H2 | ANTI | 数值：金额白名单外无其他金额（见 N8） | PASS |
| H3 | ANTI | 标准引用不写成断言：PU compound / adhesive 以书面确认为准（Note 2/11） | PASS |
| H4 | ANTI | Section 301 关税排除已披露，不写成已含关税 | PASS |
