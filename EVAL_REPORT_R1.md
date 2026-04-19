---
title: LEAN 课程评估报告 Round 1
round: 1
evaluator: Agent B1
date: 2026-04-19
status: complete
---

# EVAL_REPORT_R1 — LEAN 课程 Round 1 评估

## 总览

| 类别 | 平均分 | 最低分 | 最高分 | 合格率 | 说明 |
|---|---|---|---|---|---|
| **Lessons (10)** | **32.5/40** | 28.8 | 37.0 | **60%** | 6/10 达标（≥32 且 Dim 2,3,7≥3） |
| **Labs (5)** | **22.9/40** | 18.6 | 29.8 | **0%** | 0/5 达标（全部硬性指标不达标） |
| **总体** | **29.5/40** | 18.6 | 37.0 | **30%** | 6/15 达标 |

### 关键发现

**⚠️ 严重缺陷**：
- **Labs 硬性指标全部失败**：Lab01-03 仅 1 个 code cell（需≥12），md<5000 字符；Lab04-05 cells 分别为 8、7（需≥12）
- **Lessons Dim 2/3/7 不稳定**：L08、L09 完全缺少类比（Analogies=1），导致直接不合格
- **Lab Actionable 维度崩坏**：Lab01-03 完全缺少 Expected Output；Lab04-05 缺少 "why" 前导说明

**✓ 亮点**：
- L01 卓越（37.0/40）：完整的故事、4 层类比、ASCII 图 + Mermaid
- L04、L10 达标（33.8、33.6/40）：渐进式设计、视觉化良好
- Lab04-05 维度分布合理（Progression 高、Coherence 有 Checkpoint），但硬性指标卡壳

---

## Lessons 详评（L01-L10）

### L01 — LEAN 概览与算法交易范式

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 开头 5 条学习目标，结尾 Quick Check + Checkpoint 完整回扣 |
| Intuition（1.2） | 5 | 开篇"两个交易员的一天"故事，餐厅 + 股市两层类比清晰 |
| Analogies（1.0） | 4 | "餐厅运营模式" + "股市数据流视角" + 4 层大脑类比，多但有重复 |
| Progression（1.0） | 5 | 从故事→心智模型→QuantConnect 四层→事件驱动三层楼→最小示例→Resolution 完整递进 |
| Visuals（0.8） | 5 | 三层楼 ASCII 图 + Mermaid Flowchart + 事件流时序图 + 多表格 |
| Actionable（1.0） | 5 | Hello SPY 可运行代码 + 预期输出 + 5 个 Checkpoint 勾选框 |
| Accessibility（1.0） | 3 | 术语表完整（15 项），但多用英文术语堆砌（QCAlgorithm、Slice、Resolution 前 1000 字未见中文解释） |
| Coherence（1.0） | 5 | 主题链接清晰（[[L02]]）、标签 5 个、"下一步" 明确指向 L02 安装 |
| **总分** | **37.0/40** | ✓ 合格。缺点：术语初登场缺中文 gloss，"金叉/死叉" 概念未在 SMA 示例中具现 |

**Top-3 改造项**：
1. **位置：第 289-305 行（术语速查表）** → 在前 100 行处补充 5-10 个关键术语的中英文并列定义块（如"Slice（数据切片）= 市场快照"），确保首次出现时即有 gloss
2. **位置：第 308-365 行（Hello SPY 代码）** → 在代码后补充一个"SMA(50) vs SMA(200)：金叉与死叉"的具体信号判断 Markdown 说明，目前代码只用价格涨跌
3. **位置：第 519-565 行（Checkpoint）** → 添加一个"我觉得我还没完全理解"的选项框，链接到常见误区（Misconception Section）以形成 feedback loop

---

### L02 — 安装 LEAN CLI 与数据准备

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 5 条目标明确（Install on 3 platforms / Get API Token / Understand Data Folder / Run Jupyter / Diagnose errors）；结尾有诊断清单 |
| Intuition（1.2） | 3 | 开篇"环境折腾记" 有故事（第 12-23 行），但无类比；直接进入技术细节 |
| Analogies（1.0） | 4 | "电商物流体系" 类比（QC Cloud vs 本地 Data Folder），但只有 1 个；缺乏后续强化 |
| Progression（1.0） | 4 | 清单检查→三端安装→配置 API→验证 Jupyter，但步骤细节混乱（bash 命令未集中成 code block）|
| Visuals（0.8） | 4 | 有 33 个 code block（bash + Python），但缺 ASCII 流程图；无 Mermaid |
| Actionable（1.0） | 5 | 逐步骤 bash 命令 + 预期输出（如"应该看到 3.8+"），验收标准清晰 |
| Accessibility（1.0） | 3 | Docker、pip、lean 等术语未在首次使用时定义；假设读者已有环境知识 |
| Coherence（1.0） | 5 | 与 L01 前置条件一致，链接 L03（QCAlgorithm），标签齐全 |
| **总分** | **32.8/40** | ✓ 合格。缺点：直觉性弱（过于 checklist），缺乏为什么要这些步骤的叙述 |

**Top-3 改造项**：
1. **位置：第 40-62 行（类比）** → 扩展"电商物流"为"三层仓库"：QC Cloud（亚马逊仓库）、本地 Data（自家地下室）、自定义提供商（市场小摊），并在后续 data folder 章节多次引用
2. **位置：第 85-258 行（三端安装）** → 每个安装段前加"为什么这一步重要"的 2-3 句说明（如"Docker 是 LEAN 回测的沙盒，隔离环境确保可复现"），而不是纯命令堆砌
3. **位置：新增第 350 行后** → 补充 Mermaid 流程图："Python 3.8+ → pip install quantconnect-cli → lean init → lean login → Docker running" + "失败重试分支"

---

