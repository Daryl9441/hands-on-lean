---
title: QuantConnect LEAN 量化算法交易完整课程
type: course-index
target: Python 熟练 / 量化新手或从研究型框架迁移的开发者
duration: 25-35 小时
updated: 2026-04-19
---

# QuantConnect LEAN 完整课程

> **Lean** 是 QuantConnect 开源的**事件驱动算法交易引擎**（C# 主导 / 支持 Python），用同一套代码跑回测 → 纸面交易 → 实盘。
>
> 本课程参照吴恩达 **DeepLearning.AI** 的教学设计：**先直觉、再类比、后代码**，每节配 Expected Output 与动手实验。

---

## Why this course

| 对比维度 | Qlib | LEAN |
|---|---|---|
| 设计范式 | 批处理 / 截面研究工厂 | **事件驱动** / 交易员视角 |
| 主语言 | Python | C# + Python 双栈 |
| 强项 | 因子挖掘、Alpha 研究、Rolling | 实盘工程、多资产、多券商、期权期货 |
| 数据 | 自己准备 bin 文件 | QuantConnect Cloud / 本地 Data Folder |
| 上线路径 | 需自接交易网关 | 原生 Interactive Brokers / Tradier / Alpaca / Binance… |

学完后你能：
- 用 Python 写 LEAN 算法，在本地 LEAN CLI 和 QC Cloud 上跑回测
- 使用 Indicator / RollingWindow / Consolidator / Universe
- 重构为 Algorithm Framework 五件套（Alpha / Portfolio / Execution / Risk / Universe）
- 做参数优化、Walk-Forward、实盘部署清单

---

## How to use

1. **按顺序走 Lesson + 同号 Lab**（L01 → Lab01 → L02 → Lab02 …）
2. Lesson 提供直觉和架构；Lab 给可运行策略代码 + 回测
3. 遇到问题先查 `assets/troubleshooting.md`
4. 每学完一个 Lesson 勾选顶部 Learning Objectives

---

## 学习路径

```mermaid
flowchart LR
    L01[L01 LEAN 概览] --> L02[L02 安装 & CLI]
    L02 --> L03[L03 QCAlgorithm 基础]
    L03 --> L04[L04 Securities & 订阅]
    L04 --> L05[L05 Indicators]
    L05 --> L06[L06 订单 & 持仓]
    L06 --> L07[L07 Universe Selection]
    L07 --> L08[L08 Algorithm Framework]
    L08 --> L09[L09 分析 & 优化]
    L09 --> L10[L10 实盘 & 扩展]
    L03 -.-> Lab01
    L06 -.-> Lab02
    L08 -.-> Lab03
    L04 -.-> Lab04[Lab04 期权]
    L10 -.-> Lab05[Lab05 Capstone]
```

---

## 目录

### Lessons（概念层）

| # | 文件 | 核心主题 | 学习时间 | 难度 |
|---|---|---|---|---|
| L01 | [[lessons/L01-LEAN概览与算法交易范式]] | 事件驱动 vs 批处理；QC 生态；价值主张 | 45 min | ⭐ |
| L02 | [[lessons/L02-安装LEAN-CLI与数据准备]] | `lean init` / `lean backtest` / Data Folder / QC Cloud | 60 min | ⭐ |
| L03 | [[lessons/L03-QCAlgorithm基础]] | Initialize / OnData / Slice / Log | 60 min | ⭐ |
| L04 | [[lessons/L04-Securities与数据订阅]] | AddEquity/Forex/Crypto/Option/Future, Resolution, Consolidator | 75 min | ⭐⭐ |
| L05 | [[lessons/L05-Indicators与RollingWindow]] | 内置指标家族、自定义 Indicator、Warm Up | 75 min | ⭐⭐ |
| L06 | [[lessons/L06-订单与持仓管理]] | MarketOrder / Limit / Stop / Portfolio / Liquidation | 60 min | ⭐⭐ |
| L07 | [[lessons/L07-Universe-Selection]] | Coarse / Fine / Custom Universe / Scheduled Event | 75 min | ⭐⭐⭐ |
| L08 | [[lessons/L08-Algorithm-Framework五件套]] | Alpha / Portfolio / Execution / Risk / Universe Model | 90 min | ⭐⭐⭐ |
| L09 | [[lessons/L09-回测分析与优化]] | Statistics / Tearsheet / Parameter Optimization / Walk-Forward | 75 min | ⭐⭐⭐ |
| L10 | [[lessons/L10-实盘部署与扩展]] | Live Trading / Brokerage / ObjectStore / Custom Data / Research | 90 min | ⭐⭐⭐⭐ |

