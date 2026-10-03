# AccioWork Core Skill MVP

本目录是从本机 Accio Work 账户空间提取的最小可行、可审计迁移副本，**主要目标是在 Cursor、Qoder、Trae、Windsurf、Cline、CodeBuddy 等其他 AI IDE 的本地工作区复用 Skill 工作流**，不是迁回另一个 Accio Work 账户。

它验证以下闭环：

1. 发现 5 个核心 Skill；
2. 解析 `SKILL.md` 的 `name` 与 `description`；
3. 根据请求路由并加载 Skill 正文；
4. 通过 `AGENTS.portable.md` 和 `TOOL-COMPATIBILITY.md` 把 Accio 专属概念映射为目标 IDE 的文件、终端、提问、子代理及图像能力；
5. 校验目录完整性、敏感状态隔离和 SHA-256 清单；
6. 保留 `.skill` 包作为可选的 Accio Work 兼容产物，但跨 IDE 运行不依赖它们。

## 0. 在其他 AI IDE 中安装

推荐保持整个目录不变并复制到目标工作区：

```text
<目标工作区>/AccioWork_MVP/
```

然后执行：

```powershell
powershell -ExecutionPolicy Bypass -File AccioWork_MVP\scripts\install_ai_ide.ps1 `
  -TargetWorkspace "D:\目标工作区"
```

安装脚本会：

- 复制完整便携包并保留相对目录结构；
- 若目标已有 `AGENTS.md`，只追加带边界标记的入口块，不覆盖原规则；
- 若目标没有 `AGENTS.md`，创建最小入口文件；
- 不创建任何厂商专属规则目录；
- 不复制账号凭据、会话、记忆或 Connector 状态。

如果目标 IDE 不自动读取 `AGENTS.md`，请把 [IDE-INTEGRATION.md](IDE-INTEGRATION.md) 中的启动文本粘贴到会话，或使用：

```powershell
python AccioWork_MVP\scripts\ide_bridge.py --prompt "你的任务"
```

该命令会输出可直接加入 AI IDE 上下文的规则、工具兼容层和已选 Skill 正文。

## 1. MVP 范围

### 已迁移 Skill

| Skill | 源路径 | 目标路径 | 运行依赖 |
|---|---|---|---|
| `skill-finder` | `C:\Users\Lenovo\.accio\accounts\1789756650\skills\skill-finder` | `skills/skill-finder` | 基础加载无第三方依赖；其 GitHub 安装脚本需网络和目标环境授权 |
| `skill-creator` | `C:\Users\Lenovo\.accio\accounts\1789756650\skills\skill-creator` | `skills/skill-creator` | 基础加载无第三方依赖；官方校验/打包脚本需 `PyYAML` |
| `self-improvement` | `C:\Users\Lenovo\.accio\accounts\1789756650\skills\self-improvement` | `skills/self-improvement` | Shell 脚本需 Bash；写记忆前需目标环境授权 |
| `accio-mcp-cli` | `C:\Users\Lenovo\.accio\accounts\1789756650\skills\accio-mcp-cli` | `skills/accio-mcp-cli` | 真正调用远程服务需目标环境安装 CLI 并重新授权 |
| `image-prompt-guide` | `C:\Users\Lenovo\.accio\accounts\1789756650\skills\image-prompt-guide` | `skills/image-prompt-guide` | 真正生成/编辑图片需目标环境提供对应图像工具 |

选择这 5 个 Skill，是因为 Accio Work 发布说明将它们列为启动时自动预装的核心技能。本机 `skills_config.json` 记录前四个核心包与 `image-prompt-guide` 的版本均为 `0.0.104`。

### 已迁移设定

- `source-settings/AGENTS.md`：原 Agent 行为约束副本。
- `source-settings/SOUL.md`：原 Agent 行为风格副本。
- `source-settings/IDENTITY.md`：为工作区创建的无账号绑定身份文件。
- `source-settings/BOOTSTRAP.md`：改写为相对路径的便携启动流程。
- `source-settings/portable-agent.json`：工作区级配置，不含账号 ID、头像数据、插件绑定和外部授权。
- `skills-registry.json`：相对路径 Skill 注册表。

### 明确排除

未复制 `USER.md`、`MEMORY.md`、`diary/`、会话、消息归档、SQLite 数据库、权限审计日志、`connected-accounts.json`、`store_auth/`、Connector 数据、店铺状态、Plugin 缓存、CLI generations、`node_modules`。这些内容要么包含隐私/凭据，要么由目标运行时重建。

## 2. 目录结构

```text
AccioWork_MVP/
├─ README.md
├─ .gitignore
├─ requirements-dev.txt
├─ skills-registry.json
├─ source-settings/
│  ├─ portable-agent.json
│  ├─ IDENTITY.md
│  ├─ AGENTS.md
│  ├─ SOUL.md
│  └─ BOOTSTRAP.md
├─ skills/
│  ├─ skill-finder/
│  ├─ skill-creator/
│  ├─ self-improvement/
│  ├─ accio-mcp-cli/
│  └─ image-prompt-guide/
├─ scripts/
│  ├─ migrate_core.ps1
│  ├─ mvp_loader.py
│  └─ validate_mvp.py
├─ tests/
│  └─ test_loader.py
└─ reports/
   ├─ hash-manifest.json
   └─ validation-report.json
