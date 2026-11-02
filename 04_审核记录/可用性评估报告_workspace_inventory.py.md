# 可用性评估报告：`tools/workspace_inventory.py`

- **评估对象**：`tools/workspace_inventory.py`（命令行工具，单文件 ~259 行）
- **评估日期**：2026-10-29
- **评估方法**：静态代码走查（逐行复核源码）+ 已完成的冒烟测试实证（曾在 `.codebuddy/rules` 小目录跑通 `--preview`，输出含内容预览片段，功能可用）
- **交付形式**：结构化 Markdown 报告（仅分析，不对源码做改动）
- **说明**：本工具为命令行程序，无图形界面。原需求的「用户界面易用性 / 多设备适配」两项维度，按 CLI 语境映射为 **「命令参数易用性与帮助文档」** 与 **「跨平台（Windows 中文路径 / PowerShell）适配」**。

---

## 一、评估范围与总体结论

`workspace_inventory.py` 提供双模式：
- **list 模式**（默认）：递归列出根目录下全部文件名，支持 `txt/csv/json/md` 输出、`--preview` 内容预览、`--exclude`、`--include-hidden`、`--out`。
- **map 模式**（带 `--map`）：按 CSV 映射（`relpath -> newname`）做安全改名，默认干跑，`--go` 落盘。

**总体结论**：核心安全设计扎实（改名原子中止、扩展名/重名/0 字节/占用多重拦截），但存在若干**跨平台健壮性与双模式一致性**问题，会直接影响目标用户（中文 Windows + PowerShell 环境）的开箱体验。

**严重程度分布**：无 P0（无数据破坏或硬失效）；P1 共 4 项（跨平台中文路径兜底缺失、map 模式忽略 `--exclude`、list/map 的 `--root` 无一致性约束、大目录无进度与流式输出）；P2 共 8 项（体验与一致性打磨）。

---

## 二、五维度逐项评估

### 维度 1 · 命令参数易用性与可理解性（映射：参数命名 / 帮助文档）
- **良好**：参数命名语义清晰（`--root`/`--format`/`--preview`/`--map`/`--go`）；argparse 自动生成 `-h`；docstring 给出完整用法示例；CSV 输出用 `utf-8-sig` 便于 Excel 打开。
- **问题**：
  - `main()` 仅对 `--root` 给 `default=os.getcwd()`（L241），但 docstring 示例全部用绝对路径（L14–26），新手极易在错误目录运行而不自知。
  - docstring 与 `argparse -h` 信息存在重复与潜在漂移风险（L2–35 vs L240–249）。
  - docstring 示例含字面占位符 `"..."`（L18、L21），直接复制会失败。
  - 未提供 `--no-default-exclude`，且文档未列明「默认排除集合不可关闭」（见维度 5）。

### 维度 2 · 关键操作流程顺畅程度（list → AI 出映射 → dry-run → `--go` 闭环）
- **良好**：闭环逻辑清晰，干跑先行、确认后 `--go` 落盘，符合安全习惯。
- **问题（P1）**：**list 与 map 的 `--root` 无任何一致性约束**。list 用 `--root X` 生成的 CSV，若 map 漏写 `--root X`（回退到 `cwd`），所有 `relpath` 会在索引中 miss，输出端表现为「大规模 `[miss]`」，用户难以察觉是根目录不一致导致（D3）。
- **问题**：map 模式忽略 `--exclude`（见维度 5 D2），若用户在 list 阶段依赖排除得到干净 CSV，两端口径不一致，闭环存在隐性错位。

### 维度 3 · 错误提示与反馈机制有效性
- **良好**：map 模式错误前缀语义清晰（`[miss]`/`[dupsrc]`/`[ext ]`/`[dupdst]`/`[clash]`/`[empty]`/`[fail]`）；存在错误时原子中止（`[abort]`，L214–217）；list 的汇总统计走 `stderr`（L149），不污染 stdout 管道。
- **问题**：
  - 错误汇总只在末尾打印（L210–212），万级文件时定位单条失败需肉眼翻找，缺逐条行号/锚点。
  - list 模式扫描期间**无任何进度/计数反馈**（见维度 4），易被误判为卡死。

