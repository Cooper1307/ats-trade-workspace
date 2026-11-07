---
name: workspace-governance
description: 全工作区「结构与命名治理」的常驻体检与执行入口。当用户要求「排查/审计/体检整个工作区」「更新文件结构/目录层级」「文件名不规范/看不出用途」「更新或检查索引」，或直接说「工作区太乱了」时使用。核心是调用 tools/workspace_inventory.py --audit 先出实测数据，再按「不可读三分类（A 该改 / B 冻结不改 / C 在途不改）」与「只移不删、一目录一索引」规则处置；禁止臆造用途、禁止用脚本编辑 md 文档。
---

# 工作区结构与命名治理（workspace-governance）

> 一句话：**先体检出数，再按类别精准处置，不盲改、不臆造。**

## S1 体检（只读，先出数）
```bash
python -X utf8 tools/workspace_inventory.py --audit
python -X utf8 tools/workspace_inventory.py --audit --json                       # 机读
python -X utf8 tools/workspace_inventory.py --audit --report 04_审核记录/体检_YYYYMMDD.md
```
输出 6 段：① 顶层白名单越界 ② 索引覆盖（域级 + 需补子目录） ③ 命名可读性（按域） ④ 空目录 ⑤ >5MB 文件 ⑥ 重复 basename。

## S2 不可读三分类（决定改不改）
| 类 | 判定 | 处置 |
|---|---|---|
| **A 业务件真不可读** | 工作层且能从目录/清单推断用途 | ✅ 按命名公式改 |
| **B 冻结导出源图** | `_source/img`、`*_files/`、`2/`、`01_原始素材`、`05_归档` | ❌ 不改（路径=链接依赖 / 改名冻结） |
| **C 在途 / 图号反查件** | 分类清单靠原名「图号」反查、或标注在途 | ❌ 不改（改则断追溯） |

## S3 命名规范（让用途可见）
公式：**`<主体/客户>_<产品/项目>_<用途类型>_<YYYYMMDD>_<序号>.<ext>`**
用途类型词表（固定）：报价单 / PI / 合同 / 图纸 / 参数表 / 接线图 / 现场图 / 仓库图 / 包装图 / 货源图 / 截图 / 水单 / 报关单 / 提单 / 证书 / 清单 / 核验表 / 方案 / 报告 / 照录 / 复核 / 索引。
- 不可看图（模型不支持）→ 只写可确认上下文；不确定标 `【待确认用途】` 登记，不臆造。
- 禁：裸 `图NN`/哈希/UUID/`image(N)`/空格/`(1)(2)`。

## S4 执行（安全改名，绝不裸改）
```bash
# 1) 出清单供判定
python -X utf8 tools/workspace_inventory.py --format csv --root "<区>" --out inv.csv
# 2) AI 依据目录/内容产出 <原relpath>,<newname> 映射 CSV
# 3) 干跑 → 落盘（内置 扩展名一致 / 0字节跳过 / 不覆盖 / 同目录去重 校验）
python -X utf8 tools/workspace_inventory.py --root "<区>" --map rename_map.csv        # dry
python -X utf8 tools/workspace_inventory.py --root "<区>" --map rename_map.csv --go   # 落盘
```
- 改名前后 `refcheck_20261018.py` / `refs_scan.py` 复核引用，现役文档引用必须同步。
- 提交用定向 `git add` + `git commit --only`；并发会话下禁 `git add -A`。

## S5 索引
- **一目录一 `00_索引.md`**，粒度=业务域 + 复杂业务子目录；冻结/资源/代码/`_历史`/`_qc`/`_解压` **不建**（父级索引覆盖）。
- 索引含：用途 / 件数 / 状态 / 唯一真源 / 红线 / 历史去向。

## 红线
1. `01_原始素材` 改名冻结；`*_files/`、`2/`、`_source/img` 不改。
2. 在途件 / 图号反查件不改；历史审核报告/CHANGELOG/memory 保留原名（只登记）。
3. **禁止用脚本编辑 md 文档**（md 增删改一律 `replace_in_file`/`write_to_file`）；脚本只做文件系统/体检/改名。
4. 只移不删、原名不动、批量改动留 `rename_map.csv` 与归因备注。

## 路由
| 要做 | 跑什么 |
|---|---|
| 全工作区体检 | `workspace_inventory.py --audit` |
| 文件名审计（图片坏名） | `skills/asset-filename-guard/scripts/audit_filenames.py --root <区>` |
| 搬文件 / 改名之前：查谁提到了它 | `python -X utf8 tools/who_mentions.py 文件名`（分出要跟着改的、当时的记录、红线清单禁改的） |
| 批量改名之后：整体引用体检 | `tools/refs_scan.py --map <映射表> --out <报告>` / `tools/refcheck_20261018.py` |
| 结构审计（重号/红线） | `tools/struct_audit.py` |
| 单目录一屏化 | `skills/deal-folder-hygiene` |
