---
title: L05 Indicators 与 RollingWindow
type: lesson
module: M2 交易基础设施
est_time: 50min
prerequisites: ["L04-Securities与数据订阅"]
next: "L06-订单与持仓管理"
updated: 2026-04-19
---

# L05 — Indicators 与 RollingWindow

## 开篇故事：医生的三种看病方式

你是一个医生。病人说"医生，我最近头疼"。你有三种方式回应：

1. **医学生做法**（最原始）：用手摸摸病人额头、看看眼睛，凭经验说"可能是感冒"
   - **对标 LEAN**：自己逐根 K 线写循环，维护 SMA/EMA 状态

2. **有经验的医生**（中等）：拿出血压计、体温计、血氧仪，快速测三个数据
   - **对标 LEAN**：用 `RollingWindow`，自己管理滑动窗口，定期更新

3. **现代医疗**（最优）：病人进门，一键全身检查（CT、验血、心电图）
   - **对标 LEAN**：用 LEAN 内置 **Indicator**，一行代码挂载，自动热启、自动更新、自动 IsReady

**这节课，你学第 3 种方式。** 

---

## Learning Objectives

学完这节课，你能：

- [ ] 理解 LEAN Indicator 的 4 层架构（名字 / 输入 / 计算过程 / IsReady 信号）
- [ ] 快速识别 20+ 内置 Indicator（趋势 / 振荡 / 波动率 / 成交量四类）
- [ ] 用 `self.SMA(symbol, period)` 自动挂载，vs 手动 `rolling_window.Update()` 的区别
- [ ] 理解 `SetWarmUp()` 与 `IsReady` 的生命周期（Why warm up？When ready？）
- [ ] 写出一个"多指标组合"的策略框架（SMA + RSI + MACD，同时监控三个信号）

---

## 直觉：从"手写平均线"到"按钮指标"

### 方式 1：最原始的 SMA（你来维护状态）

```python
class ManualSMAAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        self.prices = []  # 你来维护窗口
        self.period = 50
    
    def OnData(self, slice):
        # 每根 K 线手工计算 SMA
        bar = slice[self.symbol]
        self.prices.append(bar.Close)
        
        if len(self.prices) > self.period:
            self.prices.pop(0)  # 丢掉最老的
        
        if len(self.prices) == self.period:  # 才敢用
            sma = sum(self.prices) / self.period
            self.Log(f"SMA50: {sma:.2f}")
```

**问题**：
1. 自己管理列表，容易出 bug（数组越界、时区问题）
2. 没有内置 warm up，要手工判断 `len == period`
3. 无法拿到以前的值，只能用最新值

---

### 方式 2：用 RollingWindow（半自动）

```python
class RollingWindowSMAAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        self.price_window = RollingWindow[float](50)  # 滑动窗口
    
    def OnData(self, slice):
        self.price_window.Add(slice[self.symbol].Close)
        
        if self.price_window.IsReady:  # 内置判断！
            sma = sum(self.price_window) / len(self.price_window)
            self.Log(f"SMA50: {sma:.2f}")
```

**优势**：
- 自动判断 `IsReady`（窗口满了吗？）
- 能访问历史值：`self.price_window[0]`（最新）、`self.price_window[49]`（最老）

**劣势**：
- 还是要自己 Update（`Add`）
- 计算 SMA 的逻辑还是手工

---

### 方式 3：内置 Indicator（最优雅）

```python
class IndicatorSMAAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        equity = self.AddEquity(self.symbol)
        self.SetWarmUp(50)  # 一行！
    
    def OnData(self, slice):
        if self.IsWarmingUp:  # 自动热启判断
            return
        
        # 一行代码挂载 SMA！
        sma = self.SMA(self.symbol, 50)
        self.Log(f"SMA50: {sma.Current.Value:.2f}")
```

**为什么这是最优雅的？**
1. `self.SetWarmUp(50)` → LEAN 自动喂你 50 根 K 线，不交易
2. `self.SMA()` → 自动创建、自动更新、自动热启
3. 没有列表管理、没有 bug 隐患

---

## 核心架构：Indicator 的四层

```
┌─────────────────────────────────────────────────┐
│ 你的交易算法 (QCAlgorithm)                        │
│                                                  │
│ def OnData(slice):                              │
│     sma = self.SMA("SPY", 50)                  │ ← 第 1 层：名字/方法
│     self.Log(sma.Current.Value)                │
└──────────────────────┬──────────────────────────┘
                       │
                       ↓
    ┌──────────────────────────────────────┐
    │ 第 2 层：Indicator 名字 + 参数          │
    │                                       │
    │ SMA(symbol, period)                 │
    │ ↓  ↓                 ↓               │
    │ |  |                 └─ 20/50/200 周期
    │ |  └─ "SPY"/"QQQ"
    │ └─ Simple Moving Average
    └──────────────────────┬───────────────┘
                           │
                           ↓
    ┌──────────────────────────────────────┐
    │ 第 3 层：计算过程（自动，你看不到）   │
    │                                       │
    │ t=0: price=100, SMA=?   (warm up)   │
    │ t=1: price=101, SMA=?   (warm up)   │
    │ ...                                   │
    │ t=49: price=102, SMA=100.5 ✓ Ready  │
    │ t=50: price=103, SMA=100.6           │
    │ ...                                   │
    └──────────────────────┬───────────────┘
                           │
                           ↓
    ┌──────────────────────────────────────┐
    │ 第 4 层：IsReady / Current 信号        │
    │                                       │
    │ sma.IsReady → True/False             │
    │ sma.Current.Value → 100.52           │
    │ sma.Current.Time → 2022-01-01        │
    └──────────────────────────────────────┘
```

