---
title: L04 Securities 与数据订阅
module: M1 基础
type: lesson
est_time: 80min
prerequisites: [[L01-LEAN概览与算法交易范式]], [[L03-QCAlgorithm基础]], 金融基础（资产类型）
updated: 2026-04-19
---

# L04 — Securities 与数据订阅

## 开篇故事：一个贪心的交易员

小王决定一次订阅"全世界的数据"来构建一个超级策略：

```python
def Initialize(self):
    for ticker in all_world_tickers:  # 假设 8000+ 只股票
        self.AddEquity(ticker, Resolution.Tick)  # 逐笔成交级别
    
    for crypto in all_cryptocurrencies:  # 100+ 种加密
        self.AddCrypto(crypto)
    
    for contract in all_futures:  # 1000+ 种期货
        self.AddFuture(contract)
```

**结果**？

1. **内存爆炸**：每个 Tick 都要存，数据量级 TB → 程序崩溃
2. **数据质量**：你买不起 Tick 级别的完整数据 → 回测结果虚假
3. **回测慢**：数据太多，计算 1 年回测要 10 小时 → 迭代拖累
4. **成本高**：高级数据需付费，订阅费 ￥万/月

**关键教训**：**少即是多。只订阅你真正需要的，按合适的频率。**

---

## Learning Objectives

**学完这一课，你将能够：**

1. ✅ **掌握 AddEquity / AddCrypto / AddOption / AddFuture / AddForex 的用法**，以及它们各自的特点
2. ✅ **理解 Resolution 的 5 档**：Tick / Second / Minute / Hour / Daily，各自的数据量、成本、适用场景
3. ✅ **设计一个 Consolidator**：把 Minute 级数据合并成 Hour，避免重复订阅
4. ✅ **对比不同 Resolution 的性能权衡**：回测速度 vs 信号精度
5. ✅ **选择 DataNormalizationMode**：理解前复权 / 后复权 / 原始价格的差异

---

## 直觉先行：数据频率的成本-收益权衡

### 类比：监控股价的方式

**Tick 级别**（逐笔成交）：
```
假设你用一个"高清摄像头"，每毫秒记录一次价格变化：
382.10 → 382.11 → 382.09 → 382.15 → ...

优点：没错过任何波动，能捕捉微观结构
缺点：
- 数据量太大（一支股票一天可能 100 万+ 笔）
- 需要专业数据供应商（成本高）
- 回测很慢
```

**Minute 级别**（分钟线）：
```
一个"每分钟拍照"的相机：
09:30 O:380.10 H:382.50 L:380.00 C:381.45 V:45M
09:31 O:381.50 H:382.80 L:381.20 C:381.90 V:42M
...

优点：
- 数据量适中（一支股票一天 ~390 根）
- 能捕捉短线波动（分钟级交易）
- 回测速度快（秒级完成）
缺点：
- 错过了 Tick 级的微观信息
```

**Daily 级别**（日线）：
```
一个"每天拍照"的相机：
2023-01-03 O:380.10 H:382.50 L:379.50 C:381.45 V:45.1M
2023-01-04 O:381.50 H:383.20 L:380.80 C:382.10 V:42.8M
...

优点：
- 数据量极小（一支股票一年 ~250 根）
- 完全免费（QC Cloud 提供）
- 回测很快（毫秒级）
- 易于理解和维护
缺点：
- 无法做日内交易
```

**选择标准**：
```
你的策略周期？     推荐的 Resolution
──────────────────────────────────
高频交易 (秒级)    → Tick / Second / Minute
日内交易 (分钟级)  → Minute / Hour
短线 (日间持仓)    → Minute 或 Hour
中短线 (周级)      → Hour / Daily
中长线 (月级+)     → Daily
```

---

## Securities：LEAN 支持的资产类型

LEAN 支持 5 大类资产，各有不同的订阅方法和特点。

