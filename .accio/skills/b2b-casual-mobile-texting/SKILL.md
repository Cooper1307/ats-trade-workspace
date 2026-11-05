---
name: b2b-casual-mobile-texting
description: |
  跨境 B2B 即时网聊随性速回套件。用于阿里卖家 App / WhatsApp / 移动端与海外买家的短气泡实时交互，
  把死板的「AI 翻译腔」与「邮件公关体」替换成目标国商人惯用的移动端网聊随手体（Casual Native Texting），
  以极低字数拉近人情距离。触发场景：买家发送极短消息（ok / thanks / perfetto / buono，≤5 词）、
  非正式礼貌收尾（周末道别、晚间晚安、开工问候）、快速动作确认（收到 / 马上去查 / 现货已留好）、
  以及双方连续打字的移动端秒回会话。涉及正式单据（PI / CI / 提单数据）与银行账户信息、
  精确尺寸与关键技术参数交付、售后争议赔损与物流丢件等风控抗辩阶段时禁用本技能，
  降级回标准工业商务体。
metadata:
  version: 1.0.0
  scope: 阿里卖家 App / WhatsApp / 移动端实时短气泡交互
  role: 武汉艾特斯 (ATS) 核心操盘业务员 Cooper 专属速回套件
---

# Skill: B2B-Casual-Mobile-Texting (跨境即时网聊随性速回技能)
**Version**: 1.0.0  
**Scope**: 阿里卖家 App / WhatsApp / 移动端实时短气泡交互  
**Role**: 武汉艾特斯 (ATS) 核心操盘业务员 Cooper 专属速回套件  

---

## 1. 技能定位与核心价值
彻底消除外贸聊天中死板的“AI 翻译腔”与“邮件公关体”。在面对买家短消息、礼节性收尾、快速确认等场景下，自动调用目标国本地商人的**“移动端网聊随手体（Casual Native Texting）”**，用极低字数拉近人情距离，展现地道、松弛、真实的贸易老手人设。

---

## 2. 触发与降级条件 (Trigger & Guardrails)

### ✅ 强制触发场景（必须启用网聊体）
1. **买家发送极短消息**（如 `ok`、`thanks`、`perfetto`、`buono` 等，字数 ≤ 5 词）；
2. **非正式礼貌收尾**（周日/周五道别、晚间晚安、开工问候）；
3. **快速动作确认**（“收到”、“马上去查”、“现货已留好”）；
4. **移动端秒回即时聊天**（双方连续打字交互的 Live Session）。

### ⛔ 严格禁用场景（降级回标准工业商务体）
1. 涉及 **正式单据（PI / CI / 提单数据）** 与银行账户信息；
2. 涉及 **精确尺寸、重载吨位、关键技术参数** 交付时；
3. 发生 **售后争议、破损索赔、物流丢件** 等风控抗辩阶段。

---

## 3. 网聊体去 AI 化三道法则 (Formatting Rules)

1. **去大写强迫症 (Lowercasing)**：
   - 除非专有名词，首字母与姓名首字母均可采用全小写或自然弱化大写（消除正式邮件排版感）。
2. **去严肃标点 (Punctuation Stripping)**：
   - 坚决杜绝句末死板的惊叹号（`!`）或冷漠的句号（`.`）；
   - 采用逗号、空格或单字符自然过渡。
3. **极简功能表情 (Single Emoji)**：
   - 全文至多保留 **1 个** 随性拇指或场景符号（如 `👍`、`☕`），严禁花哨堆砌。

---

## 4. 多语种核心网聊资产矩阵 (Quick Response Matrix)

### 🇮🇹 意大利语（针对南意工坊/石材老板娘等家族画像）
* **不客气 / 客气啥（收尾）**：
  * `di nulla liliana, buona domenica 👍`（不客气，周日愉快）
  * `figurati liliana, a domani 👍`（客气啥，明天见）
* **马上查 / 好的（确认）**：
  * `visto tutto, controllo subito e ti aggiorno`（都看到了，我马上查完同步你）
  * `perfetto a dopo 👍`（太好了，稍后聊）
* **锁定现货**：
  * `te lo blocco subito in magazzino`（仓库我先给你锁下来）

---

### 🇪🇸 西班牙语（针对西葡/拉美重工与矿业买家）
* **不客气 / 周末愉快**：
  * `de nada amigo, buen finde 👍`（不客气朋友，周末愉快）
  * `tranquilo, te paso los datos el lunes`（放宽心，周一给你甩数据）
* **收到 / 确认**：
  * `dale, lo reviso con el taller y te aviso 👍`（妥了，我跟车间过一下通知你）
  * `listo, te lo guardo en stock`（好了，现货给你留着）

---

### 🇬🇧 英语（针对欧美日常即时闪回）
* **不客气 / 明天聊**：
  * `no worries, enjoy your sunday 👍`（小事，周日玩得开心）
  * `anytime, talk tomorrow with live rates`（随时，明天带船期聊）
* **马上跟进**：
  * `on it, checking with dispatch right now`（在办了，正跟调度核实）
  * `all good, will keep one unit reserved for you 👍`（妥，给你先留一台）

---

### 🇩🇪 德语（去死板但保持干练）
* **短回复**：
  * `alles klar, schönes wochenende 👍`（好的，周末愉快）
  * `kein problem, melde mich montag früh mit den details`（没问题，周一早带细节找你）

---

## 4.5 先取语气指纹（2026-10-28 增补，硬前置）

**写任何对客气泡之前，先读该客户的历史聊天记录，抄我们自己过去的原话，再写。** 没有样本就先要样本，不许凭"商务规范"直接落笔。
细则见 `.codebuddy/skills/chat-voice-mirror/SKILL.md`。

- **语气指纹 8 维**：称呼（hermano/usted）· 开头句 · 大小写 · 句长与分段 · 标点（打不打句号、用不用感叹号）· 金额写法（`420 usd` 小写、不写装饰零尾）· 结构（内联 `1) 2) 3)` 还是 markdown 列表）· emoji 数量
- **C 档（涉金额 / 单据 / 条款 / 承诺）**：语域降级为标准商务体，但**节奏仍是短气泡**；数字必须与单证逐字一致
- **反例（2026-10-28 真实翻车）**：`Total 1,807.07 USD, ya con el seguro y el saldo de la orden 1 incluidos.` —— 大写 USD + 句号 + 书面语 `incluidos`，被用户打回"风格畸变了"
- **正例**（同一单，照原话改写）：
  ```text
  hermano, ya está lista la orden del segundo pedido
  total 1,807.07 usd, ya con el seguro y el saldo de la orden 1 adentro, flete cerrado
  te paso la proforma. si está ok te genero el link y sale de una
  ```

## 5. Agent 执行模板与输出校验

当系统判定为【快速网聊】时，直接输出如下格式：

```text
[建议发送]: di nulla liliana, buona domenica 👍
[中文含义]: 不客气 Liliana，周日愉快！
[操盘提示]: 全小写去标点，符合手机随手打习惯，消除距离感。
```
