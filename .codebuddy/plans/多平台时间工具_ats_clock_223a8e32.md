---
name: 多平台时间工具_ats_clock
overview: 交付一个零依赖的 Python 单文件时间工具 tools/ats_clock.py：自动检测环境时区（IANA 优先、固定偏移降级）、按 IANA 规则正确处理 DST 与历史时区变更、一次换算本地+我+N 个目标时区、按国别档案给出沟通窗口建议与三语问候、可选联网核查法定假日（缓存+超时+离线降级），全部以单一 JSON 输出供任何 harness/IDE/大模型 subprocess 调用，并配一份 tools/ats_clock.md 写清输入方式、字段定义、支持环境与跨语言集成契约。
todos:
  - id: build-detect-core
    content: 用 [skill:engineering-ops] 实现 detect 层：TZ 环境变量、localtime 链接、Windows 注册表映射、固定偏移四级降级与时区元信息输出
    status: completed
  - id: build-convert-engine
    content: 实现 convert 层：时区记录构造、偏移与 DST 求值、跨日与跨月判定、六时段问候语映射，全程零硬编码偏移
    status: completed
    dependencies:
      - build-detect-core
  - id: build-profile-window
    content: 内嵌 8 个国别 profile 与 CC 映射表，实现沟通窗口判定、下一可联系时刻双向换算、profile 过期标记
    status: completed
    dependencies:
      - build-convert-engine
  - id: build-holiday-layer
    content: 用 [skill:web-verify] 核实 Nager.Date 覆盖与补假日边界，实现缓存 TTL、auto 触发、离线与未知四层降级
    status: completed
    dependencies:
      - build-profile-window
  - id: build-cli-selftest
    content: 实现 CLI 全参数、JSON 与 human 双通道、schema 装配，内置 selftest 覆盖 10-29 07:10 波哥大问候翻车等验收用例
    status: completed
    dependencies:
      - build-holiday-layer
  - id: write-spec-doc
    content: 用 [skill:file-first-deliverable-guard] 落盘 ats_clock.py 与 ats_clock.md，文档给出四项要求逐节说明、字段定义四表、六运行时调用样例与已知局限
    status: completed
    dependencies:
      - build-cli-selftest
---

## 用户需求

开发一个可复用的多平台时间工具，自动读取当前工作环境的本地时间与时区，换算出各目标时区的时间并给出沟通时间建议，输出标准化结构供 harness、IDE、大模型等 AI 工具自动解析调用。需明确交代输入方式、输出字段定义、支持平台、跨语言集成四件事。

## 产品概述

一个零第三方依赖的 Python 单文件 CLI，通过 stdout 输出单一 JSON；任何语言、任何运行时均可通过 subprocess 调用并解析，无需 SDK、无需服务端、无需鉴权。

## 核心功能

**一、自动感知环境**

- 读取系统时钟作为当前时刻，支持 `--at` 指定任意基准时刻用于复算历史或预演未来
- 自动识别本地时区：优先 IANA 名称，其次 TZ 环境变量、系统时区文件、Windows 注册表，全部失败则降级为固定 UTC 偏移
- 明确输出时区解析来源与是否具备夏令时能力，降级时给出警告而不是崩溃

**二、多时区换算**

- 一次输出本地时区、我的时区、以及任意多个目标时区
- 正确处理夏令时、历史时区变更、半小时与 45 分钟偏移等真实世界的时区异常
- 每个时区给出当地日期、时间、星期、与本地时差、是否跨日、偏移前是否跨月跨年

**三、沟通时间建议**

- 按目标国别习惯判定当地是否处于可联系时段，含午休、周制差异、夏季作息
- 给出下一条可联系的当地时刻，并同步换算成我方时区时刻，避免反复手算
- 按对方当地时段自动映射问候语，区分清晨、上午、中午、下午、傍晚、夜间，避免北京时间早上对着拉美客户说早安的错误

**四、节假日感知**

- 联网核查目标国当日是否法定假日，结果带缓存、带来源、带置信度
- 网络不可用、国家不支持、数据不确定时标注为未知，绝不阻断主输出
- 明确区分名义节日与实际放假日的差异，无法判定时不臆断

**五、机器可读与人工可读双通道**

- 默认输出紧凑 JSON，字段名稳定、类型固定、顺序可预测，供程序解析
- 提供人类可读摘要模式，供人直接看
- 提供自检模式，内置验收用例，一条命令验证工具是否正常工作

## 边界

- 不承担日程管理、不写日历、不发消息，只做时间事实与建议计算
- 节假日数据依赖公开第三方源，覆盖范围受源限制，文档中如实标注
- 不内置任何具体客户档案，保持通用；客户名仅作为标签透传

