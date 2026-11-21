# AI Studio 发品投喂包（20261116）

> 用途：上传到 Google AI Studio，让 Gemini（含生图模型）接着做**阿里国际站发品 + 商品图生成**。
> 主源在工作区 `.codebuddy/skills/`，本包是脱敏快照，**改技能请改主源，下次重新生成**。

## 一、包内有什么

| 文件/目录 | 内容 |
|---|---|
| `聊天记录_Gemini_Prashant线_全文.txt` | 上一轮 Gemini 会话的完整交接记录（印度 Prashant 单：SWE120 刹车 + Crown 接触器，含报价、物流、待办）。按用户要求全文进包。 |
| `skills/`（12 个技能文件夹） | 发品 + 生图相关技能，每个自带 `SKILL.md`。 |

## 二、skills 清单

- `alibaba-listing-guard` — 上架信息核验与填报（本包核心）
- `alibaba-compliance-guard` — 账号风控底线
- `listing-ops-workflow` — 上架全流程编排
- `image-edit-brief` — 中文改图需求 → 英文 image editing prompt
- `image-prompt-guide` — 生图/改图提示词库（含平台规格）
- `product-description-generator` — SEO 产品文案
- `canvas-parameter-generator` — 参数表/尺寸标线矢量图（防 AI 文字变形）
- `swiss-style-design` — 详情图排版风格规范
- `verified-spec-delivery` — 规格书只输出已确认数据
- `ai-studio-handoff` — 本包这类投喂包的打包规矩
- `humanize` — 去 AI 痕迹写作（中/英）
- `web-verify` — 联网核查规矩

## 三、脱敏说明（相对主源）

| 处理 | 位置 |
|---|---|
| 原厂手机号 → `<原厂电话已脱敏>` | `listing-ops-workflow/SKILL.md`（原文只是"要遮挡"的反例，一并掩掉） |
| Cooper 邮箱 → `<ATS_SALES_EMAIL>`、电话 → `<ATS_SALES_PHONE>` | `image-edit-brief/references/sensitive-content.md` |
| 剔除 `__pycache__`、`_apply_log_*.md`、`.cfg` 垃圾文件 | 全部 |

未脱敏项（有意保留）：聊天记录全文（含买家/供应商联系方式与成本价，按用户指示原样进包）；`alibaba-listing-guard` 内商品 ID 与价格样例（商业数据，介意可删该文件夹，不影响其余）。

## 四、怎么喂（按 ai-studio-handoff 规矩）

1. 先传本 README + 聊天记录 txt，让模型建立上下文。
2. 发品文案任务：让模型先读 `alibaba-listing-guard`，再按聊天记录里的"Alibaba Listing Execution"待办执行。
3. 生图任务：**一次一张底图 + 一条指令**，底图另传（本包不含图），prompt 从 `image-edit-brief` / `image-prompt-guide` 取。
4. 参数表类图（canvas/verified-spec）：数字未核实的先不出图。
