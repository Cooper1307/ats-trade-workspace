---
name: m2-kb-assets-commit
overview: 全量落盘 30 组生产级知识库问答资产 implementation/knowledge_base_assets.md（v1.0 Max 终审版，五大切片），完成联系方式脱敏核查与写后敏感词扫描，并以限定 pathspec 方式 git 提交留痕；同时补提此前已计划但因接口限流未执行的 plan.md v1.1 提交（M1）。
todos:
  - id: commit-plan-md
    content: 补提 M1：git add implementation/plan.md 并以用户指定 message 提交 v1.1
    status: completed
  - id: create-kb-assets
    content: 全量创建 implementation/knowledge_base_assets.md：30 组问答逐字落盘，清理 LaTeX 残留
    status: completed
  - id: scan-sensitive
    content: 按 [skill:engineering-ops] 跑敏感词扫描与联系方式脱敏核查，确认零泄漏
    status: completed
    dependencies:
      - create-kb-assets
  - id: commit-kb-assets
    content: git add implementation/knowledge_base_assets.md 并提交（拟用 message 待确认）
    status: completed
    dependencies:
      - scan-sensitive
      - commit-plan-md
  - id: verify-report
    content: git log --stat 验证两次提交范围，确认 implementation/ 干净并汇报待命
    status: completed
    dependencies:
      - commit-kb-assets
---

## 用户需求

- 在当前工程目录全量创建 `implementation/knowledge_base_assets.md`，写入 30 组生产级知识库问答对，覆盖五大切片：主体资质、工况选型、运费破局、质保售后、多语种移动端；版本 v1.0（Max 终审版），内容已注入 Max 拍板的 4 项口径（合作制造主机厂表述 / ≥$800 免运费送仓门槛 / 质保红线 / 多语种策略）。
- 联系方式脱敏：对外仅保留 Cooper 已授权联系方式，核查无 Max、连董及 Cooper 私人号泄漏，写盘后以扫描复核。
- 完成后执行 git 提交留痕；同时补提此前已确认、因接口限流未执行的 `plan.md` v1.1 提交（M1）。
- 不在本次范围：明早 08:30 的阿里后台录入操作。

## 功能内容与交付效果

- 交付一份可逐条粘贴入阿里国际站 ats202505【智能接待-知识库管理】的中英双语问答正本（每条含意图标签、英文回答、中文含义）。
- git 仓库留下两次限定 pathspec 的干净提交；扫描结论确认零敏感信息泄漏；完成后汇报待命。

## 技术栈选择

- 文档落盘：write_to_file 工具直接写 Markdown（UTF-8，禁脚本改文档，遵循项目既有约定）
- 版本留痕：Git CLI（PowerShell），全程遵循 engineering-ops skill 工程铁律（pathspec 限定、提交前三查、敏感信息扫描）
- 无编程开发、无新依赖、无架构变更

## 实现方案

- 三步走：① 单文件全量创建 → ② git grep 敏感扫描 + 脱敏核查 → ③ 两次 pathspec 限定 add/commit + git log 验证。
- Q01~Q30 全文逐字保留用户定稿（只增不减）；唯一格式清理：LaTeX 残留 `$\ge \$800 转为纯文本 `≥ $800`（与 plan.md 处理方式一致）。
- M1（plan.md）与 M2（assets）分两次独立提交，message 逐字使用用户指定版本，避免卷入仓库其他脏文件。

## 执行细节（防回归）

- 严禁 `git add .` / `git add -A`；每次仅 add 单文件 pathspec（仓库现有大量其他脏文件）。
- 扫描正则：手机号 `1[3-9][0-9]{9}`；定向禁例 `15927204010`（Cooper 私人号）、`5679`（Max）、`8888`（连董）；违规工厂表述 `our own factory|assembly line|manufacturing base`；文件未入库时用 `git grep --untracked`。
- Cooper 对外号 +86 152 8265 1307 / cooper.c@atstrading.cn 属已授权对外口径且为后台知识库买家触点，按项目记忆保留（Q04/Q29）。
- plan.md 第六章内嵌的旧 commit message 与实际提交 message 不一致：属既有文档内容，按只增不减原则本次不改，留待 M4 语料清洗时同步。
- 提交后 `git log -1 --stat` 核验每次提交仅含目标文件，`git status --short -- implementation/` 确认干净；不引入一次性脚本，不打印大段正文日志。

## 架构设计

- 数据流：plan.md（方案正本）→ knowledge_base_assets.md（语料正本）→（明早）阿里后台录入。两文件均为单正本 Markdown，git 为唯一版本轨迹，无模块间调用；不涉及组件关系变化，无需架构图。

## 目录结构

```
implementation/
├── plan.md                        # [已有·M1 补提] v1.1 实施方案定稿；本次仅 git add + commit，不改内容
└── knowledge_base_assets.md       # [新建·M2] 30 组生产级问答正本：文件头（适用账号/版本/更新时间/4 项业务基线）
                                   #   + 切片一~五（Q01~Q30，每条含意图标签、英文回答、中文含义）
```

## Agent Extensions

### Skill

- **engineering-ops**
- Purpose：约束 git 提交与敏感信息扫描的工程操作（pathspec 限定、提交前三查、PowerShell 命令防坑）
- Expected outcome：两次提交范围精确无误、敏感扫描零泄漏、命令执行零踩坑