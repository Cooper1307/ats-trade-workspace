# D&S 驱动轮 16WHL001 · 图纸与模型档案（内部留档 · 禁外发）

> 本目录为**未脱敏原件**的工作区存档，仅限内部。对外（供应商）版本见
> `04_对外交付/D&S_DriveWheel_ATS-DW100-280/`（ATS-DW100-280 图号 + ATS 抬头）。

## 来源

- 客户：D&S Car Wash Equipment / Supply（美国密苏里 High Ridge），对接人 Jerry Canfield（jcanfield@dscarwash.com）
- 来件：Jerry 于询价（2026-10-12 前后，ECN 261001）发送的 2 页工程图纸 PDF（AutoCAD 2027 绘制）
- STEP：`16WHL001 - CARRIAGE DRIVE WHEEL.001.step`（经 OpenCASCADE 系工具再导出，AP214，mm）
- 入档时间：2026-10-16 12:41（原件来自微信 RWTemp 临时目录，如不清空会被自动清理，故转入本档）

## 文件中内容（内部参考）

- 件号：16WHL001（客户图号）；PROD. REV. 001；SIZE B；WEIGHT 4.1 LBS；制图 DRAWN JC 10/12/26
- 零件：CARRIAGE DRIVE WHEEL（洗车设备 carriage 驱动轮）：316/316L SS 冷拔圆钢 Ø25 h9 轴芯 + 聚醚型聚氨酯 70A ±5 热浇注包胶
- 关键尺寸：总长 280、包胶外径 Ø100 ±0.25（ground）、外伸 stub 180 ±0.5、PU 覆盖 5
- 工艺要点：2×Ø8 交叉通孔 + 2×3.0mm 环形槽机械锁；Al₂O₃ 喷砂 Ra 3–6µm + Chemlok 213/219 底涂 + ASTM D429 Method B 100% 橡胶本体撕裂。

## 脱敏执行记录（2026-10-16）

按 Cooper 确认的「五点脱敏 + 抬头替换」方案执行，工具：`tools/redact_pdf_text.py`（PyMuPDF 红墨级真脱敏，非贴图覆盖）：

| # | 位置 | 处理 | 结果 |
| :--- | :--- | :--- | :--- |
| 1 | Sheet 1&2 右下角图号栏 | `16WHL001` → `ATS-DW100-280` | ✅ 两页均已替换 |
| 2 | Sheet 1 右下角原厂主标题栏 | D&S logo / 公司名 / 地址 / 电话 / 官网 / 邮箱 / `DRAWN JC 10/12/26` 整块涂白，回写 ATS 抬头 + `DRAWN: Cooper Chen 2026-10-16` | ✅ |
| 3 | Sheet 1 保密声明框 | 全框涂白（含末行 PERMISSION...IS PROHIBITED），回写 ATS PROPRIETARY 声明 | ✅ |
| 4 | Sheet 1 Note 1 | `BY D&S` 涂抹，保留前句 | ✅ |
| 5 | Sheet 1 REVISIONS 行 | `10/12/26｜JC｜261001` → `2026-10-16｜ATS｜A01`（PROTOTYPE – RFQ 保留） | ✅ |
| 6 | PDF 元数据（方案外补充） | Author/Title/Creator/Producer 原为 D&S Car Wash Supply，已改写为 ATS | ✅ |
| 7 | STEP 文件（方案外补充） | 文件名改为 ATS-DW100-280；**文件内产物名 `16WHL001_CARRIAGE_DRIVE_WHEEL`（2 处）与 FILE_NAME/FILE_DESCRIPTION 全部改写**，几何 5477 实体未动 | ✅ |

**终检（pdftotext 词频）**：D&S / 16WHL001 / dscarwash / Brandi / 636 / techsupport / 261001 / High Ridge / CAR WASH SUPPLY / JC 全部为 0；工程数据（Ø100、280、Ø25、180、CHEMLOK、D429、PROTOTYPE、316、70±5、RUNOUT、DATUM、ASTM A967）全部在档。QC 渲染图见交付目录 `_qc/`。