## 一、技术选型

| 项 | 选择 | 理由 |
| --- | --- | --- |
| 语言 | Python 3.9+ | `zoneinfo` 自 3.9 起进入标准库，是唯一能零依赖正确处理 IANA 规则的方案 |
| 形态 | 单文件 CLI | 用户已选定；复制即用，无安装、无包管理、无版本冲突 |
| 依赖 | 仅标准库 | `zoneinfo` / `datetime` / `json` / `argparse` / `urllib.request` / `platform` / `os` / `sys` / `re` / `hashlib` |
| 输出 | stdout JSON | 语言无关的通用契约，任何运行时用 subprocess 即可消费 |
| 校验 | `jq` + 内置 `--selftest` | 遵循工作区「优先通用 CLI，不写一次性脚本」铁律 |


不引入 `pytz`、`dateutil`、`holidays`、`requests`。`tzdata` 作为**可选**增强：存在则用，不存在则降级。

## 二、实现方案

### 2.1 时区解析四级链（核心权衡点）

Windows 上 CPython 的 `zoneinfo` 找不到系统 tzdata，会抛 `ZoneInfoNotFoundError`。用户要求零依赖，因此必须设计降级而不能直接依赖 `tzdata`。

```
TZ 环境变量（Git Bash / CI / 容器）
  ↓ 未命中
/etc/localtime 符号链接（WSL / MSYS / macOS / Linux）
  ↓ 未命中
Windows 注册表 TimeZoneKeyName → 内嵌 Windows→IANA 映射表
  ↓ 未命中
datetime.now().astimezone().utcoffset() → Etc/GMT±N 固定偏移
```

无论走到哪一级，**必须输出完整 JSON**，只是 `tz_resolution` 标为 `iana` 或 `fixed_offset`、`dst_capable` 标为 `true` 或 `false`、`warnings` 追加说明。绝不允许因环境缺 tzdata 而返回非零退出码。

### 2.2 时区不是常量（用户明确关注）

全程使用 `ZoneInfo` 做 `astimezone()` 换算，**任何地方不得出现 `+8`、`-5`、`13 小时` 这类硬编码偏移**。所有偏移从 `datetime.utcoffset()` 在具体时刻上求得，因此自动覆盖：

- 巴西 2019 废除夏令时、墨西哥 2022 废除
- 智利、巴拉圭、澳洲仍有 DST；澳洲 Lord Howe 为 30 分钟 DST
- 沙特 2022 起周末为周五周六
- 各国历史时区边界变更

输出中每条时区记录都带 `is_dst` 与 `utc_offset` 实际值，而不是名称暗示。

### 2.3 国别沟通窗口：profile 聚类而非逐国硬编码

用户明确要求评估长期维护成本。**不做 200 条逐国规则**，改为按「工作周制式 + 午休 + 夏季作息」聚类成不超过 8 个 profile，国家码只做 `CC → profile_id` 的轻量映射：

| profile | 周制 | 窗口（当地） | 典型国家 |
| --- | --- | --- | --- |
| `DEFAULT` | 一至五 | 09:00–12:00 / 14:00–18:00 | 兜底 |
| `NORTH_AMERICA` | 一至五 | 08:30–12:00 / 13:00–17:30 | US / CA |
| `EU_OFFICE` | 一至五 | 08:00–12:00 / 13:00–17:00 | DE / NL / 北欧 |
| `SOUTH_EU_SIESTA` | 一至五 | 09:00–13:30 / 16:00–19:30 | ES / IT / PT / GR |
| `LATAM_SIESTA` | 一至五 | 08:30–12:00 / 14:00–18:00 | CO / MX / PE / CL / AR |
| `EAST_ASIA` | 一至五 | 09:00–12:00 / 13:30–18:00 | CN / JP / KR / TW |
| `GULF_FRI_SAT` | 日至四 | 09:00–12:00 / 13:00–17:00 | SA / AE / EG / IL |
| `SEA_OFFICE` | 一至五 | 09:00–12:00 / 13:00–17:30 | VN / TH / ID / MY |


每个 profile 携带 `source` 与 `last_reviewed`；超过 365 天标 `stale: true`，防止配置静默腐烂。支持 `--profiles <json>` 与 `<cache-dir>/profiles.json` 外部覆盖，仓内只作种子。

CC 映射表控制在约 60 个高频贸易国；未收录国家回落到 `DEFAULT` 并在 `warnings` 提示，不报错。

### 2.4 节假日：四层降级，绝不阻断

