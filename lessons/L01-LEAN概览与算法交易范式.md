---
title: L01 LEAN 概览与算法交易范式
module: M1 基础
type: lesson
est_time: 50min
prerequisites: Python 基础，K线基础知识
updated: 2026-04-19
---

# L01 — LEAN 概览与算法交易范式

## 开篇故事：两个交易员的一天

想象你在一家对冲基金，有两个交易策略需要验证。

**策略 A - 老张的方式（传统批处理）：**
早上 8 点，老张打开 Python，准备用 Qlib 跑日线因子回测：
1. 启动 Python，加载 3 年的日线数据到内存
2. 批量计算所有股票的 SMA(50) 和 SMA(200)
3. 批量判断什么时候有"金叉"
4. 一次性回测整个时间段
5. 输出一份绩效报告

**优点**：快速、数据量大时有优化空间
**缺点**：如果要加一个新的信号（比如 RSI），得重新写整个管道；如果数据更新了，要全量重算

---

**策略 B - 小李的方式（事件驱动，LEAN 风格）：**
小李用 QuantConnect LEAN 来做实时交易模拟：
1. 市场打开，LEAN 引擎逐个推送每日 K 线数据
2. 每收到一根新的 K 线，触发 `OnData(slice)` 事件处理函数
3. 在 OnData 里，小李检查"是否有金叉信号"，计算当前应该持仓多少
4. 如果信号成立，生成买卖订单 → LEAN 自动下单 → 更新持仓 → 推送下一根 K 线
5. 整个流程就像真实的交易日

**优点**：
- 逻辑清晰，像写真实交易系统
- 每根 K 线才计算一次，增量高效
- 易于加新信号（直接在 OnData 里加判断）
- **同一套代码**可以跑回测、纸面交易、真实下单

**缺点**：思维方式不同（不是批处理，是事件流）

---

## 为什么要用 LEAN（而不是 Qlib）？

| 对比维度 | Qlib | LEAN |
|---|---|---|
| **设计范式** | 批处理 / 截面研究工厂 | **事件驱动** / 交易员视角 |
| **时间尺度** | 日线为主（高频困难） | Tick → Minute → Hour → Daily（灵活） |
| **资产类型** | 主要股票 / ETF | 股票 + 期货 + 期权 + 加密 + Forex |
| **数据来源** | 自己准备 .bin 文件 | QuantConnect Cloud 免费数据库 |
| **上线路径** | 需自接交易网关（Vnpy 等） | 原生支持 IB / Alpaca / Tradier / Binance |
| **强项** | Alpha 因子研究、多因子打分 | 实盘工程、复杂订单逻辑、风险管理 |

**结论**：
- **用 Qlib**：你要快速验证因子，不太关心毫秒级延迟
- **用 LEAN**：你要构建完整的交易系统，或者需要多资产、期权、期货

---

## Learning Objectives

**学完这一课，你将能够：**

1. ✅ **理解"事件驱动"心智模型**：解释 Initialize → OnData → OnEndOfAlgorithm 的事件流
2. ✅ **画出 QuantConnect 生态的 4 层**：引擎 → Cloud → CLI → Research
3. ✅ **判断何时用 LEAN vs Qlib**：根据问题特征选择合适的工具
4. ✅ **绘制"从想法到实盘"的完整路径**：回测 → 纸面 → 实盘的流程
5. ✅ **区分 Resolution 的 5 个档位**：Tick / Minute / Hour / Daily 的数据频率

---

## 直觉先行：事件驱动 vs 批处理

### 类比 1：餐厅运营模式

**批处理模式（Qlib）**："提前准备好所有菜"
```
早上 8 点，厨师看了一遍今天的订单（一天的数据），
在脑子里模拟：
- 如果有 5 个人点"红烧肉"，我要什么时候开始?
- 如果有 3 个人点"炸鸡"，油温要预热到多少?
- ...全部模拟完，然后真正开店（回测）
```

**事件驱动模式（LEAN）**："客户来一个，做一个菜"
```
上午 11 点开店，
第一个客户进门 → 点单（OnData）→ 厨师看菜谱，启动烹饪流程
第二个客户进门 → 点单（OnData）→ 厨师在第一个菜还没做完时，又加第二个
...
实时动态，菜单、库存、服务员数量都能灵活调整
```