**课程总耗时**：约 25 小时（lectures only）

### Labs（动手层）

| # | 文件 | 做什么 | 估时 | 难度 | 前置 |
|---|---|---|---|---|---|
| Lab01 | [[labs/Lab01-你的第一只SMA交叉策略]] | SPY SMA(50,200) 金叉死叉 + 绩效解读 | 45 min | 入门 | L01-L03 |
| Lab02 | [[labs/Lab02-多资产配置与自定义Indicator]] | 股票+ETF+加密；手写 ATR Indicator | 75 min | 中级 | L01-L06 |
| Lab03 | [[labs/Lab03-Algorithm-Framework重构]] | 把 Lab02 重写成 Alpha+Portfolio+Execution | 90 min | 中级 | L01-L08 |
| Lab04 | [[labs/Lab04-期权策略Covered-Call与价差]] | OptionChain 筛选 + Covered Call + Bull Call Spread | 75 min | 进阶 | L01-L04 |
| Lab05 | [[labs/Lab05-Capstone因子组合与优化]] | 多因子打分 + 参数优化 + 实盘清单 | 120 min | 进阶 | L01-L10 |

**实验总耗时**：约 10 小时（hands-on）

### Assets

| 文件 | 用途 | 大小 |
|---|---|---|
| `assets/requirements.txt` | Python 依赖（lean CLI, pandas, numpy, matplotlib） | ~2.6 KB |
| `assets/setup_env.md` | macOS/Linux/Windows 安装 LEAN CLI 与 Docker；QC Web UI Token 获取 | ~15 KB |
| `assets/check_env.py` | 环境自检（CLI / Docker / Python 版本）；无 LEAN CLI 时优雅降级 | ~8.7 KB |
| `assets/download_data.sh` | 示例数据下载（US Equity / Crypto）；免费用户配额说明 | ~7.1 KB |
| `assets/create_tiny_sample.py` | 离线微型样本（2 个 ticker × 1 年） | ~3.6 KB |
| `assets/troubleshooting.md` | 常见错误（Docker 未启动 / 数据缺失 / 配额用尽）；快速诊断流程图；M1/M2/M3 Mac 特殊支持 | ~16 KB |

---

## 推荐学习计划

### 快速通关（1 周 / 7 天）

```
Day 1 (3h): L01 + L02 → 搭建环境
Day 2 (2h): L03 + Lab01 → 写第一个算法
Day 3 (2.5h): L04 + L05 → 订阅与指标
Day 4 (2.5h): L06 + Lab02 → 多资产策略
Day 5 (3h): L07 + L08 → Universe & Framework
Day 6 (3h): L09 + Lab03 → 优化与回测分析
Day 7 (2h): L10 + Lab05 前半部分 → 实盘思路
```

**累计**：~17.5 小时（短期突击）

### 工作日晚间（2 周 / 10 天工作日）

```
Week 1
  Mon (1.5h): L01
  Tue (1.5h): L02 + 环境搭建
  Wed (1.5h): L03 + Lab01
  Thu (1.5h): L04
  Fri (1.5h): L05

Weekend (4h): 补充 Lab01, L06, Lab02 初体验

Week 2
  Mon (1.5h): L06
  Tue (1.5h): L07
  Wed (1.5h): L08 + Lab03 初体验
  Thu (2h): L09
  Fri (2h): L10 + Lab04
  
Weekend (5h): Lab05 完整实战
```

**累计**：~20 小时（轻松节奏）

### 精品学习（3 周 / 完整版）

```
按顺序：L01 → L02 → Lab01 → L03 → L04 → L05 → Lab02 → L06 → Lab02-continued
      → L07 → L08 → Lab03 → L09 → L10 → Lab04 → Lab05

每个 Lab 配有详细的"预期输出"、"检查点"和"练习题"
允许反复调整参数、改进策略、理解细节
```

**累计**：~30-35 小时（深度掌握）

---

## Prerequisites

- Python 基础（类、装饰器、pandas 基本操作）
- 金融常识（K 线、OHLCV、资产、订单类型概念）
- Docker Desktop（本地跑 `lean backtest` 需要）
- 免费 QuantConnect 账号（跑云端回测 + 免费数据）

**不要求**：C# 经验、高频交易背景、机器学习。

