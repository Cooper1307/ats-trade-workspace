# 批次_20261204_皮带占位符夹清理 · 逐条归因

> 批次建立：2026-12-04 17:1x（系统时间）· 方式：`shutil.move` 整夹挪移（只挪不删）
> 台账：`rename_map.csv`（1 行）

## 挪出什么、为什么

| 挪出 | 原因 |
|---|---|
| `传动皮带/图11_belt-cn-banner_qiaoge-fuxi-saieying/`（仅 描述.txt，无 PNG） | ① 夹名含**未替换的占位符** `11_belt-cn-banner_qiaoge-fuxi-saieying`——12-03 批曾发生同类事故（当时修正为 `12_video-frame01_…`），本次又现；② 内容与保留夹**图11_drive-belt-fitment-cn 重复**：同一原件 `tb_image_share_1796308332502.png`，保留夹 PNG+描述齐备。 |

## 判定依据

- 占位符夹的 描述.txt 原件行指向 `tb_image_share_1796308332502.png`；全传动皮带目录内引用同一原件的夹共 2 个，另一夹 `图11_drive-belt-fitment-cn` 含该 PNG（md5 已对）且描述五段齐全。
- 12-04 双会话并行建档（本会话 drive-belt-* 序列 ×15、并发会话 belt-* 序列 ×15）产生的冗余；本夹是冗余集中唯一**夹名异常**者，按"重复+占位符双问题"优先处理。其余 12 对冗余夹的收敛另行批量执行（见后续批次 README）。

## 回滚

照 `rename_map.csv` 把夹挪回 `传动皮带/` 即还原。

## 关联

- 上次同类事故：`05_归档/批次_20261203_污染清理/`（`12_oil-filter_taobao-video` → `12_video-frame01`）。
- 占位符夹名是 AI 会话把模板串写进 mkdir 参数所致；**防线**：建夹脚本应断言夹名不含 `{{`/`SECRET`。