### 维度 4 · 响应性能与扫描体验
- **问题（P1）**：`do_list` 先将全部文件路径与元数据**完整载入内存列表**再统一输出（L102–112），不做流式写入、无进度条。对工作区全量（可能上万文件）而言：① 内存峰值高；② 扫描期零反馈，用户无法区分「正在扫」与「已卡死」。
- **潜在 I/O 放大**：`--preview` 默认关闭（L244），但若开启，会对每个文本文件 `open+read`（L71–80），大目录文本文件多时额外 I/O 明显。属可控，但应在文档提示大目录慎用。

### 维度 5 · 跨环境 / 设备适配（映射：Windows 中文路径 / PowerShell）
- **问题（P1，最高优先）**：**中文路径强依赖手动 `python -X utf8`**。`main()` 仅 `sys.stdout.reconfigure(...)`（L236–239），未处理 `sys.argv` 解码与文件系统编码；在 Windows GBK 代码页的 PowerShell 下，直接传入中文 `--root` 可能触发 `UnicodeDecodeError` 或路径乱码，而本工具的**首要使用场景就是中文工作区路径**。缺少「内置 UTF-8 兜底」（如设置 `PYTHONUTF8=1`、用 `os.fsdecode` 归一 argv、或对 stdin/stderr 一并 reconfigure）。
- **问题（P1）**：`do_map` 中 `exclude = set(DEFAULT_EXCLUDE_DIRS)` 硬编码（L160），**未读取 `args.exclude`**；且 `iter_files(..., True)` 硬编码 `include_hidden=True`（L162），**忽略 `args.include_hidden`**。后果：用户在 map 阶段传的 `--exclude`/`--include-hidden` 是**静默无效的空操作**，意图落空（D2）。
- **问题**：无 `--no-default-exclude` 开关，默认排除集合（`.git`/`node_modules`/`__pycache__`/`.codebuddy` 等，L42–45）不可关闭；当用户确实想盘点 `.codebuddy` 或 `node_modules` 时无法满足，且文档未提示该默认行为。

---

## 三、问题清单（分类 + 严重程度分级）

| 编号 | 分类 | 维度 | 严重程度 | 代码位置 | 说明 / 复现 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| D1 | 跨平台适配 | 维度 5 | **P1** | `main()` L236–239 | 中文 `--root` 依赖手动 `-X utf8`；GBK 下传中文路径可能崩/乱码。复现：PowerShell 默认编码传中文绝对路径 |
| D2 | 双模式一致性 | 维度 2/5 | **P1** | `do_map` L160–162 | map 模式硬编码默认排除且 `include_hidden=True`，`--exclude`/`--include-hidden` 静默失效 |
| D3 | 流程闭环 | 维度 2 | **P1** | `main()` L241, `do_map` L154 | list 用 `--root X` 但 map 漏写 → 全部 `relpath` miss，无提示根目录不一致 |
| D4 | 性能/扫描体验 | 维度 4 | **P1** | `do_list` L102–112 | 全量先入内存再输出、无进度；万级文件零反馈、内存峰值高 |
| D5 | 可理解性 | 维度 1/3 | P2 | L136, L139, L149 | `mtime` 以 Unix epoch 浮点输出，人类不可读；建议格式化为日期 |
| D6 | 健壮性 | 维度 3 | P2 | L172 | CSV 表头跳过集合固定为 4 个值，自定义中文表头（如 `原文件,新文件`）被误当数据行 |
| D7 | 功能缺失 | 维度 5 | P2 | L42–45, `main` 无对应参数 | 缺 `--no-default-exclude`，默认排除集合不可关闭且未文档化 |
| D8 | 输出可读性 | 维度 4 | P2 | L132–136 | `--format md` 对超大清单生成超长表格，可读性差；md 非大清单理想载体 |
| D9 | 功能缺失 | 维度 1 | P2 | `main` 无对应参数 | 缺 `--depth` 深度限制（对比 `media_rename.py` 已有），无法只扫前 N 层 |
| D10 | 代码质量 | 维度 1 | P2 | L83–91 | `short_hash` 定义后**从未调用**，死代码 |
| D11 | 文档一致性 | 维度 1 | P2 | docstring L18/L21 | 示例含字面 `"..."` 占位符，直接复制失败；docstring 与 `-h` 可能漂移 |
| D12 | 默认值直觉 | 维度 1 | P2 | L241 | `--root` 默认 `cwd` 但示例全为绝对路径，易在错误目录运行 |