### L03 — QCAlgorithm 基础

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 4 条目标+结尾 Checkpoint，链接前置（L01、L02）清晰 |
| Intuition（1.2） | 3 | "HelloWorld.py" 开篇故事（第 12-25 行），但未建立状态机心智模型；直接讲 API |
| Analogies（1.0） | 4 | "餐厅接待流程"类比（Initialize→OnData→OnEndOfAlgorithm），但深度不足 |
| Progression（1.0） | 4 | Initialize→OnData→Properties，21 个 code block 但跳跃（缺中间 Slice 结构讲解） |
| Visuals（0.8） | 4 | 有 3 张 ASCII 图（事件流、投资组合持仓），但缺 OnData 内部数据流 Mermaid |
| Actionable（1.0） | 5 | 代码 + 预期输出，Checkpoint 5 个勾选框 |
| Accessibility（1.0） | 3 | Slice、Portfolio、Order 等核心概念多数有定义，但 Resolution 嵌入在代码中，未额外说明 |
| Coherence（1.0） | 5 | 与 L02 L04 链接完整，术语前后一致 |
| **总分** | **32.8/40** | ✓ 合格。缺点：Slice 数据结构（字段、类型）讲解不足，导致后续 Lab 看不懂 |

**Top-3 改造项**：
1. **位置：第 150-200 行（核心概念）** → 补充"Slice 的解剖"：表格列出 Slice 的常见字段（Bars、Quote、Trade、Splits、Dividends）及其含义，并用 Lab01 代码示例展示如何访问
2. **位置：第 80-120 行（故事）** → 扩展"HelloWorld" 故事为完整的"Day in the Life"：8:00 市场开盘→Initialize 触发→9:30 第一根 Bar→OnData 触发→16:00 收盘→OnEndOfAlgorithm，配合时间戳
3. **位置：第 300 行后** → 新增"Slice vs Bar vs 历史数据"的对比表格，说明为何 OnData 里用 Slice、为何不能 History(...)

---

### L04 — Securities 与数据订阅

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 5 条目标+回扣完整 |
| Intuition（1.2） | 3 | 缺开篇故事；直接进 AddEquity 语法 |
| Analogies（1.0） | 5 | "报纸订阅" + "股票池" + "数据源" 多重类比，深度好 |
| Progression（1.0） | 5 | AddEquity(Equity) → AddOption(OptionChain) → Consolidator(多周期) → CustomData，难度递进清晰，28 个 code block 足量 |
| Visuals（0.8） | 4 | 有 Mermaid 数据源架构图，但缺 Security 对象的属性树形图 |
| Actionable（1.0） | 4 | 代码+输出说明完整，但 Consolidator 章节的"Expected"部分较模糊 |
| Accessibility（1.0） | 3 | Consolidator、CustomData 术语虽有定义但较密集（连续 3 个概念无气喘） |
| Coherence（1.0） | 5 | L03→L04→L05 链接清晰，术语继承良好 |
| **总分** | **33.8/40** | ✓ 合格。缺点：Consolidator 的内部工作机理（resolution 转换算法）讲解不足 |

**Top-3 改造项**：
1. **位置：Consolidator 章节** → 补充 Mermaid 时间轴图："Minute Bar 1,2,3,4 → Hour Consolidator → 触发 Hour Bar 1"，并在代码中标注每步何时触发
2. **位置：开头补充** → 添加"我应该订阅什么？决策树"Markdown：根据策略类型（日内/日线/多资产）推荐订阅策略
3. **位置：CustomData 章节** → 补充一个完整的"加载 CSV 自定义数据"的端到端示例，包括数据格式定义、加载器代码、验证步骤

---

### L05 — Indicators 与 RollingWindow

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 4 条目标+Checkpoint |
| Intuition（1.2） | 3 | 缺类比；直接讲 SMA、RSI 算法 |
| Analogies（1.0） | 4 | "滑动窗口"类比，但未在生活中举例（如"过去 20 天的平均气温"） |
| Progression（1.0） | 4 | SimpleMovingAverage → RSI → Custom Indicator，进度清晰，24 个 code block 足 |
| Visuals（0.8） | 4 | 有 2 个数据表格（Indicator 输出），缺 rolling window 的图形演示 |
| Actionable（1.0） | 5 | 代码+预期输出完整 |
| Accessibility（1.0） | 3 | Indicator、rolling window、window update 等术语定义分散 |
| Coherence（1.0） | 5 | 与前后课链接完整 |
| **总分** | **32.8/40** | ✓ 合格。缺点：缺直觉性，为什么要用 Indicator 而不是直接计算？ |

**Top-3 改造项**：
1. **位置：开篇** → 补充故事+类比："想象你在监控股价趋势，不能每次都重算 50 天平均（太慢），所以你用一个'滑动记事本'记录最近 50 个价格，新价格来时擦掉最老的，加上新的。Indicator 就是这个记事本。"
2. **位置：Indicator 章节** → 添加 Mermaid 状态图：Indicator 对象→update()→内部 RollingWindow→计算→output，及 OnData 逐 Bar 触发的时间轴
3. **位置：Custom Indicator 章节** → 补充"什么时候自定义 Indicator"的决策框架，及 3 个真实案例（ATR、CCI、自定义 volume-weighted momentum）

---

### L06 — 订单与持仓管理

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 5 条目标+Checkpoint 完整 |
| Intuition（1.2） | 3 | 缺开篇故事 |
| Analogies（1.0） | 3 | "订单 = 饭店点菜请求" 类比弱；无持仓管理的生活化类比 |
| Progression（1.0） | 4 | MarketOrder→LimitOrder→SetHoldings→OnOrderEvent，24 个 code block 足量 |
| Visuals（0.8） | 4 | 订单生命周期 ASCII 图清晰，缺持仓更新时序 Mermaid |
| Actionable（1.0） | 5 | 代码+预期输出完整，OnOrderEvent callback 示例明确 |
| Accessibility（1.0） | 3 | 订单状态（Filled、Partial、Canceled）术语定义清晰，但持仓对象属性（Quantity、Price、Unrealized）分散 |
| Coherence（1.0） | 5 | 与 L05 L07 链接完整 |
| **总分** | **31.8/40** | ✗ 不合格。原因：Analogies=3 < threshold |