---

## 学习提示

- **每个 Lesson 配一个 Lab**：读完 Lesson 立刻做同号 Lab，强化手感
- **优先用 QC Cloud 跑第一遍**：零配置，免费云端数据；本地 CLI 用于定制
- **写日志比 print 好**：`self.Log()` / `self.Debug()` 才会出现在回测报告
- **不懂先读 Slice**：所有事件驱动的入口都是 `OnData(slice)`

---

## 相关资源

- 官方文档：<https://www.quantconnect.com/docs/v2>
- LEAN GitHub：<https://github.com/QuantConnect/Lean>
- LEAN CLI：<https://www.lean.io/cli>
- Research QuantBook：<https://www.quantconnect.com/docs/v2/research-environment>
- 社区算法：<https://www.quantconnect.com/forum>

---

## 评分体系

本课程所有 Lesson / Lab 均按 [[RUBRIC]] 的 8 维度评分，两轮 Agent 流水线验收。

评估报告：
- [[EVAL_REPORT_R1]] —— 第一轮 Agent 评估
- [[EVAL_REPORT_R2]] —— 第二轮 Agent 改进验收（待生成）

---

## 术语表与概念汇总

完整的 LEAN 课程术语表（40+ 条，英中对照 + 首次出现位置）见 [[GLOSSARY]]。

常见术语快速查询：
- **Slice**：OnData 回调函数的参数，包含本 bar 的所有行情数据
- **QCAlgorithm**：LEAN 算法的基类，所有自定义算法都继承此类
- **Universe**：证券筛选规则，用于动态选择回测对象
- **Framework**：5 个模块化组件（Alpha / Portfolio / Execution / Risk / Universe）
- **Indicator**：技术指标（SMA、RSI、MACD 等）
- **RollingWindow**：固定大小的滑动窗口，存储最近 N 根 K 线
- **Warm Up**：指标初始化期，需要提前输入历史数据

---

## 常见问题速查

### 数据和环境相关

**Q: 数据下载慢或断了？**
- A: 改用离线样本数据，见 `assets/download_data.sh` 和 `create_tiny_sample.py`
- 或使用 QC Cloud 云端回测，无需本地数据

**Q: Windows 下装 LEAN 出错？**
- A: 推荐用 WSL2 或 Anaconda；详见 `assets/troubleshooting.md`

**Q: 我想在 Google Colab 上跑？**
- A: 支持！安装 LEAN CLI 和依赖即可；推荐用 `lean cloud` 云端回测

**Q: 免费配额用完了？**
- A: 等 24 小时重置，或用 `create_tiny_sample.py` 生成虚拟数据，或升级账号

### 学习进度相关

**Q: 跳过某个 Lesson 可以吗？**
- A: 不太推荐。建议按顺序学，但可以跳过某些 Lab（如不关心期权）

**Q: 我只想学数据层，不关心实盘？**
- A: 可以！学完 L01-L02 + L03-L04 + Lab01-Lab02，你就能独立做策略回测了

**Q: 能改成用期货数据吗？**
- A: 可以自建！见 L04 的"自定义数据源"。LEAN 对期货有官方支持

### 课程质量相关

**Q: 有配套视频吗？**
- A: 暂无。每个 Lesson 都设计得可独立阅读；Lab 则是"从阅读代码学"

**Q: 能下载离线版本吗？**
- A: 可以！用 `git clone` 拉整个仓库，本地 Obsidian 打开

**Q: 可以提意见 / 纠错吗？**
- A: 欢迎！见下面"如何贡献反馈"

---

## 如何贡献反馈

本课程欢迎来自学习者的建议、纠错和改进意见。

### 反馈渠道

1. **Typo / 知识错误**
   - 直接在 Lesson/Lab 文件上标注
   - 或提交 Issue 到课程仓库

2. **概念不清楚 / 需要更多例子**
   - 创建 Discussion：说明具体是哪个 Lesson/Lab 的哪个概念
   - 提供你认为更好的解释或例子

3. **环境配置问题**
   - 补充说明到 `assets/setup_env.md` 或 `troubleshooting.md`
   - 如适用于特定系统，标注 `[macOS/Linux/Windows]`

4. **Lab 难度或工作量反馈**
   - 如觉得某个 Lab 过难或过易，提出建议调整难度等级或耗时

### 提交流程