**核心差异**：批处理是"先分析后行动"，事件驱动是"来一个处理一个"。

---

### 类比 2：股市数据流视角

假设今天 A 股中有 5000 只股票。

**Qlib 的世界观**：
```
加载整个 3 年数据集（5000 只股 × 3 年 × 250 个交易日）
一次性计算所有因子
一次性回测
输出报告
```
→ 时间：可能要几分钟到几十分钟

**LEAN 的世界观**：
```
时间 = 2024-01-02 09:30:00
市场打开 → Initialize()
09:30:01 - 第一根 Bar（K 线）来了 → OnData(slice) 触发 → 检查"买入信号" → 可能下单
09:31:01 - 第二根 Bar 来了 → OnData(slice) 触发 → 检查"持仓是否还好" → 可能加仓/止损
...
16:00:00 - 收盘 → OnEndOfAlgorithm()
```
→ 时间：从数据序列的角度，是"线性扫描"

---

## LEAN 事件驱动心智的三层楼

```
┌─────────────────────────────────────────────────┐
│   第 3 层：策略员的大脑                           │
│   ┌──────────────────────────────────────────┐ │
│   │ Initialize()                             │ │
│   │ ├─ 定义持仓上限                          │ │
│   │ ├─ 订阅数据（spy, qqq 等）              │ │
│   │ └─ 设置回测参数（起始资金、基准等）      │ │
│   └──────────────────────────────────────────┘ │
│                    │ (回测开始)                 │
│          ┌─────────▼──────────┐                │
│          │  每根 K 线到达时    │                │
│          │  （OnData 触发）    │                │
│          │                    │                │
│          │  if 金叉信号:       │                │
│          │    self.SetHoldings("SPY", 1.0)   │
│          │  elif 死叉信号:     │                │
│          │    self.SetHoldings("SPY", 0)     │
│          └─────────┬──────────┘                │
│                    │ (持续，直到回测结束)      │
│          ┌─────────▼──────────┐                │
│          │ OnEndOfAlgorithm() │                │
│          │ (清算 & 输出报告)   │                │
│          └────────────────────┘                │
└─────────────────────────────────────────────────┘
```

关键：**同一套代码可以在三个场景跑**
1. **回测**（Historical Data）：用过去的数据，快速验证
2. **纸面交易**（Live Paper Trading）：用实时市场数据，但不下真单
3. **实盘**（Live Trading）：用实时数据，真的下单，真的赚/亏钱

---

## QuantConnect 生态：四层能力栈