**Top-3 改造项**：
1. **位置：开篇** → 补充故事："你想买 100 股 SPY。可以：(a) 立即买（市价单=餐厅排队现吃），(b) 设一个底价再买（限价单=预约特价餐），(c) 或让经理自动管理配比（SetHoldings=餐厅套餐）。各有成本和风险。"
2. **位置：订单生命周期** → Mermaid 图："Submit Order → (可选 Partial Fill)* → Filled/Rejected → OnOrderEvent → 更新 Holdings"
3. **位置：持仓管理** → 添加"持仓指标速查表"：Quantity、Unrealized、Realized、Fees、Return % 各自定义及用途

---

### L07 — Universe Selection

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 5 条目标+Checkpoint |
| Intuition（1.2） | 3 | 缺故事；直接讲 CoarseUniverseSelectionData |
| Analogies（1.0） | 3 | "股票池 = 候选名单" 类比浅；缺"每天重新筛选" 的生活类比 |
| Progression（1.0） | 4 | CoarseFilter→FineFilter→CustomFilter，21 个 code block |
| Visuals（0.8） | 4 | 有数据表示，缺 Universe 生命周期 Mermaid（何时触发、如何过滤、何时生效） |
| Actionable（1.0） | 5 | 代码+输出清晰 |
| Accessibility（1.0） | 3 | CoarseUniverseSelectionData、FundamentalData 术语定义分散 |
| Coherence（1.0） | 5 | 与 L08 链接完整 |
| **总分** | **31.8/40** | ✗ 不合格。原因：Analogies=3 < threshold |

**Top-3 改造项**：
1. **位置：开篇** → 故事："每天早上，你需要从 5000 只股票里选出今天要交易的 50 只。你先筛掉 ST 股、停牌股（粗筛），再按涨幅、成交量排序（精筛），最后选前 50 个。这就是 Universe Selection。"
2. **位置：CoarseFilter 章节** → Mermaid 日历图：Day 1 触发 CoarseFilter→返回 universe→Feed to OnData→Day 2 重复，及时间戳注记
3. **位置：新增** → "何时更新 Universe：每天/每周/自定义？"决策表；及"Custom Universe 3 个案例：市值加权、行业轮动、情绪衍生"

---

### L08 — Algorithm Framework 五件套

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 5 条目标+Checkpoint |
| Intuition（1.2） | 3 | 缺直觉讲解；直接列 5 个类名 |
| Analogies（1.0） | 1 | **完全缺乏类比** |
| Progression（1.0） | 4 | Alpha models → Portfolio construction → Risk models → Execution，递进清晰，19 个 code block |
| Visuals（0.8） | 4 | 有 Framework 架构表示，缺各模块协作的 Mermaid 流程 |
| Actionable（1.0） | 5 | 代码+例子清晰 |
| Accessibility（1.0） | 3 | Alpha、Portfolio Model、Risk Model 术语定义简洁但冷 |
| Coherence（1.0） | 5 | 与 L07 L09 链接完整 |
| **总分** | **29.8/40** | ✗ 不合格。原因：Analogies=1 < 3（阈值） |

**Top-3 改造项**：
1. **位置：开篇** → **强制补充故事+类比**："五件套就像制造手机：(a) Alpha = 芯片设计（什么能赚钱），(b) Portfolio = 产线规划（怎么配置资源），(c) Risk = 质检（有没有坏品），(d) Execution = 物流（怎么送到客户），(e) Transaction Cost = 包装费（真实成本）。一个都不能少。"
2. **位置：5 个模块各章** → 每章前补充"为什么需要这一件" + "如果省略会怎样"（反例）
3. **位置：新增** → Mermaid 序列图："OnData 事件 → Alpha 生成信号 → Portfolio 计算权重 → Risk 检查头寸 → Execution 下单 → 成交 → 下一个 Bar"

---

### L09 — 回测分析与优化

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 5 条目标+Checkpoint |
| Intuition（1.2） | 3 | 缺开篇故事 |
| Analogies（1.0） | 1 | **完全缺乏类比** |
| Progression（1.0） | 4 | Sharpe→Sortino→DrawDown→参数优化→Walk-Forward，递进清晰，23 个 code block |
| Visuals（0.8） | 4 | 有指标定义表，缺回测报告的 Mermaid 可视化示例 |
| Actionable（1.0） | 4 | 代码大多清晰，但"如何调参"的步骤不够细致 |
| Accessibility（1.0） | 3 | Sharpe、Sortino、Calmar 等指标定义分散 |
| Coherence（1.0） | 5 | 与 L08 L10 链接完整 |
| **总分** | **28.8/40** | ✗ 不合格。原因：Analogies=1 < 3；同时 score < 32 |

**Top-3 改造项**：
1. **位置：开篇** → **强制补充类比**："回测就像医学实验：(a) Sharpe = 药效（收益性），(b) Sortino = 副作用（下行风险），(c) 最大回撤 = 最坏病情（心理承受），(d) 参数优化 = 剂量调整（太多有毒，太少无效），(e) Walk-Forward = 不同患者验证（样本外检验）。"
2. **位置：参数优化** → 补充"Grid Search vs Bayesian Optimization"的对比类比："网格搜索 = 暴力试验所有食材搭配，贝叶斯 = 聪明厨师根据上次经验猜下次"
3. **位置：新增** → Mermaid 因果链："参数选择 → 回测表现 → Walk-Forward 验证 → (通过/失败) → 调整/上线"；及"overfitting 的 4 个症状"表

---