诚实前提：不存在覆盖全球任意国家、免鉴权、长期稳定的公开假日 API。现实可用的免费源为 Nager.Date（`https://date.nager.at/api/v3/PublicHolidays/{YYYY}/{CC}`，无 key，约百国）。

| 层 | 策略 |
| --- | --- |
| L1 缓存 | `<cache-dir>/holidays_{CC}_{YYYY}.json`，当年 TTL 7 天、往年 TTL 永久 |
| L2 联网 | `--holidays auto`（默认）：仅当目标当地日期落在 `[今天-7天, 今天+45天]` 才请求；超时 3 秒；同一 CC 年度只请求一次 |
| L3 降级 | 网络失败 / 国家不支持 / 解析失败 → `status: "unknown"`、`confidence: "low"`、写 `warnings`，**退出码仍为 0** |
| L4 不臆断 | 字段 `is_substitute_day` 三态 `true/false/unknown`。补假日（如哥伦比亚 Ley Emiliani 顺延）若源未覆盖，一律 `unknown`，不猜 |


`--no-network` 可完全离线；缓存目录默认工作区内 `.cache/atsclock/`（数据留 D 盘铁律），可用 `--cache-dir` 覆盖。

### 2.5 输出稳定性与管道安全

- JSON 走 stdout，**所有日志、警告、进度走 stderr**，否则 harness 解析必炸
- 字段顺序由构造顺序固定，不做 `sort_keys`，保证 diff 友好
- 时间全部用 RFC3339 带偏移；同时给出 UTC 秒级 epoch 便于跨语言比对
- 不做交互式提问，不读 stdin，不弹窗
- 幂等：同一 `--at`、同一参数、同一缓存状态下输出逐字节一致

### 2.6 性能

单次运行无网络路径应在 60ms 内完成（纯内存计算，无文件遍历）；联网路径受 3 秒超时约束，且同一 CC 年度去重只发一次请求，不做 N+1。缓存命中时与无网络路径同速。

## 三、架构设计

```mermaid
flowchart TB
    A[CLI 参数解析] --> B[时钟源: 系统时钟 或 --at]
    A --> C[时区解析器]
    C --> C1[TZ 环境变量]
    C --> C2[/etc/localtime 链接]
    C --> C3[Windows 注册表 + 映射表]
    C --> C4[降级: 固定偏移]
    B --> D[换算引擎]
    C --> D
    D --> E[时区记录构造器]
    E --> E1[偏移/DST/星期/跨日]
    E --> E2[问候语映射]
    A --> F[国别 profile 表]
    F --> G[沟通窗口引擎]
    E --> G
    G --> G1[当前是否可联系]
    G --> G2[下一可联系时刻双向换算]
    A --> H[节假日查询器]
    H --> H1[磁盘缓存]
    H --> H2[Nager.Date 联网]
    H --> H3[降级 unknown]
    G --> I[JSON 装配与输出]
    H --> I
    I --> J[stdout JSON]
    E --> K[人工可读摘要]
    G --> K
    K --> L[--human 时输出]
```

分层：`detect`（环境探测）→ `convert`（纯换算）→ `advise`（规则判定）→ `emit`（序列化）。各层无反向依赖，`convert` 为纯函数，可单测。

## 四、关键数据结构

### 4.1 顶层输出

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `schema` | string | 固定 `ats.clock/1.0`，供消费方做版本分支 |
| `generated_at` | string | 生成本次的本地时刻，RFC3339 带偏移 |
| `generated_at_utc` | string | 同上，UTC 形态 |
| `epoch_seconds` | integer | UTC 秒级时间戳，跨语言比对用 |
| `environment` | object | 环境与时区解析元信息，见 4.2 |
| `zones` | array | 时区记录数组，见 4.3 |
| `advice` | object | 全局沟通建议，见 4.4 |
| `warnings` | array of string | 顶层警告汇总，机器可读原因码 + 人读说明 |


### 4.2 environment

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `os` / `os_release` | string | 操作系统与版本 |
| `python` | string | 运行时版本，用于判断 zoneinfo 可用性 |
| `time_source` | string | `system_clock` 或 `argument` |
| `tz_source` | string | `env_tz` / `localtime_link` / `windows_registry` / `fixed_offset` |
| `tz_resolution` | string | `iana` 或 `fixed_offset` |
| `tz_database` | string | `system` / `tzdata_package` / `none` |
| `dst_capable` | boolean | 能否按日期感知夏令时；`false` 时下游不应信任跨季节换算 |
| `degraded` | boolean | 是否走了降级路径 |


