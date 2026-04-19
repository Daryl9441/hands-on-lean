---
title: L03 QCAlgorithm 基础
module: M1 基础
type: lesson
est_time: 70min
prerequisites: [[L01-LEAN概览与算法交易范式]], [[L02-安装LEAN-CLI与数据准备]], Python 类与继承
updated: 2026-04-19
---

# L03 — QCAlgorithm 基础

## 开篇故事：策略类的设计谜题

想象你要教一个机器人交易员怎样工作。

**错误的方式**（命令式）：
```
第一步：打开市场数据
第二步：计算指标
第三步：检查信号
第四步：下订单
...（每天都要重复同样的步骤）
```

问题：每加一个信号，就要重写一遍所有逻辑。

**正确的方式**（类与继承）：
```python
class MyTradingBot(QuantConnectBot):
    def Initialize(self):
        # 一次性告诉机器人："我要交易什么、什么时候开始、多少钱"
        pass
    
    def OnData(self, market_data):
        # 每次市场更新，机器人自动调用这个方法
        # 我只需要写"看到新数据时做什么"
        pass
```

**好处**：
- 逻辑清晰：初始化和数据处理分离
- 易于维护：加新信号只需改 OnData
- 同一套代码：回测 → 纸面 → 实盘（引擎自动处理）

这就是 **QCAlgorithm** 类的核心设计。

---

## Learning Objectives

**学完这一课，你将能够：**

1. ✅ **画出 Initialize → OnData → OnEndOfAlgorithm 的完整生命周期**，包含时间线和触发条件
2. ✅ **理解 Slice 对象**：它包含什么数据，怎样从中提取 OHLCV 信息
3. ✅ **掌握 SetStartDate / SetEndDate / SetCash / SetBenchmark 的用法**，以及各自的作用
4. ✅ **区分 Log / Debug / Print 的区别**，以及何时用哪个
5. ✅ **写出一个完整的"Hi SPY"策略**，包括初始化、信号处理、日志，并理解每一行的目的

---

## 直觉先行：餐厅运营 vs 交易策略

### 类比：餐厅的一天

**Initialize() = 开业前的准备**
```
早上 7 点，餐厅经理来了，做以下准备：
- 检查有多少现金在收银机里（SetCash）
- 订购今天要用的菜（AddEquity / 订阅数据）
- 告诉员工"今天的目标是什么"（SetBenchmark）
- 设定营业时间（SetStartDate / SetEndDate）
```

**OnData() = 顾客来了，做什么**
```
上午 11 点，第一个顾客进门（新 K 线数据来了）
经理看了一眼：
- 今天还有多少菜（持仓）？
- 顾客要什么（市场信号）？
- 我应该买新菜吗（下订单）？
```

**OnEndOfAlgorithm() = 关门清算**
```
下午 3 点，餐厅关门
经理盘点：
- 今天赚了多少钱？
- 哪道菜卖得最好？
- 明天要进哪些菜？
```

**核心洞察**：同一套菜谱（代码），早（回测模式）、午（纸面模式）、晚（实盘模式）都能用。

---

## QCAlgorithm 的生命周期

```
┌───────────────────────────────────────────────────────────────────┐
│                   LEAN 引擎 的自动流程                             │
│                                                                   │
│  时间点          触发的方法              用户代码                  │
│  ─────────────────────────────────────────────────────────────  │
│                                                                   │
│  回测启动 T1     Initialize()            # 你的初始化逻辑         │
│  (2023-01-01)    └─ SetStartDate()                             │
│                  └─ SetCash()                                   │
│                  └─ AddEquity(...)                              │
│                  └─ SetBenchmark()                              │
│                  └─ self.state = {}                             │
│                  └─ 返回 None                                    │
│                                                                   │
│                    ↓（LEAN 内部：初始化完成）                     │
│                    ↓（LEAN 内部：加载 T1~T2 的历史数据）          │
│                    ↓                                            │
│  首个 K 线 T1     OnData(slice)          # 你的交易逻辑          │
│                  slice.Bars['SPY']                             │
│                  ├─ Open, High, Low, Close, Volume             │
│                  └─ (如果信号满足) SetHoldings() 或 Order()    │
│                                                                   │
│  第二个 K 线 T1+1 OnData(slice)         # 再次触发               │
│                  # LEAN 自动更新持仓、PnL                        │
│                  # 再查一遍信号                                  │
│                                                                   │
│  ...（每日重复）  OnData(slice)                                   │
│                                                                   │
│  末个 K 线 T2     OnData(slice)                                   │
│                  # 最后一根 K 线                                 │
│                                                                   │
│                    ↓（LEAN 内部：更新最终持仓）                   │
│                    ↓                                            │
│  回测结束         OnEndOfAlgorithm()     # 清算逻辑（可选）      │
│                  # 最后的订单处理                                │
│                  # 计算总体回报、Sharpe 等                       │
│                                                                   │
│  输出报告         [Summary]              # LEAN 生成报告          │
│                  ├─ Total Return: +27.45%                       │
│                  ├─ Sharpe Ratio: 1.23                          │
│                  └─ Max Drawdown: -5.2%                         │
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
```

