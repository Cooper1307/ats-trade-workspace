---
name: 三德两视频意语本地化与ATS产品册
overview: 将两个三德翻板台车竖版短视频（720×1280；02b8=手动款约21s、98c2=电动款约45s）加工为无三德痕迹、带 ATS logo 的意语本地化视频（意语字幕、英文修正），并各产出一份意英双语 ATS Scheda Prodotto PDF 单页；术语与《Catalogue.pdf》80 页册本地化口径一致；参数只写可核实项；内部敏感信息（工厂联系方式、$639/$819 定价、货代账本）零外泄。
todos:
  - id: video-inspection
    content: 视频体检：ffmpeg 截关键帧核对 Gemini 时间点、提取音轨转写、定位三德元素坐标与英文错误，落盘体检文档到 _work/
    status: completed
  - id: terminology-table
    content: 建三栏术语表：基于 Catalogue.pdf 与盘点表扩展两款台车术语，用 [skill:web-verify] 核查意语行话，交用户确认
    status: completed
  - id: video-localize
    content: 用 [skill:engineering-ops] 执行视频本地化：遮盖三德元素、叠 ATS logo 与型号贴片、按音轨结论烧录意语字幕、hevc 转 H.264
    status: completed
    dependencies:
      - video-inspection
      - terminology-table
  - id: pdf-scheda
    content: 制作 Scheda Prodotto HTML 模板并输出两款 A4 意英 PDF：ATS 抬头/logo/型号/可核实参数/截帧三态图/QR→+39 3289315679/免责声明
    status: completed
    dependencies:
      - terminology-table
      - video-inspection
  - id: filename-delivery
    content: 用 [skill:asset-filename-guard] 规范命名并将视频/PDF/截帧图交付到 处理后/ATS-STC90 与 ATS-ESTC90-Pro 目录
    status: completed
    dependencies:
      - video-localize
      - pdf-scheda
  - id: qa-review
    content: 用 [subagent:trade-reviewer] 终检：反幻觉三查、双语 LQA、敏感词扫描（SANDE/XDT019/工厂联系方式/内部价格零命中），落待核实清单与内部备忘
    status: completed
    dependencies:
      - filename-delivery
---

## Product Overview

将两个三德翻板台车竖版短视频（720×1280；02b8 开头=手动款约21s、98c2 开头=电动款约45s，均带 AAC 音轨）加工为「意大利语本地化 + ATS 贴牌」的全套对外物料：本地化短视频 + 意英双语 Scheda Prodotto PDF 产品单页 ×2。要求：中文直译意语（不经英语转手）、保留并修正英文错误、彻底清除三德工厂痕迹、合适位置加 ATS logo、文件命名规范、不泄露源头工厂信息。

## 核心决策（对四个澄清问题的最优解）

- **交付形态**：PDF 产品册 + 本地化视频双交付。视频画面中的中文/三德元素以遮盖、裁切、贴片方式处理，不尝试逐帧重绘
- **音频**：先提取音轨转写确认内容；若是环境音则保留原声；若含中文旁白则烧录意语字幕（不做 AI 配音，避免机器味损伤意国工坊客户信任）
- **参数口径（保真红线）**：只写可核实项。手动款按工厂 XDT019 报价实证写入 500kg 载重、包装 2200×530×1730mm（2.02 CBM）、净重 82kg/毛重约 130kg ISPM15 免熏蒸木箱；电动款参数标【待核实】占位。**弃用** Gemini 的「flat-pack 省体积60%」（与工厂实测焊接不可拆包装矛盾）、「Coverings 展会背景」、€3500-5000/$1800-2200 定价（$639 FOB/$819 CIF 属内部底牌，任何对外物料零出现）
- **型号命名**：对外启用 ATS 自有型号 ATS-STC90（手动）/ ATS-ESTC90-Pro（电动）；三德型号 XDT019/FBYS 系列编号仅存内部备忘，不对外
- **术语口径**：与 Catalogue.pdf 80 页册本地化方案（`_work/处理方案_意语本地化与ATS贴牌_20261001.md`，已批准）共用同一份三栏术语表，确保视频字幕、产品册、80 页册三者措辞一致

## Core Features

- 本地化视频 ×2：去除三德 logo/水印/联系方式/二维码，叠加 ATS logo 角标与型号贴片，意语字幕烧录（含英文修正），可直接发 WhatsApp/阿里国际站
- Scheda Prodotto PDF ×2：A4 意英双语单页，含 ATS 抬头、型号、可核实参数表、视频三态截帧主图、WhatsApp 二维码（指向 +39 3289315679）、合规免责声明
- 三栏术语表（中/英修正/意）与待核实清单：交用户审核后复用于 80 页册项目

## Tech Stack

- 视频处理：ffmpeg（截帧 delogo/crop/scale/overlay、字幕烧录 subtitles 滤镜、重编码 libx264）；音轨转写：提取 AAC→wav 后转写确认内容
- PDF 产品单页：HTML/CSS 排版 + 单页导出 PDF（浏览器打印或 weasyprint），复用 80 页册项目的贴牌要素与版式方向
- 二维码：wa.me/393289315679 预填意语文本，与 80 页册方案一致
- 全程通用 CLI 工具（ffmpeg/exiftool），不写一次性脚本，遵循 `skills/engineering-ops` 工具选型铁律

