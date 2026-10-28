# 定时任务登记表

> 状态口径：`待建`（尚未在 Accio 自动化里创建）｜`运行中`｜`暂停`｜`已下线`
> 创建方式：聊天里描述 cron，或「自动化」页面配置。创建后在「Accio job 名」列回填，便于后续定位。

| # | 任务 | 频率 | 类型 | 输出位置 | Accio job 名 | 状态 | 备注 |
| :-- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 素材文件名体检 | 每小时 | 只读 + 可选改名 | `.accio/automations/asset-filename-check/memory.md` | — | 待建 | 对应 CodeBuddy `automation-4`，历史见 `.codebuddy/automations/automation-4/memory.md` |

---

## 1. 素材文件名体检（每小时）

### 可直接粘贴的 prompt

```
【定时任务：素材文件名体检】

数据源：扫描工作区内新增/变更的素材目录（默认根目录为本工作区；重点 01_原始素材/、1008塑料托盘上架素材与方案/、generated-images/）。
工具：.codebuddy/skills/asset-filename-guard/scripts/audit_filenames.py
时间范围：上次运行以来有修改的文件（首次运行按全量）。

步骤：
1. 先 dry-run（不加 --apply），把 BAD 清单写进报告；
2. 若 BAD=0：只在 .accio/automations/asset-filename-check/memory.md 追加一行"YYYY-MM-DD HH:MM 无命中，GOOD=N"；
3. 若 BAD>0：列出每个待改名文件的 old 路径、判定依据（如 Snipaste 截图、纯数字名、含禁忌关键词）；
   执行 --apply 前先校验目标名不冲突、不做跨目录移动；执行时用 --log 指定
   .accio/automations/asset-filename-check/rename_log_YYYYMMDD.md；
4. 执行后复跑一次体检，记录 BAD/GOOD/PARTIAL 数量与跳过目录清单（活跃下载目录只列不改）。

禁止：
- 不删除任何文件；
- 不改动 01_原始素材/ 之外的源文件内容，只改文件名；
- 不对 .download/.crdownload 半成品改名；
- 不做跨目录移动；
- 不对外发送任何内容。

幂等：若当日 rename_log 已存在同名批次，先读日志，跳过已处理文件再继续。
```

### 参数备忘（脚本实测支持）

`--root` 扫描根目录｜`--apply` 实际改名（默认仅报告）｜`--mtime` 按修改时间编号｜`--report` dry-run 写映射表｜`--log` 实际改名写日志

---

## 模板（新增任务时复制）

```md
## N. 任务名（频率）

### 可直接粘贴的 prompt

【定时任务：任务名】
数据源：
工具：
时间范围：
步骤：
禁止：
幂等：
```

## 维护约定

- 任务上线前在本表登记，状态从 `待建` 改 `运行中`。
- 频率调整、prompt 变更，都要在本表"备注"留一行变更记录（日期 + 改了什么）。
- 用户改了未来运行要求（例如"以后周报加上退款率"），要**改任务本身的 prompt**，不能只写在会话里。
