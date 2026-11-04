# automation-4 · 素材文件名体检（每小时）

## 最近执行摘要
- 2026-10-07 14 时许：dry-run 检出 BAD=11（全部为 `Snipaste_2026-10-07_*` 截图，位于 `产品发布素材/2026年10月2日/石料-三德相关/产品册12-13/`）。
- 执行 `--apply`：成功改名 11 个（0 跳过 / 0 缺失），命名形如 `石料-三德相关_产品册12-13_截图01..11.jpg`。
- 复跑体检：**BAD=0**，GOOD=6266，PARTIAL(跳过)=6，活跃下载目录跳过 8 个（只列不改）。
- 8 个活跃下载目录（含 `2/`、`*_files/`、`产品发布素材` 根等）按规则只列未改名；半成品 `.download/.crdownload` 共 6 个跳过。
- 注意：本次 `--log` 指定路径 `.codebuddy/automations/automation-4/rename_log.md` 因目录不存在写入失败（不影响改名结果）；如需留存日志，后续先建目录或改用绝对路径。

## 2026-10-21 执行摘要
- dry-run 检出 BAD=2（均位于 `01_原始素材\202610091718fabian\PCB上品\`，为 `Snipaste_2026-10-21_11-00-02.jpg/.png` 截图，特征 Snipaste截图）。
- 执行 `--apply`：成功改名 2 / 跳过 0 / 缺失 0。
- 复跑体检：**BAD=0**，GOOD=6924，PARTIAL(跳过)=6，活跃下载目录跳过 14 个（只列不改）。
- 改动清单：
  - `Snipaste_2026-10-21_11-00-02.jpg` → `202610091718fabian_PCB上品_截图05.jpg`
  - `Snipaste_2026-10-21_11-00-02.png` → `202610091718fabian_PCB上品_截图02.png`
- 未触发 911/禁忌数字等其它规则；未删除任何文件。

## 2026-10-25 执行摘要
- dry-run 检出 BAD=4（均位于 `01_原始素材\202610091718fabian\PCB上品\`，特征均为微信图，含 2 个 `.mp4` 与 2 个配对 `.mp4.baiduyun.uploading.cfg` 百度云上传配置残留）。
- 执行 `--apply`：成功改名 4 / 跳过 0 / 缺失 0。
- 复跑体检：**BAD=0**，GOOD=6913，PARTIAL(跳过)=6，活跃下载目录跳过 14 个（只列不改）。
- 改动清单：
  - `Weixin Videos2026-10-21_214123_822.mp4` → `202610091718fabian_PCB上品_截图01.mp4`
  - `Weixin Videos2026-10-21_214123_822.mp4.baiduyun.uploading.cfg` → `202610091718fabian_PCB上品_截图02.cfg`
  - `Weixin Videos2026-10-21_214140_741.mp4` → `202610091718fabian_PCB上品_截图03.mp4`
  - `Weixin Videos2026-10-21_214140_741.mp4.baiduyun.uploading.cfg` → `202610091718fabian_PCB上品_截图04.cfg`
- 注：`.baiduyun.uploading.cfg` 为百度云上传配置残留，已随 mp4 一并改名（非活跃下载目录，脚本判定可改）；未删除任何文件。

## 2026-10-25（第 2 次执行，当日稍晚）执行摘要
- dry-run 检出 BAD=3（均直接位于 `01_原始素材\产品发布素材\` 根目录，非活跃下载子目录）：
  - `[平台哈希H]` `He0103abb303d4f27a522a3c085213fa8Y.png` → `货源图01.png`
  - `[阿里抓取冗余]` `Hydraulic Motorcycle Lift Table ... - Buy Product on Alibaba.com.mp4` → `参考视频01.mp4`
  - `[阿里抓取冗余]` `Raizi Countertop Kitchen ... - Buy Product on Alibaba.com.mp4` → `参考视频02.mp4`
- 执行 `--apply`：成功改名 3 / 跳过 0 / 缺失 0。
- 复跑体检：**BAD=0**，GOOD=6915，PARTIAL(跳过)=0，活跃下载目录跳过 12 个（只列不改）。
- 未删除任何文件。

## 2026-10-26（第 N 次执行，当日稍晚）执行摘要
- dry-run 检出 BAD=1：位于 `01_原始素材\产品发布素材\悍象\`，特征 `[UUID]` `a7b58d43-2c78-4d8f-9459-f3a4f35ac49e.png` → `悍象_图01.png`。
- 执行 `--apply`：成功改名 1 / 跳过 0 / 缺失 0。
- 复跑体检：**BAD=0**，GOOD=6916，PARTIAL(跳过)=0，活跃下载目录跳过 12 个（只列不改）。
- 未删除任何文件。

## 2026-11-03 执行摘要
- dry-run 检出 **BAD=627**：绝大多数位于 `01_原始素材\20261007_GoogleAIStudio导出\Google AI Studio\`（及其 `_extracted\` 子目录），特征均为 `[重复标记(1)]`（`(1)`/`(2)`/… 序号重复标记），脚本统一命名为 `20261007_GoogleAIStudio导出_Google AI Studio_图NN.md`（子目录为 `Google AI Studio__extracted_图NN.md`）。
- 执行 `--apply`：成功改名 627（dry-run 时 GOOD=6961，复跑后 GOOD=7588，差值 627 印证全部改名成功；0 跳过 / 0 缺失）。
- 复跑体检：**BAD=0**，GOOD=7588，PARTIAL(跳过)=0，活跃下载目录跳过 12 个（只列不改）。
- 注意：本次为体量最大的一次批量改名（627 个），均由 Google AI Studio 导出目录的 `(N)` 序号标记触发；命名序号在跨文件时连续累加（如 `图610`/`图617`），非错误，系脚本按目录顺序生成。未删除任何文件。