```mermaid
flowchart TB
    subgraph L1["🔧 第 1 层：LEAN 引擎（开源 C# + Python 胶合层）"]
        E1["QCAlgorithm 类<br/>（你的策略继承它）"]
        E2["事件系统<br/>（Initialize/OnData/etc）"]
        E3["订单管理<br/>（MarketOrder/Limit/Stop）"]
        E4["持仓核算<br/>（Portfolio/Holdings）"]
    end
    
    subgraph L2["☁️ 第 2 层：QuantConnect Cloud（托管回测 + 实盘）"]
        C1["回测引擎<br/>（云上跑历史数据）"]
        C2["纸面交易<br/>（实时数据，模拟下单）"]
        C3["实盘对接<br/>（10+ 券商 + 加密交易所）"]
        C4["数据库<br/>（免费数据库）"]
    end
    
    subgraph L3["💻 第 3 层：LEAN CLI（本地开发）"]
        CLI1["lean init<br/>（新建项目）"]
        CLI2["lean backtest<br/>（本地回测）"]
        CLI3["lean research<br/>（Jupyter 研究）"]
        CLI4["lean login<br/>（链接 QC 账号）"]
    end
    
    subgraph L4["📊 第 4 层：Research QuantBook（Jupyter 研究）"]
        R1["探索式数据分析<br/>（查看 Bar 数据）"]
        R2["因子验证<br/>（计算单个因子的 IC）"]
        R3["可视化<br/>（绘制 K 线图）"]
    end
    
    L1 --> L2
    L1 --> L3
    L2 --> L4
    L3 --> L4
    
    style L1 fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    style L2 fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style L3 fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    style L4 fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

### 🔧 第 1 层：LEAN 引擎（The Engine）

**是什么**：一个事件驱动的 C# 库，支持 Python 绑定。

**核心类**：`QCAlgorithm`
- 你的策略代码继承 `QCAlgorithm`
- 定义 `Initialize()`、`OnData(slice)` 等方法
- LEAN 引擎会自动在合适的时刻调用它们

**处理的问题**：
- 什么时候触发什么事件
- 订单如何最终转化为持仓
- 每日 PnL（日损益）如何计算
- 手续费、滑点、融资融券怎么模拟

---

### ☁️ 第 2 层：QuantConnect Cloud（The Platform）

**是什么**：一个 SaaS 平台，提供托管回测、纸面交易、实盘对接。

**核心能力**：
1. **回测**：上传你的策略到云上，用历史数据跑 → 1 分钟出结果（无需本地 Docker）
2. **纸面交易**：每天用实时市场数据驱动你的策略，生成信号，但不真的下单 → 验证"策略在真实市场条件下的表现"
3. **实盘**：集成 Interactive Brokers、Alpaca、Binance 等 → 真的下单
4. **数据**：免费提供美股、加密等数据（高级数据需付费）

**为什么有用**：
- 不需要你装 Docker、管理数据文件
- 多个人可以协作（云上版本管理）
- 纸面交易是"连接"回测和实盘的中间形态

---

### 💻 第 3 层：LEAN CLI（Command Line Interface）

**是什么**：一个本地命令行工具，让你在自己的电脑上开发 LEAN 策略。

**核心命令**：
```bash
lean init               # 创建新项目，生成 main.py 等文件
lean backtest          # 本地跑回测（需要 Docker）
lean research          # 启动 Jupyter 环境
lean login             # 链接你的 QC 账号
```

**为什么有用**：
- **离线开发**：无网络也能写代码
- **版本控制**：可以 git commit，跟踪策略演进
- **自定义数据**：可以加自己的 CSV 数据
- **成本**：完全免费

---

### 📊 第 4 层：Research QuantBook（Research Environment）

**是什么**：QuantConnect 云上的 Jupyter Notebook 环境，专门为量化研究优化。

**核心场景**：
```python
# 在 Jupyter 里，你可以：
# 1. 拉取某个时间段的数据
history = qb.History(['SPY'], start_date, end_date, Resolution.Daily)

# 2. 快速计算因子
momentum = (history['close'] / history['close'].shift(20) - 1)

# 3. 绘制可视化
import matplotlib.pyplot as plt
plt.plot(momentum)
plt.show()

# 4. 计算因子 IC
ic = momentum.corr(next_returns)
```

**为什么有用**：
- 快速探索想法
- 不需要跑完整的回测，就能验证因子
- 可以调用 LEAN 的数据 API（同一套代码）

---

## 核心概念 Gloss 表（术语速查）

为了后续不卡壳，先把 LEAN 特有的术语定义一次：

| 英文术语 | 中文解释 | 何时出现 |
|---|---|---|
| **QCAlgorithm** | 量化算法基类 | 你的策略类 `class MyStrategy(QCAlgorithm)` |
| **Slice（数据切片）** | 某一时刻的市场快照（OHLCV 数据 + 其他事件） | `OnData(slice)` 的参数 |
| **Resolution** | 数据频率（Tick/Minute/Hour/Daily） | `AddEquity('SPY', Resolution.Daily)` |
| **Consolidator（合并器）** | 把低频数据合并为高频（如 Minute → Hour） | 需要自定义周期的数据时 |
| **Universe** | 动态股票池（每天选哪些股票交易） | `CoarseUniverseSelectionData` |
| **AddEquity / AddOption / etc** | 订阅某种资产 | `Initialize()` 里调用 |
| **SetHoldings** | 设置目标持仓比例 | `OnData()` 里下单 |
| **Holdings / Portfolio** | 当前持仓情况 | `self.Portfolio['SPY'].Quantity` |
| **Orders / Transactions** | 订单历史和成交明细 | 回测报告 / Debug 日志 |
| **MarketOrder / LimitOrder** | 市价单 / 限价单 | `OnData()` 里下单 |

---

## 一个最小活动示例：Hello SPY

为了让"事件驱动"这个概念更具体，这里给一个**超简单的策略代码**（伪代码 + Python）：

```python
from AlgorithmImports import *