---

## LEAN Indicator 家族速查表

LEAN 内置 **50+ Indicator**。按用途分类：

### 趋势类（Trend Following）

| 指标 | 类名 | 参数 | 用途 |
|---|---|---|---|
| **SMA** | SimpleMovingAverage | period | 平滑趋势，最基础 |
| **EMA** | ExponentialMovingAverage | period | 更快响应，权重近期数据 |
| **DEMA** | DoubleExponentialMovingAverage | period | 双 EMA，更敏锐 |
| **TEMA** | TripleExponentialMovingAverage | period | 三 EMA |
| **WMA** | WeightedMovingAverage | period | 权重移动平均 |
| **Bollinger Bands** | BollingerBands | period, std_devs | 平均线 ± N 倍标准差（支阻位） |

**快速例子**：
```python
def Initialize(self):
    self.symbol = "SPY"
    self.AddEquity(self.symbol)
    
    # 趋势三剑客
    self.sma50 = self.SMA(self.symbol, 50)
    self.ema12 = self.EMA(self.symbol, 12)
    self.bb = self.BB(self.symbol, 20, 2)  # 20 周期，2 倍标准差

def OnData(self, slice):
    if not self.sma50.IsReady:
        return
    
    mid = self.bb.MiddleBand.Current.Value     # 中线（SMA）
    upper = self.bb.UpperBand.Current.Value    # 上轨
    lower = self.bb.LowerBand.Current.Value    # 下轨
    
    self.Log(f"BB: [{lower:.2f}, {mid:.2f}, {upper:.2f}]")
```

---

### 振荡类（Oscillator）

| 指标 | 类名 | 参数 | 用途 |
|---|---|---|---|
| **RSI** | RelativeStrengthIndex | period (14) | 0-100 超买/超卖（>70 超买，<30 超卖） |
| **MACD** | MovingAverageConvergenceDivergence | fast, slow, signal | 动量指标，MACD > Signal = 涨 |
| **Stochastic** | Stochastic | period, k_period, d_period | K%D 线，类似 RSI 但更快 |
| **ROC** | RateOfChange | period | 变化率，衡量动量 |
| **TRIX** | TRIX | period | 三重 EMA 变化率 |

**快速例子**：
```python
def Initialize(self):
    self.rsi = self.RSI(self.symbol, 14)
    self.macd = self.MACD(self.symbol, 12, 26, 9)

def OnData(self, slice):
    if not self.macd.IsReady:
        return
    
    rsi_val = self.rsi.Current.Value
    macd_val = self.macd.Current.Value        # MACD 主线
    signal_val = self.macd.Signal.Current.Value  # Signal 线
    
    if macd_val > signal_val and rsi_val < 70:
        self.SetHoldings(self.symbol, 1.0)  # 两个信号都看涨
    elif macd_val < signal_val or rsi_val > 70:
        self.Liquidate()
```

---

### 波动率类（Volatility）

| 指标 | 类名 | 参数 | 用途 |
|---|---|---|---|
| **ATR** | AverageTrueRange | period (14) | 真实波幅平均，衡量波动率；止损点位 |
| **Volatility** | StandardDeviation / AnnualizedVolatility | period | 标准差，衡量价格波动大小 |
| **Donchian** | Donchian | period | N 根 K 线高低点（突破信号） |

**快速例子**：
```python
def Initialize(self):
    self.atr = self.ATR(self.symbol, 14)
    self.donchian = self.Donchian(self.symbol, 20)

def OnData(self, slice):
    if not self.atr.IsReady:
        return
    
    close = self.Securities[self.symbol].Close
    atr_val = self.atr.Current.Value
    
    # 用 ATR 设动态止损
    self.stop_loss = close - 2 * atr_val
    self.Log(f"Close: {close:.2f}, ATR: {atr_val:.2f}, Stop Loss: {self.stop_loss:.2f}")
```

---

### 成交量类（Volume）

| 指标 | 类名 | 参数 | 用途 |
|---|---|---|---|
| **OBV** | OnBalanceVolume | — | 累积成交量方向 |
| **MFI** | MoneyFlowIndex | period | 资金流指数（0-100） |
| **AD** | AccumulationDistribution | — | 累积/派发指数 |
| **VWAP** | VolumeWeightedAveragePrice | period | 成交量加权平均价格 |

---

## 核心 1：SetWarmUp vs IsWarmingUp 生命周期

LEAN 有一个"热启"概念，很重要：