```
1. Fork 本仓库（如有权限）或直接提交 Issue
2. 标明：
   - 涉及文件（如 L03, Lab02, setup_env.md）
   - 问题类型（typo / 概念 / 环境 / 难度）
   - 具体描述 + 建议修复
3. 维护者会在 1 周内响应
4. 采纳的建议会在课程更新中致谢
```

### 致谢

感谢所有反馈贡献者帮助改进课程质量！

---

## 阅读约定与符号

| 符号 | 含义 | 例子 |
|---|---|---|
| 🧪 | 可运行 Jupyter Lab | Lab 01, Lab 02, ... |
| 📘 | 概念 Lesson（以图表/清单为主） | L01, L03, L05 |
| ✅ | Checkpoint（自测清单） | 本节末尾 |
| ⚠️ | 常见坑 / 要注意的 | "误区 2：不能直接拿成品因子..." |
| `$close` | LEAN 数据字段（虽 LEAN 用 `bar.Close`，但示意时用此） | `bar.Open`, `bar.Volume` |
| `QCAlgorithm()` | 代码假设这行已执行或导入 | 后续代码默认环境已就绪 |
| [[L02]] | 内部链接（Obsidian wikilink） | 支持 Ctrl+Click 导航 |

---

## 课程工作量预计

| 模块 | Lesson 时数 | Lab 时数 | 总计 |
|---|---|---|---|
| M1 基础 | 1.75 | 0 | 1.75 |
| M2 数据与订阅 | 2.5 | 1.25 | 3.75 |
| M3 订单与持仓 | 1 | 0 | 1 |
| M4 Universe & Framework | 2.75 | 2 | 4.75 |
| M5 分析与优化 | 2.5 | 0 | 2.5 |
| M6 实盘与扩展 | 1.5 | 0 | 1.5 |
| Labs（独立） | — | 6.5 | 6.5 |
| **总计** | **14** | **9.75** | **~25-35** |

> 取决于学习深度和反复次数

---

## 关键参考资源

| 资源 | 说明 | 链接 |
|---|---|---|
| **LEAN 官方仓库** | 源码、examples、issues 都在这 | https://github.com/QuantConnect/Lean |
| **官方文档** | API 速查、example 详解 | https://www.quantconnect.com/docs/v2 |
| **设计论文** | QuantConnect 系统架构论述 | https://www.quantconnect.com/research/white-papers |
| **本课程资料** | requirements.txt、setup_env.sh 等 | `assets/` 文件夹 |
| **故障排查指南** | 常见报错 + 解决方案 | `assets/troubleshooting.md` |
| **术语表** | 40+ LEAN 概念汇总 | [[GLOSSARY]] |
| **评分标准** | 课程质量维度 | [[RUBRIC]] |

---

## 致谢

本课程参考了 Andrew Ng 的 DeepLearning.AI 课程设计理念（从直觉到公式，从概念到代码），并结合 LEAN 的官方文档与社区反馈而编制。

感谢 QuantConnect 开源 LEAN，感谢全球量化交易社区的支持。

---

## 课程元数据

| 属性 | 值 |
|---|---|
| **难度** | 中等（需要 Python + 金融常识） |
| **预计总耗时** | 25-35 小时（不含课外研究） |
| **推荐学习节奏** | 每周 10-15 小时（2-3 周完成） |
| **更新频率** | 每季度跟进 LEAN 大版本 |
| **最后更新** | 2026-04-19 |
| **许可证** | CC-BY-4.0（可自由分享，需注明来源） |
| **维护者** | Claude Code @ QuantConnect 社区 |
| **支持的 LEAN 版本** | 1.0.170+ |

---

## 快速导航

- 🚀 **快速开始**：[[assets/setup_env.md|环境安装]]
- 🔧 **故障排查**：[[assets/troubleshooting.md|Troubleshooting]]
- 📋 **课程标准**：[[RUBRIC|评分 Rubric]]
- 📊 **术语表**：[[GLOSSARY|LEAN Glossary]]
- 📖 **第一课**：[[lessons/L01-LEAN概览与算法交易范式|L01 - 概览]]
- 🧪 **第一个 Lab**：[[labs/Lab01-你的第一只SMA交叉策略|Lab01 - SMA 交叉]]

---

Related:
- [[RUBRIC|课程质量标准]]
- [[GLOSSARY|LEAN 术语表]]
- [[EVAL_REPORT_R1|第一轮评估报告]]

Tags:
#lean #quantconnect #量化交易 #算法交易 #事件驱动 #回测 #纸面交易 #实盘部署