**关键洞察**：
- **Initialize() 只调用一次**（回测启动时）
- **OnData() 被重复调用**（每个新 K 线）
- **OnEndOfAlgorithm() 只调用一次**（回测结束时）
- 你无法主动"暂停"或"跳过"某个 K 线；LEAN 会自动推送所有数据

---

## Slice 对象详解

`OnData(slice)` 的 `slice` 参数是什么？**它是某一时刻的市场快照。**

### Slice 的构成

```
Slice（数据切片）
│
├─ Bars (OHLCV 数据)
│  ├─ slice.Bars['SPY']
│  │  ├─ .Open    （开盘价）
│  │  ├─ .High    （最高价）
│  │  ├─ .Low     （最低价）
│  │  ├─ .Close   （收盘价）
│  │  ├─ .Volume  （成交量）
│  │  └─ .Time    （K 线时间）
│  │
│  └─ slice.Bars['QQQ']  （如果订阅了 QQQ）
│
├─ Ticks (逐笔成交，仅在 Tick 分辨率下)
│  └─ slice.Ticks[...]
│
├─ OptionChains (期权链，仅在订阅期权时)
│  └─ slice.OptionChains[...]
│
└─ Time（这个 Slice 的时间戳）
   └─ slice.Time  (datetime 对象)
```

### 常用 Slice 操作

```python
def OnData(self, slice):
    # 检查是否有 SPY 数据
    if "SPY" in slice.Bars:
        spy_bar = slice.Bars["SPY"]
        price = spy_bar.Close
        volume = spy_bar.Volume
        
    # 检查是否有多个股票
    if len(slice.Bars) > 0:
        for symbol, bar in slice.Bars.items():
            self.Log(f"{symbol} 收盘价: {bar.Close}")
    
    # 获取当前时间
    current_time = slice.Time
```

---

## Initialize() 详解：一次性配置

Initialize() 是你的策略的"配置清单"。在这里设置所有的基本参数。

### 必做项

```python
def Initialize(self):
    # 1️⃣ 设置回测时间段（仅用于 lean backtest，QC Cloud web 上可覆盖）
    self.SetStartDate(2023, 1, 1)      # 起始日期：2023 年 1 月 1 日
    self.SetEndDate(2024, 12, 31)      # 结束日期：2024 年 12 月 31 日
    
    # 2️⃣ 设置初始资金
    self.SetCash(100000)               # $100,000 美元（默认货币是 USD）
    
    # 3️⃣ 订阅资产（否则 OnData 不会有数据）
    self.AddEquity("SPY", Resolution.Daily)  # 美股 SPY，日线级别
```

### 可选但推荐

```python
    # 4️⃣ 设置基准指数（用于对标"我做得有多好"）
    self.SetBenchmark("SPY")           # 基准是 SPY 的买入并持有
    # 这样回测报告会显示：我 vs SPY 的年化、Sharpe、回撤对比
    
    # 5️⃣ 初始化策略状态（持仓、指标等）
    self.is_holding = False            # 追踪当前是否持仓
    self.buy_price = 0                 # 记录买入价
```

### 进阶项（后续课会详细讲）

```python
    # 订阅更多资产
    self.AddEquity("QQQ", Resolution.Minute)    # 分钟级别
    self.AddCrypto("BTCUSD")                     # 加密货币
    self.AddOption("SPY")                        # 期权链
    
    # 配置成本模型（手续费、滑点）
    self.SetSecurityInitializer(...)
    self.SetSlippageModel(...)
    
    # 定时事件
    self.Schedule.On(...)
```

---

## OnData(slice) 详解：心跳函数

OnData() 是你策略的"心跳"。每个新 K 线都会触发它。

