---
name: app-installation-path-guard
description: >-
  应用软件、开发项目、依赖包与运行环境安装路径守卫门禁。强制规定新项目及相关依赖默认安装至 `D:\MyData\installations\` 目录；严禁私自往 C 盘系统盘写大文件或随意分散安装。若某些组件或安装器（如特定 Electron、npm/pip 全局缓存、Python 虚拟环境）不支持自定义安装路径，必须提前向用户明确说明限制，并强制将可迁移的数据、本地数据库、配置文件、缓存目录及虚拟环境通过符号链接（mklink /J）或环境变量优先重定向至 `D:\MyData\installations\`。
---

# App Installation Path Guard · 应用与依赖安装路径守卫门禁

**核心戒律**：
在 Windows 工作站与生产工程环境中，**系统盘（C盘）必须保持纯净与轻量**。
严禁 AI 或自动化脚本不加思索地把大型软件、编译工具链、第三方项目、缓存与虚拟环境默认塞进 `C:\Program Files`、`C:\Users\...\AppData` 或系统根目录！

所有后续新项目、工具程序、库依赖及运行时环境，必须**统一收敛、标准化沉淀于唯一的基准安装根目录**：
$$\text{基准安装目录：} \mathbf{D:\backslash MyData\backslash installations\backslash}$$

---

## 一、 四大场景安装与部署硬指标

### 1. 支持自定义安装路径的独立软件 / 项目（Default Standard）
* **安装路径规范**：强制指定为 `D:\MyData\installations\<AppName>\`。
* **数据与工作区**：其产生的数据文件、输出产物、日志优先配置在 `D:\MyData\installations\<AppName>\data` 或业务指定的数据盘路径。

### 2. 源码项目、CLI 工具与二次开发工程
* **工程根目录**：统一放置于 `D:\MyData\installations\<ProjectName>\`。
* **依赖环境隔离**：
  * **Python 项目**：虚拟环境禁止创建在 C 盘用户目录，必须就地创建在 `D:\MyData\installations\<ProjectName>\.venv\`。
  * **Node.js 项目**：`node_modules` 必须位于项目所在根目录内，严禁 `npm install -g` 随意全局扩散。

### 3. 闭源 / 固定安装路径软件（不支持自定义路径的组件）
部分 Electron 客户端、ClickOnce 或 Windows 专用安装包强制安装至 `%LocalAppData%\Programs\<AppName>` 或 `%ProgramFiles%`。
遇到此类组件时，**必须执行以下两步防御措施**：
1. **提前声明**：在执行安装或引导前，必须向用户**明确说明该组件的安装器无法选择路径**及其默认安装位置。
2. **数据与缓存强行剥离至 D 盘**：
   * 将该组件的用户数据目录（`AppData\Roaming\<AppName>`）、本地数据库和缓存，通过 Windows 目录联接（`mklink /J`）重定向至 `D:\MyData\installations\<AppName>\` 下。
   * 示例：
     ```powershell
     # 提前迁移并建立目录联接
     Move-Item "$env:APPDATA\<AppName>" "D:\MyData\installations\<AppName>\data"
     cmd /c mklink /J "$env:APPDATA\<AppName>" "D:\MyData\installations\<AppName>\data"
     ```

### 4. 语言级全局缓存与工具链迁移（pip / npm / huggingface / pipenv）
若涉及高吞吐全局缓存或包管理工具：
* **pip 缓存**：优先配置 `PIP_CACHE_DIR=D:\MyData\installations\pip_cache`。
* **npm 全局目录**：优先配置 `npm config set prefix "D:\MyData\installations\npm_global"`。

---

## 二、 WeFlow 迁移与落地的执行范式

针对 WeFlow 项目的具体部署，必须严格贯彻本门禁：

| 组件 / 目录 | 物理路径规划 | 规范说明 |
| :--- | :--- | :--- |
| **应用安装目录** | `D:\MyData\installations\WeFlow\` | 安装向导中手动指定或便携包解压目标 |
| **微信数据源指向** | `D:\MyData\wechat-backup\xwechat_files\wxid_...` | 严禁再指向空置的 C 盘路径 |
| **本地导出输出目录** | `D:\MyData\installations\WeFlow\exports\` | 导出报告、HTML、JSON 等文件的默认落盘点 |
| **第三方扩展解密组件** | `D:\MyData\installations\WeFlow\components\` | 解密 DLL、`wcdb_api.dll`、插件放置路径 |
| **HTTP API 服务** | `http://127.0.0.1:5031`（或自定义 `5030`） | 用于本地脚本或 AI 代理查询数据 |

---

## 三、 违规拦截清单

- ❌ **严禁行为 1**：在用户未明确要求的情况下，将项目 clone 到用户文档或系统 C 盘。
- ❌ **严禁行为 2**：在安装不支持改路径的软件后，任由其几十 GB 的解密数据库和媒体缓存堆积在 `%APPDATA%`。
- ❌ **严禁行为 3**：未向用户说明即默默在系统盘生成全局虚拟环境。