```
┌─────────────────────────────────────────────────────┐
│         LEAN 资产生态                                │
├─────────────────────────────────────────────────────┤
│                                                     │
│  📈 股票 (Equity)                                   │
│     AddEquity("SPY", Resolution.Daily)             │
│     ✅ 美股、欧股、亚股 (高级数据)                   │
│     ✅ 免费数据 (美股)                               │
│     ⏱️  Tick ~ Daily                               │
│                                                     │
│  💰 加密 (Crypto)                                   │
│     AddCrypto("BTCUSD", Resolution.Hour)           │
│     ✅ 比特币、以太坊、主流币                         │
│     ✅ 24/7 交易                                    │
│     ⏱️  Minute ~ Daily                             │
│                                                     │
│  📊 期货 (Future)                                   │
│     AddFuture(Futures.Indices.SP500EMini)          │
│     ✅ 商品期货、股指期货                            │
│     ✅ 高杠杆                                       │
│     ⏱️  Tick ~ Daily                               │
│                                                     │
│  📞 期权 (Option)                                   │
│     AddOption("SPY")                               │
│     ✅ 看涨 / 看跌期权                               │
│     ✅ 策略组合 (Covered Call、Spread)               │
│     ⏱️  Minute ~ Daily                             │
│                                                     │
│  💱 外汇 (Forex)                                    │
│     AddForex("EURUSD", Resolution.Minute)          │
│     ✅ 主流汇率对 (EUR/USD, GBP/USD 等)              │
│     ✅ 24/5 交易                                    │
│     ⏱️  Tick ~ Hour                                │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## AddEquity：订阅股票

### 基本用法

```python
def Initialize(self):
    # 最简形式：默认 Daily 频率
    self.AddEquity("SPY")
    
    # 指定频率
    self.AddEquity("QQQ", Resolution.Minute)
    self.AddEquity("AAPL", Resolution.Hour)
    
    # 一次订阅多个
    for ticker in ["SPY", "QQQ", "IWM"]:
        self.AddEquity(ticker, Resolution.Daily)
```

### 股票来源与费用

| 数据来源 | 覆盖范围 | 费用 | 包含分辨率 |
|---|---|---|---|
| **QC US Equity (免费)** | 美国上市股票 ~8000 只 | ✅ 免费 | Daily + Minute |
| **QC US Equity (高级)** | 美国上市股票 + 高频 | 💰 付费 | Tick + Second + Minute |
| **其他交易所** | 欧洲、亚洲、加密 | 💰 按订阅购买 | 取决于提供商 |

### 示例：多资产美股组合

```python
def Initialize(self):
    # 科技股
    self.AddEquity("AAPL", Resolution.Daily)   # 苹果
    self.AddEquity("MSFT", Resolution.Daily)   # 微软
    self.AddEquity("NVDA", Resolution.Daily)   # 英伟达
    
    # 指数 ETF
    self.AddEquity("SPY", Resolution.Daily)    # 标普 500
    self.AddEquity("QQQ", Resolution.Daily)    # 纳斯达克 100
    self.AddEquity("IWM", Resolution.Daily)    # 罗素 2000
    
    # 设置基准为 SPY
    self.SetBenchmark("SPY")
```

---

## AddCrypto：订阅加密货币

### 基本用法

```python
def Initialize(self):
    # 比特币 USD 交易对
    self.AddCrypto("BTCUSD", Resolution.Hour)
    
    # 以太坊 USD
    self.AddCrypto("ETHUSD", Resolution.Minute)
    
    # 一些其他币种
    self.AddCrypto("XRPUSD")  # 默认 Daily
    self.AddCrypto("LTCUSD")
```

### 加密货币的特点

| 特点 | 说明 |
|---|---|
| **交易时间** | 24/7（不像股票只在交易所营业时间交易） |
| **流动性** | 比股票差（币安、Coinbase 等交易所规模不同） |
| **数据质量** | Minute 及以上较好，Tick 可能不完整 |
| **杠杆** | 支持，但风险极高 |
| **对接交易所** | Binance、Coinbase、Kraken、Interactive Brokers |

### 示例：加密策略

```python
def Initialize(self):
    self.SetStartDate(2022, 1, 1)
    self.SetEndDate(2023, 12, 31)
    self.SetCash(100000)
    
    # 订阅 BTC 和 ETH（小时级别，适合日间交易）
    self.AddCrypto("BTCUSD", Resolution.Hour)
    self.AddCrypto("ETHUSD", Resolution.Hour)
    
    # 加密没有"标准交易所"，所以用 BTC 作基准
    self.SetBenchmark("BTCUSD")

