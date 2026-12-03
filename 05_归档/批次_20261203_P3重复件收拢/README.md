# 批次_20261203_P3重复件收拢 · 逐条归因

> 批次建立：2026-12-03 · 来源：`tools/pollution_scan.py` P3（同目录同 MD5 重复，只标记不删的存量）
> 处置：**只挪不删**，4 件全部原样收入本批次，`rename_map.csv` 逐条含 MD5。

## 为什么只有 4 件（14 组里其余 10 组不动）

| 组 | 判定 |
|---|---|
| `active.json \| latest.json` ×8 | 工具运行态（.workctl_tmp/.bgcheck_runs 等），非业务资产，常驻工具本就不该碰 |
| `mk_kb_kb_words.py \| mk_kb_words.py` | **用户待拍板项**：`04_审核记录/02_审核/交接_知识库冲突排查_20261104_v01.md:204` 明写「决定是否清理」——等裁决，任何会话不得代决 |
| `_step3.stdout \| _step3_raw.json`、`direct_answer.md \| final_report.md` | `.bgcheck_runs/`、`deliveries/` 运行产物，随其生命周期 |

## 4 件的本相（11-22 批B改名治理的自伤）

1. **`外传版本_文档01/02.docx`（162B×2，同 MD5）**：实为 Word 所有者锁文件 `~$S_Product_Catalog_{CN,EN}_外传版本_v2_20261104.docx`（头部含 `Cooper Chen` 用户名字节，非 zip/docx 结构）。11-22 批A把 `~$` 前缀当「特殊符号坏名」改名成「素材」收进了知识库——**误把系统垃圾当资产**。真模板 `ATS_Product_Catalog_EN_外传版本_v2_20261104.docx`（16.0K）在同目录健在。零引用。
2. **`资质与模板_表01.csv`**：11-22 批B给 `ATS20251014MAX PI模板 - Proforma Invoice.csv` 改名时**未判重**，同一文件被登记出两个名字（同 MD5 `7a14653a…`）。被引用方是原名（`11_单据/00_索引.md:85`、`00_说明_资质与模板.md:7`、`gen_pi.py:2`），中性名 `_表01` 零引用 → `git mv` 走。
3. **`04_买家合规件_文档01.pdf`（263.8K）**：同上事故，与 `RUT ACTUALIZADO.pdf` 同 MD5（`f291ef00…`）；被引用方是 RUT 原名（`00_说明_买家合规件.md:5`、`11_单据/00_索引.md:58`），中性名零引用 → `git mv` 走。

## 教训回写

11-22 批B「改名随改」流程漏了**改名前的同目录 MD5 判重**，才造出 2+ 对双胞胎。后续批次改名前应先对同目录跑一遍 md5 比对。已在日记忆登记。

## 回滚

`git mv` 两件直接 `git mv` 回原位即恢复历史；两件 gitignored/untracked 的从本目录挪回原路径即可（见 rename_map 原路径列）。