### L10 — 实盘部署与扩展

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（1.0） | 5 | 4 条目标+Checkpoint 完整 |
| Intuition（1.2） | 3 | 缺清晰的开篇故事；直接讲部署步骤 |
| Analogies（1.0） | 3 | "飞行员执照" + "风险隔离" 类比，但深度不足 |
| Progression（1.0） | 5 | 监控系统→错误处理→风险管理→扩展迭代，递进清晰，31 个 code block 最多 |
| Visuals（0.8） | 5 | 部署架构 Mermaid 图清晰，监控面板示意图好 |
| Actionable（1.0） | 5 | checklist、预期行为、emergency 处理都有 |
| Accessibility（1.0） | 3 | 实盘术语（hedge、drawdown limit、circuit breaker）定义分散 |
| Coherence（1.0） | 5 | 与整个课程闭环（L01→L10），内部链接完整 |
| **总分** | **33.6/40** | ✓ 合格。缺点：缺乏"common gotchas"和错误日志解读指南 |

**Top-3 改造项**：
1. **位置：风险管理** → 补充"实盘 vs 回测的 5 大差异"表格：滑点、费用、流动性、系统风险、心理压力，及对应缓解方案
2. **位置：监控系统** → 新增"实盘日志解读"案例：3-5 条真实日志（如"Order rejected due to daily loss limit"）+ 原因 + 应对
3. **位置：新增** → Mermaid 决策树："策略表现异常 → (是市场变化/是参数问题/是系统问题) → 对应行动"

---

## Labs 详评（Lab01-Lab05）

### Lab01 — 你的第一只 SMA 交叉策略

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（0.8） | 4 | 有 Learning 目标，有 Checkpoint，但未明确列举 3-5 条可勾选项 |
| Intuition（1.0） | 2 | 无故事开篇；直接代码 |
| Analogies（1.0） | 1 | **完全缺乏类比** |
| Progression（1.2） | 3 | 仅 1 个 code cell（需≥12），难度梯度无法建立 |
| Visuals（0.8） | 2 | 无图表、ASCII、Mermaid |
| Actionable（1.2） | 4 | 有 Expected Output 描述，但缺 code 前的 "why" 说明 |
| Accessibility（1.0） | 2 | 术语定义缺乏；假设读者已读 L01-05 |
| Coherence（1.0） | 2 | 无链接、无导航、无前置条件说明 |
| **总分** | **20.2/40** | ✗ 严重不合格 |

**硬性指标失败**：
- ❌ MD 字符数：4175 < 5000（缺 825 字）
- ❌ Code cells：1 < 12（缺 11 cells）
- ⚠️ MD/Code ratio：4.04 > 1.0（可接受但反映代码不足）

**Top-3 改造项**：
1. **拆分代码为 12+ cells**：(1) Import 和初始化，(2) 定义 Initialize，(3) 定义 OnData，(4) 定义信号逻辑（MA 计算），(5) 交叉逻辑，(6) 下单逻辑，(7) 回测参数，(8) 运行回测，(9) 提取结果，(10) 可视化 equity curve，(11) 性能分析，(12) 调试失败案例
2. **补充 MD 内容到 5000+ 字**：(a) 开篇故事"SMA 之父的故事"（类比），(b) 为什么选 SMA(50,200)（经验论+理论论），(c) 金叉信号详解（3 段），(d) 每个 code cell 前的 "why"（至少 50 字），(e) Expected Output 详解（每次 50-100 字）
3. **补充导航**：开头加前置条件（L01-L03），结尾加"下一步"（Lab02），每个 code cell 前补充 H3 标题（"## A.1 导入库和基类"）

---

### Lab02 — 多资产配置与自定义 Indicator

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（0.8） | 2 | 无明确学习目标列表 |
| Intuition（1.0） | 2 | 无故事 |
| Analogies（1.0） | 1 | **缺乏** |
| Progression（1.2） | 3 | 1 个 code cell，无递进 |
| Visuals（0.8） | 2 | 无视觉 |
| Actionable（1.2） | 4 | 有预期输出说明 |
| Accessibility（1.0） | 2 | 术语无定义 |
| Coherence（1.0） | 2 | 无链接、无导航 |
| **总分** | **18.6/40** | ✗ 最低分 |

**硬性指标失败**：
- ❌ MD < 5000（3960 字，缺 1040 字）
- ❌ cells < 12（仅 1 个）

**Top-3 改造项**：
1. **同 Lab01 拆分策略**：(1) 数据订阅多资产（SPY, QQQ, TLT），(2) 自定义 Indicator 框架，(3) Portfolio 初始化，(4) 多资产信号生成，(5) 相关性检查，(6) 权重计算，(7) Rebalancing 逻辑，(8-12) 回测、分析、对比单资产
2. **补充 MD 到 5000+ 字**：(a) 多资产配置的优势类比（"一支队伍 vs 多支队伍"），(b) 为什么要自定义 Indicator（选项：现成指标不适配、需要 domain knowledge），(c) 相关性管理讲解，(d) 每个 cell 的 "why" + "Expected"
3. **补充导航和可视化**：(a) 开头链接 L04（Securities）和 L05（Indicators），(b) Checkpoint 勾选框，(c) Mermaid 流程：多资产订阅→Indicator 计算→权重生成→Rebalance

---

### Lab03 — Algorithm Framework 重构

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（0.8） | 2 | 无明确目标 |
| Intuition（1.0） | 2 | 无故事 |
| Analogies（1.0） | 1 | **缺乏** |
| Progression（1.2） | 3 | 1 cell，无递进 |
| Visuals（0.8） | 2 | 无视觉 |
| Actionable（1.2） | 4 | 预期输出有 |
| Accessibility（1.0） | 2 | 术语无定义 |
| Coherence（1.0） | 2 | 无链接 |
| **总分** | **18.6/40** | ✗ 最低分（与 Lab02 并列） |

