---
name: organize-2026-10-02-assets
overview: 整理 `01_原始素材/产品发布素材/2026年10月2日/` 目录：按产品聚合为一产品一目录，重复文件隔离不删除，零散杂物归 `_待分类/`，保持文件总数守恒，md 文档内相对路径引用只报不改。
todos:
  - id: snapshot-before
    content: 整理前全量快照：文件计数、MD5、目录树存档为基线（只读）
    status: completed
  - id: merge-afr-sr
    content: 合并 A 字架与 SR：方案/底图/README 并入 ats-afr、ats-sr，撤销两个上传包目录
    status: completed
    dependencies:
      - snapshot-before
  - id: merge-vacuum
    content: 合并真空吸盘：3 个 md 移入方案与指令/，竞品素材两目录去重合并，上传包目录撤销
    status: completed
    dependencies:
      - snapshot-before
  - id: quarantine-dups
    content: 隔离重复与旧版文件至 _重复文件_待确认/（保留原相对路径，零删除）
    status: completed
    dependencies:
      - merge-afr-sr
      - merge-vacuum
  - id: stray-triage
    content: 零散杂物归 _待分类/ 并输出归属不明清单请用户标注
    status: completed
    dependencies:
      - snapshot-before
  - id: verify-report
    content: 守恒校验 + md 相对路径失效引用扫描 + 最终目录快照与整理报告落盘
    status: completed
    dependencies:
      - quarantine-dups
      - stray-triage
---

## 用户需求

用户于 2026-10-12 要求整理 `d:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\2026年10月2日` 目录（原话「我们来整理一下文件，放得太乱了」），暂停此前的 FBYS-HA 上架计划。

## 现状诊断（已实测）

- 共 234 个文件；文件名层面 BAD=0（命名本身合格），**问题全在结构散乱**：

1. 同一产品素材分散多处：A 字架（归档树 `ats-afr/` + 上传包 + 根目录 2 个 md）、SR 展示架（`ats-sr/` + 上传包 + 根目录 2 个 md）、真空吸盘（`真空吸盘/` 4 个子目录 + 上传包 + 根目录 3 个 md）共 5 处。
2. 重复文件：AFR 方案 md 根目录与上传包版 MD5 相同；SR 指令 md、CHB 方案 md/指令 md 各有重复副本；`ATS公司logo图.png` 3 份全同；真空吸盘 10 张截图、竞品素材 17 个文件两目录重复；2 个 avif 互为同 MD5。
3. 版本分裂（严禁覆盖）：SR 方案 md 根目录为 v3 新版（17778B，10-10 更新）而上传包内为 10-04 旧版（7149B）；CHB「上架方案与改图指令」两份不同（差 291B）。
4. 零散杂物：`_afr_v3.py`、`ats-afr - Shortcut.lnk`、孤立图 `ats-sr-src-04.jpg`、归属不明的 `石料-三德相关_截图01.jpg`、`gpt自动下载/`（2 个 dup）。

## 整理目标（用户视角效果）

- 一产品一目录：A 字架、SR 展示架、真空吸盘的方案文档、AI Studio 底图、归档树全部并入各自产品主目录；根目录只留产品目录 + 公共素材 + `_待分类/`。
- 零删除零覆盖：所有疑似重复/旧版本隔离到 `_重复文件_待确认/`（保留原相对路径），由用户事后决断；文件总数守恒。
- 不动区：`老品优化/…_files/`（网页另存活跃区）、文件内容本身、md 文档内的相对路径引用（只扫描报告，不擅改）。
- 归属不明项归 `_待分类/` 并出清单请用户标注，不臆造内容。

## 技术方案

纯文件系统整理任务，无代码逻辑改动。

### 执行方式

- 全部移动/改名用一次性 `python -X utf8` 脚本（PowerShell 直传中文路径会 GBK 乱码），按产品分 3 批执行，脚本用完即删。
- 每条移动前强制校验：`os.path.exists(src)` 且 `os.path.getsize(src) > 0`；`not os.path.exists(dst)` 为真才 `os.rename`；同盘移动优先 `os.rename`，跨盘才 `shutil.move`。
- 不删除任何文件（删除须用户确认）；不用 `shutil.rmtree`（项目铁律：CodeBuddy shim 转回收站会失败）。

### 目标结构（最小侵入：保留现有产品目录名，只做聚合）

```
2026年10月2日/
├─ ats-afr/                  # A字架主目录（归档树 00-catalog~99-reject、处理后/ 原位不动）
│  ├─ 方案与指令/            # [移入] 根目录 2 个 AFR md + 上传包 README
│  └─ AIStudio底图/          # [移入] A字架_AIStudio上传包 的 8 张底图 + logo（原上传包目录撤销）
├─ ats-sr/                   # SR 主目录（归档树原位不动）
│  ├─ 方案与指令/            # [移入] 根目录 SR v3 方案 + 指令 md + 上传包 README
│  └─ AIStudio底图/          # [移入] 展示架_AIStudio上传包 的 12 张底图（原上传包目录撤销）
├─ 真空吸盘/                  # 顶层 11 截图、AI生成图/ 原位不动
│  ├─ 方案与指令/            # [移入] 根目录 3 个 CHB md
│  ├─ 竞品参考_内部对标/      # [合并] 三德竞品盗图 25 文件 + 竞品参考 18 文件中不重复者
│  └─ _重复文件_待确认/       # [隔离] 上传包内重复副本（保留原相对路径）
├─ 翻板运输车电动/            # 已规整，保持不动
├─ 产品册06-07/               # 归属未标，保持原位并在报告中提示
├─ 老品优化/                  # _files 活跃下载区不动
├─ 通用图-工厂图/             # 公共素材，保持
├─ _待分类/                   # gpt自动下载/、截图01.jpg、ats-sr-src-04.jpg、_afr_v3.py、Shortcut.lnk
└─ _重复文件_待确认/          # 全局重复/旧版隔离区（保留原相对路径）
```

### 关键决策与理由

- **保留产品目录原名**（ats-afr/ats-sr/真空吸盘）而非另起中文花名：方案 md 与 README 内部大量相对路径引用旧名，改名会扩大破坏面；聚合已完成「不乱」目标。
- **隔离而非删除**：项目军规 + asset-filename-guard 铁律「不擅删」，重复/旧版全部保留待用户确认，杜绝误删唯一素材。
- **旧版 md 不覆盖**：SR v3 留在产品目录内为唯一现行版，10-04 旧版与 CHB 差异版移入隔离区并加 `_旧版_` 前缀标注。

### 风险控制

- 移动前后各跑一次全目录清单，校验文件总数守恒（234 → 234）与 0 字节文件数为 0。
- md 文档移动后扫描其内部相对路径引用（如 `底图_*.jpg`、`ats-afr/...`），输出失效引用报告供用户决定是否修改，不自动改文档。
- 全部操作幂等：脚本对已移动文件打印 SKIP，可重复执行。

## Agent Extensions

### Skill

- **asset-filename-guard**
- Purpose：作为本次整理的执行规范源（S1 检测 → S2 命名提案 → S3 安全改名 → S4 复核留痕），约束中文路径操作、0 字节校验、目标不覆盖、疑似重复保留、活跃下载区不动等铁律。
- Expected outcome：整理全过程符合守卫规范，产出 BAD/重复/归属不明三类清单与最终目录快照，无一文件被误删或覆盖。