def OnData(self, slice):
    if "BTCUSD" in slice.Bars and "ETHUSD" in slice.Bars:
        btc_price = slice.Bars["BTCUSD"].Close
        eth_price = slice.Bars["ETHUSD"].Close
        
        # 简单策略：比值过高就减仓 BTC，增加 ETH
        ratio = btc_price / eth_price
        if ratio > 20:  # BTC 相对贵了
            self.SetHoldings("BTCUSD", 0.4)
            self.SetHoldings("ETHUSD", 0.6)
```

---

## AddOption：订阅期权链

### 基本用法

```python
def Initialize(self):
    # 订阅 SPY 的所有期权链（calls + puts，所有到期日）
    self.AddOption("SPY")
    
    # 订阅后，在 OnData 中可以访问 OptionChain
```

### 期权的复杂性

期权比股票复杂得多：
- **维度多**：每个 symbol 有多个 strike（执行价）× 多个 expiration（到期日）
- **数据量大**：1 支股票可能 50+ 个 strike × 10+ 个到期日 = 500+ 个合约
- **流动性**：远月期权、极度虚值期权可能没有成交
- **定价**：需要 Black-Scholes 等模型计算

### 期权策略例子：Covered Call

```python
class CoveredCallStrategy(QCAlgorithm):
    """
    Covered Call（备兑看涨）：
    1. 持有 100 股 SPY
    2. 卖出 1 份 SPY 看涨期权（比如 1 个月后到期）
    目的：获得期权费收入
    风险：股票被强行卖出（如果股价上涨）
    """
    
    def Initialize(self):
        self.SetStartDate(2023, 1, 1)
        self.SetEndDate(2023, 12, 31)
        self.SetCash(100000)
        
        self.AddEquity("SPY")
        self.AddOption("SPY")
    
    def OnData(self, slice):
        # 简化逻辑：只在 Initialize 时买股票
        if not self.Portfolio.Invested:
            self.SetHoldings("SPY", 0.5)  # 买 SPY
            self.Log("Bought SPY stock")
        
        # 如果有期权链，寻找合适的看涨期权来卖出
        if "SPY" in slice.OptionChains:
            chain = slice.OptionChains["SPY"]
            
            # 筛选看涨期权
            calls = [x for x in chain if x.Right == OptionRight.Call]
            
            if len(calls) > 0:
                # 选择：接近 SPY 现价 + 1 个月后到期的 call
                # （这是简化，实际需要更复杂的逻辑）
                call = calls[0]
                
                # 卖出 1 份看涨期权
                self.Sell(call.Symbol, 1)
                self.Log(f"Sold covered call: {call.Symbol}")
```

---

## AddFuture：订阅期货

### 基本用法

```python
def Initialize(self):
    # 标普 500 期货 (ES)
    self.AddFuture(Futures.Indices.SP500EMini, Resolution.Minute)
    
    # 原油期货 (CL)
    self.AddFuture(Futures.Commodities.CrudeOil, Resolution.Daily)
    
    # 黄金期货 (GC)
    self.AddFuture(Futures.Commodities.Gold)  # 默认 Daily
```

### 期货的特点

| 特点 | 说明 |
|---|---|
| **高杠杆** | 5-20 倍杠杆常见，爆仓风险高 |
| **到期交割** | 必须在到期前平仓，否则强制交割 |
| **数据复杂** | 需要处理"主力合约"切换、展期等 |
| **流动性** | 大部分期货流动性好（成交量大） |
| **成本** | 手续费比股票高 |

### 期货策略例子：股指套利（简化版）

```python
class FuturesArbStrategy(QCAlgorithm):
    """
    简化的期货交易策略：
    当 ES 期货价格 > SPY 股票价格时，做空期货 + 做多股票
    """
    
    def Initialize(self):
        self.SetStartDate(2023, 1, 1)
        self.SetEndDate(2023, 12, 31)
        self.SetCash(500000)  # 期货需要更多初始资金
        
        # 订阅股票
        self.AddEquity("SPY", Resolution.Minute)
        
        # 订阅期货
        self.AddFuture(Futures.Indices.SP500EMini, Resolution.Minute)
    
    def OnData(self, slice):
        if "SPY" not in slice.Bars:
            return
        
        # 获取 SPY 股票价格
        spy_price = slice.Bars["SPY"].Close
        
        # 获取 ES（标普期货）的最新价格
        # 注意：期货有多个合约（近月、次近月），需要选择
        for symbol in self.Portfolio.Keys:
            if symbol.SecurityType == SecurityType.Future:
                if "ES" in symbol.Value:
                    es_price = slice.Bars[symbol].Close
                    
                    # 简单逻辑：期货比股票贵，则做空期货，做多股票
                    if es_price > spy_price * 1.005:  # 期货贵 0.5%
                        self.SetHoldings(symbol, -0.5)  # 做空期货
                        self.SetHoldings("SPY", 0.5)     # 做多股票