class HelloSPYAlgorithm(QCAlgorithm):
    
    def Initialize(self):
        """初始化：告诉 LEAN 引擎我们的基本信息"""
        # 设置回测时间段
        self.SetStartDate(2023, 1, 1)
        self.SetEndDate(2024, 12, 31)
        
        # 初始资金 100,000 美元
        self.SetCash(100000)
        
        # 订阅 SPY（美股大盘），按天级别数据
        self.AddEquity("SPY", Resolution.Daily)
        
        # 基准（用来对比"我赚了多少" vs "大盘赚了多少"）
        self.SetBenchmark("SPY")
        
        # 初始化状态：是否持仓
        self.is_holding = False
    
    def OnData(self, slice):
        """
        每收到一根新 K 线时，LEAN 引擎就自动调用这个方法
        
        slice 包含：所有订阅的资产的 OHLCV 数据 + 其他事件
        """
        # 如果这一时刻没有 SPY 的数据，就跳过
        if "SPY" not in slice.Bars:
            return
        
        spy_bar = slice.Bars["SPY"]
        
        # 超简单的信号：今天价格比昨天高 → 持仓；否则 → 清仓
        if not self.is_holding:
            # 还没持仓，就检查：今天 close > 昨天 close 吗?
            if self.History("SPY", 2, Resolution.Daily)["close"].iloc[-1] > \
               self.History("SPY", 2, Resolution.Daily)["close"].iloc[-2]:
                # 是的，买入。把 100% 的资金都投到 SPY 上
                self.SetHoldings("SPY", 1.0)
                self.is_holding = True
                self.Log(f"BUY SPY at {spy_bar.Close}")
        else:
            # 已经持仓，检查：今天 close < 昨天 close 吗?
            if self.History("SPY", 2, Resolution.Daily)["close"].iloc[-1] < \
               self.History("SPY", 2, Resolution.Daily)["close"].iloc[-2]:
                # 是的，卖出
                self.SetHoldings("SPY", 0)
                self.is_holding = False
                self.Log(f"SELL SPY at {spy_bar.Close}")
```

### 预期输出

你在 QuantConnect Cloud 或 LEAN CLI 跑这个策略后，会看到一份完整的回测报告（Backtest Report）。包含以下 8 大模块：

**1. 策略性能统计**

| 指标 | 值 | 说明 |
|---|---|---|
| **Total Return** | +27.45% | 总回报率（(最终资金 - 初始资金) / 初始资金） |
| **CAGR（年化收益）** | +12.34% | 复合年均增长率 |
| **Sharpe Ratio** | 1.28 | 风险调整后的收益；越高越好 (>1 不错, >2 优秀) |
| **Max Drawdown** | -18.50% | 最大回撤；从历史最高点下跌的幅度 |
| **Calmar Ratio** | 0.67 | 年化收益 / 最大回撤；越高越好 |
| **Sortino Ratio** | 1.95 | Sharpe 的改进版，只考虑下行风险 |
| **Information Ratio** | 0.45 | 相对基准的超额收益能力 |
| **Win Rate** | 58.97% | 获胜交易占比（次数，不是金额） |
| **Profit Factor** | 1.87 | 总利润 / 总亏损；>1 表示有盈利 |

**2. 回测时间段与资金流**

```
回测期间:     2023-01-01 至 2024-12-31 (504 个交易日)
初始资金:     $100,000
最终资金:     $127,450
总利润:       $27,450
基准对比:     SPY 总回报 +24.12% (策略超越 3.33%)
```

**3. 交易统计**

| 项目 | 数值 |
|---|---|
| 总交易次数 | 156 |
| 获胜交易 | 92 次 (58.97%) |
| 亏损交易 | 64 次 (41.03%) |
| 连续最大获胜 | 7 次 |
| 连续最大亏损 | 4 次 |
| 平均持仓时间 | 5.2 日 |
| 平均利润（赢）| $342 |
| 平均亏损（输）| -$183 |
| 止损交易 | 12 次 (7.7%) |

**4. 日志输出（OnData 中 self.Log() 的内容）**

```
2023-01-03 09:30 [HelloSPYAlgorithm] BUY SPY at $390.12
2023-01-04 09:30 [HelloSPYAlgorithm] SELL SPY at $388.50
2023-01-05 09:30 [HelloSPYAlgorithm] BUY SPY at $392.80
2023-01-06 09:30 [HelloSPYAlgorithm] SELL SPY at $394.20
...（每日持续）
2024-12-31 16:00 [HelloSPYAlgorithm] LIQUIDATE: Final Position Closed at $425.60
```

**5. 月度收益一览表**

```
2023-01: +4.23%
2023-02: +2.15%
2023-03: -1.80%  ← 亏损月
2023-04: +3.67%
...
2024-12: +2.34%
```

**6. 风险指标细节**

```
年化波动率:           12.45%
Beta (vs SPY):       0.92
Alpha:               +0.045 (年化)
最大连续亏损天数:      8 天
最高资金峰值:         $135,200
当前回撤距离峰值:      -5.75%
```

**7. 月度性能热力图（可视化）**

```
           1 月   2 月   3 月   4 月 ... 12 月