### 4.3 zones 数组元素

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `role` | string | `local` / `owner` / `target` |
| `label` | string | 调用方传入的标签，原样透传，未传则为时区名 |
| `query` | string | 原始查询串（IANA 名或国家码） |
| `resolved_zone` | string | 最终解析出的 IANA 名；固定偏移时为 `Etc/GMT±N` |
| `country_code` | string / null | 由 `--country` 带入或从 IANA 名反推，无法确定则 null |
| `utc_offset` | string | 形如 `-05:00`，该时刻的实际偏移 |
| `utc_offset_minutes` | integer | 偏移分钟数，便于直接相减 |
| `is_dst` | boolean | 该时刻是否处于夏令时 |
| `abbreviation` | string | 该时刻的时区缩写，如 `COT`、`CST` |
| `local_datetime` | string | 当地时刻，`YYYY-MM-DDTHH:MM:SS` |
| `local_date` | string | 当地日期 |
| `local_time` | string | 当地时间 |
| `weekday` | integer | ISO 星期，1 = 周一 … 7 = 周日 |
| `weekday_name` | string | 英文星期名 |
| `delta_hours` | number | 相对本地的时差，带小数，`8.0` 表示快 8 小时 |
| `delta_human` | string | 人读时差，如 `-13h`、`+5h30m` |
| `ahead_of_local` | boolean | 是否领先本地 |
| `date_shift_days` | integer | 相对本地日期的日差，`-1` 表示前一天 |
| `greeting` | object | 见 4.3.1 |
| `window` | object | 见 4.3.2 |
| `holiday` | object | 见 4.3.3 |


**4.3.1 greeting**

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `period` | string | `dawn` / `morning` / `noon` / `afternoon` / `evening` / `night` |
| `es` / `en` / `zh` | string | 三语问候语，按当地时段映射 |
| `confidence` | string | `high` / `medium` / `low`，时区为固定偏移时降为 `low` |


**4.3.2 window**

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `profile_id` | string | 命中的 profile 名 |
| `profile_source` | string | `builtin` / `external_file` |
| `profile_stale` | boolean | profile 超过 365 天未复核 |
| `is_workday` | boolean | 当地当日是否工作日 |
| `is_within_work_hours` | boolean | 是否落在工作时段 |
| `is_within_contact_window` | boolean | 是否落在推荐联系窗口 |
| `windows_local` | array | 当日窗口列表，每项 `{start, end}` |
| `next_open_local` | string / null | 下一条可联系的当地时刻 |
| `next_open_in_minutes` | integer / null | 距下一条可联系还有多少分钟 |
| `next_open_in_owner_time` | string / null | 上述时刻换算成我方时区，用于直接定闹钟 |
| `advice` | string | `send_now` / `wait` / `avoid_holiday` |
| `reason` | string | 一句人读判定依据 |


**4.3.3 holiday**

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `date` | string | 被查询的当地日期 |
| `is_public_holiday` | boolean / null | 是否法定公共假日；未知为 null |
| `holiday_name` | string / null | 假日名称 |
| `is_substitute_day` | string | `true` / `false` / `unknown`，补假日判定 |
| `status` | string | `ok` / `unknown` / `not_checked` / `unsupported_country` / `offline` |
| `source` | string | `nager.date` / `cache` / `none` |
| `fetched_at` | string / null | 数据抓取时刻 |
| `confidence` | string | `high` / `medium` / `low` |


### 4.4 advice

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `best_target` | string / null | 当前最适合联系的目标时区 |
| `send_at_owner_local` | string / null | 建议我方在何时发送 |
| `send_at_target_local` | string / null | 对应对方当地时刻 |
| `reason` | string | 规则依据 |
| `confidence` | string | `high` / `medium` / `low` |
| `caveats` | array of string | 不确定性说明，如节假日数据未覆盖 |


## 五、CLI 契约

```
python tools/ats_clock.py                                 # 零配置：本地 + 我的时区 + 波哥大
python tools/ats_clock.py --at 2026-10-29T07:10           # 指定基准时刻
python tools/ats_clock.py --zone "Fabián=America/Bogota"  # 带标签的目标时区
python tools/ats_clock.py --country CO,JP                 # 按国家码
python tools/ats_clock.py --owner-zone Asia/Shanghai      # 我方时区
python tools/ats_clock.py --holidays auto|on|off          # 节假日策略
python tools/ats_clock.py --no-network                    # 完全离线
python tools/ats_clock.py --profiles custom.json          # 外部 profile 覆盖
python tools/ats_clock.py --pretty                        # 缩进 JSON
python tools/ats_clock.py --human                         # 人读摘要，非 JSON
python tools/ats_clock.py --selftest                      # 内置验收用例
```

退出码：`0` 正常（含降级）、`2` 参数错误、`3` 内部异常。降级永不返回非零。