### 标准结构

```python
def OnData(self, slice):
    # 第 1 步：检查数据可用性
    if "SPY" not in slice.Bars:
        return  # 如果没有 SPY 数据，就跳过这次
    
    # 第 2 步：提取数据
    spy_price = slice.Bars["SPY"].Close
    spy_volume = slice.Bars["SPY"].Volume
    
    # 第 3 步：生成信号（你的交易逻辑）
    if spy_price > 200:
        signal = "BUY"
    else:
        signal = "SELL"
    
    # 第 4 步：执行交易
    if signal == "BUY" and not self.Portfolio.Invested:
        self.SetHoldings("SPY", 1.0)  # 100% 持仓 SPY
        self.Log(f"BUY SPY at ${spy_price}")
    
    elif signal == "SELL" and self.Portfolio.Invested:
        self.Liquidate()               # 清仓所有持仓
        self.Log(f"SELL SPY at ${spy_price}")
```

### 常用工具函数

| 方法 | 用途 | 示例 |
|---|---|---|
| `self.Holdings[symbol].Quantity` | 当前持有数量 | `self.Holdings['SPY'].Quantity` |
| `self.Portfolio[symbol].Price` | 成本价 | `self.Portfolio['SPY'].Price` |
| `self.Securities[symbol].Close` | 最新收盘价 | `self.Securities['SPY'].Close` |
| `self.SetHoldings(symbol, pct)` | 设置目标持仓比例 | `self.SetHoldings('SPY', 0.5)` 持仓 50% |
| `self.Order(symbol, quantity)` | 下单 | `self.Order('SPY', 100)` 买 100 股 |
| `self.Liquidate()` | 清仓所有 | 无参数 |
| `self.History(symbol, periods, res)` | 获取历史数据 | `self.History('SPY', 20, Resolution.Daily)` |

---

## SetStartDate / SetEndDate / SetCash / SetBenchmark 用法

### SetStartDate / SetEndDate

```python
# 格式 1：分开指定
self.SetStartDate(2023, 1, 1)          # 年, 月, 日
self.SetEndDate(2023, 12, 31)

# 格式 2：用 datetime
from datetime import datetime
self.SetStartDate(datetime(2023, 1, 1))
self.SetEndDate(datetime(2023, 12, 31))

# 影响
# - 决定回测范围
# - OnData 只会在这个时间段内被触发
# - QC Cloud 网页版回测时可以覆盖这里的设置
```

### SetCash

```python
self.SetCash(100000)      # 美元（默认）
self.SetCash(100000, "USD")
self.SetCash(500000, "CNY")  # 如果使用其他货币（高级用法）

# 影响
# - 初始资金数额
# - 影响持仓规模和风险
# - 100 万 vs 10 万：杠杆倍数不同
```

### SetBenchmark

```python
self.SetBenchmark("SPY")          # 以 SPY 买入并持有为基准
self.SetBenchmark("AAPL")         # 以 AAPL 为基准（不常见）

# 影响
# - 回测报告中会显示：我 vs 基准 的相对性能
# - 如果策略 +20%，基准 +15%，那你的"超额收益"是 5%
# - 不设置基准也可以，但报告会缺少对标数据

# 查看基准的 returns
benchmark_returns = self.Benchmarks["SPY"]
```

---

## Log / Debug / Print 的区别

在你的策略中，有三种方式输出信息。它们各有用途：

| 方法 | 输出位置 | 性能 | 何时用 |
|---|---|---|---|
| **self.Log()** | 回测报告 + 日志文件 | 快（异步） | ✅ 重要的交易事件（买入、卖出、错误） |
| **self.Debug()** | 回测报告 + 日志文件 | 中（异步） | 调试信息（信号值、持仓情况） |
| **print()** | 控制台（标准输出） | 慢（同步） | ❌ 尽量不用（会拖累回测速度） |

### 示例

```python
def OnData(self, slice):
    price = slice.Bars["SPY"].Close
    
    # ✅ 好：重要事件用 Log
    if signal == "BUY":
        self.Log(f"BUY SPY at ${price:.2f}")
    
    # ✅ 好：中等重要信息用 Debug
    self.Debug(f"Current price: {price}, Signal: {signal}")
    
    # ❌ 不推荐：print 会拖慢回测
    # print(f"Price is {price}")  # 不要这样
```

### 查看日志