```
时间轴：

        warm up 期（不交易）        ← 交易期开始
        ↓                        ↓
        ┌─────────────────┬──────────────────
        │  K0  K1  K2 ... K49 │ K50  K51 K52 ...
        │  ↑                  │  ↑
        │  OnData 被调用      │  IsWarmingUp=False
        │  IsWarmingUp=True   │  指标 IsReady=True
        │  指标还在累积       │  现在才能交易
        └─────────────────┴──────────────────

问题：
- 如果你在 K0-K49 就开始交易（SMA 还不足 50 根），会炸
- LEAN 要求：让算法吞下前 N 根 K 线，自动喂给 Indicator，然后才让你用

解决：
SetWarmUp(n)  ← 告诉 LEAN："我要 n 根 K 线来热启"
IsWarmingUp   ← 在 OnData 里判断："现在还在热启吗？"
```

**代码示例**：

```python
class WarmUpExampleAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        
        # 最关键的一行！
        self.SetWarmUp(50)  # 需要 50 根 K 线热启
        
        self.sma = self.SMA(self.symbol, 50)
    
    def OnData(self, slice):
        # 第 1 步：检查热启状态
        if self.IsWarmingUp:
            self.Log(f"Bar {self.CurrentSlice.Count}: Warming up...")
            return  # 不交易！
        
        # 第 2 步：只有到这里，指标才准备好
        self.Log(f"Bar {self.CurrentSlice.Count}: SMA={self.sma.Current.Value:.2f}")
        
        if not self.Portfolio.Invested:
            self.SetHoldings(self.symbol, 1.0)

# 输出：
# Bar 1: Warming up...
# Bar 2: Warming up...
# ...
# Bar 50: Warming up...
# Bar 51: SMA=100.25  ← 第 51 根 K 线，IsWarmingUp=False，开始交易
```

**重点**：
- `SetWarmUp(50)` ≠ "等待 50 秒"，而是"自动喂 50 根 K 线给指标"
- 在热启期间，`OnData` 仍然被调用，但 `IsWarmingUp=True`
- 你要在 `OnData` 里手工 `if self.IsWarmingUp: return`

### Indicator Warmup 时序图（可视化）

下面是一张完整的 Indicator 生命周期时序图，展示从"初始化"到"可用"的每一步：

```mermaid
sequenceDiagram
    participant Market as 市场数据流
    participant Engine as LEAN 引擎
    participant Indicator as SMA(50)
    participant Algorithm as OnData 方法

    Note over Market,Algorithm: Initialize() 调用
    Engine->>Engine: SetWarmUp(50)
    Engine->>Engine: self.SMA("SPY", 50)
    Note over Indicator: SMA 对象创建，但 IsReady=False

    Note over Market,Algorithm: 热启期开始（50 根 K 线）
    
    Market->>Engine: K 线 #1 到达
    Engine->>Indicator: Update(100.00)
    Indicator->>Indicator: 累积中... (1/50)
    Engine->>Algorithm: OnData() 触发
    Algorithm->>Algorithm: if IsWarmingUp: return
    Note over Algorithm: 不交易，静默等待

    Market->>Engine: K 线 #2 到达
    Engine->>Indicator: Update(101.50)
    Indicator->>Indicator: 累积中... (2/50)
    Engine->>Algorithm: OnData() 触发
    Algorithm->>Algorithm: IsWarmingUp=True, return

    Note over Market,Algorithm: ... (第 3~49 根 K 线，重复上述过程)

    Market->>Engine: K 线 #50 到达（临界点）
    Engine->>Indicator: Update(102.30)
    Indicator->>Indicator: SMA 计算完成！(50/50)
    Indicator->>Indicator: IsReady = True
    Engine->>Algorithm: OnData() 触发
    Algorithm->>Algorithm: IsWarmingUp 仍=True（还要再等）
    Note over Algorithm: 第 50 根 K 线：仍不交易

    Note over Market,Algorithm: 热启期结束
    
    Market->>Engine: K 线 #51 到达（第一个真实交易 K 线）
    Engine->>Indicator: Update(103.10)
    Indicator->>Indicator: SMA 更新为 101.95
    Engine->>Algorithm: OnData() 触发
    Algorithm->>Algorithm: IsWarmingUp=False ✓
    Algorithm->>Algorithm: sma.IsReady=True ✓
    Algorithm->>Algorithm: 可以交易了！SetHoldings(...)
    Note over Algorithm: 第 51 根 K 线：第一个交易决策

    Market->>Engine: K 线 #52 到达
    Engine->>Indicator: Update(103.50)
    Engine->>Algorithm: OnData() 触发
    Algorithm->>Algorithm: IsWarmingUp=False
    Algorithm->>Algorithm: 交易逻辑继续...
```

**关键时刻标记**：

| K 线号 | 事件 | IsWarmingUp | sma.IsReady | OnData 操作 |
|---|---|---|---|---|
| 1~50 | 热启中 | `True` | `False` | `return`（不交易） |
| 51~N | 热启完成 | `False` | `True` | 正常交易逻辑 |

---

## 核心 2：自动挂载 vs 手动维护（三种方式对比）

### 方式 A：完全自动（最推荐）