## 备注

- 供应商版本图纸上的制图人「Cooper Chen 2026-10-16」为商务抬头口径（供应商工作文件），原始设计出处以 Jerry 10/12/26 版本为准，见本目录留档原件。
- 对外发送前确认：与 D&S 的合作条款允许委托第三方厂生产；附件勿夹带其他客户资料。

---

## 追加记录：v2 重绘（2026-10-16 13:20，Cooper 指示重修排版）

v1 版存在白块出界压线、`CO., LTD.` 违反法定名、文字未居中、Note 1 未重排等问题。按 Cooper 细化规格用 `tools/redact_pdf_text.py` v3 从**原始 PDF 重做**并覆盖交付件 `ATS-DW100-280_Carriage_Drive_Wheel_Specification.pdf`：

**法定名红线**：全文 `ATS INTERNATIONAL TRADING`，**零 `CO.` / `LTD.`**（v1 的 CO., LTD. 已根除；元数据同步改写）。

| 项 | v2 处理 |
| :--- | :--- |
| 白块逻辑 | 全部白块内缩 1.5pt 于单元格内框，不碰黑框；apply 后按 0.5pt 重画全部单元格封闭边框 + 保密框内分隔线 |
| 公司抬头 | `ATS INTERNATIONAL TRADING` 加粗居中（单元格净宽 126.7pt，9.5pt 需 145pt 放不下，实测自适应 **8.3pt**，仍大于原 D&S 的 6.8pt）；`Custom Engineering & Machinery Division` 6.5pt 居中 |
| 专属联络 | `Mobile: +86 15282651307 ｜ Email: cooper.c@atstrading.cn` 5.5pt 两行，置于左上角单元格（原 D&S logo 位图格；标题栏底条已被 SCALE/WEIGHT/SHEET 占据） |
| 零件名 | DESCRIPTION 单元格 `CARRIAGE DRIVE WHEEL` **原样未动** |
| 图号 | `ATS-DW100-280` 加粗 **10pt** 居中于 DWG NO. 值格（顶部 DWG. NO. 标签保留） |
| 制图/日期 | DRAWN 行 NAME/DATE 值格：`Cooper Chen` ｜ `2026-10-16`（DRAWN/ENG APPR./MFG APPR. 标签与 --- 保留） |
| 保密框 | 整框涂白 + 重画外框与内部分隔线；`PROPRIETARY & CONFIDENTIAL.` + ATS 版权句（5.5pt，4 行） |
| Note 1 | 原文整段涂白（含编号列 `1.`，编号列在 page y 28–32.5）后重排为两行 5.4pt，无 `BY D&S` |
| REVISIONS | `A 01 ｜ PROTOTYPE – RFQ ｜ --- ｜ 2026-10-16 ｜ ATS ｜ A01`，JC/261001 清零 |
| logo | D&S logo 是 348×695 位图（非文本层），整格涂抹 + 图像级移除，`CAR WASH SUPPLY` 横幅随之清除 |

**踩坑记录（工具复用必读）**：
1. **MuPDF 对 /Rotate 270 旋转页二次 `apply_redactions` 会损坏旋转文本**（实测 DESCRIPTION 值被截断移位成 `CARRIAGE DRIVE WH`）——必须所有 annot 一次性提交、**单次 apply**。
2. AutoCAD 类 PDF 的 `get_drawings()` 常把整页合成少数巨型 path，bbox 覆盖全页，**不能用来选区**（会误抹整个图面）。
3. `insert_textbox` 对旋转文本有约 1.72 倍行高惩罚（字号被压瘪），改用 **`insert_text` 单行 + 实测校准公式**（视觉中心 = 插入点 + 0.38×字号）。
4. Note 区涂白须覆盖编号列（page y≈28）与整行宽度（第一行实测延伸至 y≈464，约 430pt 宽）。

