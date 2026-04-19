---
title: LEAN 课程评分标准（吴恩达 DeepLearning.AI 风格对齐）
type: rubric
updated: 2026-04-19
---

# LEAN 课程评分 Rubric（适用于 Lesson .md 与 Lab .ipynb）

> **目标**：把"吴恩达风格"这个抽象要求，量化成 8 个可打分维度。总分 40；Lesson 与 Lab 的维度权重略有不同。

## 8 个维度

| # | 维度 | 判定问题 | Lesson 权重 | Lab 权重 |
|---|---|---|---|---|
| 1 | Learning Objectives（学习目标） | 开头是否有 3-5 条可勾选学习目标？结尾是否回扣？ | 1.0 | 0.8 |
| 2 | Intuition First（先直觉后代码） | 是否先讲「为什么」再讲「怎么做」？有无事件驱动 vs 批处理的心智模型？ | 1.2 | 1.0 |
| 3 | Analogies & Examples（类比与例子） | 是否至少 1 个生活化类比 + 1 个具体例子？（如"Slice 就像股票市场的广播"） | 1.0 | 1.0 |
| 4 | Progression（难度阶梯） | 是否从 Hello Algorithm 逐步到 Framework / 组合 / 实盘？每章只引入 1-2 个新概念？ | 1.0 | 1.2 |
| 5 | Visuals（图表/架构图/公式） | 是否有 ASCII 图、Mermaid 图、事件时序图？核心公式有文字解释？ | 0.8 | 0.8 |
| 6 | Actionable（可执行性） | Lesson 有「动手实验」入口；Lab 每个 code cell 前有 why，后有 Expected Output + Checkpoint | 1.0 | 1.2 |
| 7 | Accessibility（新手友好） | LEAN 专属术语（QCAlgorithm / Slice / Resolution）首现都有中文+英文 gloss | 1.0 | 1.0 |
| 8 | Coherence（连贯性） | 与前后 Lesson/Lab 互相链接；与 README 导航一致；术语前后一致 | 1.0 | 1.0 |

每维度 1-5 分，加权求和后 ×(40/权重和)，规范化到 40 分制。

## 档位定义（1-5）

- **5（卓越）**：维度完全满足，并主动引导下一步探索
- **4（达标）**：维度满足，个别地方可更好
- **3（勉强）**：关键要素缺失或示例薄弱
- **2（不合格）**：只有代码/骨架、缺解释
- **1（缺失）**：几乎没体现

## Anti-patterns（自动扣分项）

| Anti-pattern | 描述 | 扣分 |
|---|---|---|
| Code-only Lab | Lab 里 code cell 前后无 markdown，直接甩代码 | −3 |
| Jargon dump | 连续 5+ LEAN 术语不解释 | −2 |
| Missing Expected Output | code cell 没告诉学员应看到什么 | −2 |
| Broken link | wikilink 指向不存在的 note | −1 |
| No Prerequisites | Lesson 没说明前置知识 | −1 |
| 英文原文堆砌 | 直接贴官方文档英文段落不解释 | −2 |

## 合格阈值

- **Lesson**：≥32/40（即 4 分档平均），且第 2、3、7 维度不得低于 3
- **Lab**：≥32/40，且 markdown 字符数 / code 字符数 ≥1.0，每 code cell 有前置 why 与 Expected Output

## 评分输出格式（EVAL_REPORT.md 用）

```markdown
### L03 - QCAlgorithm 基础

| 维度 | 得分 | 证据/问题 |
|---|---|---|
| LO | 4 | 开头 4 条目标明确，但结尾未回扣 |
| Intuition | 3 | 直接讲 API，Slice 的"事件流"隐喻未建立 |
| ... |
| **总分** | **29/40** | 需补 Slice 时序图 + 结尾勾选框 |

**Top-3 改造项**：
1. 加一张 Slice 事件时序 Mermaid 图
2. Initialize vs OnData 用"餐厅开业 vs 顾客点单"类比
3. 结尾加勾选框 Recap
```