**硬性指标失败**：
- ❌ MD < 5000（3632 字）
- ❌ cells < 12（仅 1 个）

**Top-3 改造项**：
1. **拆分为 12+ cells**：(1) Framework 基类导入，(2) Alpha model 定义，(3) Portfolio model，(4) Risk model，(5) Execution model，(6) 整体 QCAlgorithm 子类，(7-10) 各模块单元测试，(11) 集成测试，(12) 与 Lab02 框架对比
2. **补充 MD 到 5000+ 字**：(a) Framework 的优势开篇故事（"从民兵组织到正规军"），(b) 各模块的职责讲解（Alpha→信号，Portfolio→头寸，Risk→防线，Execution→下单），(c) 每个 cell 前 50 字以上的 "why"，(d) 代码架构图（Mermaid）
3. **补充前后链接**：(a) 前置（L08 Framework），(b) 后续（Lab04 期权实现），(c) 每个 model 类前有 docstring，(d) Checkpoint 勾选框

---

### Lab04 — 期权策略：Covered Call 与价差

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（0.8） | 5 | 明确的学习目标 + Checkpoint 勾选框完整 |
| Intuition（1.0） | 3 | "期权是精确风险管理" 开篇故事，但缺乏生活类比（如"保险"） |
| Analogies（1.0） | 3 | "期权=保险合同"类比提及但未展开；缺"Covered Call=卖保险"的类比 |
| Progression（1.2） | 5 | Black-Scholes→Greeks→Covered Call→Bull Call Spread→到期检查→LEAN 实现→OptionChain 筛选→Kelly 准则，8 个 code cell 但跨度大 |
| Visuals（0.8） | 3 | 有数学公式和表格，缺期权 payoff 的曲线图；缺 Greeks 的时间衰减可视化 |
| Actionable（1.2） | 2 | **缺少 "why" 前导说明**；code cell 大多无先行 markdown 解释；Expected Output 缺乏（只有代码，无"应该看到什么"） |
| Accessibility（1.0） | 5 | 期权术语（Call、Put、Strike、Greeks、Payoff）定义完整；OptionChain 数据结构说明清晰 |
| Coherence（1.0） | 4 | 有 Checkpoint，与 Lab05 链接弱（无显式"下一步"）；标签缺失 |
| **总分** | **29.8/40** | ✗ 不合格 |

**硬性指标失败**：
- ❌ Code cells：8 < 12（缺 4 cells）
- ✓ MD > 5000（8421 字）
- ✓ Ratio > 1.0（1.20）

**Top-3 改造项**：
1. **拆分 code 为 12+ cells**：(1) 期权数据加载，(2) Black-Scholes 计算，(3) Greeks 计算，(4) Covered Call payoff，(5) Bull Call Spread payoff，(6) 期权链数据查询，(7) 期权筛选逻辑，(8) 头寸设置，(9) 到期管理，(10) 风险监控，(11) Kelly 准则计算，(12) 综合回测
2. **补充每个 cell 前的 "why" markdown**：例如 cell 2（Greeks）前加："为什么要计算Greeks？因为我们需要知道期权价格对市场变化的敏感度（Delta）、时间衰减速度（Theta）等，才能决定什么时候平仓或加仓。"
3. **补充 Expected Output 说明**：每个 code cell 后加 markdown"期望看到："告诉学员应该看到什么数值范围、什么图表等，便于自检

---

### Lab05 — Capstone：因子组合与优化

| 维度 | 得分 | 证据 |
|---|---|---|
| LO（0.8） | 5 | 清晰的研究假设 + Checkpoint 完整 |
| Intuition（1.0） | 3 | "从假设到结论"故事，但缺强有力的生活类比 |
| Analogies（1.0） | 1 | **几乎无类比**；试图通过科学方法叙述，但缺比喻 |
| Progression（1.2） | 4 | 假设→因子→优化→Walk-Forward→上线清单→报告，进度清晰，但 7 个 code cell 不够（缺中间验证步骤） |
| Visuals（0.8） | 4 | 有配置表、Walk-Forward 示意图，缺因子关联热力图、优化曲线 Mermaid |
| Actionable（1.2） | 2 | **缺 Expected Output 说明**；code cell 前缺 "why"；仅靠变量名推断意图 |
| Accessibility（1.0） | 5 | 因子、Walk-Forward、Kelly 等术语定义清晰；示例代码有注释 |
| Coherence（1.0） | 4 | Checkpoint 完整，但无"下一步"（从研究到实盘）；与 Lab04 链接弱 |
| **总分** | **27.4/40** | ✗ 不合格 |

**硬性指标失败**：
- ❌ Code cells：7 < 12（缺 5 cells）
- ✓ MD > 5000（7509 字）
- ✓ Ratio > 1.0（1.12）

**Top-3 改造项**：
1. **拆分 code 为 12+ cells**：(1) 数据加载与清洗，(2) 因子 1（Momentum）计算，(3) 因子 2（Mean Reversion），(4) 因子 3（Volatility），(5) 因子标准化与相关性检查，(6) 组合权重初始化，(7) 单因子有效性测试（IC、Rank IC），(8) Grid Search 参数优化，(9) Walk-Forward OOS 验证，(10) 回测与分析，(11) 风险调整后收益（Sharpe、Calmar），(12) 上线前 checklist
2. **补充每个 cell 前的 "why"**：例如"因子标准化"前加："如果 Momentum 的值是 0.1-0.5，Volatility 是 10-100，直接加权会让 Volatility 压倒 Momentum。所以先标准化到同一量纲（如 z-score）。"
3. **补充 Expected Output 与 checkpoint**：(a) 每个 cell 后明确说明"应该看到什么"（数据统计量、图表特征），(b) 添加 Mermaid"因子与收益的关联强度"热力图示例，(c) 最后补充"从研究到实盘的 5 个关键检查点"Markdown