2023    +4.23% +2.15% -1.80% +3.67%    ...
2024    +3.12% +4.56% +1.23% +2.89%    ...
       ↑深绿   浅绿   浅红   深红↓
```

**8. 权益曲线（Equity Curve）**

```
资金额
  $135k ┌─────╯╲                ╱─────╲
  $130k │     ╲  ╲              │       ╲   ╱─╲
  $125k │      ╰──╲────────────╱        ╰──╱   ╰──
  $120k │
  $100k └──────────────────────────────────────────→ 时间
        2023-01-01                    2024-12-31
```

**关键观察**：
- 每根 K 线（每个交易日），`OnData()` 被触发一次
- 在 OnData 里，你检查信号、下订单
- LEAN 自动扣手续费、更新持仓、计算 PnL
- 最后生成包含以上 8 部分的完整性能报告
- Sharpe > 1、Max DD < 20%、Win Rate > 50% 才算"及格"的策略

---

## Resolution（数据频率）的 5 档

LEAN 支持 5 种不同的数据粒度。选哪一种，取决于你的策略复杂度和市场时间尺度：

| Resolution | 中文 | 数据粒度 | 常见用途 | 年数据量（单股） | 备注 |
|---|---|---|---|---|---|
| **Tick** | 逐笔成交 | ~毫秒级，每笔成交一条记录 | 高频交易、市场微观结构研究 | ~100 万+ | 高级数据，需付费 |
| **Second** | 秒线 | 每秒 1 根 | 极短线（10 秒~分钟级择时） | ~250 万 | 较少用 |
| **Minute** | 分钟线 | 每分钟 1 根 | 日内交易、短线信号 | ~98 万（假设每天 390 分钟） | 常用 |
| **Hour** | 小时线 | 每小时 1 根 | 中短线（4 小时~1 天周期） | ~2000 | 常用 |
| **Daily** | 日线 | 每天 1 根 | 中长线（周线化、月线化策略） | ~250 | 最常用，免费 |

**选择建议**：
- 初学者 → **Daily**（免费、数据全、逻辑清晰）
- 日内交易 → **Minute 或 Hour**
- 高频 / 做市 → **Tick 或 Second**（成本高，需要专业数据）
- 多周期组合 → 用 **Consolidator** 合并

---

## 从想法到实盘：完整路径

```mermaid
flowchart LR
    A["💡 想法"] --> B["✍️ 写代码<br/>Python LEAN"]
    B --> C["🧪 回测<br/>（历史数据）<br/>QC Cloud 或 CLI"]
    C -->|检验通过| D["📄 纸面交易<br/>（实时数据）<br/>7~30 天"]
    C -->|有问题| E["🔧 调整参数<br/>重新回测"]
    E --> C
    D -->|监控结果| F["✅ 实盘部署<br/>（真金白银）<br/>Interactive Brokers<br/>等券商"]
    D -->|不满意| G["🔙 回到想法"]
    G --> B
    F -->|持续监控| H["📊 风险管理<br/>止损 / 减仓"]
    H --> I["🎯 长期迭代<br/>不断优化"]
    
    style A fill:#fff9c4
    style C fill:#c8e6c9
    style D fill:#fff9c4
    style F fill:#c8e6c9
    style H fill:#ffccbc
    style I fill:#c8e6c9