```python
def Initialize(self):
    self.symbol = "SPY"
    self.AddEquity(self.symbol)
    self.SetWarmUp(50)  # 热启
    
    # 自动创建 + 自动更新 + 自动 IsReady
    self.sma = self.SMA(self.symbol, 50)

def OnData(self, slice):
    if self.IsWarmingUp:
        return
    
    if self.sma.IsReady:  # 理论上这里总是 True（因为 SetWarmUp=50）
        self.Log(f"SMA: {self.sma.Current.Value}")
```

**LEAN 干了什么**：
1. 看到 `self.SMA(...)` 调用
2. 自动创建 SMA Indicator 对象
3. 挂载到算法的事件流（每根 K 线自动 Update）
4. 在 `SetWarmUp` 期间自动累积，到 K50 时 `IsReady=True`

---

### 方式 B：手动维护（需要细粒度控制时）

有时你想：
- 对不同 symbol 用不同周期
- 手工控制 Update 时机（比如在特定时间更新）
- 访问指标的中间状态

```python
from QuantConnect.Indicators import SimpleMovingAverage

def Initialize(self):
    self.symbol = "SPY"
    self.AddEquity(self.symbol)
    
    # 手工创建 Indicator 对象
    self.sma = SimpleMovingAverage(50)
    self.bar_count = 0

def OnData(self, slice):
    bar = slice[self.symbol]
    
    # 手工 Update
    self.sma.Update(bar.EndTime, bar.Close)
    self.bar_count += 1
    
    # 手工判断 IsReady
    if self.bar_count >= 50:
        self.Log(f"SMA: {self.sma.Current.Value}")
```

**何时用**：
- 指标需要特殊的输入（比如 High/Low，不只是 Close）
- 需要在不同分辨率上计算（1min vs daily）
- 研究指标的数学细节

---

### 方式 C：RollingWindow（介于两者之间）

```python
def Initialize(self):
    self.symbol = "SPY"
    self.AddEquity(self.symbol)
    
    self.price_window = RollingWindow[float](50)

def OnData(self, slice):
    self.price_window.Add(slice[self.symbol].Close)
    
    if self.price_window.IsReady:
        sma = sum(self.price_window) / 50
        self.Log(f"SMA: {sma:.2f}")
        
        # RollingWindow 的优势：能访问历史值
        self.Log(f"当前: {self.price_window[0]}, 50 根前: {self.price_window[49]}")
```

**何时用**：
- 想自己定制计算逻辑，但需要自动的滑动窗口管理

---

## 比较表

| 维度 | 自动挂载 | RollingWindow | 手动创建 |
|---|---|---|---|
| 代码长度 | ⭐⭐ 最短 | ⭐⭐⭐ 中等 | ⭐⭐⭐⭐ 最长 |
| 学习曲线 | ⭐⭐ 简单 | ⭐⭐⭐ 中等 | ⭐⭐⭐⭐⭐ 陡 |
| 灵活性 | ⭐⭐⭐ 中等 | ⭐⭐⭐⭐ 高 | ⭐⭐⭐⭐⭐ 最高 |
| 自动热启 | ✅ | ❌ 需手工判断 | ❌ 需手工判断 |
| 访问历史 | ❌ 只有当前值 | ✅ | ✅ |
| 推荐场景 | 快速原型 / 回测 | 自定义指标 | 复杂交易逻辑 |

**建议**：新手用方式 A（自动挂载）。

---

## 核心 3：多指标组合框架

真实策略不会只用一个指标。这里是一个"SMA + RSI + MACD"的完整框架：

```python
class MultiIndicatorStrategy(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        equity = self.AddEquity(self.symbol, Resolution.Daily)
        
        # 热启：最长指标周期 = 26（MACD slow）
        self.SetWarmUp(26)
        
        # 趋势
        self.sma_fast = self.SMA(self.symbol, 20)
        self.sma_slow = self.SMA(self.symbol, 50)
        
        # 动量
        self.rsi = self.RSI(self.symbol, 14)
        self.macd = self.MACD(self.symbol, 12, 26, 9)
        
        self.trades = 0
    
    def OnData(self, slice):
        if self.IsWarmingUp:
            return
        
        # 检查所有指标是否都准备好
        if not (self.sma_fast.IsReady and self.rsi.IsReady and self.macd.IsReady):
            self.Debug("指标还未准备")
            return
        
        price = self.Securities[self.symbol].Close
        sma_fast = self.sma_fast.Current.Value
        sma_slow = self.sma_slow.Current.Value
        rsi_val = self.rsi.Current.Value
        macd_val = self.macd.Current.Value
        signal_val = self.macd.Signal.Current.Value
        
        # 信号 1：SMA 金叉（20 > 50）
        sma_bullish = sma_fast > sma_slow
        
        # 信号 2：RSI 未超卖（> 30）
        rsi_ok = rsi_val > 30
        
        # 信号 3：MACD 走正（> Signal）
        macd_bullish = macd_val > signal_val
        
        # 综合信号
        if sma_bullish and rsi_ok and macd_bullish:
            if not self.Portfolio.Invested:
                self.SetHoldings(self.symbol, 0.95)
                self.trades += 1
                self.Log(f"BUY #{self.trades}: SMA={sma_fast:.2f}, RSI={rsi_val:.0f}, MACD={macd_val:.4f}")
        
        # 反向信号：卖出
        if (not sma_bullish) or (rsi_val > 70):
            if self.Portfolio.Invested:
                self.Liquidate()
                self.Log(f"SELL: RSI={rsi_val:.0f}, 触发超卖或 SMA 死叉")
```