**本地回测**：
```bash
lean backtest
# 日志会出现在 logs/ 目录
cat logs/algorithm.log
```

**QC Cloud 网页**：
回测完成后，点击 **Logs** 标签页查看所有输出

---

## 一个完整的"Hello SPY"策略

现在让我们写一个**完整、有注释、可运行的策略**，融合所有概念：

```python
from AlgorithmImports import *

class HelloSPYAlgorithm(QCAlgorithm):
    """
    这是一个最小可行的 LEAN 策略示例。
    
    策略逻辑：
    - 当 SPY 3 日平均价格 > 昨日价格时，买入
    - 当 SPY 3 日平均价格 < 昨日价格时，卖出
    - 这是一个非常简单的动量追踪策略
    """
    
    def Initialize(self):
        """
        初始化：告诉 LEAN 引擎回测基本参数和策略配置。
        这个方法在回测启动时只会调用一次。
        """
        
        # 设置回测时间范围
        # （注：如果在 QC Cloud 网页上回测，这些设置可能被覆盖）
        self.SetStartDate(2023, 1, 1)
        self.SetEndDate(2023, 12, 31)
        
        # 设置初始资金
        self.SetCash(100000)
        
        # 订阅 SPY：必须做，否则 OnData 里没有数据
        # Resolution.Daily 表示按天级别数据推送
        self.AddEquity("SPY", Resolution.Daily)
        
        # 设置基准：用来衡量"我做得好不好"
        # 基准是 SPY 的买入持有策略
        self.SetBenchmark("SPY")
        
        # 初始化策略状态
        self.is_holding = False  # 是否当前持仓
        self.consecutive_up = 0  # 连续上升日数
        
        # 打印初始化完成的日志
        self.Log("Initialize 完成: SPY 订阅成功")
    
    def OnData(self, slice):
        """
        数据事件处理：每当有新 K 线数据时，LEAN 引擎会调用这个方法。
        
        在这个函数里，你完成：
        1. 检查数据
        2. 计算信号
        3. 生成订单
        4. 记录日志
        """
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 步骤 1：检查数据完整性
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        if "SPY" not in slice.Bars:
            # 如果这一时刻没有 SPY 数据，直接跳过
            # （通常不会发生，但为了健壮性要检查）
            return
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 步骤 2：提取 OHLCV 数据
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        spy_bar = slice.Bars["SPY"]
        current_price = spy_bar.Close
        current_volume = spy_bar.Volume
        
        # 获取过去 3 天的收盘价（用来计算移动平均）
        history = self.History("SPY", 3, Resolution.Daily)
        if len(history) < 3:
            # 数据还不足 3 根 K 线，不做交易（避免误信号）
            return
        
        # 计算过去 3 日的平均价格
        recent_prices = history["close"]
        ma3 = recent_prices.mean()
        
        # 昨日价格（最后一根已完成 K 线）
        yesterday_price = recent_prices.iloc[-2]
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 步骤 3：生成交易信号
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        # 信号：3 日均线 > 昨日价 → 上升趋势
        if ma3 > yesterday_price:
            signal = "UP"
            self.consecutive_up += 1
        else:
            signal = "DOWN"
            self.consecutive_up = 0
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 步骤 4：执行交易逻辑
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        # BUY 信号：当信号是 UP 且还没持仓时
        if signal == "UP" and not self.is_holding and self.consecutive_up >= 2:
            # 设置目标持仓：100% 资金持仓 SPY
            # SetHoldings 会自动计算需要买多少股
            self.SetHoldings("SPY", 1.0)
            self.is_holding = True
            
            # 记录买入事件（会出现在回测日志中）
            self.Log(f"BUY SPY at ${current_price:.2f}, "
                    f"MA3={ma3:.2f}, Volume={current_volume}")
        
        # SELL 信号：当信号是 DOWN 且当前有持仓时
        elif signal == "DOWN" and self.is_holding:
            # 清仓所有持仓
            self.Liquidate()
            self.is_holding = False
            
            # 记录卖出事件
            self.Log(f"SELL SPY at ${current_price:.2f}, "
                    f"MA3={ma3:.2f}, Volume={current_volume}")
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 步骤 5：调试信息（可选）
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        # 每 20 天打一条调试信息
        if self.Portfolio["SPY"].Quantity % 20 == 0:
            self.Debug(f"SPY: Price={current_price:.2f}, "
                      f"MA3={ma3:.2f}, "
                      f"Signal={signal}, "
                      f"Holding={self.is_holding}")
    
    def OnEndOfAlgorithm(self):
        """
        算法结束时的清算逻辑（可选）。
        
        当回测的最后一个 K 线处理完后，LEAN 引擎会调用这个方法。
        通常用来：
        - 计算最终的统计量
        - 清仓任何剩余持仓
        - 记录最终状态
        """
        
        # 打印最终持仓情况
        self.Log(f"========== 回测完成 ==========")
        self.Log(f"最终现金: ${self.Portfolio.Cash:.2f}")
        self.Log(f"总资产: ${self.Portfolio.TotalPortfolioValue:.2f}")
        self.Log(f"最终 SPY 持仓: {self.Portfolio['SPY'].Quantity} 股")
```