```

---

## AddForex：订阅外汇

### 基本用法

```python
def Initialize(self):
    # EUR/USD 交易对
    self.AddForex("EURUSD", Resolution.Minute)
    
    # GBP/USD
    self.AddForex("GBPUSD", Resolution.Hour)
    
    # JPY/USD
    self.AddForex("JPYUSD", Resolution.Daily)
```

### 外汇的特点

| 特点 | 说明 |
|---|---|
| **交易时间** | 24/5 (周一 ~ 周五，周末休市) |
| **流动性** | 极好（外汇市场全球最大） |
| **杠杆** | 通常 50:1 ~ 200:1 |
| **点差** | 比股票期货的成本高（0.1-1 pip） |
| **对接经纪商** | Interactive Brokers（主要） |

### 外汇策略例子：利率差套利（简化版）

```python
class ForexCarryTrade(QCAlgorithm):
    """
    简化的套息交易（Carry Trade）：
    高利率货币（如 AUD）借贷资金，投到低利率货币
    """
    
    def Initialize(self):
        self.SetStartDate(2022, 1, 1)
        self.SetEndDate(2023, 12, 31)
        self.SetCash(100000)
        
        # 订阅高利率对：AUDUSD（澳元相对强）
        self.AddForex("AUDUSD", Resolution.Daily)
    
    def OnData(self, slice):
        if "AUDUSD" not in slice.Bars:
            return
        
        aud_price = slice.Bars["AUDUSD"].Close
        
        # 简化：如果 AUD 价格 > 某个水位，就增加持仓
        if aud_price > 0.67:
            self.SetHoldings("AUDUSD", 0.8)  # 持仓 80%
        elif aud_price < 0.64:
            self.Liquidate()  # 清仓
```

---

## Resolution 详解：数据频率的 5 档

```
┌────────────────────────────────────────────────────────────┐
│              Resolution（分辨率/频率）                      │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  Resolution.Tick（逐笔成交）                                │
│  ├─ 数据粒度: 每笔成交一条记录（毫秒级）                    │
│  ├─ 年数据量（单股）: ~100 万+                             │
│  ├─ 回测速度: ❌ 很慢（需要 10+ 小时）                    │
│  ├─ 费用: 💰💰💰 高级数据，需付费                         │
│  ├─ 用途: 高频交易、Market Microstructure 研究              │
│  └─ 示例: self.AddEquity("SPY", Resolution.Tick)          │
│                                                            │
│  Resolution.Second（秒线）                                 │
│  ├─ 数据粒度: 每秒 1 根 K 线                                │
│  ├─ 年数据量（单股）: ~250 万                               │
│  ├─ 回测速度: ❌ 慢（2~5 小时）                          │
│  ├─ 费用: 💰💰 付费                                       │
│  ├─ 用途: 极短线交易（10~60 秒周期）                       │
│  └─ 示例: self.AddForex("EURUSD", Resolution.Second)      │
│                                                            │
│  Resolution.Minute（分钟线）✅ 常用                        │
│  ├─ 数据粒度: 每分钟 1 根 K 线                              │
│  ├─ 年数据量（单股）: ~98 万（252 × 390）                  │
│  ├─ 回测速度: ✅ 快（1~10 分钟）                          │
│  ├─ 费用: 💰 部分免费（美股 Minute 免费）                 │
│  ├─ 用途: 日内交易、短线追踪                               │
│  └─ 示例: self.AddEquity("SPY", Resolution.Minute)        │
│                                                            │
│  Resolution.Hour（小时线）                                 │
│  ├─ 数据粒度: 每小时 1 根 K 线                              │
│  ├─ 年数据量（单股）: ~2000（252 × 8）                    │
│  ├─ 回测速度: ✅ 很快（秒级）                             │
│  ├─ 费用: ✅ 免费或低成本                                 │
│  ├─ 用途: 中短线（3~24 小时周期）                         │
│  └─ 示例: self.AddEquity("SPY", Resolution.Hour)          │
│                                                            │
│  Resolution.Daily（日线）✅ 默认/最常用                     │
│  ├─ 数据粒度: 每天 1 根 K 线                                │
│  ├─ 年数据量（单股）: ~250                                 │
│  ├─ 回测速度: ✅✅ 极快（毫秒级）                        │
│  ├─ 费用: ✅ 完全免费                                     │
│  ├─ 用途: 中长线（周级+）                                  │
│  └─ 示例: self.AddEquity("SPY")  // 默认 Daily            │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## Consolidator：数据合并（从高频到低频）