## Implementation Approach

1. **先体检后动手**：两视频各截取约 10-15 帧关键帧，核对 Gemini 给的截帧时间点（00:08-00:10/00:16 与 00:01/00:15/00:35），定位三德品牌元素（SD 齿轮 logo、SANDE 字样、电话、二维码、中文贴纸）的像素位置与画面内英文错误——遮盖方案分级：delogo 插值 / 裁切 / 色块贴片
2. **术语先行**：以 80 页册盘点表（`_work/盘点_raw.md` 已记录 FBYS 翻板运输车系列术语）为基础扩展本次两款台车术语，中文直译意语，英文保留+修正；敏感行话（carrello ribaltabile per lastre、portata utile、lastra gres porcellanato）联网核查
3. **视频加工**：ffmpeg 滤镜链一次成型（去品牌→ATS logo 角标→字幕烧录），输出 720×1280 H.264 兼容 WhatsApp/阿里国际站的版本；原文件不动，输出到 `处理后/`
4. **产品册落版**：A4 单页 HTML 模板化（两款共用版式，换参数/图/型号），截帧图抠图复用，生成后与视频交叉核对型号/参数一致
5. **零泄漏质控**：交付前对视频帧样本与 PDF 全文扫描工厂敏感词（SANDE/三德/sandetools/Will Chen/Sabrina/XDT019/工厂电话/内部价格），零命中才放行

## Implementation Notes

- 视频为 h264/hevc 混编：hevc 源（98c2）转码 H.264 时注意画质损失控制（crf 18-20），处理链合并为单次 ffmpeg 调用避免多代转码
- 字幕烧录前意语文案须先经用户确认（保真红线：核查与审核结论一律 `[建议]`，终裁权在用户）
- 中间产物一律落 `_work/`，最终交付落 `产品发布素材/2026年9月27日/处理后/`，不覆盖原始 mp4
- 对话记录总结 md 中的客户信息（Liliana/Basile Stone）、货代账本、工厂联系方式属内部数据，不得写入任何对外物料与交付文档明面

## Architecture Design

- 输入层：2 个 mp4 + Catalogue.pdf 80 页册术语资产 + ats_master.json 主数据
- 加工层：视频体检→术语表→视频滤镜链加工 / 产品册 HTML 模板渲染
- 质控层：反幻觉三查（型号/数值/日期）+ 意语 LQA + 敏感信息泄漏扫描
- 交付层：`处理后/ATS_STC90系列/`、`处理后/ATS_ESTC90-Pro系列/`（视频 + PDF + 截帧图），内部备忘落 `_work/`

## Directory Structure

```
01_原始素材/产品发布素材/2026年9月27日/三德产品册/
├── 02b80850ee83d81be18293b55efd9da7.mp4   # [只读] 手动款源视频
├── 98c20de314c8bdc4b8aeca13473496ee.mp4   # [只读] 电动款源视频
├── Catalogue.pdf                          # [只读] 80 页原册（术语基准）
└── _work/
    ├── 视频体检_截帧与音轨_20261001.md     # [NEW] 截帧清单、三德元素坐标、音轨转写、英文错误清单
    ├── 术语表_翻板台车_三栏_20261001.md    # [NEW] 中/英修正/意三栏对照（与80页册口径合并）
    ├── video_frames/                       # [NEW] 关键帧截取与产品册用图
    ├── scheda_template.html                # [NEW] A4 单页意英双语模板（两款共用）
    └── 内部备忘_风控与待核实_20261001.md    # [NEW] 内部定价/包装底牌、待核实清单（仅内部）
└── 处理后/（最终交付）
    ├── ATS-STC90/  # [NEW] 本地化视频 + Scheda Prodotto PDF + 截帧图，命名：ATS-STC90_视频_意语字幕_20261001.mp4 等
    └── ATS-ESTC90-Pro/  # [NEW] 同上
```

## Agent Extensions

### Skill

- **web-verify**
- Purpose: 核查意语石材机械行话（carrello ribaltabile、portata utile 等）与 CE/SWL 等合规表述的准确性
- Expected outcome: 术语表意语列全部有来源依据，杜绝意语硬译错误
- **asset-filename-guard**
- Purpose: 按「文件命名规范」要求，对交付到 `处理后/` 的视频/PDF/图片执行内容无关的安全命名
- Expected outcome: 交付文件名统一 `ATS-型号_类型_语言_日期` 规范，无 UUID/哈希残留
- **engineering-ops**
- Purpose: 约束 ffmpeg/exiftool 命令行操作、文件删除（os.remove 而非 shutil.rmtree）、D 盘落盘等工程铁律
- Expected outcome: 命令可复用、原始素材零覆盖、无踩坑返工

### SubAgent

- **trade-reviewer**
- Purpose: 对 Scheda Prodotto 双语文案与字幕文案执行商务英文/意语质量审核 + 反幻觉三查（型号/数值/日期）+ 敏感信息泄漏扫描
- Expected outcome: 审核报告落地修正后放行，工厂信息与内部价格零外泄