```

## 3. 复制方式与元数据

首次复制使用：

```powershell
robocopy <源 Skill 目录> <目标 Skill 目录> /E /COPY:DAT /DCOPY:DAT /R:1 /W:1
```

`/COPY:DAT` 保留文件数据、属性和时间戳；`/DCOPY:DAT` 对目录同样处理。没有使用 `/COPYALL` 或 `/SEC`，因此目标副本继承当前工作区 ACL，而不是携带源账户目录 ACL。这是有意的：账号目录的权限边界不应传播到项目目录或另一台机器。

源账户根目录的本机 ACL 为：当前用户、`SYSTEM`、`Administrators` 继承式完全控制；目标目录应继续继承其所在工作区的 ACL。若目标是共享盘或多人机器，应主动收紧权限，而不是照抄源 ACL。

可重复迁移脚本：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\migrate_core.ps1 `
  -SourceAccountRoot "C:\Users\Lenovo\.accio\accounts\1789756650" `
  -Destination "D:\目标工作区\AccioWork_MVP_Staging"
```

该脚本故意拒绝覆盖现有目标目录，避免把用户修改与新版本混合。

## 4. 验证方式

### A. 工作区独立加载验证

```powershell
python tests\test_loader.py
python scripts\validate_mvp.py
```

检查内容：

- 注册表恰好发现 5 个 Skill；
- 每个 `SKILL.md` 有合法 frontmatter，且 `name` 与注册 ID 一致；
- 中文请求“请创建一个新技能并验证 SKILL.md”路由到 `skill-creator`；
- 可直接加载 `self-improvement`；
- 不存在记忆、会话、认证、数据库、缓存等禁迁内容；
- 未发现常见明文凭据模式；
- 为所有交付文件生成 SHA-256、大小和 UTC 修改时间清单。

### B. 上游 Skill 校验器

