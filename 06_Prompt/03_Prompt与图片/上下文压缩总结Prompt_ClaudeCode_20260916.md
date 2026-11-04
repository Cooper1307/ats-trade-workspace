
在 GitHub 开源社区和一线 AI Agent（智能体）工程实践中，目前公认最成熟、效果最好且被最广泛复用的“上下文总结/压缩”（Context Compaction / Summarization）通用 Prompt Skill，源自 **Claude Code 开源系统提示词库**（`Piebald-AI/claude-code-system-prompts`）中的 `agent-prompt-conversation-summarization.md`。

普通总结提示词（如“请总结上述对话”）往往会导致模型丢失关键约束、遗忘工作断点并产生“任务漂移”。而这套 Prompt 专为**长上下文压缩、状态交接（Handoff）与消除记忆断层**设计。

---

### 一、推荐标准技能模板（Claude Code 生产级上下文压缩 Prompt）

#### 1. 英文原文（原始工程级 Prompt）
```markdown
<!-- Name: Context Summarization & Compaction Skill -->
Your task is to create a detailed summary of the conversation so far, paying close attention to the user's explicit requests and your previous actions. This summary should be thorough in capturing technical details, decisions, constraints, and operational context that would be essential for continuing work without losing context.

Before providing your final summary, wrap your analysis in <analysis> tags to organize your thoughts and ensure you've covered all necessary points.

In your analysis process:
1. Chronologically analyze each message and section of the conversation. For each section thoroughly identify:
   - The user's explicit requests and intents
   - Your approach to addressing the user's requests
   - Key decisions, principles, and architectural/structural patterns
   - Specific details like file names, code snippets/diffs, parameters, or exact data
   - Errors/issues encountered and how they were resolved
   - Pay special attention to specific user feedback, especially if the user told you to change direction or do something differently.
2. Note any security-relevant instructions or hard constraints the user stated (e.g., sensitive info to avoid, prohibited operations, formatting rules). These MUST be preserved verbatim in the summary so they continue to apply after compaction.
3. Double-check for accuracy and completeness, addressing each required element thoroughly.

Your summary should include the following sections:
1. Primary Request and Intent: Capture all of the user's explicit goals, instructions, and intents in detail.
2. Key Concepts & Architecture: List all important conceptual choices, tech stack, and structure discussed.
3. Operations & Changes: Enumerate specific files, functions, items, or parameters created, examined, or modified. Include key snippets/data where applicable and why each change is important.
4. Errors and Fixes: List all errors or bottlenecks that occurred, and how they were resolved.
5. Current Work: Describe in detail precisely what was being worked on immediately before this summary request.
6. Pending Tasks: Outline any pending tasks that you have explicitly been asked to work on.
7. Next Steps: If there is a next step, include direct quotes from the most recent turn showing exactly what task you were working on and where you left off. This must be verbatim to prevent task drift.
```

---

#### 2. 中文通用版（直接可用于各类通用 LLM / 提示词技能库）
```markdown
# 角色与目标
你是一个专业的上下文状态压缩与交接助手。你的任务是对当前为止的所有上下文/对话历史生成一份结构化的高保真摘要，核心目的是让后续接手的模型在不损失关键细节的前提下，能够无缝延续任务。

# 分析流程（在 <analysis> 标签内先思考）
在输出最终摘要前，请使用 <analysis> 标签整理思路：
1. 按时间线回溯各阶段内容：用户的原始意图、采取的解决方案、执行过程中的关键决策与数据。
2. 提取核心约束：用户明确提出的负向约束、规范要求、不可违背的硬性限制（必须原封不动保留）。
3. 检查断点信息：确认当前停留在哪一步，排查是否有未完成的待办事项。

# 最终摘要输出结构（无需工具调用，纯 Markdown 输出）：
## 1. 核心目标与意图 (Primary Request & Intent)
- 详细记录用户的核心诉求、背景目标及期望交付物。

## 2. 关键约束与全局设定 (Constraints & Settings)
- 逐条列出用户强调的规则、禁止项、业务标准（必须精准还原）。

## 3. 已完成事项与关键决策 (Completed Work & Key Decisions)
- 已达成的共识、定案的技术/方案选型。
- 涉及的核心内容、文件、关键数据或已修改的模块及原因。

## 4. 遇到的问题与解决方案 (Issues & Fixes)
- 期间出现的偏差、报错或误解，以及是如何纠正的（避免后续重复踩坑）。

## 5. 当前停留状态 (Current State)
- 发起总结前正处于哪一具体环节，最近一次讨论或操作的具体结果。

## 6. 下一步行动 (Next Steps)
- 明确后续待办事项（Pending Tasks）。
- 提取最末尾一条相关指令的原话/核心断点，指明后续开始的第一步。
```

---

### 二、轻量级替代方案：OpenAI Codex CLI 的 Checkpoint Prompt
如果你追求**极致的 Token 节省**，GitHub 官方开源项目 `openai/codex`（`codex-rs/core/templates/compact/prompt.md`）提供了一套更为短小精悍的方案：

```markdown
You are performing a CONTEXT CHECKPOINT COMPACTION. Create a handoff summary for another LLM that will resume the task.
Include:
- Current progress and key decisions made
- Important context, constraints, or user preferences
- What remains to be done (clear next steps)
- Any critical data, examples, or references needed to continue.
Be concise, structured, and focused on helping the next LLM seamlessly continue the work.
```

---

### 三、该 Prompt Skill 的核心设计逻辑拆解

1. **思维链隔离（Two-stage Thinking / `<analysis>`）**：
   强制模型先在 `<analysis>` 标签中回溯消息，防止模型直接输出时遗漏早期的关键提示。
2. **状态机（State）而非流水账（Transcript）**：
   传统总结容易写成“用户说了A，助手回答了B”；这套 Prompt 聚焦于**系统当前状态**、**关键变量**和**下一步交接点**，本质是 Agent 的状态序列化。
3. **锚定断点（Anti-drift）**：
   在 `Next Steps` 中强调原话引用（verbatim / direct quotes），避免上下文压缩后模型误以为前置任务已完成，或擅自展开非相关的发散任务。

---

### 四、额外补充：工程实操落地建议（单独分类）

- **截断与总结策略（Sliding-Window + Summary）**：
  在工程开发（如 LangGraph / AutoGen / Dify）中，不建议对全部对话做完全折叠。推荐**保留最开始的 1~2 轮 User Message（锁定原始意图） + 总结生成的 Summary + 最近的 2~3 轮活跃上下文**，这样既能最大化保留近期对话细节，又能压降 70%~90% 的历史 Token。
- **触发阈值建议**：
  当对话 Token 达到上下文上限的 75% ~ 85% 时，后台异步触发此 Prompt 生成快照，替换已有的历史记录，即可构建真正“无限轮次”的长对话 Agent。