**输出示例**：
```
2020-01-15: BUY #1: SMA=130.45, RSI=55, MACD=0.0234
2020-02-10: SELL: RSI=75, 触发超卖或 SMA 死叉
2020-02-20: BUY #2: SMA=135.67, RSI=48, MACD=0.0156
...
```

---

## 核心 4：Indicator 的 Current 属性

所有 LEAN Indicator 都有一个 `Current` 属性，存储最新的值和时间：

```python
indicator = self.SMA(self.symbol, 50)

# Current 是一个 IndicatorDataPoint 对象
print(indicator.Current.Value)   # 指标值（float）
print(indicator.Current.Time)    # 更新时间（datetime）

# 对于有多条线的指标（如 MACD、BB）
macd = self.MACD(self.symbol, 12, 26, 9)
macd.Current.Value      # MACD 主线
macd.Signal.Current.Value  # Signal 线
macd.Histogram.Current.Value  # MACD - Signal（柱状图）

bb = self.BB(self.symbol, 20, 2)
bb.MiddleBand.Current.Value   # 中线（SMA）
bb.UpperBand.Current.Value    # 上轨
bb.LowerBand.Current.Value    # 下轨
```

---

## Pitfalls（常见坑）

### 坑 1：没有 SetWarmUp，指标从 K1 就开始用

```python
# ❌ 错误
def Initialize(self):
    self.symbol = "SPY"
    self.AddEquity(self.symbol)
    # 忘记 SetWarmUp！
    self.sma = self.SMA(self.symbol, 50)

def OnData(self, slice):
    # 在第 1-49 根 K 线，sma.IsReady=False
    # 你可能不小心用了未就绪的指标
    if self.sma.IsReady:
        self.SetHoldings(self.symbol, 1.0)  # 第 50 根 K 线才执行
```

**改正**：
```python
def Initialize(self):
    self.SetWarmUp(50)  # 关键！
    self.sma = self.SMA(self.symbol, 50)

def OnData(self, slice):
    if self.IsWarmingUp:  # 先检查热启状态
        return
    # 从 K51 开始，指标肯定就绪
```

---

### 坑 2：SetWarmUp 值小于最长指标周期

```python
# ❌ 错误
def Initialize(self):
    self.SetWarmUp(20)  # 只热启 20 根
    
    self.sma = self.SMA(self.symbol, 50)  # 需要 50 根！
    self.macd = self.MACD(self.symbol, 12, 26, 9)  # 需要 26 根

def OnData(self, slice):
    if self.IsWarmingUp:
        return
    
    # K21 时，sma 才有 20 个数据，还缺 30 个
    # sma.IsReady 仍然 False，但 IsWarmingUp 已经 False
```

**改正**：
```python
def Initialize(self):
    # SetWarmUp = max(50, 26) = 50
    self.SetWarmUp(50)  # 或用所有指标的最大周期
    
    self.sma = self.SMA(self.symbol, 50)
    self.macd = self.MACD(self.symbol, 12, 26, 9)
```

---

### 坑 3：在热启期间尝试交易

```python
# ❌ 错误
def OnData(self, slice):
    if self.sma.IsReady:  # 依赖指标的 IsReady
        self.SetHoldings(self.symbol, 1.0)  # 可能在热启期间执行！

# 更好的做法
def OnData(self, slice):
    if self.IsWarmingUp:
        return  # 先挡掉热启期
    
    if self.sma.IsReady:  # 现在安全
        self.SetHoldings(self.symbol, 1.0)
```

---

### 坑 4：混淆不同 symbol 的指标

```python
# ❌ 错误：两只股票，但只创建了一个 SMA
def Initialize(self):
    self.symbols = ["AAPL", "MSFT"]
    for sym in self.symbols:
        self.AddEquity(sym)
    
    self.sma = self.SMA(self.symbols[0], 50)  # 只有 AAPL 的

def OnData(self, slice):
    for symbol in self.symbols:
        if self.sma.IsReady:
            # MSFT 用了 AAPL 的 SMA，逻辑错误！
            self.Log(f"{symbol}: SMA={self.sma.Current.Value}")

# 改正：为每只股票创建独立指标
def Initialize(self):
    self.symbols = ["AAPL", "MSFT"]
    self.sma = {}
    
    for sym in self.symbols:
        self.AddEquity(sym)
        self.sma[sym] = self.SMA(sym, 50)

def OnData(self, slice):
    for symbol in self.symbols:
        if self.sma[symbol].IsReady:
            self.Log(f"{symbol}: SMA={self.sma[symbol].Current.Value}")
```

---

## Expected Output

运行一个"SMA 金叉"策略（参考上面的多指标框架），应该看到：

