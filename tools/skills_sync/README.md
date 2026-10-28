# 跨平台 Skills 自动同步与一致性保障方案手册

> **方案适用平台**：CodeBuddy (`.codebuddy\skills`)、AccioWork 工作区 (`.accio\skills`)、Accio Agent 运行时 (`agent-core\skills` & `skills.jsonc`)  
> **归档位置**：`tools\skills_sync\README.md`  
> **核心工具引擎**：`tools\skills_sync\sync_engine.py`

---

## 一、 架构设计与三层同步节点

为彻底解决不同 AI 平台工作目录隔离、Skill 新增修改删除后各端不同步的问题，本方案采用**“多主对等事件监听 + SHA256 无损镜像同步（Multi-Master Event-Driven Mirror Engine）”**架构：

```
                ┌────────────────────────────────────────────────────────┐
                │             Central Sync Engine (sync_engine.py)       │
                │        • 跨盘双向监听  • SHA-256防抖  • 冲突自动备份   │
                └───────────────▲────────────────────────▲───────────────┘
                                │                        │
         ┌──────────────────────┴───────┐        ┌───────┴──────────────────────┐
         ▼                              ▼        ▼                              ▼
┌──────────────────┐          ┌──────────────────┐            ┌───────────────────────────┐
│  CodeBuddy 节点  │          │   Accio 工作区   │            │   Accio Agent 运行时节点  │
│ .codebuddy\skills│ ◄──────► │   .accio\skills  │ ◄────────► │     agent-core\skills     │
│ (代码助手与开发) │          │ (项目工作区资产) │            │  (含 skills.jsonc 自动注册)│
└──────────────────┘          └──────────────────┘            └───────────────────────────┘
```

### 三大同步节点定义：
1. **Node 1 (CodeBuddy 项目级)**：`D:\MyData\projects\01-活跃项目\07_外贸业务\.codebuddy\skills`
2. **Node 2 (Accio 工作区项目级)**：`D:\MyData\projects\01-活跃项目\07_外贸业务\.accio\skills`
3. **Node 3 (Accio Agent Core 运行时)**：`C:\Users\Lenovo\.accio\accounts\1789756650\agents\MID-13756650U1789119-D6A076-6967-501B52\agent-core\skills`

---

## 二、 六大核心可靠性机制

1. **统一源与增量无损同步（Additive Non-Destructive Mirror）**：
   - 任何平台节点新增文件或修改 `SKILL.md`，同步引擎基于最高 `mtime`（最后修改时间）与 `SHA256` 指纹自动识别主版本；
   - 仅对哈希不一致的文件执行增量更新，杜绝无意义磁盘 I/O。
2. **防回环与防抖锁（Anti-Loop & Debounce Gate）**：
   - 同步引擎在向其他节点写入文件前，先行校验目标文件哈希。若一致则跳过，杜绝“节点 A 写入 B，B 触发事件又写回 A”的死循环震荡。
3. **安全删除与回收站机制（Safe-Trash Instead of rm）**：
   - 当需要废弃某项 Skill 时，引擎严禁直接物理抹除；
   - 统一移入工作区回收站目录：`.skills-trash\YYYYMMDD_HHMMSS_{skill_name}\`，提供 100% 可逆还原保障。
4. **冲突解决策略（Last-Write-Wins with Conflict Backup）**：
   - 同一 Skill 在两端并发修改时，采用最新 mtime 胜出策略；
   - 但被覆盖的版本自动在同一目录下重命名归档为 `{file}.conflict_{timestamp}.bak`，并写入日志，杜绝代码覆灭。
5. **Accio 专属 `skills.jsonc` 自动对齐引擎（Manifest Auto-Updater）**：
   - 每次同步自动解析各 Skill 下 `SKILL.md` 的 YAML Frontmatter（提取 `name` 与 `description`）；
   - 自动增量写入 `agent-core\skills\skills.jsonc`，确保 AccioWork 随时可原生感知新技能，无需人工手写 JSON 配置。
6. **无侵入与零依赖（Zero-Dependency Standard Library）**：
   - 引擎采用 100% Python 标准库（`os`, `shutil`, `hashlib`, `json`, `re`），无需额外安装第三方模块（如 watchdog），开箱即用。

---

## 三、 目录结构与落地资产清单

```text
07_外贸业务/
├── .accio/
│   └── skills/                 # 节点 2：Accio 专属工作区技能目录（19 项全量）
├── .codebuddy/
│   └── skills/                 # 节点 1：CodeBuddy 专属技能目录（19 项全量）
├── tools/
│   └── skills_sync/
│       ├── sync_engine.py      # 核心跨平台双向同步引擎
│       ├── start_sync.bat      # Windows 一键后台自动监听守护批处理
│       ├── manual_sync.ps1     # PowerShell 手动核验与即时同步脚本
│       └── README.md           # 本配置说明与运行手册
├── .skills-trash/              # 安全回收站目录（删除备份）
└── .skills-sync.log            # 同步日志审计流
```

---

## 四、 快速使用与配置步骤

### 1. 手动即时同步（推荐在做完重大技能修改后执行）
- **方式 A（PowerShell）**：
  ```powershell
  powershell -ExecutionPolicy Bypass -File "D:\MyData\projects\01-活跃项目\07_外贸业务\tools\skills_sync\manual_sync.ps1"
  ```
- **方式 B（命令行直接执行）**：
  ```bash
  python "D:\MyData\projects\01-活跃项目\07_外贸业务\tools\skills_sync\sync_engine.py"
  ```

### 2. 启动常驻自动监听守护进程（任一平台修改，3 秒内自动全同步）
- 双击运行：
  `D:\MyData\projects\01-活跃项目\07_外贸业务\tools\skills_sync\start_sync.bat`
- 或在终端后台运行：
  ```bash
  python "D:\MyData\projects\01-活跃项目\07_外贸业务\tools\skills_sync\sync_engine.py" --watch
  ```

### 3. 开机自启配置（可选）
若希望每次开机自动在后台运行同步守护：
1. 按 `Win + R` 输入 `shell:startup` 回车打开 Windows 开机启动文件夹；
2. 将 `tools\skills_sync\start_sync.bat` 创建快捷方式并放置在启动文件夹中即可。
