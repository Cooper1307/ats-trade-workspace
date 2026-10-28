# 中国货币网汇率接口速查（逆向验证于 2026-10-10）

## 1. 最新中间价（静态文件，无鉴权）

- 方法：`GET`
- URL：`https://www.chinamoney.com.cn/r/cms/www/chinamoney/data/fx/ccpr.json`
- 来源页面：中间价频道 `https://www.chinamoney.com.cn/chinese/bkccpr/`（其 JS `ccpr-cn.html` 中 `DURL + 'fx/ccpr.json'`，`DURL=/r/cms/www/chinamoney/data/`）
- 响应：
  ```
  {"data":{"lastDate":"2026-10-09 9:15","lastDateEn":"09/10/2026 9:15"},
   "records":[{"vrtCode":"1","price":"6.7330","bp":"37.00","vrtName":"美元/人民币",
               "vrtEName":"USD/CNY","foreignCName":"USD","bpDouble":-37.0, ...}, ...]}
  ```
- `records` 共 25 条。关键字段：`vrtEName`（如 `USD/CNY`/`100JPY/CNY`/`CNY/MOP`）、`foreignCName`（3 位代码）、`price`。

### 解析规则（→ quotes[CODE] = 1 外币兑 CNY）
| vrtEName 形态 | 含义 | 公式 |
|---|---|---|
| 结尾 `/CNY`（如 `USD/CNY`） | 1 单位 X = price CNY | `quotes[X] = price` |
| 开头 `100` 且 `/CNY`（如 `100JPY/CNY`） | 100 单位 X = price CNY | `quotes[JPY] = price/100` |
| 开头 `CNY/`（如 `CNY/MOP`） | 1 CNY = price X | `quotes[MOP] = 1/price` |

## 2. 历史中间价（POST，需会话 cookie，无 key）

- 方法：`POST`
- URL：`https://www.chinamoney.com.cn/ags/ms/cm-u-bk-ccpr/CcprHisNew`
  - `BK_URL=/ags/ms/`，来自 `ccpr-his-cn.html` 的 `queryCcpr()`。
- 前置：先 `GET /chinese/bkccpr/` 拿 cookie（否则 403）。
- 请求头：`Referer: https://www.chinamoney.com.cn/chinese/bkccpr/`、`X-Requested-With: XMLHttpRequest`；**勿带 `Content-Type`**（带则 403）。
- 查询串：`startDate=YYYY-MM-DD&endDate=YYYY-MM-DD&currency=&pageNum=1&pageSize=50`
  - `pageSize` 上限 50（100 即 403），大区间分页。
  - `currency` 留空=全部；填单币种（如 `USD`）实测返回 500，故始终留空再本地筛选。
- 响应：
  ```
  {"data":{"head":["USD/CNY","EUR/CNY","100JPY/CNY",...],"total":N,"pageTotal":M},
   "records":[{"date":"2026-10-09","values":["6.7330","7.5323","4.2571",...]}]}
  ```
  `values` 顺序与 `data.head` 一一对应；解析规则同表（按 head 名称去 `100` 前缀得 code）。

## 3. 防爬（仅作避坑，本 skill 用不到）

- 官网另有一条接口 `/dqs/rest/cm-u-rbt/apply`，带固定防爬参数 `key`（值 = 反转串 `"==AO3QVZSV0VzkWNYdjSwhjW"` → `WjhwSjdYNWkzV0VSZVQ3OA==`），FORM 格式、需 cookie。该接口返回空 `records`，**非中间价正路**，勿用。

## 4. 已验证的 25 个货币对（2026-10-09 样本）

USD 6.7330 · EUR 7.5323 · JPY 0.042571(÷100) · HKD 0.85798 · GBP 8.8872 · AUD 4.6746 · NZD 3.7634 · SGD 5.246 · CHF 8.0821 · CAD 4.7204 · MOP 0.83257(倒数) · MYR 1.643764 · RUB 0.078819 · ZAR 0.405186 · KRW 0.004996 · AED 1.828321 · SAR 1.788877 · HUF 0.020634 · PLN 1.722653 · DKK 1.007658 · SEK 0.673491 · NOK 0.701951 · TRY 0.13627 · MXN 0.369795 · THB 0.199406