```
2020-01-15 09:31:00: Warming up...
2020-01-16 09:31:00: Warming up...
...
2020-02-12 09:31:00: Warming up...
2020-02-13 09:31:00: Warming up...
2020-02-14 09:31:00: 指标还未准备
2020-02-14 09:31:00: BUY #1: SMA=127.45, RSI=52, MACD=0.0156
2020-03-10 09:31:00: SELL: RSI=72, 触发超卖或 SMA 死叉
2020-03-20 09:31:00: BUY #2: SMA=132.67, RSI=48, MACD=0.0234
...

End of file. Processing complete.
```

关键点：
- 前 ~26 根 K 线全是 "Warming up"
- K27 后，指标就绪，开始交易逻辑
- 每次交易都记录了三个指标值

---

## Try It Yourself

### 实验 1：验证 SetWarmUp + IsWarmingUp 的生命周期

创建一个脚本：
```python
class WarmUpLifecycleTest(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        self.SetWarmUp(10)
        self.sma = self.SMA(self.symbol, 10)
        self.bar = 0
    
    def OnData(self, slice):
        self.bar += 1
        self.Log(f"Bar {self.bar}: IsWarmingUp={self.IsWarmingUp}, SMA.IsReady={self.sma.IsReady}")
```

**你应该看到**：
- Bar 1-10: `IsWarmingUp=True, SMA.IsReady=False`
- Bar 11+: `IsWarmingUp=False, SMA.IsReady=True`

---

### 实验 2：比较三个 SMA 的金叉/死叉

```python
class SMACrossoverTest(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        self.SetWarmUp(200)
        
        self.sma20 = self.SMA(self.symbol, 20)
        self.sma50 = self.SMA(self.symbol, 50)
        self.sma200 = self.SMA(self.symbol, 200)
    
    def OnData(self, slice):
        if self.IsWarmingUp or not self.sma200.IsReady:
            return
        
        v20 = self.sma20.Current.Value
        v50 = self.sma50.Current.Value
        v200 = self.sma200.Current.Value
        
        # 检查金叉（20 > 50 > 200）和死叉
        if v20 > v50 > v200:
            self.Log(f"Gold Cross: 20={v20:.2f} > 50={v50:.2f} > 200={v200:.2f}")
        elif v20 < v50 < v200:
            self.Log(f"Death Cross: 20={v20:.2f} < 50={v50:.2f} < 200={v200:.2f}")
```

---

## 常见误区与解决方案（三段式深度诊断）

### 误区 1：没有设置 SetWarmUp，Indicator 返回 0

**症状**：
```
日志输出：
  14:30: SMA50 = 0.00（第 1 根 K 线）
  14:31: SMA50 = 0.00（第 2 根 K 线）
  ...
  14:50: SMA50 = 380.45（终于不是 0 了）

为什么前 50 根 K 线的 SMA 都是 0？
```

**根因链**：
```
原因 1：OnData 从第 1 根 K 线就开始调用
    ↓
原因 2：但 Indicator 需要 50 个数据点才能算出 SMA
    ↓
原因 3：前 49 根 K 线，SMA 的窗口还没满
    ↓
原因 4：没有 SetWarmUp，就会在这 49 根 K 线上交易（用 0 值决策）
    ↓
原因 5：导致错误的交易信号
```

**对策**：
```python
# ❌ 错误：没有 SetWarmUp
class BadAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.AddEquity("SPY")
        self.sma50 = self.SMA("SPY", 50)  # 没有 SetWarmUp！
    
    def OnData(self, slice):
        # 第 1-49 根 K 线时，sma50.Current.Value = 0
        if self.sma50.Current.Value > 380:  # 用 0 比较！bug
            self.MarketOrder("SPY", 100)

# ✅ 正确：设置 SetWarmUp
class GoodAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.AddEquity("SPY")
        self.SetWarmUp(50)  # 告诉 LEAN：喂我 50 根 K 线
        self.sma50 = self.SMA("SPY", 50)
    
    def OnData(self, slice):
        if self.IsWarmingUp:  # IsWarmingUp 自动检查
            return  # 跳过热启期，不交易
        
        # 从第 51 根 K 线开始，sma50 一定有效
        if self.sma50.Current.Value > 380:
            self.MarketOrder("SPY", 100)
```

---

### 误区 2：SetWarmUp 值设得太小

**症状**：
```
设置：SetWarmUp(50)
但我有 3 个指标：
  - SMA50（需要 50 个）
  - RSI(14)（需要 14 个）
  - MACD（需要 26+9=35 个）

结果：MACD 还在热启，就开始交易了
```

**根因链**：
```
原因 1：SetWarmUp 的值是"全局"的预热期
    ↓
原因 2：如果设 50，表示"前 50 根 K 线不交易"
    ↓
原因 3：但 MACD 需要 26 个周期计算，再用 9 个计算信号线
    ↓
原因 4：实际需要 26 + 9 = 35 个，但我们只设了 50（刚好够）
    ↓
原因 5：如果有其他长周期指标（200 日 SMA），需要 200 个！
    ↓
原因 6：SetWarmUp(50) 不够，导致 200 日 SMA 在第 100-200 根 K 线时还是 0
```