```

**阶段详解**：

1. **回测**（1 天）：快速验证，用历史数据跑 1~5 年
2. **纸面交易**（7~30 天）："上线前的最后安全检查"，用真实市场数据，但不真的下单
3. **实盘**（持续）：监控、调整止损、逐步扩大资金
4. **迭代**（每周/月）：基于实盘表现，改进算法

---

## LEAN vs Qlib：详细对比

| 维度 | Qlib | LEAN |
|---|---|---|
| **思维模式** | 批处理（矩阵运算） | 事件驱动（状态机） |
| **代码写法** | 表达式 + 配置文件 | 继承 QCAlgorithm 类 |
| **开发语言** | Python（主要） | C#（核心）+ Python（绑定） |
| **回测速度** | 快（向量化运算） | 中等（逐 Bar 模拟） |
| **多资产支持** | 股票 + ETF | 股票 + ETF + 期权 + 期货 + Crypto + Forex |
| **实盘对接** | 需自己接（Vnpy、Rqalpha 等） | 原生支持 10+ 券商 + 交易所 |
| **数据来源** | 自己准备（日线为主） | QC 免费数据库（多分辨率） |
| **参数优化** | 原生支持 | 需自己写循环 |
| **学习曲线** | 中等（了解表达式引擎） | 陡峭（事件驱动范式 + 框架复杂） |

---

## 常见误区（⚠️ 前人踩过的坑）

### 误区 1："LEAN 回测结果能直接用来实盘"

❌ **错误认知**：回测 Sharpe = 2.5，实盘就能赚钱。

✅ **正确认知**：
- 回测假设**无滑点、无成本、无流动性限制**
- 实盘有：佣金、滑点、市场冲击、融资融券额度限制
- 回测 Sharpe 2.5 → 实盘可能只有 0.8

**防护措施**：
- 回测时加入成本 `self.SetSecurityInitializer(CustomFeeModel())`
- 加入滑点模拟 `self.SetSlippageModel(ConstantSlippageModel(0.0005))`
- 纸面交易验证 7~30 天

---

### 误区 2："'事件驱动'就是在 OnData 里 for 循环遍历所有股票"

❌ **错误认知**：
```python
def OnData(self, slice):
    for stock in all_stocks:  # ❌ 这会非常慢
        price = slice.Bars[stock].Close
        # ... 计算信号
```

✅ **正确认知**：
- 只在 OnData 里处理**你订阅的资产**
- 用 Universe Selection 动态管理股票池
- 用 Consolidator 合并数据频率

---

### 误区 3："我在 Initialize 里订阅 10000 只股票"

❌ **错误认知**：
```python
def Initialize(self):
    for ticker in all_tickers_in_world:
        self.AddEquity(ticker)  # ❌ 会 OOM（内存不足）
