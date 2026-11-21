# 回执 · 草稿箱提交批次（2026-11-09）

> 执行依据：`方案_AccioWork草稿箱提交_能力与实施设计_20261109.md` §2.2/§2.4/§2.5 + `交接指令_AccioWork_草稿箱提交_Qwen38Flash_10积分_20261109.md`
> 状态唯一判据：逐 item 只认 `publish_results[].publishType`（原文取自各目录 `.publish_summary.json` / `.run_publish_ledger.json`，本轮只读、未重发、未点发布）。
> 核验口径：因本轮约束「不联网」，5 个已有草稿的核验 = 本地流水字段核验（publishType=draft、settled=true），未做后台页面实测打开。

## 0. 模型与额度

| 项 | 实际值 |
| :--- | :--- |
| 实际模型 | 由客户端会话模型下拉决定，会话内运行时不暴露模型名，**无法自证是否为 Qwen 3.8 Flash**；请以客户端当前所选为准（无则 Auto 的 fallback 同理由用户侧确认） |
| 剩余额度 | 运行时未暴露积分读数，**无法读取**；本轮零发品调用、零生图、零联网、零并行，工具调用共 9 次（≤12） |

## 1. 已有 5 个草稿 · 状态核验（只核验、不重发）

全部 `publishType=draft`，`publish_type_counts.product=0`：

| 目录 | publishType | productId | 草稿链接 | 备注（流水原文） |
| :--- | :--- | :--- | :--- | :--- |
| 01_控制板_ATS-EC500 | `draft`（publishTypeSource=publish_mode） | 1602004500721 | https://post.alibaba.com/product/publish.htm?itemId=1602004500721&pubAction=draft | settled；`deductReasons=["image_num"]`、finalScore=4.4、lowScore=true → 主图不足致质量分低，可补图后**仅在草稿内编辑，不发布** |
| 06_pepsen…1062634423847（PU穿梭车轮） | `draft`（url_save_draft） | 1602004676006 | https://post.alibaba.com/product/publish.htm?itemId=1602004676006&pubAction=draft | taskId 257914359、settled=true、succeeded=1/failed=0 |
| 08_pepsen…1040636532392（金刚石切割导轮） | `draft`（url_save_draft） | 1602004672267 | https://post.alibaba.com/product/publish.htm?itemId=1602004672267&pubAction=draft | taskId 258605045、settled=true |
| 09_pepsen…1040084399376（导轮 品A/品B） | `draft`（url_save_draft） | 1602004693212 | https://post.alibaba.com/product/publish.htm?itemId=1602004693212&pubAction=draft | taskId 258552363、settled=true |
| 10_pepsen…1092282096319（洗涤龙PU轮） | `draft`（url_save_draft） | 1602004668684 | https://post.alibaba.com/product/publish.htm?itemId=1602004668684&pubAction=draft | taskId 257112153、settled=true；浮雕胶 P0 未解除，仅核验不补发 |

- 01 首次正式发布被拦回退字段 `first_time_publish_error`：流水中不存在该字段（缺失即不推断成因）。
- url-direct 四条 `productTitle` 在流水中为空字符串，上表括注仅为目录品名，非发品标题。
- url-direct 链路无 Product.xlsx 产物，不出文件清单。

## 2. 待提交 5 个目录 · material 链路入队结果

按判据「catId／价格／SKU 为空或属性错配 → blocked 跳过、不代填」逐一检查（证据：`202611061106\00_商品优化清单_20261106.md:19` 「价格、SKU/库存明细、类目 ID（catId 全部为空）」+ 各目录 grep 实测）：

| 目录 | 结果 | blocked 原因（证据） |
| :--- | :--- | :--- |
| 02_滑板车胎_9.5-250 | `blocked` | catId 空（目录内无发布类目字段）；价格/SKU 空；主图 3<4 |
| 03_PU承载轮_80x75-6204 | `blocked` | 商品发布 catId 空（仅定招 easyList URL 参数 `industryCollectTopicCatId=202222806`，非发品 catId 字段，不代用）；价格/SKU 空 |
| 04_塞尔多瓦客户询盘 | `blocked` | catId 空；价格/SKU 空；属性错配未修（`3 m` vs 实测 1040 mm，标注不代改） |
| 05_叉车轮辋_10寸OTR_13247139 | `blocked` | 商品发布 catId 空（仅 `industryCollectTopicCatId=1435` 主题参数，不代用）；价格/SKU 空；主图 2<4 |
| 07_6204RS轴承_1602005862006 | `blocked` | catId 空；价格/SKU 空；属性错配未修（6204RS `Ball Transfer Unit`，标注不代改） |

**实际入队并提交 = 0 个；本轮 material 链路零调用**（符合方案预期：catId 全空时本轮退化为已有草稿状态核验）。解锁条件：Cooper 提供 catId 映射表（价格/SKU 可留空存草稿的口径与「价格/SKU 空即 blocked」冲突时，以你一句话确认为准）。

## 3. 失败项

无失败 item（无提交即无 `publish_results[].error`；已有草稿流水中 failed=0）。禁止本地重发条款本轮未触发。

## 4. 总声明

**本轮全部 `publishType=draft`，零发布上架；无重复提交、无 catId/价格/SKU 代填、无属性代改。**
