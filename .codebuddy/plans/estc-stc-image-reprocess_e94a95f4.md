---
name: estc-stc-image-reprocess
overview: 统一加工 ESTC90-Pro 与 STC90 共 6 张三态图：去除旧白底 logo、统一叠加新透明 ATS 水印、英文化命名，输出到 processed 子目录（不覆盖原图），并登记到方案文件。
todos:
  - id: audit-folders
    content: 递归盘点两个子目录全部文件，逐张看图确认内容与旧标位置（含 Snipaste 新图归类）
    status: completed
  - id: process-estc-images
    content: ESTC90-Pro 三张图：抹除旧白底 logo、叠加新透明水印、按英文规范命名输出
    status: completed
    dependencies:
      - audit-folders
  - id: process-stc-images
    content: STC90 三张图：叠加新透明水印、按英文规范命名输出
    status: completed
    dependencies:
      - audit-folders
  - id: visual-check
    content: 逐张目检输出图：旧标抹净、浅背景不露白底、水印位置统一
    status: completed
    dependencies:
      - process-estc-images
      - process-stc-images
  - id: register-mapping
    content: 方案文件登记输出清单与命名映射，删除一次性脚本
    status: completed
    dependencies:
      - visual-check
---

## Product Overview

对 `01_原始素材\202610081146patrick\ATS-ESTC90-Pro` 与 `ATS-STC90` 两个子目录的素材进行再加工，使这批 10-01 的旧素材与今天已完成的品牌规范（6 页 Line Card、三支品牌化视频）完全对齐。

## Core Features

- **图片品牌化（6 张三态图）**：
- ESTC90-Pro 三张：抹除右上角烧入的旧白底 logo（delogo，区域已在视频上验证：720×1280 下 x=405,y=10,w=305,h=140 附近）
- 全部 6 张：叠加与视频同款透明 ATS 水印（logo 抠白 colorkey=white:0.38:0.22，右上角，半透明）
- **命名英文化**：新名走纯小写+连字符规范（如 `ats-estc90-pro-vertical-01.jpg` / `tilting-02.jpg` / `flat-03.jpg`），原文件不覆盖
- **新增散图收编**：目录中新出现的 `Snipaste_2026-10-08_14-13-22.jpg` 等散图先做文件名体检与内容归类，再决定是否纳入本批加工
- **留痕**：方案文件登记输出清单与映射表；临时脚本用完即删

## Tech Stack

- Python 3（`python -X utf8` 运行，规避中文路径 GBK 乱码）
- Pillow：图片 delogo 替代实现（旧标区域用白底覆盖或模糊填充）、logo 抠白合成、输出 JPEG
- ffmpeg（备选）：单图 delogo/overlay 滤镜与视频已验证参数一致
- PyMuPDF（fitz）：如需核对新截图内容

## Implementation Approach

1. **先盘点**：递归列出两个子目录全部文件（含新落入的 Snipaste 截图），逐张看图确认内容与旧标位置，避免按尺寸盲处理
2. **加工管线**（一次性脚本，用完即删）：

- ESTC90-Pro 三张：右上角旧白底 logo 区域用 Pillow 做背景色填充/模糊（等效 delogo），再叠新透明水印
- STC90 三张：直接叠新透明水印
- 水印参数复用已验证值：logo `colorkey=white:0.38:0.22` 抠白、宽 150px、右上角边距 24px、透明度 0.9
- 输出到各自子目录下 `processed/`（或按英文名平级输出，不覆盖原件）

3. **命名映射**：`图01_立放态→vertical-01`、`图02_翻转态→tilting-02`、`图03_平放态→flat-03`，前缀 `ats-estc90-pro-` / `ats-stc90-`
4. **目检**：每张输出图抽看（重点：ESTC90 旧标区是否抹净、浅色背景处水印是否露白底）
5. **留痕**：方案文件「产品线定位口径」行追加 6 张图加工完成记录与命名映射

## Implementation Notes

- 红线：不覆盖原始素材；0 字节/不存在的文件跳过并打印 MISS；删文件用 os.remove 勿用 shutil.rmtree
- Snipaste 截图内容未知，看图归类后才命名，绝不臆造内容词
- 水印若遇 ESTC90 图中深色展台背景，透明度 0.9 已验证可读；STC90 图背景多为浅色车间，需抽帧复核不露白
- 性能：6 张静态图 Pillow 毫秒级完成，无瓶颈

## Directory Structure

```
01_原始素材\202610081146patrick\
├── ATS-ESTC90-Pro\
│   ├── ATS-ESTC90-Pro_图0X_*.jpg        # [不动] 原始素材保留
│   ├── ats-estc90-pro-vertical-01.jpg   # [NEW] 抹旧标+新水印
│   ├── ats-estc90-pro-tilting-02.jpg    # [NEW] 同上
│   ├── ats-estc90-pro-flat-03.jpg       # [NEW] 同上
│   └── Snipaste_2026-10-08_14-13-22.jpg # [体检] 看图归类后决定命名/加工
├── ATS-STC90\
│   ├── ATS-STC90_图0X_*.jpg             # [不动] 原始素材保留
│   ├── ats-stc90-vertical-01.jpg        # [NEW] 新水印
│   ├── ats-stc90-tilting-02.jpg         # [NEW] 同上
│   └── ats-stc90-flat-03.jpg            # [NEW] 同上
└── 10_对外交付/Patrick_ATS-SC50_crusher_IT_20261012/20261008_Patrick_车间升级DDP交付方案_双轨执行.md  # [MODIFY] 登记输出清单
```

## Agent Extensions

### Skill

- **asset-filename-guard**
- Purpose: 对两目录新出现的 Snipaste 截图等散图做文件名体检与内容无关安全命名
- Expected outcome: 散图获得规范化文件名或明确归入加工批次，不臆造内容