`skill-creator/scripts/quick_validate.py` 使用 `PyYAML`。在隔离环境中安装开发依赖后运行：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$names = @("skill-finder", "skill-creator", "self-improvement", "accio-mcp-cli", "image-prompt-guide")
foreach ($name in $names) {
  .\.venv\Scripts\python.exe skills\skill-creator\scripts\quick_validate.py "skills\$name"
}
```

`.venv/` 不属于迁移产物，不应提交或复制。

### C. 其他 AI IDE 识别与运行

其他 IDE 不会读取 Accio Work 的内部注册表。使用根 `AGENTS.md` 入口或厂商自己的 Project Rules 指向本包：

```text
AccioWork_MVP/AGENTS.portable.md
AccioWork_MVP/skills-registry.json
AccioWork_MVP/TOOL-COMPATIBILITY.md
```

验收时要求 IDE 能列出 5 个 Skill、为任务选择正确 Skill、实际读取对应 `SKILL.md`，并对不存在的 Accio 专属工具做显式降级。详细步骤见 [IDE-INTEGRATION.md](IDE-INTEGRATION.md)。

### D. 可选的 Accio Work 原生识别

若将来还要导回 Accio Work，官方支持方式不是直接编辑 `~/.accio/accounts` 注册表，而是：

1. 打开 Accio Work 的“技能”页面；
2. 选择“安装本地技能”；
3. 逐个选择 `skills/<skill-name>/`，或先用 `package_skill.py` 生成 `.skill` 包再导入；
4. 确认技能为 Enabled；
5. 在目标 Agent 的“管理技能”中将其 Selected；
6. 新建会话，使用 `/` 显式选择一次，再用自然语言测试自动触发。

工作区加载器通过不等于 Accio Work 已完成原生注册。只有 UI/Skill 工具返回已安装并在新会话中可选择，才算原生识别通过。

## 5. 最小执行示例

```powershell
python scripts\mvp_loader.py --list
python scripts\mvp_loader.py --prompt "请创建一个新技能并验证 SKILL.md"
python scripts\mvp_loader.py --load self-improvement
```

MVP 的“执行”含义是可发现、可路由、可加载 Skill 指令，并可将完整规则注入其他 AI IDE 的上下文。目标 IDE 随后使用自身文件编辑、终端、搜索和模型能力执行工作流。它不模拟 Accio Work 的插件 Hook、Connector、远程账号或专有图像工具。

## 6. 风险与注意事项

1. **路径依赖**：原 `skills.jsonc`、`profile.jsonc`、Plugin 状态文件含绝对路径或账户 ID，不能原样复用。本 MVP 全部使用相对路径。
2. **版本差异**：本机 `Accio.exe` 文件版本为 `0.33.0`；工作区安装目录还保留较旧安装包名称。目标环境版本不同可能改变配置 Schema 或加载行为。
3. **设定冲突**：目标工作区已有根 `AGENTS.md`，因此迁移设定放在 `source-settings/`，不覆盖现有项目规则。合并时必须人工解决优先级和冲突。
4. **依赖差异**：Skill 正文可被加载，不代表其脚本依赖已满足。应检查 `requirements.txt`、`package.json`、锁文件、CLI 和工具声明，并在目标环境重装。
5. **工具名差异**：`Skill(action=read)`、`ask_user`、`sessions_spawn`、`image_generate`、`image_edit` 等是 Accio 工具名。其他 IDE 必须通过 `TOOL-COMPATIBILITY.md` 映射；没有等价能力时只能交付可执行部分或提示词，不能声称已经调用。
6. **规则优先级**：目标项目已有 `AGENTS.md` 或厂商规则时不得覆盖；项目安全、代码规范和用户当前要求优先于迁移 Skill。
7. **权限差异**：应用层 `allow/ask/deny` 与 NTFS ACL 是两套系统。文件可读不代表工具获准执行；复制权限策略也不等于获得原账号授权。
8. **外部服务**：Plugin、Connector、店铺、Gmail、MCP、浏览器会话等必须在目标环境重新安装和授权。
9. **脚本信任**：迁移脚本运行前必须审阅；尤其是 Shell、PowerShell、Python、Node 脚本及其网络访问。
10. **许可证**：账户核心 Skill 可用于本机迁移验证；向他人分发前仍应检查每个包的 LICENSE 和服务条款。
11. **哈希局限**：SHA-256 证明复制后的文件未被悄然修改，不证明代码安全或业务逻辑正确。
12. **不要整包复制账户目录**：SQLite/WAL、缓存、认证状态和会话可能导致隐私泄露、状态不一致、锁冲突和跨版本损坏。

## 7. 完整工作逻辑复现路线

MVP 跑通后按以下层次扩展，不要一步复制全部账户状态：

1. **入口规则**：把 `IDE-INTEGRATION.md` 的入口块合并到目标工作区 `AGENTS.md` 或目标 IDE 的 Project Rules，保持 Skill 目录为单一真源。
2. **设定层**：按需合并 `IDENTITY.md`、`SOUL.md`、`BOOTSTRAP.md`；目标项目原规则优先，不迁移私人记忆。
3. **Skill 层级**：使用 `skills-registry.json` 管理 enabled、版本和相对路径；有同名规则时建立明确优先级。
4. **渐进加载**：常驻 `name + description`；触发后加载 `SKILL.md`；只按需加载 `references/`，脚本无需全文注入上下文。
5. **工具适配**：把 Accio 工具名映射到目标 IDE 的文件、搜索、终端、提问、子代理和图像功能；缺失能力必须显式降级。
6. **依赖安装**：按锁文件重建 Python/Node/CLI 环境，不复制 `node_modules`、虚拟环境或生成缓存。
7. **权限模型**：使用目标 IDE 的审批机制；对写入、Shell、浏览器、消息发送、发布和账号操作保持确认。
8. **外部能力**：MCP、Plugin、Connector、店铺和浏览器账号在目标平台单独安装与授权，不迁移登录状态。
9. **回归测试**：每个 Skill 至少做触发、非触发、资源缺失、依赖缺失、权限拒绝和成功路径测试。
10. **验收**：新会话能选择正确 Skill、读取完整正文和相对资源、调用真实存在的目标工具、通过项目测试，且对不可用能力不做虚假完成声明。

## 8. 官方依据

- [Agent 核心设计](https://www.accio-ai.com/work/documents/zh/agent-core-design.html)
- [技能管理指南](https://www.accio-ai.com/work/documents/zh/skills-guide.html)
- [插件说明](https://www.accio-ai.com/work/documents/zh/help-plugins.html)
- [权限与安全指南](https://www.accio-ai.com/work/documents/zh/permissions-guide.html)
- [Agent 记忆](https://www.accio-ai.com/work/documents/zh/agent-memory-guide.html)
- [创建 Agent 指南](https://www.accio-ai.com/work/documents/zh/create-agent-guide.html)
- [连接第三方应用](https://www.accio-ai.com/work/documents/zh/help-connectors.html)
- [发布说明](https://www.accio-ai.com/work/documents/zh/changelog.html)