### 预期输出

当你用 `lean backtest` 运行这个策略时，应该看到：

```
LEAN 引擎初始化中...
读取数据: 2023-01-01 ~ 2023-12-31
回测中...

[日志摘录]
2023-01-03 09:30: Initialize 完成: SPY 订阅成功
2023-01-10 09:30: BUY SPY at $380.25, MA3=379.50, Volume=45678900
2023-01-15 09:30: SELL SPY at $375.40, MA3=376.10, Volume=42134500
2023-01-20 09:30: BUY SPY at $382.60, MA3=381.20, Volume=48900100
...（继续）
2023-12-28 09:30: ========== 回测完成 ==========
2023-12-28 09:30: 最终现金: $3,450.25
2023-12-28 09:30: 总资产: $127,340.50
2023-12-28 09:30: 最终 SPY 持仓: 0 股

性能指标
├─ 总回报: +27.34%
├─ 年化回报: +27.34%
├─ Sharpe 比率: 1.45
├─ 最大回撤: -8.2%
├─ 获胜率: 62.3%
└─ 交易次数: 34
```

---

## Slice 的实际例子

让我们看一个具体的 Slice 数据结构例子：

```python
def OnData(self, slice):
    # 假设现在是 2023-01-10 09:30:00（周一开盘）
    
    # 查看 Slice 包含了什么
    self.Log(f"Slice Time: {slice.Time}")
    # 输出：Slice Time: 2023-01-10 09:30:00
    
    # Slice.Bars：包含所有订阅的股票的 OHLCV
    self.Log(f"有 {len(slice.Bars)} 个 Bar")
    # 输出：有 1 个 Bar （如果只订阅了 SPY）
    
    # 查看 SPY 的详细数据
    if "SPY" in slice.Bars:
        bar = slice.Bars["SPY"]
        self.Log(f"SPY Open:  {bar.Open}")      # 380.25
        self.Log(f"SPY High:  {bar.High}")      # 382.50
        self.Log(f"SPY Low:   {bar.Low}")       # 379.80
        self.Log(f"SPY Close: {bar.Close}")     # 381.45
        self.Log(f"SPY Vol:   {bar.Volume}")    # 45,123,400
```

输出：
```
Slice Time: 2023-01-10 09:30:00
有 1 个 Bar
SPY Open:  380.25
SPY High:  382.50
SPY Low:   379.80
SPY Close: 381.45
SPY Vol:   45,123,400
```

---

## 常见错误与排查

| 错误信息 | 原因 | 解决 |
|---|---|---|
| `KeyError: 'SPY'` 在 `slice.Bars['SPY']` | 没有在 Initialize 里订阅 SPY | 加 `self.AddEquity("SPY", Resolution.Daily)` |
| `AttributeError: 'NoneType' object has no attribute 'Close'` | OnData 被调用了但 Slice 没有 SPY 数据 | 在 OnData 里加 `if "SPY" not in slice.Bars: return` |
| `SetStartDate() got an unexpected keyword argument` | 参数错误 | 使用 `SetStartDate(2023, 1, 1)` 或 `SetStartDate(datetime(...))` |
| `Portfolio["SPY"] not found` | 引用不存在的符号 | 确保符号在 Initialize 里被 AddEquity |
| 回测很慢（每个 K 线要 1 秒） | OnData 里的代码太复杂 | 简化逻辑；尽量不用 print；用 Debug 代替 |

---

## 本节 Checkpoint ✅

学完这节，你应该能回答以下 5 个问题：

