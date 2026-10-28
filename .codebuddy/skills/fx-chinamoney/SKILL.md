---
name: fx-chinamoney
description: 从「中国货币网 chinamoney.com.cn」（人民银行授权外汇交易中心 CFETS 官方发布）抓取人民币汇率中间价，替换第三方公开汇率接口。触发场景：工作台/报价/规格书的汇率数据源要改成权威源、需要某日历史中间价、纯前端页面被 CORS 拦截需本地代理、或用户说「汇率走中国货币网」。
---

# Fx Chinamoney — 中国货币网汇率中间价抓取

## Overview

外贸报价/工作台的汇率应优先取自**中国货币网（CFETS 官方，人民银行授权发布）**，而非 open.er-api、frankfurter、jsDelivr 等第三方聚合接口（这些在极端行情/节假日常失真或停更）。

本 skill 提供两套已逆向验证、无需破解的接口：

1. **最新中间价**（静态文件，无需 cookie / 防爬 key）
2. **历史中间价**（按日期区间，仅需一次会话 cookie，无 key）

并提供一个**本地 CORS 代理**脚本，解决纯前端 `index.html` 直连官网被浏览器跨域拦截的问题。

> 口径一致：所有输出 `quotes[CODE] = 1 单位外币折合多少人民币(CNY)`，`USD` 为锚点。与工作台 `fx.js` 的 `effRate` 直接兼容。
> 人民币中间价 ≠ 银行现汇买入/卖出价；对外正式报价请以中行现汇价或公司核算口径为准。

## 何时使用

- 用户要求「汇率走中国货币网 / 用官方源」。
- 改写 `07_工作台/js/fx.js`，把第三方源换成权威源。
- 取某历史日期的中间价（如按成交日核算）。
- 纯前端页面 `fetch` 官网报 CORS 错误。

## Core Capabilities

### 1. 抓最新中间价（推荐，最稳定）

静态文件，无鉴权：
```
GET https://www.chinamoney.com.cn/r/cms/www/chinamoney/data/fx/ccpr.json
```
返回 `{data:{lastDate:"2026-10-09 9:15"}, records:[{vrtEName:"USD/CNY", foreignCName:"USD", price:"6.7330", bp:"37.00"}, ...]}`，共 25 个货币对。
- `X/CNY` 对：`price` = 1 单位 X 兑多少 CNY。
- `CNY/X` 对：`price` = 1 CNY 兑多少 X → 取倒数得「1 X 兑多少 CNY」。
- `100JPY/CNY`：price 为 100 日元兑 CNY，需 ÷100。

### 2. 抓历史中间价（按日期区间）

```
POST https://www.chinamoney.com.cn/ags/ms/cm-u-bk-ccpr/CcprHisNew
     ?startDate=YYYY-MM-DD&endDate=YYYY-MM-DD&currency=&pageNum=1&pageSize=50
```
- **先访问一次** `https://www.chinamoney.com.cn/chinese/bkccpr/` 拿会话 cookie（否则 403）。
- 请求头需带 `Referer: .../chinese/bkccpr/` 与 `X-Requested-With: XMLHttpRequest`，**不要**带 `Content-Type`。
- `pageSize` 最大 50，超过即 403；大区间需分页（脚本已处理）。
- 返回 `{data:{head:["USD/CNY",...], total:N}, records:[{date:"2026-10-09", values:["6.7330",...]}]}`，`values` 顺序与 `head` 一致。

### 3. 防爬说明（重要，避免踩坑）

- 官网部分接口（如 `/dqs/rest/cm-u-rbt/apply`）带固定反转串 `key` 防爬；**本 skill 用到的两个接口都不需要 key**，切勿画蛇添足。
- 高频请求会触发 403，脚本/代理已做必要退避与一次性 cookie 复用，调用方勿在循环里狂打。

## Scripts

### `scripts/fetch_ccpr.py` — 命令行抓取（后端/手动导入）

```bash
python fetch_ccpr.py                      # 最新一日，JSON 到 stdout
python fetch_ccpr.py --pretty            # 美化
python fetch_ccpr.py --date 2026-10-09   # 指定单日
python fetch_ccpr.py --start 2026-10-01 --end 2026-10-09   # 区间，按日分组
python fetch_ccpr.py --out fx.json       # 同时落盘
```
输出 `quotes` 已是 `{USD:6.733, EUR:7.5323, JPY:0.042571, ...}`，可直接喂给工作台 `S.rates.quotes`。

### `scripts/fx_proxy.py` — 本地 CORS 代理（纯前端工作台用）

纯前端 `index.html` 直连官网会被浏览器 CORS 拦截。起本地代理，前端改调本机：

```bash
python fx_proxy.py                 # 默认 http://127.0.0.1:8787
python fx_proxy.py --port 9000
```
端点（均带 `Access-Control-Allow-Origin: *`）：
- `GET /fx/latest` → `{source, type, dataDate, quotes{...}}`
- `GET /fx/history?start=YYYY-MM-DD&end=YYYY-MM-DD` → `{source, type, start, end, series:[{date, quotes}]}`

#### 接入工作台 `fx.js`（替换第三方源）

把 `fetchRates()` 里的 `sources` 数组换成单源直连代理（需先启动 `fx_proxy.py`）：
```js
const j = await fetchJSON('http://127.0.0.1:8787/fx/latest', 12000);
if(!j || !j.quotes || !j.quotes.CNY) throw new Error('空');
const quotes = {};
SEED.fxAll.forEach(c => { if(j.quotes[c] > 0) quotes[c] = j.quotes[c]; });
S.rates = {quotes, src:'中国货币网 chinamoney.com.cn', updated:nowStamp(),
           offline:false, dataDate:j.dataDate||'', failInfo:''};
```
离线兜底仍保留内置 `SEED.fxFallback`。代理起不来时回退第三方/内置值。

> 若不想常驻本地代理，也可在工作台「刷新」时由用户手动跑 `fetch_ccpr.py --out` 导出 JSON，再 `fetchJSON` 读本地文件（file:// 同域可读）。

## Resources

- `references/endpoint.md` — 接口字段与解析细节速查表。
- `scripts/fetch_ccpr.py` / `scripts/fx_proxy.py` — 抓取与代理实现（已验证）。

## Caveats

- 中间价每日 9:15 左右发布一次，非盘中实时价；周六/日显示上一交易日。
- 仅含中国货币网公布的 25 个货币对；未公布币种（如部分小众币）需用交叉或第三方补全。
- 对外正式报价（PI/CI/合同）请以银行现汇价或公司核定汇率，本源作权威参考/自动核算。