---

## 全局发现（Cross-cutting Issues）

### 1. **Lessons 的"直觉先行"维度崩坏**

**问题**：L05、L06、L07、L08、L09、L10 的 Intuition（维度 2）都评分≤3，主要原因是：
- **缺开篇故事**：直接进入技术细节，无"Day in the Life"或"Problem Motivation"
- **缺类比深度**：L08、L09 完全无类比（Analogies=1），违反吴恩达风格的"Intuition First"核心原则

**示例**（反面）：L08 的 5 个模块（Alpha、Portfolio、Risk、Execution、Cost）直接列举，无任何类比说明"为什么这 5 个"或"它们如何协作"。

**影响**：导致 L06、L07、L08、L09 四节不合格（总分<32 或维度 3<3）。

**建议**：每个 Lesson 的开篇 300 字内，必须包含：
- 一个具体故事（发生的事件，有主人公）
- 至少 2 个生活化类比（不能是"技术 A vs 技术 B"的对比）
- 问题陈述（"为什么需要这个 Lesson"）

---

### 2. **Labs 的"实践性"完全缺失**

**问题**：所有 5 个 Lab 都失败硬性检查，根本原因：
- **代码单元格过少**（Lab01-03 仅 1 cell，Lab04-05 分别 8、7 cell）
  - 无法体现"逐步构建策略"的学习过程
  - 学员无法在中途 debug、观察中间结果

- **Markdown 不足**(Lab01-03 <5000 字)
  - 缺乏"为什么这样做"的解释
  - 缺乏"应该看到什么"的预期设定
  - 代码行间逻辑跳跃，新手无法跟进

- **缺乏"Why + Code + Expected Output"的三段式结构**
  - Lab04、Lab05 的 code cell 前后无 Markdown 说明
  - 学员看代码时，不知道"这一步的目的是什么"

**影响**：
- Lab01-03 分数 18.6-20.2/40（最低档）
- Lab04-05 分数 27.4-29.8/40（仍不合格）
- **5/5 Labs 硬性失败，0% 合格率**

**建议**：
```markdown
### A.2 计算 SMA(50) 和 SMA(200)

为什么要分别计算 50 日和 200 日平均？
- SMA(50) 反映短期趋势（1-3 月）
- SMA(200) 反映长期趋势（8-10 月）
- 当短期穿过长期时（"金叉"），预示上升趋势

预期代码输出：
```
  self.ma_50 = SimpleMovingAverage(50)
  self.ma_200 = SimpleMovingAverage(200)
  [输出：每个 Bar，SMA(50)、SMA(200) 的当前值]
```

期望看到：SMA(50) 从开始的 ~390 逐步上升到 ~410，SMA(200) 平稳在 ~400。
```

---

### 3. **术语首现时缺乏"中英文 gloss"**

**问题**：Lessons 中大量 LEAN 特有术语（QCAlgorithm、Slice、Resolution、Consolidator 等）首次出现时，缺乏即时的中英文定义。

**示例**（反面）：L01 第 210 行出现 "QCAlgorithm 类"，但没有括号内的"= 量化算法基类"说明，靠读者自己推断。

**影响**：Accessibility（维度 7）在所有 Lessons 中都评分 3 分（勉强），无法达到 4-5 分。

**建议**：建立全局"术语首现检查清单"，确保：
- 每个新术语的首次出现时带括号中英文定义：`**QCAlgorithm**（量化算法基类）`
- 在 Lesson 末尾补充"核心术语速查表"（已在 L01、L02 等有部分实现）
- 跨 Lesson 的术语继承说明（"回顾 L01：Slice 是……"）

---

### 4. **缺乏"反面案例"和"常见错误"**

**问题**：所有 Lessons 的"Misconception"章节（已在 L01、L09 有示范）应该标准化：
- 列举 3-5 个"错误做法"
- 解释为什么错
- 给出正确做法和原因

**影响**：学员容易在实践中踩坑，缺乏自我检查机制。

**建议**：
```markdown
### 常见误区

❌ 误区 1："在 Initialize 里订阅所有股票"
  理由：会 OOM（内存不足）

✅ 正确做法：用 Universe Selection，每天动态筛选 100 只股票

❌ 误区 2："Indicator 的值忽然跳跃"
  理由：RollingWindow 还没填满（需要 N 个 Bar 才能有值）

✅ 正确做法：用 `indicator.IsReady` 检查，或在 OnData 里做 warm-up
```

---

### 5. **Visuals 的一致性问题**

**问题**：
- L01 有 Mermaid 图 + ASCII 图，但后续 Lessons 的图表风格不一致
- Labs 完全缺乏"过程可视化"（如因子计算的流程、期权定价的流程）

**建议**：建立"图表库"：
- **时间轴图**：用于解释事件顺序（Initialize → OnData → OnEndOfAlgorithm）
- **架构图**：用于展示模块关系（Alpha → Portfolio → Risk → Execution）
- **决策树**：用于展示条件分支（Universe Selection、订单类型选择）
- **数据流**：用于展示数据如何从源头到计算结果

---

### 6. **缺乏"Hands-on Checkpoint"在 Lesson 中**

**问题**：虽然每个 Lesson 结尾都有"Checkpoint"勾选框，但这些框是"纯知识确认"，不是"动手实验"入口。

**改进**：在 Lesson 末尾补充"Try It Yourself"模块，包括：
- 一个 3-5 行的代码片段（可直接粘贴到 LEAN CLI）
- 预期行为描述
- 常见失败原因

**示例**（L05 应该补充）：
```python
# Try It Yourself: 计算 SMA(20) 与 SMA(5) 的交叉

self.sma_fast = SimpleMovingAverage(5)
self.sma_slow = SimpleMovingAverage(20)

# 在 OnData 里添加这些行
if self.sma_fast.Current.Value > self.sma_slow.Current.Value:
    self.SetHoldings('SPY', 1.0)

# 预期：每次快线穿过慢线，都会输出一条"BUY"日志
# 如果看不到日志，检查：(1) Indicator 是否都 IsReady，(2) 条件是否正确
```