**终检（2026-10-16 13:20）**：
- span 级回归：原稿 → 输出，移除 20 项**全部**为身份泄漏点（D&S 全套/16WHL001/JC/261001/10-12-26/old Note 1），新增 16 项**全部**为 ATS 值；编号列 2.–11. 无一丢失；工程数据（尺寸/公差/GD&T/Notes 2–11/材料表）span 级零变动。
- 泄漏词频：D&S / 16WHL / dscarwash / Brandi / 636 / techsupport / 261001 / High Ridge / CAR WASH SUPPLY / CO. / LTD —— **全部 0**（Note 3 的 `CAR WASH CARRIAGE DRIVE` 为工况描述，按工程需要保留，如需抹掉一句话的事）。
- 渲染回归：两页全图 + 标题栏放大已入 `_qc/`（v2 后缀）。

## 追加记录 2：STEP 换行符修复（2026-10-16 13:43，Cooper 要求复核「是否脱敏且数据没问题」）

复核 `04_对外交付/D&S_DriveWheel_ATS-DW100-280/ATS-DW100-280_Carriage_Drive_Wheel.step` 时发现：12:41 生成时用 Python 文本模式写入，把原件的纯 LF 换行（8,137 行）转成了 CRLF（文件虚胖 8,137 B，功能无损但偏离原字节）。已用**二进制模式**从原件重新生成（byte 级 replace，零附带改动）：

- 与原件的有意差异**仅 6 行**：FILE_DESCRIPTION 1 行、FILE_NAME 块 3 行、`#7 = PRODUCT(...)` 2 行（产品名+描述）；净增 +66 B。
- 复核四级证据：① 反向替换后与原件**逐字节一致**；② 2,150 个 CARTESIAN_POINT **有序列表完全相等**；③ 实体数 5,477 = 5,477；④ 包络 70.00 × 32.50 × 280.00 mm、单位 mm、Schema AUTOMOTIVE_DESIGN、圆弧半径分布（r12.5×21 / r11×18 / r11.5×4 / r48×4 / r50×2）与原文件完全一致。
- 脱敏终扫：16WHL / D&S / JC / Jerry / Canfield / Brandi / High Ridge / dscarwash / techsupport / 261001 / Open CASCADE —— **全部 0**；非 ASCII 0；邮箱/URL 0。
- 最终文件：379,991 B，纯 LF 换行（CRLF=0 字节级确认）。
- 教训：文本模式读写会触发 Windows 换行转换——处理 CAD/工程文件一律用二进制模式（`'rb'/'wb'`）。

## 追加记录 3：书签大纲与图层组名修复（2026-10-16 13:53，Cooper 指示）

Cooper 发现 PDF 书签残留旧模板痕迹。核查确认：书签树有 6 条 AutoDog 模板书签（`10PLT260801 - PUMP MOUNTING PLATE.001-Layout1/2.pdf` 等），且同名字符串还深埋在 **Catalog `/OCProperties` 图层组显示名**里（`garbage=4` 回收不掉，因仍被目录引用——这是比书签本身更隐蔽的泄漏点，之前的纯文本层泄漏扫描抓不到它）。

处理（方案 2：替换为 ATS 规范书签）：
- `set_toc()` 整体替换为：`ATS-DW100-280 Sheet 1: Wheel Assembly`（p1）/ `ATS-DW100-280 Sheet 2: Core Shaft Machining`（p2）；
- `OCProperties/D/Order` 图层组名外科式改名：`(10PLT260801 - PUMP MOUNTING PLATE.001-LayoutN.pdf)` → `(ATS-DW100-280 Sheet N)`，OCG 引用全保留；
- 保存 `garbage=4, deflate=True`。

终验：书签恰为 2 条 ATS；`10PLT/PUMP/MOUNTING` 在全对象+解压流 0 残留；文本层泄漏全 0；关键工程内容（CARRIAGE DRIVE WHEEL/Ø100/CHEMLOK/D429/PROTOTYPE）在档；**同渲染器逐像素对比两页零差异**（图层改名对画面无影响）。文件 323,430 B。