有时你需要多个时间周期的数据。比如：
- 想要 **Minute** 数据来快速反应，但也想要 **Hour** 数据来确认趋势
- 想要 **Daily** 数据做长线，**Minute** 数据做短线

**不推荐的做法**：订阅两次
```python
# ❌ 不推荐：订阅两个分辨率（数据重复，低效）
self.AddEquity("SPY", Resolution.Minute)   # 会订阅 390 个 Bar/天
self.AddEquity("SPY", Resolution.Hour)     # 再订阅 8 个 Bar/天
```

**推荐的做法**：Consolidator
```python
# ✅ 推荐：订阅一次（Minute），然后合并成 Hour
self.AddEquity("SPY", Resolution.Minute)

# 创建合并器：每 60 分钟生成 1 个 Hour K 线
hour_consolidator = TradeBarConsolidator(60)  # 60 分钟
hour_consolidator.DataConsolidated += self.OnHourBar
self.SubscriptionManager.AddConsolidator("SPY", hour_consolidator)

def OnHourBar(self, bar):
    """每当 Hour K 线生成时调用"""
    self.Log(f"Hour Bar: {bar.Close}")
```

### 完整的多周期例子

```python
class MultiTimeframeStrategy(QCAlgorithm):
    """
    多时间周期策略：
    - Minute 数据：检查短期趋势、快速进场
    - Hour 数据：确认中期趋势、止损位置
    """
    
    def Initialize(self):
        self.SetStartDate(2023, 1, 1)
        self.SetEndDate(2023, 12, 31)
        self.SetCash(100000)
        
        # 订阅 Minute
        self.AddEquity("SPY", Resolution.Minute)
        
        # 创建 Hour Consolidator（从 Minute 合并）
        self.hour_consolidator = TradeBarConsolidator(60)
        self.hour_consolidator.DataConsolidated += self.OnHourBar
        self.SubscriptionManager.AddConsolidator("SPY", self.hour_consolidator)
        
        # 创建 Daily Consolidator（从 Minute 合并）
        self.day_consolidator = TradeBarConsolidator(1440)  # 1440 分钟 = 1 天
        self.day_consolidator.DataConsolidated += self.OnDayBar
        self.SubscriptionManager.AddConsolidator("SPY", self.day_consolidator)
        
        # 存储各时间周期的数据
        self.minute_ma = []
        self.hour_ma = []
        self.day_ma = []
    
    def OnData(self, slice):
        """Minute 级别的数据处理"""
        if "SPY" not in slice.Bars:
            return
        
        price = slice.Bars["SPY"].Close
        self.minute_ma.append(price)
        
        # 保留最近 20 个 Minute
        if len(self.minute_ma) > 20:
            self.minute_ma.pop(0)
        
        minute_avg = sum(self.minute_ma) / len(self.minute_ma)
        
        # 短期信号：当前价格 > Minute MA
        if len(self.minute_ma) >= 20 and price > minute_avg:
            self.Log(f"Minute signal: BULLISH (price={price}, ma={minute_avg})")
    
    def OnHourBar(self, bar):
        """Hour 级别的数据处理（由 Consolidator 触发）"""
        self.hour_ma.append(bar.Close)
        
        if len(self.hour_ma) > 20:
            self.hour_ma.pop(0)
        
        hour_avg = sum(self.hour_ma) / len(self.hour_ma)
        
        self.Log(f"Hour Bar: Close={bar.Close}, MA20={hour_avg}")
    
    def OnDayBar(self, bar):
        """Day 级别的数据处理（由 Consolidator 触发）"""
        self.day_ma.append(bar.Close)
        
        if len(self.day_ma) > 20:
            self.day_ma.pop(0)
        
        day_avg = sum(self.day_ma) / len(self.day_ma)
        
        self.Log(f"Day Bar: Close={bar.Close}, MA20={day_avg}")
```

