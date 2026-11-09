# 中英翻译准确性与数据口径规则

> 版本：v1.0 ｜ 建立：20261103 ｜ 真源：09_阿里后台AI知识库/01_模块正本/16_bilingual_glossary_kb.md；09_阿里后台AI知识库/01~10 正本及对应 CN 正本；03_distilled/04_单据审核规则清单.md；03_distilled/14_阿里国际站_定价方法论.md；03_distilled/21_供应链与货代资源SOP.md；03_distilled/23_受控英语写作_ASD-STE100借鉴.md；03_distilled/26_工业配件公式化精准定位与AI诊断定位SOP.md；03_distilled/data/ats_master.json；.accio/skills/plain-idiomatic-copy/references/term_glossary.md ｜ 审校状态：待人工终审

## 1. 单位与数字书写

- 长度统一使用 mm，质量使用 kg 或 t，体积使用 CBM，电压使用 V，电流使用 A，功率使用 kW，压力使用 bar，频率使用 Hz，容量使用 Ah，时间使用 working days 或 days。数字与单位之间保留半角空格，如 500 kg、1500 mm、2 t。
- 千分位使用逗号，小数点使用句点。数字区间使用 en dash，如 15–25 working days；不得用连字符代替范围，也不得把区间抹平为单一数字。
- approx. 只用于真源已经给出近似值或航程估算的场景，并与具体单位或区间同写，例如 approx. 28–38 days。型号、铭牌数据、合同金额和已核验尺寸不得自行加 approx.。
- 公制为主；若真源同时给出英制，保持原始换算并标明 in 或 lbs，不自行重算、舍入或替换公制原值。
- 符号必须原样保留：Q、c、h1、h2、h3、h4、h6、h7、h13、Ast、Wa、Wc、y、b10、b11、b5。符号不得改成普通英文单词或大小写混写。

## 2. 禁止直译与术语选择

- lead time 译为交货期或生产交期；它只覆盖真源定义的生产、品控及交至中国出发港仓库周期，不等于 ocean transit time 海运航程时间。
- rated load 译为额定载荷；load capacity 依据上下文译为承载能力或载荷能力；residual capacity 若真源出现，译为残余载荷。承重是结构或支撑语境的口径，不能把三者互换。
- host machine 译为宿主整机；spare part 译为备件；complete assembly 译为总成。整机不能译成配件，配件也不能写成整机。
- warranty 译为质保或保修；remote parts support 译为远程零件支持。远程零件支持不是质保期，也不是免费维修或无限期服务。
- domestic short-haul delivery 译为国内短驳送仓；不要写成 free delivery。只有真源明确且带书面确认边界时，才可描述免国内短驳费。
- freight and insurance 使用名词对称结构；不要误写为 freight and insure。billed weight 译为计费重量，volumetric weight 译为体积重。
- Full Container Load 使用整柜，Less than Container Load 使用拼箱；不要把 LCL 写成小柜或把 FCL 写成满货量。
- Free on Board、Cost and Freight、Cost Insurance and Freight、Delivered at Place、Delivered Duty Paid、Carriage and Insurance Paid To 必须保留对应缩写 FOB、CFR、CIF、DAP、DDP、CIP，并按 Incoterms 2020 解释责任边界。

## 3. 数据口径与风险边界

- 每个型号、尺寸、重量、载荷、周期、HS Code、认证号、标准号均须能回溯到来源文件。来源不清时写【待核实】，不得估算或用行业常识补齐。
- VDI 2198 是参数符号约定，不等于某一产品已经取得认证。CE、ISO、EN、DoC、HS Code 也必须按具体型号、目的地和证据范围表述。
- 付款、交期、运费、关税、质保、免费送仓和兼容性均属于受条件约束的信息。使用 subject to written confirmation、subject to nameplate cross-check 或模型专属条件，避免扩大承诺。
- 关税、清关和当地认证适用性由买方作为 Importer of Record 核实当地最终归类。不要把 DAP、CIF 或平台保障写成目的地税费已经全部承担。
- 贸易单据须保持 PI、CI、PL、B/L、CO、Form E、Form F、T/T 等缩写和中文释义一一对应，数量必须带单位，产品代码必须与 PO 和 Description 自洽。

## 4. 平台 RAG 书写约束

- 内容采用短句、单一事实、稳定字段名和可检索的英文术语。每条定义只表达一个业务判断，并保留必要限定语。
- 不使用英文双引号，不使用 emoji，不使用夸大、保证式或不可核验的措辞。兼容性优先使用 designed to fit、verified equivalent 或 compatible replacement。
- 不混入个人联系方式、账户信息、纳税识别信息、银行信息、人名、供应商名称、子账号标识、内部成交条件或具体成交金额。
- 同一概念在标题、正文、表格和问答中必须沿用术语表译法；如真源存在冲突，保留并列口径并标注【待核实】，不得替某一版本背书。

## 5. AI 自检清单

1. 术语是否在 16 号总表出现，英文、中文、符号和单位是否逐项一致。
2. 数字是否来自真源，单位是否正确，区间是否保留，是否误把交货期写成航程时间。
3. 是否区分承重、额定载荷、残余载荷；整机、配件；质保、远程零件支持；国内短驳送仓、免费送货。
4. Incoterms、单证缩写、HS Code、CE、ISO、EN 和 VDI 2198 是否带有正确的适用边界。
5. 是否删除个人及内部敏感信息，是否使用【待核实】处理未证实字段。
6. 是否无英文双引号、emoji、夸大承诺和不可回溯数字；是否以 subject to written confirmation 等限定语收束条件信息。
7. 最后按契约第 8 节执行敏感信息、双引号与 emoji、绝对化与实体身份违规三项扫描，并确认命中数为 0。