---

## 给下一轮优化 Agent 的优先级清单

### P0（必须修：阻碍交付）

#### P0.1：Lab 硬性指标补救
- **Lab01-03**：
  - 扩展 md 到 5000+ 字（补充故事、为什么、各 cell 的 Expected Output）
  - 拆分成 12+ code cells（每个步骤一个 cell：初始化、定义、计算、下单、回测、分析、可视化）
  - 补充前置条件和下一步链接
  
- **Lab04-05**：
  - 补充至 12+ code cells（目前分别 8、7）
  - 每个 code cell 前补充 H3 标题 + "为什么" markdown（50+ 字）
  - 每个 code cell 后补充 "Expected Output" markdown

#### P0.2：Lessons 的类比补救
- **L08、L09**：完全缺乏类比（Analogies=1）
  - L08：补充"五件套 = 制造手机的流程"类比
  - L09：补充"参数优化 = 医学剂量调整"类比
  - 两者都要补充"如果省略这一步会怎样"的反面例子
  
- **L06、L07**：Analogies=3（勉强及格）
  - L06：补充"订单和持仓的生活化类比"（目前只有"点菜"）
  - L07：补充"每日重新筛选的 Universe"的生活类比

#### P0.3：Lab "Why + Code + Expected Output" 三段式
- **所有 5 个 Lab**：标准化结构
  - 每个逻辑单元应该是：
    ```markdown
    ### X. [标题]
    
    为什么要做这一步？[解释 50+ 字]
    
    ```python
    # code
    ```
    
    期望看到：[描述预期输出、数值范围、图表特征]
    
    常见错误：[3 个失败原因]
    ```

---

### P1（强烈建议：降低学习成本）

#### P1.1：L02 的"直觉性"
- 补充"为什么这一步"的叙述（目前过于 checklist）
- 补充"万一失败怎么办"的诊断表

#### P1.2：L03-L05 的"术语 gloss"
- 补充"Slice 的解剖"表格（字段 + 类型）
- 补充"Indicator 的生命周期" Mermaid 图
- 补充"Consolidator 的时间轴" Mermaid 图

#### P1.3：L06-L10 的开篇故事
- 补充具体的、有主人公的故事，而不是抽象的问题陈述

#### P1.4：全课程的"术语索引"
- 补充一个汇总的、可搜索的"LEAN 术语速查表"（所有 50+ 个术语）
- 供学员随时查阅，而不是散落在各 Lesson 末尾

---

### P2（可选：打磨细节）

#### P2.1：Anti-pattern 库
- 补充"前人踩过的坑"库：常见错误代码 + 正确做法 + 原理解释
- 可以独立成一个"Troubleshooting.md"文件

#### P2.2：Lab 数据可视化
- Lab01-03：补充 equity curve、drawdown chart
- Lab04：补充 Greeks 随时间变化曲线、期权 payoff 图
- Lab05：补充因子关联热力图、Walk-Forward 优化曲线

#### P2.3：多语言支持
- 所有中文讲解都配英文注释，便于国际学员

---

## 合规性汇总

### Lessons 合规性

| Lesson | 总分 | 维度 2 | 维度 3 | 维度 7 | 是否合格 |
|---|---|---|---|---|---|
| L01 | 37.0 ✓ | 5 ✓ | 4 ✓ | 3 ✓ | ✓ |
| L02 | 32.8 ✓ | 3 ✓ | 4 ✓ | 3 ✓ | ✓ |
| L03 | 32.8 ✓ | 3 ✓ | 4 ✓ | 3 ✓ | ✓ |
| L04 | 33.8 ✓ | 3 ✓ | 5 ✓ | 3 ✓ | ✓ |
| L05 | 32.8 ✓ | 3 ✓ | 4 ✓ | 3 ✓ | ✓ |
| L06 | 31.8 ✗ | 3 ✓ | 3 ✓ | 3 ✓ | ✗ |
| L07 | 31.8 ✗ | 3 ✓ | 3 ✓ | 3 ✓ | ✗ |
| L08 | 29.8 ✗ | 3 ✓ | 1 ✗ | 3 ✓ | ✗ |
| L09 | 28.8 ✗ | 3 ✓ | 1 ✗ | 3 ✓ | ✗ |
| L10 | 33.6 ✓ | 3 ✓ | 3 ✓ | 3 ✓ | ✓ |
| **汇总** | **32.5** | — | — | — | **60% (6/10)** |

**不合格原因**：
- L06、L07：总分 < 32（31.8）
- L08、L09：Analogies=1 < 3（维度 3 不达标）+ 总分 < 32

---

### Labs 合规性

| Lab | 总分 | MD 字符 | Code cells | Ratio | 是否合格 |
|---|---|---|---|---|---|
| Lab01 | 20.2 | 4175 ✗ | 1 ✗ | 4.04 ✓ | ✗ |
| Lab02 | 18.6 | 3960 ✗ | 1 ✗ | 5.22 ✓ | ✗ |
| Lab03 | 18.6 | 3632 ✗ | 1 ✗ | 1.42 ✓ | ✗ |
| Lab04 | 29.8 | 8421 ✓ | 8 ✗ | 1.20 ✓ | ✗ |
| Lab05 | 27.4 | 7509 ✓ | 7 ✗ | 1.12 ✓ | ✗ |
| **汇总** | **22.9** | — | — | — | **0% (0/5)** |

**全部不合格原因**：
- Lab01-03：md < 5000 + cells < 12
- Lab04-05：cells < 12（缺 4、5 个 cells）

---

## 评估方法论

### 打分维度详解