**对策**：
```python
# ❌ 错误：SetWarmUp 太小
class BadAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.AddEquity("SPY")
        self.SetWarmUp(50)  # 太小！
        
        self.sma50 = self.SMA("SPY", 50)    # 需要 50 根
        self.sma200 = self.SMA("SPY", 200)  # 需要 200 根！
        self.macd = self.MACD("SPY", 12, 26, 9)  # 需要 26+9=35 根
    
    def OnData(self, slice):
        if self.IsWarmingUp:  # 只跳过前 50 根
            return
        
        # 从第 51 根开始
        # sma50 可用 ✓
        # sma200 还是 0（需要 200 根）❌
        # macd 可用 ✓

# ✅ 正确：SetWarmUp 要 >= 所有指标最大周期
class GoodAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.AddEquity("SPY")
        
        # 方式 1：显式计算最大周期
        max_period = 200  # 最长的指标周期
        self.SetWarmUp(max_period)
        
        self.sma50 = self.SMA("SPY", 50)
        self.sma200 = self.SMA("SPY", 200)
        self.macd = self.MACD("SPY", 12, 26, 9)
    
    def OnData(self, slice):
        if self.IsWarmingUp:
            return  # 前 200 根不交易
        
        # 从第 201 根开始，所有指标都保证有效
        if self.sma50.IsReady and self.sma200.IsReady and self.macd.IsReady:
            # 安全地使用所有指标
            pass
```

---

### 误区 3：Indicator 不知何时 IsReady，导致 bug

**症状**：
```
AttributeError: 'SimpleMovingAverage' object has no attribute 'Current'
或
ValueError: Trying to get Value of indicator that's not ready
```

**根因链**：
```
原因 1：直接访问 `indicator.Current.Value` 不检查 IsReady
    ↓
原因 2：在热启期间，Indicator 还没有有效值
    ↓
原因 3：Current 对象存在，但 Value 是 None 或 undefined
    ↓
原因 4：访问时引发异常
```

**对策**：
```python
# ❌ 错误：不检查 IsReady
class BadAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.SetWarmUp(50)
        self.sma50 = self.SMA("SPY", 50)
    
    def OnData(self, slice):
        # 直接用，没检查！
        price = self.sma50.Current.Value
        if price > 380:  # 在热启期间会 crash！
            self.MarketOrder("SPY", 100)

# ✅ 正确：先检查 IsReady
class GoodAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.SetWarmUp(50)
        self.sma50 = self.SMA("SPY", 50)
    
    def OnData(self, slice):
        # 方式 1：用 IsWarmingUp
        if self.IsWarmingUp:
            return  # 热启期直接返回，不会执行下面的代码
        
        # 到这里，Indicator 一定就绪了
        price = self.sma50.Current.Value
        if price > 380:
            self.MarketOrder("SPY", 100)
        
        # 方式 2：或者用 IsReady（更明确）
        if not self.sma50.IsReady:
            return
        
        # 现在肯定有值了
        price = self.sma50.Current.Value
```

---

### 误区 4：多个 Symbol 的 Indicator 互相干扰

**症状**：
```
策略对 3 只股票运行：SPY、QQQ、TLT

日志输出：
  SPY SMA50 = 410.2
  QQQ SMA50 = 380.1
  TLT SMA50 = 99.0
  
但突然：
  TLT SMA50 = 410.2  ← 错了！TLT 的 SMA 应该 < 100，怎么变成 410？
```

**根因链**：
```
原因 1：用的是 self.SMA("SPY", 50)，指定了 symbol
    ↓
原因 2：但如果在循环里重复调用，或者多个 symbol 共用一个 self.sma_indicator
    ↓
原因 3：后面的 symbol 会覆盖前面的
    ↓
原因 4：导致 TLT 的指标被 SPY 的值覆盖
```

**对策**：
```python
# ❌ 错误：共用一个 Indicator 变量
class BadAlgorithm(QCAlgorithm):
    def Initialize(self):
        for symbol in ["SPY", "QQQ", "TLT"]:
            self.AddEquity(symbol)
        
        # 错误！只有最后一个 symbol 的指标被保存
        for symbol in ["SPY", "QQQ", "TLT"]:
            self.sma = self.SMA(symbol, 50)  # self.sma 被覆盖 3 次！
    
    def OnData(self, slice):
        # self.sma 只代表 TLT 的 SMA，SPY 和 QQQ 的都丢了
        price = self.sma.Current.Value  # 这是 TLT 的吗？还是哪只？

# ✅ 正确：每个 Symbol 独立保存
class GoodAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.symbols = ["SPY", "QQQ", "TLT"]
        for symbol in self.symbols:
            self.AddEquity(symbol)
        
        # 方式 1：用字典存储
        self.sma_dict = {}
        for symbol in self.symbols:
            self.sma_dict[symbol] = self.SMA(symbol, 50)
    
    def OnData(self, slice):
        for symbol in self.symbols:
            sma = self.sma_dict[symbol]
            price = sma.Current.Value
            self.Log(f"{symbol} SMA50 = {price:.2f}")
        
        # 方式 2：或者用 self.Indicators
        for symbol in self.symbols:
            # LEAN 的 Indicators 自动按 symbol 分组
            if symbol in self.Indicators:
                sma = self.Indicators[symbol].SMA(50)
                price = sma.Current.Value
                self.Log(f"{symbol} SMA50 = {price:.2f}")
```