---

### SubscriptionManager 的去重机制（内部运作原理）

上面的例子中，我们对同一只股票（"SPY"）进行了**一次订阅**（`AddEquity("SPY", Resolution.Minute)`），然后添加了**两个 Consolidator**（Hour 和 Day）。

**关键问题**：为什么我们不用再次调用 `AddEquity("SPY", Resolution.Hour)` 或 `AddEquity("SPY", Resolution.Daily)`？

**答案**：SubscriptionManager 的**去重机制**。

```
LEAN 的数据订阅管理（内部流程）：

Initialize():
  │
  ├─ AddEquity("SPY", Resolution.Minute)
  │  └─ SubscriptionManager 注册：("SPY", Minute) → 向 QC Cloud 订阅
  │
  ├─ AddConsolidator("SPY", hour_consolidator)
  │  └─ SubscriptionManager 检查：("SPY", Minute) 已存在 ✓
  │     不重复订阅！只是在内存中注册"Hour Consolidator 的处理函数"
  │
  └─ AddConsolidator("SPY", day_consolidator)
     └─ SubscriptionManager 检查：("SPY", Minute) 已存在 ✓
        不重复订阅！只是注册"Day Consolidator 的处理函数"

运行时（OnData 被触发）：
  每根 Minute K 线来了 → Consolidator 自动合并
  → 每 60 分钟 → Hour K 线 → OnHourBar() 触发
  → 每 1440 分钟 → Day K 线 → OnDayBar() 触发
```

**三个关键点**：

1. **单一订阅源**：只从 QC Cloud 订阅**一份** Minute 数据流
2. **本地合并**：Minute 数据进来后，在本地（内存）合并成 Hour、Day
3. **事件触发**：当合并条件满足时，触发 `OnHourBar()` / `OnDayBar()` 回调

**如果错误的做法是什么样的？**

```python
# ❌ 错误做法：重复订阅（低效）
self.AddEquity("SPY", Resolution.Minute)    # 订阅 1
self.AddEquity("SPY", Resolution.Hour)      # 订阅 2
self.AddEquity("SPY", Resolution.Daily)     # 订阅 3

# SubscriptionManager 会注册三次，造成：
# - 网络开销 3 倍（下载三份数据）
# - 内存占用 3 倍
# - 回测速度下降 50%+

# 结果：回测报告会说 "Downloaded 3x data" 或内存爆炸
```

**正确的做法（推荐）**：

```python
# ✅ 推荐做法：订阅一次，用 Consolidator 合并
self.AddEquity("SPY", Resolution.Minute)        # 订阅 1
hour_cons = TradeBarConsolidator(60)
self.SubscriptionManager.AddConsolidator("SPY", hour_cons)
day_cons = TradeBarConsolidator(1440)
self.SubscriptionManager.AddConsolidator("SPY", day_cons)

# SubscriptionManager 去重机制：
# - 检测 ("SPY", Minute) 已存在
# - 不再订阅新数据
# - 只在本地内存中注册合并逻辑
# 结果：网络开销 1x，内存占用 1x，效率最优
```
```

---

## DataNormalizationMode：价格复权处理

当股票发生 **分拆、拆细、合并** 等公司行为时，历史价格需要调整。LEAN 提供了 3 种处理方式：

```python
self.AddEquity("SPY", 
               Resolution.Daily,
               dataNormalizationMode=DataNormalizationMode.Raw)  # 选择一种
```

### 三种模式对比

| 模式 | 中文 | 说明 | 何时用 |
|---|---|---|---|
| **Raw** | 原始价格 | 不做任何调整，显示原始成交价 | 期货、期权（没有分拆） |
| **Adjusted** | 后复权 | 调整历史数据，使所有价格基于最新分拆 | ✅ **最常用**（股票研究） |
| **SplitAdjusted** | 前复权 | 调整未来数据以匹配历史价格 | 少用（技术分析师偏好） |

### 实际例子

假设 AAPL 在 2020-08-31 发生 **4:1 分拆**（原来 1 股变 4 股）：

```
日期         原始价格    Adjusted    SplitAdjusted
2020-08-28   403.00      403.00      403.00 × 4 = 1612
2020-08-31   403.00      100.75      100.75
（分拆）
2020-09-01   121.00      121.00      121.00
```

**在回测中**：
```python
# ✅ 推荐：Adjusted（默认）
self.AddEquity("AAPL")  # 默认 Adjusted
# 这样你的历史价格始终是"可比的"（调整后）

