# AI 写作痕迹清单（29 类）

> 本清单蒸馏自 Wikipedia "Signs of AI writing"（WikiProject AI Cleanup），对应 skill `humanize/humanizer-en.md`。审校本地化时，先把译文里的 AI 痕迹清掉——这是"不像 AI 翻的、像美国编剧写的"第一关。

## 内容模式（CONTENT PATTERNS）

| # | 模式 | 触发词/表现 | 改写方向 |
|---|---|---|---|
| 1 | 夸大重要性 | stands/serves as, testament, vital/significant/crucial/pivotal/key role, underscores, setting the stage for | 删掉拔高语句，让事实自己说话 |
| 2 | 夸大知名度 | independent coverage, leading expert, active social media presence | 给出具体来源而非罗列媒体 |
| 3 | 肤浅 -ing 分析 | highlighting/underscoring/ensuring/reflecting/contributing to/showcasing | 拆成独立短句 |
| 4 | 广告式语言 | boasts, vibrant, rich, profound, nestled, in the heart of, breathtaking, stunning, must-visit | 中性陈述 |
| 5 | 模糊归属 | Industry reports, Observers have cited, Experts argue, several sources | 给出具体来源 |
| 6 | 模板化"挑战与展望"段 | Despite its... faces several challenges, Future Outlook | 删掉公式化段落 |

## 语言与语法模式（LANGUAGE & GRAMMAR）

| # | 模式 | 触发词/表现 | 改写方向 |
|---|---|---|---|
| 7 | AI 高频词 | Actually, additionally, align with, crucial, delve, enhance, fostering, garner, highlight, interplay, intricate, key, landscape, pivotal, showcase, tapestry, testament, underscore, valuable, vibrant | 换普通词 |
| 8 | 回避 is/are | serves as/stands as/marks/represents, boasts/features/offers | 用 is/are/has |
| 9 | 否定排比/尾随否定 | Not only...but, It's not just...it's, "no guessing" | 写成实义从句 |
| 10 | 三段式强迫 | X, Y, and Z 堆叠 | 二段或一段 |
| 11 | 同义词循环 | 同一指代换多种说法 | 接受重复 |
| 12 | 假范围 | from X to Y（X/Y 非同一量纲） | 直陈事实 |
| 13 | 被动/无主句 | No configuration needed, results are preserved automatically | 补主语、主动态 |

## 风格模式（STYLE）

| # | 模式 | 触发词/表现 | 改写方向 |
|---|---|---|---|
| 14 | em-dash 滥用 | —— 密集出现 | 逗号/句号/括号 |
| 15 | 机械加粗 | 大量 **加粗** 短语 | 去加粗 |
| 16 | 行内标题竖排列表 | **标题:** 说明 | 改成连贯句子 |
| 17 | 标题全大写 | Strategic Negotiations And Global Partnerships | 只首字母大写 |
| 18 | emoji | 🚀💡✅ 装饰标题 | 删 emoji |
| 19 | 卷曲引号 | “...” | 直引号 "..." |

## 沟通模式（COMMUNICATION）

| # | 模式 | 触发词/表现 | 改写方向 |
|---|---|---|---|
| 20 | 协作沟通残留 | I hope this helps, Certainly!, You're absolutely right!, let me know | 删掉 |
| 21 | 知识截止声明 | as of [date], Up to my last update, While details are limited | 删掉 |
| 22 | 谄媚语气 | Great question!, That's an excellent point | 直接陈述 |

## 填充与含糊（FILLER & HEDGING）

| # | 模式 | 触发词/表现 | 改写方向 |
|---|---|---|---|
| 23 | 填充短语 | In order to, Due to the fact that, At this point in time | 删冗余 |
| 24 | 过度含糊 | could potentially possibly be argued | 直接陈述 |
| 25 | 通用积极结论 | The future looks bright, Exciting times lie ahead | 给出具体计划 |
| 26 | 连字符堆砌 | third-party, cross-functional, data-driven, well-known | 去连字符 |
| 27 | 说教式权威 | The real question is, at its core, what really matters | 直接说 |
| 28 | 预告式开头 | Let's dive in, let's explore, here's what you need to know | 直接说 |
| 29 | 碎片标题 | 标题后一句重复标题的废话 | 删废话 |

---

## 剧本对白专项：威胁最大的 8 类

> 翻译短剧对白时，上述 29 类中这 8 类最常踩、最伤本地化质量。审校时优先扫这 8 类。

| 优先级 | AI 痕迹 | 剧本典型错误 | 正确方向 |
|---|---|---|---|
| P0 | AI 高频词 | "This decision is crucial" | "This matters" |
| P0 | 同义词循环 | 同一集"看着我"5 种译法 | 接受重复 |
| P0 | em-dash 滥用 | "She ran--and never looked back" | 改句号/逗号 |
| P1 | 三段式强迫 | "hurt, betrayed, and broken" | 一段更狠 |
| P1 | 夸大重要性 | "This underscores the importance of trust" | 删掉 |
| P1 | 卷曲引号 | "He said "trust me"" | 直引号 |
| P2 | 回避 is/are | "The office boasts a view" | "The office has a view" |
| P2 | 谄媚语气 | "Great question!" | 直接陈述 |

---

## 去 AI 味自检 Prompt（可复制给审校模型）

```
下面这段英文台词，什么让它"明显是 AI 生成的"？（简短列出剩余痕迹）
然后：把它改得不那么像 AI 生成的。
```
