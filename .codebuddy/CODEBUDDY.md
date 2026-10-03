# CODEBUDDY.md（项目记忆 · 自动加载）

> 本文件供 CodeBuddy 自动加载，作为项目级记忆入口。详细规范见 `.codebuddy/memory/MEMORY.md` 与各 `rules/` 文件。
> 来源：依据 CodeBuddy 官方 `.codebuddy` 目录结构最佳实践补建（原工作区缺少此自动加载入口）。

## 项目概览

- **主体**：武汉艾特斯进出口贸易有限公司（ATS INTERNATIONAL TRADING）
- **业务**：工业设备与工程机械出海供应链（电动叉车整机 + 900+ SKU 易损配件）
- **市场**：欧洲、中东、北非
- **主要平台**：阿里国际站（Alibaba.com）——上架/定价/标题卖点规则以该平台为准（详见 `03_distilled/10_*`、`14_*`）
- **工作区**：`D:\MyData\projects\01-活跃项目\07_外贸业务`

## 关键约定（速查）

- **保真红线 / 审核分级 / 商务英文标准**：`rules/project_rules.md`
- **单证专项 R1–R15**：`rules/trade-doc_rules.md`
- **审核 agent**：`agents/trade-reviewer.md`（字段 / 英文质量 / 反幻觉三维度）
- **工程防坑**：`skills/engineering-ops/`
- **联网核查**：`skills/web-verify/`；**需求澄清**：`skills/prompt-sharpener/`
- **改图指令封装**：`skills/image-edit-brief/`（主图/详情图中文改图需求 → 英文 image editing prompt + 中文对照表）
- **蒸馏真源**：`03_distilled/`（`data/ats_master.json` 机器可读主数据）
- **记忆系统**：`.codebuddy/memory/`（MEMORY.md 长期 + 每日日志）

## 数据落盘（用户硬性要求）

- 全部数据尽量留 D 盘：OneDrive Personal=`D:\MyData\OneDrive`；工作区=`D:\MyData\projects\...`；OneDrive Business1=`D:\MyData\OneDriveBusiness1`；坚果云登录时同步目录指 D 盘。

## 常用命令

- **工具选型铁律：优先用通用 CLI 工具，不写一次性脚本**（可复用 / 可批处理 / 不重复造轮子）。详见 `skills/engineering-ops/SKILL.md` §工具选型。
- 图片批量转 1:1：`tools/img_1x1.ps1 -In "目录" -Size 1000 -Bg 0xFFFFFF`（封装 ffmpeg，输出到独立目录，**原图不覆盖**）。
- 常用 CLI：图片 `ffmpeg` / `magick`；元数据 `exiftool`；PDF 取字 `fitz`(PyMuPDF)；文档转换 `pandoc`；JSON `jq`。
- 装 CLI 工具（非管理员）：`winget install --id <id> --scope user --accept-source-agreements --accept-package-agreements --disable-interactivity`（装完需刷新 PATH）。
- 安装 Python 包用 `python -m pip`。
- 删除文件用 `os.remove`+`os.rmdir`，**勿用 `shutil.rmtree`**（CodeBuddy shim 转回收站会失败）。

## 协作红线（给 AI）

- 外贸单证**零度忠实**：不擅自改写原文/数据；核查与审核结论一律 `[建议]`，终裁权在用户。
- 时效敏感事务以 `03_distilled/02_客户档案.md` 中的截单/船期为准，用户提及优先处理。

> 工程细节见 `implementation.md` / `todo.md` / `CHANGELOG.md`；长期记忆见 `.codebuddy/memory/MEMORY.md`。