---

### 误区 5：从 Indicator 访问历史值时混乱

**症状**：
```
想要"前一根 K 线的 SMA"，但：
  self.sma.Current.Value    → 当前值 ✓
  self.sma[1]               → 前一根值？报错！
  self.sma.Previous.Value   → 前一根值？也没有这个属性
```

**根因链**：
```
原因 1：Indicator 没有 Previous 或者 [index] 访问
    ↓
原因 2：只有 RollingWindow 才能访问历史值
    ↓
原因 3：如果想要 Indicator 的历史，需要自己维护 RollingWindow
    ↓
原因 4：或者用 History() 调用重新计算
```

**对策**：
```python
# ❌ 错误：企图直接访问 Indicator 历史
class BadAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.SetWarmUp(50)
        self.sma50 = self.SMA("SPY", 50)
    
    def OnData(self, slice):
        if self.IsWarmingUp:
            return
        
        current = self.sma50.Current.Value
        previous = self.sma50[1]  # ❌ 报错！Indicator 没有 [index]
        
        # 或者
        previous = self.sma50.Previous.Value  # ❌ 也报错！

# ✅ 正确方式 1：用 RollingWindow 包装 Indicator
class GoodAlgorithm1(QCAlgorithm):
    def Initialize(self):
        self.SetWarmUp(50)
        self.sma50 = self.SMA("SPY", 50)
        self.sma_window = RollingWindow[float](5)  # 保存最近 5 个 SMA 值
    
    def OnData(self, slice):
        if self.IsWarmingUp:
            return
        
        self.sma_window.Add(self.sma50.Current.Value)
        
        if self.sma_window.IsReady:
            current = self.sma_window[0]      # 最新
            previous = self.sma_window[1]     # 前一根
            two_bars_ago = self.sma_window[2] # 前两根
            
            # 比较当前和前一根 SMA，判断是否有交叉
            if previous < current:  # SMA 上升
                self.Log("SMA trending up")

# ✅ 正确方式 2：用 History 重新计算
class GoodAlgorithm2(QCAlgorithm):
    def Initialize(self):
        self.SetWarmUp(50)
        self.AddEquity("SPY")
    
    def OnData(self, slice):
        if self.IsWarmingUp:
            return
        
        # 获取最近 5 根 K 线的历史数据
        history = self.History("SPY", 5, Resolution.Daily)
        
        # 对历史数据计算 SMA
        closes = history['close'].values
        sma_current = sum(closes[-5:]) / min(5, len(closes))
        sma_previous = sum(closes[-6:-1]) / min(5, len(closes))
        
        if sma_previous < sma_current:
            self.Log("SMA trending up")
```

---

## Self-Check

学完这节课，能回答这些问题吗？

- [ ] Indicator 的 4 层架构是什么？
- [ ] SetWarmUp vs IsWarmingUp 的区别是什么？
- [ ] 为什么 SetWarmUp 值应该 >= 所有指标的最大周期？
- [ ] RollingWindow 和自动 Indicator 的主要区别（访问历史值）？
- [ ] MACD 有几条线？分别是什么？
- [ ] 如何为多只 symbol 维护独立的指标？

---

## 总结表

| 概念 | 记住这个 |
|---|---|
| **Indicator 挂载** | `self.SMA/EMA/RSI(symbol, period)` 自动创建 + 更新 |
| **热启** | `SetWarmUp(n)` → 前 n 根 K 线自动喂给指标，不交易 |
| **就绪检查** | `IsWarmingUp=False` 时，`IsReady=True` |
| **多指标策略** | SetWarmUp=max(所有周期)；逐个检查 IsReady；综合信号 |
| **指标家族** | 趋势(SMA/EMA/BB) / 振荡(RSI/MACD) / 波动(ATR/Donchian) / 成交量(OBV/MFI) |
| **Current 属性** | `.Current.Value` 当前值，`.Current.Time` 更新时间 |

---

## Next Lesson

现在你知道怎么用指标了。但指标只是信号。**怎么根据信号下单、管理持仓、防止爆仓？**

下一节 **L06 — 订单与持仓管理**，你学：
- 5 种订单类型（Market / Limit / Stop / StopLimit / MarketOnClose）
- 订单生命周期（Submitted → Filled / Canceled）
- OnOrderEvent 回调处理部分成交
- Portfolio 和 Securities 对象（查询持仓、成本均价、未实现盈亏）
- `SetHoldings / Liquidate` 的幕后逻辑

继续 [[L06-订单与持仓管理]] 吧！

---

## 扩展阅读

- [LEAN Indicator 官方文档](https://www.quantconnect.com/docs/v2/writing-algorithms/indicators/indicator-reference)
- [Indicator 源码（GitHub）](https://github.com/QuantConnect/Lean/tree/master/Indicators)
- [RollingWindow 用法](https://www.quantconnect.com/docs/v2/writing-algorithms/rolling-windows)

Related:
- [[L04-Securities与数据订阅]]
- [[L06-订单与持仓管理]]
- [[L07-Universe-Selection]]

Tags:
#lean #indicators #technical-analysis #warm-up #moving-averages #rsi #macd #bollinger-bands
