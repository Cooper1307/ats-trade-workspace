# 批次_20261105_根层散件收敛

> 执行日期：2026-11-05 · 原则：**只移不删**，逐条可回滚（`rename_map.csv` 12 条）。
> 背景：根层白名单失守——14 个文件里 **11 个越界**（8 张草稿渲染 + 3 个会话临时件），另有 1 个越界目录（`media-output/` 21.05MB）。

## 一、本批处理（11 文件 + 1 目录）

| 分组 | 件数 | 体积 | 内容 |
|---|---:|---:|---|
| `01_渲染件/` | 8 | 991.5 KB | `drafts-all-48-one-page.png`、`drafts-page-1.png`、`drafts-page-1-final.png`、`drafts-page-1-50-final.png`、`drafts-page-2.png` ~ `drafts-page-5.png` |
| `02_会话临时件/` | 3 | 4.0 KB | `drafts-findings.txt`（1.3KB）、`_dl_assets_20261104.ps1`（1.8KB）、`_editplan_drafts_20261104.json`（0.9KB） |
| `08_生图工作流/_产物/20261105_根层回收_media-output/` | 11 | 21.05 MB | 哈希名 PNG，生图产物落错到根层；**归位生图域**而非归档 |

## 二、逐条归因

| 文件 | 为什么在根层 | 为什么可以移走 |
|---|---|---|
| `drafts-*.png`（8 张） | 商品优化会话把草稿页渲染直接写到工作区根 | 纯渲染产物，零路径引用；原件在会话产出目录已有一份 |
| `drafts-findings.txt` | 同批会话的核对结论 | 被 `04_审核记录/审核_知识库跨文档冲突逐条判定_20261104_v01.md:228` 提及，但属**历史叙述**（"快照缺陷…`drafts-findings.txt`(1566B)"），按 §6.3「历史留痕不改」**不修改**，不构成活路径断链 |
| `_dl_assets_20261104.ps1` | 会话下载脚本 | 被 `.codebuddy/automations/github/memory.md:41` 提及，同为**历史记忆叙述**（"本轮阻断项…如 `_dl_assets_20261104.ps1`"），不改 |
| `_editplan_drafts_20261104.json` | 会话编辑计划 | 同上，历史记忆叙述，不改 |
| `media-output/`（11 PNG） | `08_生图工作流` 默认输出路径写成了根 | `gitignore` 已忽略、Git 未跟踪；移入生图域 `_产物/` 更符合归属 |

## 三、回滚动作

- 11 个文件：按 `rename_map.csv` 的「原路径」移回工作区根目录即可。
- `media-output`：把 `08_生图工作流/_产物/20261105_根层回收_media-output/` 整目录改名回 `media-output/` 并移到根。
- 引用同步：3 处引用（movement 的 2 个 md）需一并回滚为新路径 → 旧路径。

## 四、防复发（同批已做）

`.gitignore` 追加根锚定规则：

```
/drafts-*.png
/drafts-*.txt
/_dl_assets_*.ps1
/_editplan_*.json
/media-output/
```

> 说明：`media-output/` 原规则未加 `/` 前缀（匹配任意层级），补根锚定版本后可避免误伤业务子目录同名文件夹；原规则保留。

## 五、结果

- 根层文件 **14 → 3**：`AGENTS.md`、`.gitignore`、`.ai-memory.toml`（+ 本批新增 `00_工作区导航.md` 后为 4）。
- 根层越界目录 **1 → 0**。
- 零删除：11 个文件全部可在 `rename_map.csv` 倒查。