## 六、跨语言集成契约

| 运行时 | 调用方式 |
| --- | --- |
| Node / Deno / Bun | `child_process.execFileSync('python', [absPath, '--zone', 'America/Bogota'], {encoding:'utf8'})` 后 `JSON.parse` |
| PowerShell | `python tools\ats_clock.py | ConvertFrom-Json` |
| Go / Java / Rust / C# | 起进程读 stdout，按 JSON 解析；不解析 stderr |
| Shell / Make | `python tools/ats_clock.py --pretty > out.json` |
| IDE / Harness / Agent | 以 CLI 工具注册，声明「输出 JSON、无交互、幂等」 |


硬约定：只用绝对路径调用；超时设 10 秒（含联网）或 3 秒（`--no-network`）；失败先读 stderr 再判退出码；不得依赖 stdout 顺序以外的任何隐含状态。

## 七、目录结构

```
tools/
├── ats_clock.py   [NEW] 单文件主程序。分区：常量与 schema 版本 → 内嵌数据（Windows→IANA 映射表、CC→IANA 主时区表、CC→profile 映射、8 个 profile 定义）→ detect 层（TZ 环境变量、localtime 链接、Windows 注册表、固定偏移降级）→ convert 层（纯函数换算、时区记录构造、问候语映射、跨日判定）→ advise 层（窗口判定、下一可联系时刻、节假日查询与四层降级）→ emit 层（JSON 装配、人读摘要）→ CLI 与 --selftest。必须 `# -*- coding: utf-8 -*-`、`from __future__ import annotations`、模块 docstring 写用法与退出码，对齐 tools/gate_co01_order2.py 的既有体例。
└── ats_clock.md   [NEW] 规格文档。四节对应用户四项要求：输入方式（时钟源与时区探测优先级、每级失败后果）；输出字段定义（4.1–4.4 四张表逐字段给名称/类型/含义）；支持平台与运行环境（Python 3.9+、Windows 10/11、Linux、macOS、容器、CI；有/无 tzdata 两种状态；有/无网络两种状态）；跨语言集成契约（六种运行时调用样例、超时与错误处理、幂等与确定性说明）。附验收用例与已知局限（节假日源覆盖范围、补假日无法自动判定、固定偏移模式下无 DST 能力）。

.cache/atsclock/   [RUNTIME] 运行期自动创建，存 holidays_{CC}_{YYYY}.json 与可选 profiles.json。不预置、不入库、不写 C 盘。
```

## 八、实施注意

- **编码**：文件首行 `# -*- coding: utf-8 -*-`；所有字符串常量用中文时不加 `u` 前缀（Py3 默认 UTF-8）；Windows 控制台输出前对 `sys.stdout` 做 `reconfigure(encoding='utf-8')` 兜底。
- **中文路径坑**：自测与验收调用避开 `python -c` 内联中文路径，改用 `runpy.run_path` 或直接以参数传路径。
- **删除**：清理缓存只用 `os.remove` + `os.rmdir`，禁用 `shutil.rmtree`。
- **不写 C 盘**：缓存目录默认相对工作区根解析，`ROOT` 用 `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` 求得，与既有 tools 脚本一致。
- **不联网默认值**：`--holidays auto` 在 `--no-network` 下自动转 `off`，不得报错。
- **数据表只增不改语义**：Windows→IANA 与 CC→IANA 表标注来源与生成说明，改动须留注释日期，避免后人误以为是手写业务规则。

## Agent Extensions

### Skill

- **web-verify**
- Purpose: 核实 Nager.Date 是否覆盖目标国（尤其哥伦比亚）且其 2026 年数据是否包含 Ley Emiliani 顺延的补假日（2026-11-01 诸圣节实放 2026-11-02），据此决定 `is_substitute_day` 字段的可判定边界
- Expected outcome: 得到带来源的明确结论，写入 `tools/ats_clock.md` 的「已知局限」节；若源不含补假日，字段固定为 `unknown` 并在文档中声明

- **engineering-ops**
- Purpose: 规避 Windows 下中文路径编码、控制台编码、脚本写入落 0 字节、`shutil.rmtree` 失效等已知工程坑
- Expected outcome: `tools/ats_clock.py` 在 PowerShell 下可直接运行，自测调用不出现 mojibake，缓存清理不报错

- **file-first-deliverable-guard**
- Purpose: 强制 `tools/ats_clock.py` 与 `tools/ats_clock.md` 物理落盘，而不是只在对话里贴代码
- Expected outcome: 两个文件实际存在于 `tools/` 目录，回复中给出绝对路径与 `--selftest` 的实际通过结果