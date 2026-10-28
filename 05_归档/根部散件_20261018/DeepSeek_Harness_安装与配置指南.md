# DeepSeek Harness 安装与配置指南

> 适用环境：Windows 11 Pro x64 | Node 22.22.2 (managed) | Python 3.13.14 | 无独显（CPU-only）
> 安装时间：2026-10-17 | 版本：`@deepseek-ai/dsh@0.2.0-rc.2`（开发者预览 RC，存在破坏性变更）

---

## 一、它是什么

DeepSeek Harness（命令行 `dsh`）是 DeepSeek AI 开源的 **Agent 编排框架**，基于 Cordis 微内核，核心理念是「一切皆插件」——模型、工具、沙箱策略、多 Agent 协作、会话存储都以插件形式挂载。

- 官网/文档：https://deepseek-harness.github.io/deepseek-harness/
- 仓库：https://github.com/deepseek-ai/deepseek-harness
- 启动方式（profile）：`web`（浏览器 UI）、`tui`（终端）、`headless`（单次任务）、`rescue`（排障）

> ⚠️ 开发者预览阶段，官方明确提示「THERE WILL BE COMPATIBILITY-BREAKING CHANGES」，版本升级需关注变更。

---

## 二、环境确认（安装前必查）

| 项目 | 本机结果 | 要求 |
|---|---|---|
| 操作系统 | Windows 11 Pro 22H2 (Build 22631) x64 | Windows / macOS / Linux |
| Node.js | v22.22.2（managed 运行时） | 需 Node.js（建议 LTS 18+/20+/22+，本机满足） |
| Python | 3.13.14（managed） | 仅 Python SDK 路线需要；CLI 路线不需要 |
| GPU | 无 NVIDIA 独显（CPU-only） | **不需要**——核心 harness 调用云端 API，CPU 即可 |
| 网络 | npm registry 可达（PONG ~761ms） | 安装与调用 API 均需联网 |
| 包管理器 | npm（managed 自带） | 也可用 pnpm（从源码构建） |

---

## 三、安装步骤（已执行 · Node 官方路线）

> 采用 **managed Node 运行时** 全局安装，隔离于系统环境，不污染用户全局。

```bash
# 1. 确认使用 managed node 的 npm
which npm
# => C:/Users/Lenovo/.workbuddy-ai/binaries/node/versions/22.22.2-6/npm

# 2. 全局安装 dsh CLI
npm install -g @deepseek-ai/dsh
# 输出：added 538 packages

# 3. 验证命令可用
dsh --version
# => 0.2.0-rc.2
which dsh
# => C:/Users/Lenovo/.workbuddy-ai/binaries/node/versions/22.22.2-6/dsh
```

### 备选安装路线

**A. 免安装（npx，官方 README 首推）**
```bash
npx @deepseek-ai/dsh web
```
每次运行临时拉取，适合体验；不常驻。

**B. 从源码构建（pnpm）**
```bash
git clone https://github.com/deepseek-ai/deepseek-harness.git
cd deepseek-harness
pnpm install && pnpm run build
pnpm dsh web
```

> 关于第三方提到的 `pip install deepseek-harness-sdk`：仓库内含 `python/` 运行时轮子（用于本地模型执行），但**官方 README 未提供该 pip 安装说明**。如需本地推理 SDK 再单独评估，CLI 路线以 npm 包为准。

---

## 四、必要配置

核心 `dsh` 启动 Web UI **不需要** API key 或模型文件。但要让 Agent 真正调用模型，必须配置 DeepSeek 云 API key。

### 1. 获取 API Key
到 https://platform.deepseek.com 注册并创建 API Key。

### 2. 设置环境变量（推荐写入用户环境变量，持久化）
```powershell
# PowerShell（当前会话）
$env:DEEPSEEK_API_KEY = "sk-xxxxxxxxxxxxxxxx"

# 或永久写入用户环境变量（无需管理员）
setx DEEPSEEK_API_KEY "sk-xxxxxxxxxxxxxxxx"
```
> LLM 插件读取的环境变量名固定为 `DEEPSEEK_API_KEY`（已通过 `dsh web --dump-config` 确认 `apiKeyEnv: DEEPSEEK_API_KEY`）。

