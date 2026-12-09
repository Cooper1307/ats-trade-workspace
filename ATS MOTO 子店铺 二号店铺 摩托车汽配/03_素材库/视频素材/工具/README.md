# 视频商品片剪辑工具

把下载的原始视频剪成阿里国际站商品视频（1080×1920 竖屏、ATS MOTO logo 左上、英文关键词字幕）。

## 用法

```bash
cd "ATS MOTO 子店铺 二号店铺 摩托车汽配/03_素材库/视频素材/工具"

# 1) 生成素材（logo角标 + 各条字幕条）→ assets/
python make_assets.py

# 2) 按需跑单条成片脚本
python build_lock.py      # 点火锁
python build_pump.py      # 燃油泵
python build_tank.py      # 燃油箱
python build_fb_v2.py     # FB Reel 全片对照版
python build_short.py     # 短版批量（9 条 short_*.mp4）
```

## 文件说明

| 文件 | 作用 |
|---|---|
| `make_assets.py` | 生成 logo 角标与字幕条 PNG，落 `assets/`。字幕自动量宽，超 960px 直接抛错（不静默裁字）。 |
| `build_lock.py` | 点火锁片（源 WXxZVYyd-Ek.mp4 100-145s，裁竖带 405x720@x=440） |
| `build_pump.py` | 燃油泵片（源竖屏原生，仅加 logo+字幕） |
| `build_tank.py` | 燃油箱片（裁底部中文字幕带 + 模糊背景填充） |
| `build_fb_v2.py` | FB Reel 全片 80s + 9 条英文对照字幕（红线段空窗） |
| `build_short.py` | 短版批量生成，≤45s 极简关键词字幕。`cap_y` 参数用于避开原片自带教学字幕。 |

## 素材从哪来

`assets/` 里的 PNG 是脚本生成的中间产物，**不在 git 里**（项目规则：媒体文件不入库）。第一次跑 `make_assets.py` 即可重建。

## 两条硬规矩（别踩）

1. **成片不能当二次加工源**。要重做某条，必须回到 `_下载原始/` 的原始素材重跑，否则会出现双层字幕。踩过一次：拿已带字幕的 short_MIO.mp4 重做 MIO 原版，两层字幕叠上。
2. **横屏转竖屏必须逐段抽帧验构图**。固定机位好裁，手持跟拍会主体出框（MA8 那条就是这么废掉的）。

## 音频口径

成片一律把源音轨压到 -4dB～-8dB 当环境声，不做全程原声。原因：源片多为教学/推广口播，含寿命承诺、报价、竞品引导（FB 原片有"寿命 5000KM""Where to buy - links in description"），进商品页踩红线。**英文字幕是我们自己的中性表述，原片字幕按用户口径保留不动。**

## 字幕口径

- 不写死适配车型（库里适配清单全是 `[待核]`，写死=适配承诺）
- 一律加 "check your old part's code / part number before ordering"
- 不出现报价、质保、寿命承诺