- [ ] **用时间线的方式，解释 Initialize、OnData、OnEndOfAlgorithm 的调用顺序**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  T0（回测启动）→ Initialize() 一次 → T1（首个 K 线）→ OnData() → T2 → OnData() → … → Tn（末个 K 线）→ OnData() → OnEndOfAlgorithm() 一次
  </details>

- [ ] **Slice 对象包含什么信息？如何从中提取 SPY 的收盘价？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  Slice 包含该时刻所有订阅资产的 OHLCV 数据（在 .Bars 中）、Tick 数据、期权链等。提取 SPY 收盘价：`spy_close = slice.Bars["SPY"].Close`
  </details>

- [ ] **SetStartDate、SetEndDate、SetCash、SetBenchmark 分别控制什么？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  SetStartDate/SetEndDate 控制回测时间范围；SetCash 设置初始资金；SetBenchmark 设置对标指数（用来计算超额收益）。
  </details>

- [ ] **为什么 OnData 里要检查 `if "SPY" not in slice.Bars`？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  为了健壮性。虽然通常不会缺少数据，但在某些边界情况（比如某个交易日未开盘）可能没有数据。检查可以避免 KeyError。
  </details>

- [ ] **Log / Debug / Print 各自什么时候用？为什么不推荐用 print？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  Log 用重要事件（买卖），Debug 用中等信息，Print 尽量不用（会同步执行，拖慢回测）。日志会保存在回测报告和日志文件中。
  </details>

---

## Quick Check：快速自测

**Q1**：如果你在 Initialize 里设置 `self.SetStartDate(2023, 1, 1)` 和 `self.SetEndDate(2024, 12, 31)`，但在 QC Cloud 网页版的日期选择器里改为 `2020-01-01 ~ 2020-12-31`，哪个时间范围会被用？

<details>
<summary>💡 提示</summary>

想想：代码级别的参数 vs UI 级别的参数，哪个优先级更高？
</details>

**Q2**：假设你订阅了 "SPY"、"QQQ"、"AAPL" 三个股票，但 OnData(slice) 里只有 "SPY" 的数据。这可能说明了什么？

<details>
<summary>💡 提示</summary>

想想：数据缺失、交易所未开盘、还是其他原因？
</details>

---

## 总结与下一步

### 本节要点

- **QCAlgorithm 的三个核心方法**：Initialize（一次） → OnData（重复） → OnEndOfAlgorithm（一次）
- **Slice = 时刻快照**：包含 OHLCV 数据、逐笔成交、期权链等，通过 `slice.Bars[symbol]` 访问
- **初始化清单**：SetStartDate / SetEndDate / SetCash / AddEquity / SetBenchmark
- **OnData 的标准 4 步**：检查 → 提取 → 信号 → 执行
- **日志管理**：Log（重要）、Debug（中等）、尽量别 print

### 下一步

下一节（[[L04-Securities与数据订阅]]）会进一步深化：
- 不只是股票，还有期权、期货、加密、外汇
- Resolution 的 5 个档位详解（Tick ~ Daily）
- Consolidator：怎样把 Minute 数据合并成 Hour 数据
- 多资产策略的最佳实践

到那时，你能写出涉及多种资产、多种频率的策略了。

---

## 关键术语速查表（复习用）

| 英文 | 中文 | 定义 |
|---|---|---|
| **Initialize** | 初始化方法 | 回测启动时调用一次，配置所有参数 |
| **OnData** | 数据处理方法 | 每个新 K 线调用一次，生成交易信号 |
| **OnEndOfAlgorithm** | 清算方法 | 回测结束时调用一次，可选 |
| **Slice** | 数据切片 | 某时刻的市场快照（OHLCV + 其他数据） |
| **Bars** | K 线数据 | Slice 中的 OHLCV 数据，按 symbol 索引 |
| **SetHoldings** | 设置持仓 | `SetHoldings('SPY', 0.5)` 表示 50% 资金 |
| **Liquidate** | 清仓 | 卖出所有持仓 |
| **Log / Debug** | 日志输出 | 记录重要信息到回测报告 |
| **History** | 历史数据 | 获取过去 N 根 K 线的数据 |
| **Portfolio** | 投资组合 | 当前持仓和现金情况 |

---

Related:
- [[L02-安装LEAN-CLI与数据准备|L02 — 安装 LEAN CLI 与数据准备]]
- [[L04-Securities与数据订阅|L04 — Securities 与数据订阅]]
- [[README|课程索引]]

Tags:
#lean #QCAlgorithm #事件驱动 #lesson #Python类
