---
name: workspace_inventory 可用性评估报告
overview: 对刚编写的 CLI 工具 tools/workspace_inventory.py 做可用性评估，按五个维度（命令行参数易用性与可理解性、关键操作流程顺畅度、错误提示与反馈有效性、响应性能与扫描体验、跨环境/设备适配）检视，将问题分类并给出 P0/P1/P2 严重程度分级与具体优化建议，最终落盘为结构化 Markdown 报告。
todos:
  - id: verify-defects
    content: 逐行复核 workspace_inventory.py，取证 --exclude 失效、-X utf8 缺兜底、文档未实现参数等疑似缺陷
    status: completed
  - id: write-dimension-review
    content: 按五维度逐项撰写可用性评估结论与实证依据
    status: completed
    dependencies:
      - verify-defects
  - id: classify-severity
    content: 汇总问题清单，分类并给出 P0/P1/P2 严重程度分级表
    status: completed
    dependencies:
      - write-dimension-review
  - id: propose-optimizations
    content: 针对每类问题给出含代码位置指向的具体优化建议与优先级行动清单
    status: completed
    dependencies:
      - classify-severity
  - id: deliver-report
    content: 落盘 可用性评估报告_workspace_inventory.md 并完成物理交付
    status: completed
    dependencies:
      - propose-optimizations
---

## 用户需求

对 `tools/workspace_inventory.py`（刚编写的命令行工具）做可用性评估，并产出一份结构化 Markdown 报告。

## 评估对象

- `tools/workspace_inventory.py`：单文件约 300 行，双模式——`list`（递归列文件名，支持 txt/csv/json/md、`--preview` 内容预览、`--exclude`、`--include-hidden`）与 `map`（按 CSV 映射安全改名，默认干跑，`--go` 落盘）。
- 命令行工具无图形界面，用户已确认将「用户界面 / 多设备适配」维度映射为「参数易用性与帮助文档 / 跨平台中文路径适配」。

## 评估维度（5 项）

1. 命令参数易用性与可理解性（帮助文档、参数命名、默认值直觉性）
2. 关键操作流程顺畅程度（list → AI 出映射 → dry-run → `--go` 闭环是否顺滑）
3. 错误提示与反馈机制有效性（报错是否可读、能否定位问题、进度/结果反馈）
4. 响应性能与扫描体验（大目录扫描耗时、阻塞感、是否卡死无反馈）
5. 跨环境 / 设备适配（Windows 中文路径、PowerShell 调用、`python -X utf8` 依赖、跨平台兼容）

## 交付物

- 落盘一份 Markdown 报告，结构：评估范围与方法 → 五维度逐项评估 → 问题清单（分类 + P0/P1/P2 严重程度表）→ 具体优化建议（含可落地的代码改动指向）→ 优先级行动清单。
- 仅产出报告，不对工具做代码改动（用户已选「结构化报告」交付形式）。

## 技术栈选择

- 纯文档交付任务，无新增技术栈；评估方法为**静态代码审查 + 已完成的冒烟测试实证**（此前已在 `.codebuddy/rules` 小目录跑通 `--preview`）。
- 报告载体：Markdown，落盘于工作区根目录 `可用性评估报告_workspace_inventory.md`。

## 实施方法

- **方法**：以「用户视角 + 代码走查」双轨评估。先逐行复核 `workspace_inventory.py` 确认已暴露的疑似缺陷是否属实，再按 5 个维度给出可用性结论，最后归类、定级、给建议。
- **关键核查点（须逐条在代码中取证，不得凭记忆断言）**：

1. docstring 声明 `--no-default-exclude`，但代码未实现（接口承诺与实现不一致）；
2. `do_map()` 中 `exclude` 硬编码为 `DEFAULT_EXCLUDE_DIRS`，未读取 `args.exclude`，导致 `--exclude` 在改名模式下失效；
3. 中文路径依赖手动 `python -X utf8`，缺省运行在 PowerShell/GBK 下会乱码或崩溃，无内置兜底；
4. 大目录（工作区全量可能上万文件）扫描无进度条/计数反馈，易误判卡死；
5. CSV 表头跳过集合固定为 `("relpath","old","原路径","原相对路径")`，用户自定义中文表头或不匹配时会被误当数据行；
6. 帮助文档（argparse 默认 `-h`）与 docstring 信息重复且 docstring 含未实现参数，新人易混淆；
7. `--format md` 对超大清单会生成极长表格、可读性差；无 `--depth` 深度限制（对比 `media_rename.py` 有 `--depth`）；
8. 改名原子中止逻辑合理，但错误汇总只在 stderr 末尾打印、无逐项错误定位锚点。

- **性能**：`os.walk` + `getsise`/`getmtime` 为 O(N)；`--preview` 对文本文件逐文件 `open`+`read` 会造成额外 I/O，大目录需提示或默认关闭；md5 仅 map 模式对命中文件计算，影响可控。

## 实施注意

- 报告内所有「问题」必须标注在源码中的**确切位置（函数名 / 行号区间）**与**复现方式**，避免空泛。
- 严重程度分级标准：P0 = 导致功能失效或数据风险（如 `--exclude` 失效、`-X utf8` 缺失崩溃）；P1 = 显著可用性损伤（无进度反馈、表头误判）；P2 = 体验优化（文档一致性、md 长表、缺 `--depth`）。
- 优化建议须给出**最小改动指向**（如 `do_map` 读取 `args.exclude`、`main()` 内自动 `reconfigure` 编码、加 `tqdm`/简易计数、表头检测改为首行探测），但不在此阶段落地代码。

## 目录结构

```
07_外贸业务/
└── 可用性评估报告_workspace_inventory.md   # [NEW] 五维度评估 + 问题分类(P0/P1/P2) + 优化建议 + 行动清单，纯文档交付
```

## 架构与数据流

- 无架构改动；本任务为「分析 → 文档」单向产出，不触碰 `workspace_inventory.py` 源码。