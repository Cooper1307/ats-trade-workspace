---
name: deepseek_harness_doc_update
overview: 更新 DeepSeek Harness 本地配置文档（05_归档/根部散件_20261018/DeepSeek_Harness_安装与配置指南.md），把 2026-11-01 实际配置状态、连通验证结果、已知问题与账户余额告警、各客户端界面对外贸工作的作用说明补入，使其从"安装草稿"升级为反映真实可运行状态的现役文档。
todos:
  - id: read-doc
    content: 读取目标文档最新内容，锁定待改章节与插入位置
    status: completed
  - id: update-config-status
    content: 增补真实配置状态（PATH 已加、KEY 已写入、版本 0.2.0-rc.2、Node 22.22.2、安装路径）
    status: completed
    dependencies:
      - read-doc
  - id: add-verify-issues
    content: 新增验证与已知问题（dump-config 插件栈、headless 连通但余额不足、tPAL secret 疑点、第三方插件未装）
    status: completed
    dependencies:
      - read-doc
  - id: add-ui-guide
    content: 新增各客户端界面对外贸工作的作用说明（大白话版）
    status: completed
    dependencies:
      - read-doc
  - id: finalize
    content: 全文复查一致性，掩码 key，更新顶部最后更新日期与当前状态
    status: completed
    dependencies:
      - update-config-status
      - add-verify-issues
      - add-ui-guide
---

## 用户需求

更新/整理 DeepSeek Harness 本地配置文档，使文档从"安装草稿"升级为反映 2026-11-01 真实可运行状态的现役文档。

## 目标文件（已确认由我决定）

- `05_归档/根部散件_20261018/DeepSeek_Harness_安装与配置指南.md`
- 原位更新，**不移动文件**（避免破坏 05_归档 结构与潜在引用）。

## 内容范围（已确认全收）

1. **真实配置状态**：dsh 已进 PATH、`DEEPSEEK_API_KEY` 已写入用户环境变量、版本 0.2.0-rc.2、Node v22.22.2、实际安装路径。
2. **验证与已知问题**：插件栈完整（dump-config）、headless 真实连通验证但账户余额不足（QUOTA）、`~/.dsh/.credentials.yaml` 的 tPAL secret 疑点、第三方 VS Code 插件未装且需用户确认信任、官方页面未推 VS Code 插件。
3. **各客户端界面对外贸工作的作用说明**：web / 桌面应用 / VS Code 插件 / TUI / headless / rescue，大白话 + 外贸场景。

## 技术方案

纯 Markdown 文档原位编辑，不新增/不移动文件，保持原文接地气的中文风格与八节骨架（一、是什么；二、环境确认；三、安装步骤；四、必要配置；五、验证；六、模型/网络/GPU；七、排障；八、安全权限）。

### 关键修改点（对照原文 167 行）

- **顶部元信息**：安装时间保留 2026-10-17，新增"最后更新：2026-11-01"与"当前状态：已配置可运行（仅缺账户余额）"。
- **第二节 环境确认表**：在"本机结果"列补充当前实测值（Node v22.22.2、全局 npm 为空因装在 managed node 版本目录）。
- **第三节 安装步骤**：补充"dsh 实际位于 `C:/Users/Lenovo/.workbuddy-ai/binaries/node/versions/22.22.2-6/`，含 dsh/dsh.cmd/dsh.ps1"。
- **第四节 必要配置**：
- §2 在 setx 示例后补一行：**2026-11-01 已实际写入用户级环境变量**；key 用 `sk-a953…` 掩码，**不写明文**。
- §3 补充 `DSH_HOME`/`DSH_PERMISSION_MODE`/`DSH_TELEMETRY_MODE`/`DSH_TOOLS_MODE` 当前均未设、走默认。
- **第五节 验证**：新增第 ⑤ 项 `dsh headless "..."` 真实连通验证——记录"请求已发出、非 401、但返回 `QUOTA: Insufficient Balance`"，结论"key 有效、链路通、唯一卡点=账户余额"。
- **新增 第九节 各客户端界面作用（大白话）**：web/桌面=人机对话日常入口；VS Code 插件=整理资料顺手问（第三方 0.1.18 对应本机 dsh，需确认信任）；TUI=终端聊天；Headless=丢一句自动跑完（接 timer 定时任务，外贸自动化入口）；Rescue=排障。
- **新增 第十节 已知问题与待办**：①账户余额不足需充值；②`~/.dsh/.credentials.yaml` 内 `secret:`（43 字符、前缀 tPAL、非 sk- 格式）疑点待用户确认；③第三方 VS Code 插件未装；④官方 harness 页面仅推桌面/npx/源码三种方式。

### 约束

- 文档为内部工具记录，**绝不写入真实 API key 明文**（掩码或标注"已写入用户环境变量"）。
- 不改动 05_归档 目录结构与其他文件，仅编辑该单文档。
- 保持中文、口语化、与原文一致的行文基调。