1. **Learning Objectives（学习目标）** — 权重 Lesson=1.0, Lab=0.8
   - 5 分：3-5 条明确的可勾选目标，开头有清单，结尾有 recap 和自检题
   - 4 分：有目标列表，结尾有部分回扣
   - 3 分：有目标但不清晰，或无结尾回扣
   - 2 分：仅有隐含目标，无显式列表
   - 1 分：无目标

2. **Intuition First（先直觉后代码）** — 权重 Lesson=1.2, Lab=1.0
   - 5 分：开篇故事明确，有 2+ 个类比，贯穿全文；"为什么"问题被反复回答
   - 4 分：故事清晰，1-2 个类比，部分"为什么"有答
   - 3 分：故事或类比之一较弱，或"为什么"答得不充分
   - 2 分：缺故事或类比
   - 1 分：完全缺乏直觉性，纯技术叙述

3. **Analogies & Examples（类比与例子）** — 权重 1.0
   - 5 分：3+ 个生活化类比，每个深入展开；2+ 个具体例子
   - 4 分：2+ 个类比，1+ 例子
   - 3 分：1-2 个类比，但可能不够深入
   - 2 分：类比浅或缺乏
   - 1 分：无类比

4. **Progression（难度阶梯）** — 权重 Lesson=1.0, Lab=1.2
   - 5 分：从 Hello World 逐步到复杂功能，每章仅 1-2 个新概念，代码量递增
   - 4 分：阶梯清晰，但有小跳跃
   - 3 分：基本递进，但某些地方陡峭或平坦
   - 2 分：缺乏递进，或内容顺序不合理
   - 1 分：完全无递进，跳来跳去

5. **Visuals（图表、架构图、公式）** — 权重 0.8
   - 5 分：≥3 种视觉形式（ASCII、Mermaid、表格、公式），覆盖核心概念
   - 4 分：2 种形式，覆盖大多数概念
   - 3 分：1-2 种形式，但覆盖不全
   - 2 分：有图但少，或仅有代码输出
   - 1 分：无视觉辅助

6. **Actionable（可执行性）** — 权重 Lesson=1.0, Lab=1.2
   - 5 分（Lesson）：有完整代码示例 + 预期输出，还有可修改的练习题
   - 5 分（Lab）：每个 code cell 前有"为什么"，后有"Expected Output"
   - 4 分：有代码和输出，但缺练习或缺少前导说明
   - 3 分：有代码，但输出说明不清
   - 2 分：代码不完整或无输出说明
   - 1 分：无代码或无可执行部分

7. **Accessibility（新手友好）** — 权重 1.0
   - 5 分：所有新术语首现时都有中英文括号定义；末尾有术语表；循环回顾
   - 4 分：大部分术语有定义；有术语表
   - 3 分：部分术语有定义，或术语表不完整
   - 2 分：术语定义稀疏
   - 1 分：无术语定义

8. **Coherence（连贯性）** — 权重 1.0
   - 5 分：与前后章节有显式链接 ([[L02]])，与 README 导航一致，术语前后一致，有"下一步"指引
   - 4 分：有链接和术语一致，但缺部分链接或下一步不够明确
   - 3 分：基本一致，但链接稀疏
   - 2 分：链接缺乏或术语不一致
   - 1 分：完全孤立，无链接

### 硬性指标（Labs 额外检查）

- **MD 字符数** ≥ 5000：确保讲解足量
- **Code cells** ≥ 12：确保逐步构建，不是"一坨代码"
- **MD/Code ratio** ≥ 1.0：确保讲解多于代码（从学习角度）

### Anti-pattern 自动扣分

| Anti-pattern | 扣分 |
|---|---|
| Code-only（无 markdown 前导） | −3 |
| Jargon dump（连续 5+ 术语不解释） | −2 |
| Missing Expected Output（code cell 无预期） | −2 |
| Broken link | −1 |
| No Prerequisites | −1 |
| 英文原文堆砌（直接贴官方文档） | −2 |

---

## 结论与下一步

### 总体评估

LEAN 课程整体框架**良好**，但执行细节**不完整**：

- **Lessons 平均 32.5/40**（达标）：故事和类比的 Intuition-First 风格有，但 L06-L09 的类比深度不足；术语定义散落，缺统一索引
- **Labs 平均 22.9/40**（远低于标准）：5/5 失败硬性检查；代码细节化不足（cells 太少），讲解深度不足（MD 太少或缺 Expected Output）

### 最急迫的修复优先级

**必须在下一轮修复（P0）**：
1. **Lab01-03**：补充到 12+ cells + 5000+ 字 md
2. **Lab04-05**：补充到 12+ cells 并补充每个 cell 的"为什么"和"Expected Output"
3. **L08、L09**：补充类比（目前 Analogies=1 导致直接不合格）
4. **L06、L07**：补充类比深度（目前 31.8/40，差 0.2 分，主要是类比）

**下一轮优化 Agent 的工作清单**：
- [ ] 所有 Labs 拆分为 12+ code cells，每个 cell 有 H3 标题、"为什么" markdown、代码、"Expected Output" markdown
- [ ] 所有 Lessons 补充缺失的类比和故事（尤其 L06-L09）
- [ ] 补充全局"LEAN 术语索引"（一个独立文件或 Appendix）
- [ ] 补充 Lab01-03 的 md 内容到 5000+ 字（故事、为什么、各 cell 的 Expected）
- [ ] 删除或标记所有"Broken Links"（如 [[L02-安装LEAN-CLI与数据准备]] 应该改为相对或绝对路径）
- [ ] 补充"Anti-pattern 库"和"Troubleshooting 指南"

---

**评估完成时间**: 2026-04-19 23:45 UTC
**评估者**: Agent B1
**下一步**: 待优化 Agent 根据此报告执行 P0、P1 修复，之后可进入 Round 2 评估

