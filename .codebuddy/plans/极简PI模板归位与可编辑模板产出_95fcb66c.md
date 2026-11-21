---
name: 极简PI模板归位与可编辑模板产出
overview: 把本次最终产物（PI PDF + HTML 源）复制进 `11_单据/极简pi模板/`，并产出一套**通用可编辑模板**（占位符 HTML 源 + 一键导出 bat + 编辑指南），保证你手动改字后能自助导出 PDF。deal 目录现行件不动。
todos:
  - id: copy-artifacts
    content: 复制定稿 PDF+HTML 源与 logo/签名素材到极简pi模板目录并跑 MD5 一致性校验
    status: completed
  - id: build-template
    content: 生成通用占位符模板 HTML（PENDING 价格位、买方空签署线、条款占位，相对路径引用 _assets）
    status: completed
    dependencies:
      - copy-artifacts
  - id: write-tools-guide
    content: 编写 html2pdf.bat 一键导出工具与 00_说明_编辑与导出指南（含发前红线清单）
    status: completed
    dependencies:
      - build-template
  - id: index-and-verify
    content: 用 [skill:deal-folder-hygiene] 写 00_索引.md，并端到端自测 bat 渲染模板出 PDF（探针通过后清理测试产物）
    status: completed
    dependencies:
      - copy-artifacts
      - build-template
      - write-tools-guide
---

## 产品概述

将本次极简 PI 的最终产物与可编辑模板归位到 `11_单据/极简pi模板/`，形成「模板家族」目录：MAX 原样备份 xlsx、Fabian 版面样本 PDF、本次 Prashant 定稿副本（PDF+HTML 源）、通用占位符模板（HTML 源文件，可直接手动编辑）、一键导出工具与使用指南。用户要求：模板必须有源文件，方便手动编辑后自助导出 PDF。

## 核心功能

- 定稿副本归档：`PI-ATS-20261109-IN01_EN_英文版PI.pdf` + 同名 `.html` 源复制入模板目录（MD5 与源一致，deal 目录现行件不移动）
- 素材自包含：logo/签名复制入 `极简pi模板/_assets/`，整个目录可拷走仍能渲染
- 通用模板：把 Prashant 专属内容抽成大写占位符（[PI NO.] / [BUYER NAME] / [PRODUCT NAME] / [OEM PART NO.] / PENDING 价格位），版面配色与定稿完全一致
- 编辑导出双通道：①记事本/VSCode 改 HTML 源 → 拖到 `html2pdf.bat` 出同名 PDF（Edge headless）②浏览器打开 Ctrl+P 打印
- 指南与索引：编辑点位速查、发前红线（金额禁忌 911/666/1313、去 .00、SWIFT 首收款复核、OSINT 字段不进单据）、模板家族一屏化索引

## 技术栈

- 纯文件系统操作（复制 + `hashlib` MD5 校验），零新依赖
- HTML 模板（UTF-8，相对路径引用 `_assets/`，与定稿同源结构）
- `html2pdf.bat`：纯 ASCII 内容防中文代码页坑，调用已验证可用的 Edge headless（`--headless --print-to-pdf --no-pdf-header-footer`）
- 校验：副本 MD5 对比、模板 HTML 探针（占位符计数 + 素材相对路径存在）、bat 端到端渲染自测后清理测试产物

## 实现方法

1. 复制不移动：deal 目录 `ATS_Prashant_20261109/` 现行件保持原位，模板目录只放副本与模板家族（deal-folder-hygiene 约定）
2. 模板 HTML 以定稿 HTML 为基，仅做参数化替换（专属值→占位符），保证所见即所得
3. bat 命名用 ASCII（`html2pdf.bat`），模板 HTML 用中文命名（文件名不影响渲染）
4. 自测闭环：bat 用模板 HTML 实际渲染一次 PDF 验证可用性，探针通过后删除测试 PDF，不留垃圾件

## 目录结构

```
11_单据/极简pi模板/
├── 00_索引.md                                  # [NEW] 模板家族一屏化索引
├── 00_说明_编辑与导出指南.md                    # [NEW] 编辑点位/导出两法/发前红线
├── ATS_PI模板_极简英文版_20261109.html          # [NEW] 通用占位符模板（可编辑源文件）
├── html2pdf.bat                                # [NEW] 拖 HTML→同名 PDF（Edge headless）
├── PI-ATS-20261109-IN01_EN_英文版PI.pdf         # [COPY] 本次定稿副本
├── PI-ATS-20261109-IN01_EN_英文版PI.html       # [COPY] 定稿源文件副本
├── ATS20251014MAX_PI模板_原样备份.xlsx          # [已有] 不动
├── PI-ATS-20261026-CO01-R2_EN_英文版PI.pdf     # [已有样本] 不动
└── _assets/
    ├── ATS_logo.png                            # [COPY]
    └── ATS_signature.png                       # [COPY]
```

## Agent Extensions

### Skill

- **deal-folder-hygiene**
- Purpose: 按工作区单据目录约定生成 `00_索引.md`（一屏化地图、模板家族分类、溯源指引）
- Expected outcome: 模板目录索引符合既有 00_索引.md 风格，现行件/样本/模板/工具分类清晰