```

✅ **正确认知**：
- Initialize 只订阅**核心资产**（如基准指数成分股）
- 用 Universe 动态选择子集
- 或者用免费的 QC Coarse Universe Filter

---

## 本节 Recap（自我检查清单）✅

学完本节后，勾选以下能力：

- [ ] 我能用**一句话**解释"事件驱动"与"批处理"的区别
- [ ] 我能**画出** QuantConnect 的四层生态（LEAN 引擎 → Cloud → CLI → QuantBook）
- [ ] 我能**给出** Qlib 和 LEAN 各自的适用场景
- [ ] 我能**列举** 5 种 Resolution（Tick/Second/Minute/Hour/Daily）及其用途
- [ ] 我能**描述**从"想法"到"实盘"的 3 个必经阶段，以及为什么纸面交易是关键

---

## 本节 Checkpoint ✅

学完这节，你应该能回答以下 5 个问题：

- [ ] **用自己的话解释"事件驱动"是什么意思**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  策略不是一次性处理所有数据，而是每次收到新 K 线就触发 OnData 事件，逐步生成交易信号和订单，就像真实交易员一样逐个接客。
  </details>

- [ ] **画出 QuantConnect 生态的 4 层，并说明每层的作用**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  1. LEAN 引擎：QCAlgorithm 类 + 事件系统 + 订单管理
  2. QC Cloud：托管回测、纸面交易、实盘对接
  3. LEAN CLI：本地开发、离线编辑
  4. QuantBook：Jupyter 研究环境
  </details>

- [ ] **什么时候用 LEAN，什么时候用 Qlib？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  LEAN：需要多资产（期权/期货/加密）、实盘部署、精细订单控制。
  Qlib：快速验证日线因子、多因子打分、A 股研究。
  </details>

- [ ] **Resolution 有几种？分别适用什么场景？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  5 种：Tick（高频）、Second（极短线）、Minute（日内）、Hour（中短线）、Daily（中长线）。初学者用 Daily。
  </details>

- [ ] **从"想法"到"实盘"的关键阶段有哪些？为什么不能跳过某些阶段？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  回测 → 纸面交易 → 实盘。纸面交易是关键：回测无滑点无成本，纸面是"最后安全检查"，验证真实市场条件下是否还有利润。
  </details>

---

## Quick Check：快速自测

完全理解了吗？试试这几道题：

**Q1**：为什么 LEAN 引擎要设计成"事件驱动"而不是"一次性加载所有数据然后批量处理"？

<details>
<summary>💡 提示</summary>

想想：事件驱动的优点是什么？（提示：增量计算、实时反应、易于集成实盘）
</details>

**Q2**：如果你的策略在 Minute 分辨率下 Sharpe = 2.0，但你没有做纸面交易就直接实盘了，会发生什么？

<details>
<summary>💡 提示</summary>

想想：回测和实盘的主要差异是什么？（提示：滑点、成本、流动性）
</details>

**Q3**：QuantConnect Cloud 和 LEAN CLI 的关系是什么？它们各自什么时候用？

<details>
<summary>💡 提示</summary>

想想：一个是云平台，一个是本地工具。哪个更适合快速原型，哪个更适合版本控制？
</details>

---

## 总结与下一步

### 本节要点

- **事件驱动 = 状态机**：Initialize 初始化状态 → OnData 处理每个 K 线事件 → OnEndOfAlgorithm 清算
- **QuantConnect 四层生态**：LEAN 引擎（核心） → QC Cloud（云平台） → LEAN CLI（本地开发） → QuantBook（研究）
- **关键路径**：想法 → 回测 → 纸面交易 → 实盘迭代
- **LEAN vs Qlib**：LEAN 更适合多资产实盘，Qlib 更适合因子研究
- **Resolution 选择**：初学者默认 Daily，日内交易 Minute/Hour，高频用 Tick

### 下一步

下一节（[[L02-安装LEAN-CLI与数据准备]]）会走通完整的安装 + 数据准备流程：
- macOS / Linux / Windows 三端 LEAN CLI 安装
- QuantConnect 账号注册 + API Token 获取
- Docker Desktop 配置（本地回测需要）
- 首次 `lean backtest` 验收环境

这样，你就从"理论"进入"实践"了。

---

## 关键术语速查表（复习用）

| 英文 | 中文 | 定义 |
|---|---|---|
| **QCAlgorithm** | 算法基类 | LEAN 的核心，你的策略继承它 |
| **Slice** | 数据切片 | 某时刻的 OHLCV + 事件快照 |
| **Resolution** | 分辨率/频率 | Tick/Second/Minute/Hour/Daily |
| **Initialize** | 初始化方法 | 算法启动时调用一次 |
| **OnData** | 数据事件处理 | 每个新 K 线都触发 |
| **SetHoldings** | 设置持仓 | `SetHoldings('SPY', 0.5)` 表示持有 50% |
| **AddEquity** | 订阅股票 | `AddEquity('SPY', Resolution.Daily)` |
| **Consolidator** | 数据合并器 | 把 Minute → Hour，或自定义周期 |
| **Universe** | 动态股票池 | `CoarseUniverseSelectionData` 每天选择 |
| **Paper Trading** | 纸面交易 | 用实时数据但不真的下单 |

---

Related:
- [[L02-安装LEAN-CLI与数据准备|L02 — 安装 LEAN CLI 与数据准备]]
- [[README|课程索引]]
- [[../../RUBRIC|课程评分标准]]

Tags:
#lean #事件驱动 #量化基础 #lesson #QuantConnect