# ❌ 不推荐（除非特殊原因）
self.AddEquity("AAPL", dataNormalizationMode=DataNormalizationMode.Raw)
# 这样会混淆 2020 年 8 月前后的价格，导致回测结果不可信
```

---

## 一个完整的多资产示例

```python
class DiversifiedPortfolioStrategy(QCAlgorithm):
    """
    多资产组合策略：
    - 股票：SPY, QQQ（日线）
    - 加密：BTC, ETH（小时线）
    - 期货：ES（分钟线，用 Consolidator 合并成小时线）
    """
    
    def Initialize(self):
        self.SetStartDate(2023, 1, 1)
        self.SetEndDate(2023, 12, 31)
        self.SetCash(500000)
        
        # 股票订阅（日线）
        self.AddEquity("SPY", Resolution.Daily)
        self.AddEquity("QQQ", Resolution.Daily)
        
        # 加密订阅（小时线）
        self.AddCrypto("BTCUSD", Resolution.Hour)
        self.AddCrypto("ETHUSD", Resolution.Hour)
        
        # 期货订阅（分钟线 → 用 Consolidator 合并）
        self.AddFuture(Futures.Indices.SP500EMini, Resolution.Minute)
        
        # 创建 ES 的小时线 Consolidator
        es_consolidator = TradeBarConsolidator(60)
        es_consolidator.DataConsolidated += self.OnESHourBar
        self.SubscriptionManager.AddConsolidator(
            self.Symbol("ES"),
            es_consolidator
        )
        
        self.SetBenchmark("SPY")
    
    def OnData(self, slice):
        """处理日线数据（股票）"""
        
        # 股票逻辑
        if "SPY" in slice.Bars and "QQQ" in slice.Bars:
            spy_price = slice.Bars["SPY"].Close
            qqq_price = slice.Bars["QQQ"].Close
            
            ratio = qqq_price / spy_price  # 科技 vs 大盘
            
            if ratio > 1.1:  # 科技强
                self.SetHoldings("QQQ", 0.6)
                self.SetHoldings("SPY", 0.4)
            elif ratio < 0.9:  # 科技弱
                self.SetHoldings("SPY", 0.6)
                self.SetHoldings("QQQ", 0.4)
        
        # 加密逻辑
        if "BTCUSD" in slice.Bars and "ETHUSD" in slice.Bars:
            btc = slice.Bars["BTCUSD"].Close
            eth = slice.Bars["ETHUSD"].Close
            
            if btc > 30000 and eth > 1800:  # 牛市信号
                self.SetHoldings("BTCUSD", 0.2)
                self.SetHoldings("ETHUSD", 0.2)
            else:
                self.Liquidate()  # 清仓加密
    
    def OnESHourBar(self, bar):
        """处理 ES 期货的小时线（由 Consolidator 触发）"""
        
        es_price = bar.Close
        
        if es_price > 4200:
            self.Log(f"ES strong: {es_price}")
        elif es_price < 4000:
            self.Log(f"ES weak: {es_price}")
