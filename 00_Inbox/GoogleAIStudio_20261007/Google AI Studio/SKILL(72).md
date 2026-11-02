---
name: elements-of-style
description: 英文对白 LQA 审校规则库（Strunk《The Elements of Style》蒸馏）。审校英文译文的地道性/简洁性/语法正确性、查悬垂分词与易误用词时使用；与 humanize skill 互补（去 AI 痕迹），不重复。
---

# Elements of Style — 英文风格审校规则库

源自 William Strunk Jr.《The Elements of Style》（Gutenberg 公共域版）蒸馏，专用于中英短剧英文对白的后编辑（MTPE）/ AI 初译质检 / TM 金句打磨。

## 何时使用
- 审校某项目英文交付稿 / 修改稿时，逐项核对英文台词是否地道、简洁、语法正确
- 排查中式英语高频错（悬垂分词、弱被动、抽象堆砌）
- 给 AI 初译做 LQA 预筛

## 如何使用
按 references/ 四份卡逐项核对，发现问题时在英文行对应处标注触发标签（如 `[语态]` `[啰嗦]` `[抽象]` `[否定]` `[悬垂]` `[用词]` `[拼写]`）：

- `references/usage_rules.md` — II 章 7 条用法规则（标点/逗号/句首分词），含改写示例
- `references/principles.md` — III 章 9 条写作原则（主动/肯定/具体/删废话/平行结构），含改写示例
- `references/misused_words.md` — V 章易误用词全表（like/while/due to/less-fewer/literally…）
- `references/spelling.md` — VI 章 76 个高频错词扫描表 + 双写规则

## 核心红线（速记）
1. 默认主动语态，合理被动（施动者未知/欲隐/受事为焦点）保留
2. 肯定式陈述，含糊否定改肯定词
3. 具体具象，删抽象名词堆砌
4. 砍废话（the fact that / he is a man who / in a hasty manner）
5. 句首分词须指主语（悬垂分词=中式英语高频错）
6. 易误用词按 misused_words.md 校正

## 互补关系
- 与 `humanize` skill 互补：本 skill 管"语法/简洁/用词正确性"，humanize 管"AI 写作痕迹/语气自然度"，不重复覆盖
- 与 `localization-sop` skill 互补：本 skill 管"英文写得对不对"，localization-sop 管"够不够西化/本土"

## 工具化
`tools/check_style.py` 可批量扫描 [用词]/[啰嗦]/[拼写] 类问题并报告行号。
