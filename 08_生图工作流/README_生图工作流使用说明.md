# 08_生图工作流：机械商品本地优先作图系统

> 与 `07_工作台/index.html` 完全隔离；本目录只存放机械商品作图代码、输入、缓存、运行清单和输出。

## 1. 当前流程

```text
产品原图 + 有来源的产品 JSON
        ↓
本地白底连通区域抠图（缓存 PNG）
        ↓
纯白主图 / 场景版式 / 来源受控尺寸图 / 可见部件批注图 / 来源受控参数表
        ↓
1000×1000 JPG + 每个 SKU 的运行清单
```

原则：AI 不负责写字和画参数。文字、表格、箭头、批注均由 Pillow 确定性渲染；没有来源的尺寸、认证、质保、交期、性能承诺不进入图片。

## 2. 目录

```text
08_生图工作流/
├── budget_config.json                       API 预算与熔断配置
├── README_生图工作流使用说明.md
├── sample_assets/
│   ├── sample_lift.jpg                      示例原图
│   └── MHL-500_verified.json                带字段来源的示例输入
├── cache/cutouts/                           抠图缓存，同一原图只处理一次
├── run_manifests/                           每个 SKU 的真实耗时、调用和文件回执
├── output_showcase/<SKU>/                   最终输出
└── machinery_asset_engine/
    ├── asset_pipeline.py                    白底连通抠图、紧裁、缩放、接地阴影
    ├── content_guard.py                     来源门禁、预算门禁、运行清单
    ├── config.py                            颜色、字体、安全边距
    ├── utils.py                             文字自适应、页眉页脚、标尺、引线卡片
    ├── engine.py                            五图调度器
    ├── render_scene_composite.py            场景/卖点版式
    ├── render_dimension.py                  尺寸图
    ├── render_callout.py                    部件批注图
    ├── render_spec_table.py                 参数表
    └── run_batch_pipeline.py                单品或 JSON 列表批处理入口
```

## 3. 截图中问题及已修复项

- 白色矩形块：原图是 JPG 白底，过去直接贴到灰色画布。现在先删除“与画布边缘连通”的近白色背景，再缓存透明 PNG；产品内部白色铭牌不会因全局阈值被直接删除。
- 主图违规风险：过去在主图添加 ATS 和 CE 角标。现在主图只保留真实产品、纯白背景和克制接地阴影。
- 虚构规格与承诺：过去模板内置多个型号、尺寸、认证、质保、出货和测试文案。现在字段必须同时具有值和 `sources` 来源；缺来源即阻断或不显示。
- 参数表拥挤：改为单型号优先；只有提供带来源的 `comparison_models` 时才启用多型号比较，并按列宽自动缩小字体。
- 批注误指与硬编码：部件标题、描述、归一化锚点均来自产品 JSON；每条批注必须带来源。
- 版式重复：主图、叙事场景、来源受控数据卡、技术批注和规格卡采用不同表达方式，仅批注图使用引线。
- 绝对路径：运行目录由脚本位置自动推导，避免迁移后仍写入 `07_工作台`。

## 4. 如何批量运行

单个 JSON：

```powershell
python "D:\MyData\projects\01-活跃项目\07_外贸业务\08_生图工作流\machinery_asset_engine\run_batch_pipeline.py" --input "D:\MyData\projects\01-活跃项目\07_外贸业务\08_生图工作流\sample_assets\MHL-500_verified.json"
```

批量：把多个产品对象放进同一个 JSON 数组，继续使用同一命令。每个对象至少提供：

```json
{
  "model": "SKU",
  "short_name": "English product name",
  "source_image": "source.jpg",
  "sources": {
    "model": "文件名:行号或截图位置",
    "short_name": "文件名:行号或截图位置"
  }
}
```

数值字段若要上图，必须同时写入 `sources`。部件批注使用 `callouts`，每项带 `title`、`description`、归一化 `anchor` 和 `source`。

## 5. AI 与人工边界

- 本地程序：抠图、裁切、尺寸统一、文字排版、批注、表格、缓存、批量导出、成本记录。
- 付费 AI：仅用于复杂背景替换、严重遮挡修复或源图质量确实无法通过本地方法处理的单张异常图。
- 人工：确认源数据、认证和承诺；首批模板抽检；发布前检查产品结构与铭牌是否被改变。
- 禁止：让 AI 直接绘制尺寸、型号、认证、价格、交期、质保或长段英文。

## 6. API Key 简化接入与预算

`budget_config.json` 默认：

```json
{
  "mode": "local_only",
  "monthly_budget_usd": 0.0,
  "max_paid_calls_per_sku": 0,
  "max_paid_cost_usd_per_sku": 0.0
}
```

只会填写 API key 也能使用：默认无需 key。以后确需付费能力时，把 key 放入系统环境变量，不写入项目文件；再把 `mode` 改成 `metered`，填写月预算和单 SKU 上限。所有付费调用必须先过 `content_guard.py` 预算门禁；达到任一上限即停止。

## 7. 缓存与按需调用

- 同一原图的透明抠图缓存到 `cache/cutouts/`，源图未变化时直接复用。
- 模板文本与布局不调用模型；商品只换 JSON 数据和产品透明图。
- 同一 SKU 局部修订只重渲染受影响的图片，不重做全套。
- 每次运行写入 `run_manifests/<SKU>_latest.json`，记录真实耗时、Token、付费调用次数、成本和输出路径。
- 先对一个产品家族抽检模板，再扩批；不要直接对所有类目套一套坐标。

## 8. 优先实施顺序

1. P0：来源门禁、纯白主图合规、白底连通抠图、绝对路径清理。
2. P1：按产品家族建立锚点模板，如剪叉升降台、堆高车、搬运车、货架。
3. P1：输入 JSON 批量生成与缓存复用，输出运行清单。
4. P2：仅对异常源图配置付费 API，启用预算熔断。
5. P2：积累人工修订记录，把常见修订转为模板参数，不让模型反复推理同一问题。