```

---

## 常见错误与排查

| 错误 | 原因 | 解决 |
|---|---|---|
| `KeyError: 'SPY'` 在 `OnData` | 没订阅 SPY 或数据缺失 | 确保 Initialize 里有 `AddEquity("SPY")` |
| `Symbol not found` | 输入的代码有误 | 检查 ticker 拼写（如 "BTCUSD" 不是 "BTCUD"） |
| `Consolidator not triggered` | Consolidator 周期设置错误 | TradeBarConsolidator(60) 表示 60 分钟合并一次 |
| 回测数据不连续 | 国家假日、交易所休市 | 正常现象，LEAN 会跳过非交易日 |
| Minute 回测很慢 | 数据量太大 | 考虑换成 Hour 或 Daily，或缩小回测范围 |
| "Provider not found" 在 Tick/Second | 数据不可用 | Tick/Second 需付费订阅，改用 Minute 或 Hour |

---

## 本节 Checkpoint ✅

学完这节，你应该能回答以下 5 个问题：

- [ ] **列举 LEAN 支持的 5 大资产类型，以及各自的订阅方法**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  股票 AddEquity、加密 AddCrypto、期权 AddOption、期货 AddFuture、外汇 AddForex。
  </details>

- [ ] **Resolution 有 5 档，如何快速判断"应该用哪一档"？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  看策略的"持仓周期"：高频秒级→Tick/Minute，日内分钟级→Minute/Hour，中短线日级→Daily。默认用 Daily（免费、快速）。
  </details>

- [ ] **为什么不推荐同一个 symbol 订阅两个 Resolution？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  数据重复订阅低效，且 LEAN 内部会产生冲突。应该订阅一次（高频），然后用 Consolidator 合并到低频。
  </details>

- [ ] **Consolidator 的作用是什么？举个例子**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  Consolidator 把高频数据合并成低频。比如 TradeBarConsolidator(60) 把 Minute 数据每 60 个合并成 Hour K 线，避免重复订阅。
  </details>

- [ ] **DataNormalizationMode.Adjusted vs Raw，分别应该在什么场景用？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  Adjusted（后复权）用于股票回测，保证历史价格可比；Raw（原始）用于期货、期权（没有分拆）。
  </details>

---

## Quick Check：快速自测

**Q1**：如果你想同时追踪 SPY 的日线趋势和分钟线的短期波动，最高效的做法是？

<details>
<summary>💡 提示</summary>

想想：订阅两次？还是有更好的办法？（提示：Consolidator）
</details>

**Q2**：期权比股票复杂在哪些地方？为什么 Covered Call 策略的回测比简单股票策略难？

<details>
<summary>💡 提示</summary>

想想：期权有多少个维度的选择？每个选择对回测结果的影响？
</details>

---

## 总结与下一步

### 本节要点

- **5 大资产类型**：股票（AddEquity）、加密（AddCrypto）、期权（AddOption）、期货（AddFuture）、外汇（AddForex）
- **Resolution 5 档**：Tick / Second / Minute / Hour / Daily，按策略周期选择，默认 Daily（免费、快速）
- **Consolidator**：把高频数据合并成低频，避免重复订阅，提高回测效率
- **DataNormalizationMode**：股票用 Adjusted（后复权），期货期权用 Raw
- **多资产策略**：混合不同频率 + 不同资产类型，用 Consolidator 管理多个时间周期

### 下一步

下一讲（L05 - Indicators 与 RollingWindow，在后续模块）会进一步深化：
- 内置 20+ 个技术指标（SMA, RSI, Bollinger Bands 等）
- 自定义 Indicator：构建自己的信号
- RollingWindow：管理滑动窗口的历史数据

到那时，你能构建真正复杂的多周期、多指标的量化策略了。

---

## 附录：资产代码速查表

### 主要股票 Ticker（美股）

```
科技：AAPL MSFT NVDA GOOGL AMZN META TSLA
指数 ETF：SPY（标普 500）QQQ（纳斯达克 100）IWM（罗素 2000）
能源：XLE（能源 ETF）
金融：XLF（金融 ETF）
生医：XBI（生物技术 ETF）
```

### 加密货币

```
BTCUSD   - 比特币
ETHUSD   - 以太坊
XRPUSD   - 瑞波币
LTCUSD   - 莱特币
BCHUSD   - 比特币现金
```

### 期货符号

```
Futures.Indices.SP500EMini     - E-mini S&P 500
Futures.Indices.Nasdaq100EMini - E-mini Nasdaq 100
Futures.Commodities.Gold       - 黄金
Futures.Commodities.CrudeOil   - 原油
Futures.Commodities.Wheat      - 小麦
Futures.Currencies.EuroFX      - 欧元期货
```

### 外汇对

```
EURUSD  - 欧元 / 美元
GBPUSD  - 英镑 / 美元
JPYUSD  - 日元 / 美元
AUDUSD  - 澳元 / 美元
CHFUSD  - 瑞法 / 美元
```

---

Related:
- [[L03-QCAlgorithm基础|L03 — QCAlgorithm 基础]]
- [[README|课程索引]]

Tags:
#lean #Securities #Resolution #Consolidator #多资产 #lesson