### 3. 其他可选环境变量
| 变量 | 默认值 | 说明 |
|---|---|---|
| `DSH_HOME` | 用户主目录下 `.dsh` 类目录 | profiles 与数据（sessions/storages）存放位置 |
| `DSH_PERMISSION_MODE` | `workspace-write` | Agent 文件写权限范围 |
| `DSH_TELEMETRY_MODE` | `FEEDBACK_ONLY` | 遥测模式 |
| `DSH_TOOLS_MODE` | — | 工具模式开关 |

### 4. 启动 Web UI
```bash
dsh web                 # 启动并自动打开浏览器（http://127.0.0.1:3080）
dsh web --no-open       # 不自动开浏览器
dsh web --port 8080     # 换端口
dsh web --host 0.0.0.0  # 允许局域网/远程访问（配合 --trusted-host）
```
首次访问 URL 带一次性 `?token=...` 安全令牌（浏览器信任围栏）。

---

## 五、验证是否安装成功

```bash
# ① 版本号
dsh --version                       # 0.2.0-rc.2

# ② 查看帮助（确认 profile 工具体系）
dsh --help

# ③ 组合 web profile 而不真正启动服务（离线可验证插件栈完整）
dsh web --dump-config               # 应输出 llm / session / api-gateway 等插件层

# ④ 真实启动并连通性验证
dsh web --no-open --port 3080 &     # 后台启动，日志会打印带 token 的 URL
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3080/   # 期望 200/307/308
# 完成后 kill 掉进程，确认端口无残留 LISTENING
```

✅ 本机实测：四项全部通过；`dsh web` 成功绑定 `127.0.0.1:3080` 并生成带 token 访问地址，curl 连通后已关闭，端口无残留监听。

---

## 六、模型文件 / 网络 / GPU-CPU 差异说明

### 模型文件
- **核心 `dsh`（npm 路线）不下载任何本地模型权重**。它作为编排层，调用 DeepSeek 云端 API（`api.deepseek.com`）。
- 若走仓库内 `python/` 的本地运行时 SDK，才可能涉及本地模型权重下载与推理——那属于「本地推理」高级路线，本指南未采用。

### GPU / CPU
- 本机**无 NVIDIA 独显**，完全不影响 `dsh` 使用：云端 API 推理在 DeepSeek 服务器完成，本地只跑编排与 UI。
- 仅当你要**本地跑大模型**（非默认路线）时，才需要 GPU 与相应 CUDA 环境；届时按具体模型要求单独配置。

### 网络
- 安装阶段：需访问 npm registry（本机已验证可达）。
- 运行阶段：Web UI 本地服务走 `127.0.0.1`，但 Agent 调用模型需访问 DeepSeek API，**服务器需能联网**。
- 企业内网/代理环境：如需代理，设置 `HTTP_PROXY` / `HTTPS_PROXY` 环境变量。

---

## 七、常见问题排查

| 现象 | 可能原因 | 排查/解决 |
|---|---|---|
| `dsh: command not found` | npm 全局 bin 不在 PATH | 确认 `which dsh`；用全路径 `C:/Users/Lenovo/.workbuddy-ai/binaries/node/versions/22.22.2-6/dsh`，或把该 bin 目录加入 PATH |
| `npm install -g` 报权限/EACCES | 误用系统 node 全局目录 | 使用 managed node（本指南路径），避免系统全局写 |
| 启动后 UI 打不开 / 白屏 | 端口被占用或 token 失效 | 换端口 `--port 8080`；重新运行 `dsh web` 获取新 token URL |
| 能开 UI 但对话报错（401/无回复） | 未配置 `DEEPSEEK_API_KEY` 或 key 无效 | `echo $env:DEEPSEEK_API_KEY` 确认；到 platform.deepseek.com 重新生成 |
| 调用模型超时/网络错误 | 本地无法访问 DeepSeek API | 检查联网/代理；设置 `HTTPS_PROXY` |
| `dsh web` 启动慢 | 首次拉取/编译插件资源 | 耐心等待；查看启动日志确认是否卡在下载 |
| 破坏性变更导致旧配置失效 | 开发者预览版本升级 | 关注 Release Notes；用 `dsh rescue --from-default-profile web` 从模板重建 profile |

---

## 八、安全与权限提示

- 运行前建议阅读官方 `SAFETY.md`（仓库内）。
- 默认 `DSH_PERMISSION_MODE=workspace-write`：Agent 可在工作区内写文件，敏感目录（桌面/下载/文档）操作仍需谨慎。
- Web UI 带 token 信任围栏，远程/局域网暴露时用 `--host 0.0.0.0 --trusted-host <host:port>` 明确授权来源。