> 严重程度标准：**P0**=数据破坏或硬失效（本次无）；**P1**=显著可用性或健壮性损伤（需优先修）；**P2**=体验打磨/一致性。

---

## 四、具体优化建议（含最小改动指向，本阶段不落地代码）

### P1 建议

**D1 · 内置 UTF-8 兜底（跨平台中文路径）**
- 在 `main()` 顶部除 `sys.stdout.reconfigure` 外，补充 `sys.stderr`/`sys.stdin` reconfigure；并用 `os.fsdecode` 归一 `args.root`，或检测未设 `PYTHONUTF8` 时提示。最简：脚本首行逻辑读取环境变量，或在文档顶部明确「Windows 必须 `-X utf8`」，但更稳的是代码内 `sys.argv = [os.fsdecode(a) for a in sys.argv]`。

**D2 · map 模式尊重 `--exclude` / `--include-hidden`**
- `do_map` L160–162 改为：`exclude = set(DEFAULT_EXCLUDE_DIRS); for x in (args.exclude or []): exclude.add(x)`，并在 `iter_files` 调用处传入 `args.include_hidden` 而非硬编码 `True`。使 list/map 两模式过滤口径一致。

**D3 · 闭环根目录一致性保护**
- 方案 A（轻）：在 CSV 输出首行追加注释行记录当时 `--root` 绝对路径（如 `# root: <abs>`），map 读取时若用户未显式传 `--root` 则告警。
- 方案 B（稳）：map 时若 `--root` 缺失，报错并要求显式传入，杜绝 cwd 误用。

**D4 · 流式输出 + 进度反馈**
- `do_list` 边遍历边写（尤其 `--format txt/csv` 可逐行 `fout.write`），降低内存峰值。
- 大目录加轻量计数：`print(f"…已扫描 {n} 个", file=sys.stderr, end="\r")` 或引入 `tqdm`；末尾汇总保持不变。

### P2 建议

- **D5**：`mtime` 格式化为 `datetime.fromtimestamp(mt).strftime("%Y-%m-%d %H:%M")`；AI 解析仍可用，人类可读。
- **D6**：表头检测改为「首行若两列均非合法路径特征则视为表头」或支持 `--no-header`；放宽到常见中文表头（`原文件`/`新文件`/`源`/`目标`）。
- **D7**：新增 `--no-default-exclude` 开关；并在 docstring 显式列出默认排除目录集合。
- **D8**：`--format md` 建议仅用于小目录；超大清单默认引导用 `csv`/`txt`，或在 md 模式下分页/折叠。
- **D9**：补齐 `--depth` 参数（参照 `media_rename.py` 实现），`iter_files` 内按相对深度剪枝。
- **D10**：删除未调用的 `short_hash`，或接入 `--preview` 的二进制去重（目前 preview 仅文本）。
- **D11**：docstring 示例用真实可运行命令替换 `"..."`；将参数说明单一来源化（以 argparse `help=` 为准，docstring 只留场景示例）。
- **D12**：`--root` 帮助文案注明「默认当前目录，建议显式传绝对路径」。

---

## 五、优先级行动清单

1. **【P1·先做】D1** 内置 UTF-8 兜底——直接决定中文 Windows 用户能否开箱即用。
2. **【P1】D2** 修复 map 模式 `--exclude`/`--include-hidden` 静默失效。
3. **【P1】D3** 增加 list/map 根目录一致性保护，避免闭环大规模误 miss。
4. **【P1】D4** 流式输出 + 进度反馈，消除大目录卡死错觉。
5. **【P2·可排期】** D5→D12 按上述建议逐项打磨（文档、md 可读性、`--depth`、`short_hash` 死代码清理等）。

> 注：以上均为「建议」，终裁与实施时机由用户决定；本报告不修改 `workspace_inventory.py` 源码。