踩坑：① PDF 泄漏扫描必须覆盖**非文本层**（书签 /Outlines、图层 /OCProperties、元数据、命名目标 /Names）——纯 pdftotext 搜索会全部漏掉；② 交付件被外部程序（预览面板/阅读器）占用时 `os.replace` 报 WinError 5，可先 `open('rb+')` 探测，用**原位覆写**（r+b 写入+truncate）绕过重命名权限。

## 追加记录 4：议价证据归档与成交结果（2026-10-19）

- **谈判录音**：`价格谈判工厂New Recording_20261019111845.mp3`（34m56s）→ 已拆 4 段投喂 Gemini；四段照录+复核落盘 `00_Inbox/20261019_D&S驱动轮价格谈判录音Part01~04_照录与复核.md`。
- **议价证据**（新增子目录）：`议价证据_20261019/`——微信确认截图 ×3 + 工厂报价单截图 ×2（PEPSEN 报价单 **BS-H-2609-000001**，2026-10-19 制表胡睿强，原件 340/300/2000）。
- **成交结果**（2026-10-19 13:29 微信书面确认，供应商=上海博盛聚氨酯制品有限公司 PEPSEN，对接人 胡睿强）：打样 **¥270/件**、批量 **¥240/件**、模具费 **¥1,800/套**。
- **未闭环三项**：① 工厂未出修改后正式报价单（原件仍为旧价）；② **交期作废未书面更新**（原件 7/5/15 工作日，工厂自认漏计金属件加工）；③ 买方主体「武汉艾特斯科技有限公司」与电话自述「贸易有限公司」不一致，进出口权与专票待核。
- [建议] 补入：工厂报价单 PDF 原件 + 修订版报价单（270/240/1800 + 新交期 + 收款账户）。

## 追加记录 6：同类件照片（2026-11-03）

`同类件照片/ATS_Similar_PU_Wheel_01.jpg`（1400×881，112.9 KB，EXIF 已清）
- 取自 `上海博盛企业介绍.pdf` 第 18 页内嵌图（xref 561，原图 3000×1889），裁 0.5% 边 + 缩放 + JPEG q88。
- 内容：米白热浇注 PU 包胶辊 + 车削阶梯钢轴，黑底，无厂标/中文/铭牌。
- 用途：对客「similar part」附件（Jerry 2026-10-31 索要）；**不可**宣称自有产线或客户本件；整本画册仍严禁外发。
- 详见 `同类件照片/README.md`（含使用边界与不足）。

## 追加记录 5：中文图纸（2026-11-02）

`中文图纸/` 下两份，均为 2 页、版式与原图一致，**内部阅读用、不得作为对外附件**：

1. `16WHL001_中文图纸_20261102.pdf` —— 客户原图（含 D&S 抬头与图号）的中文对照版
2. `ATS-DW100-280_Carriage_Drive_Wheel_Specification_中文.pdf` —— ATS 脱敏版规格书的中文对照版（2026-11-02 从 `04_对外交付/` 移入，避免误当对外件发出）

- 做法：**只改 PDF 文字层**——线图、剖面线、尺寸数字与公差符号全部原样；说明 1–11 与材料备注整块重排，其余标签逐行原位替换（含页面 /Rotate 270 的竖排处理）。
- 生成脚本 `tools/pdf_draw_zh.py`（词表内嵌，`--demo` 重跑即更新；改词表即可修词）。
- 保留英文：公司名 `D&S CAR WASH SUPPLY`、地址与电话传真、图号 `16WHL001`、全部尺寸数字。
- 页脚灰字：`内部中文对照版（非受控）· ATS 2026-11-02 · 不得外发`。
- ⚠️ 仍含 D&S 名称、图号与总部联系方式，**对外发送仍须走脱敏流程**，不可直接作报价附件。

