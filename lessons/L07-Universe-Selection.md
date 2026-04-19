---
title: L07 Universe Selection
type: lesson
module: M3 多资产与动态筛选
est_time: 60min
prerequisites: ["L04-Securities与数据订阅", "L06-订单与持仓管理"]
next: "L08-Algorithm-Framework五件套"
updated: 2026-04-19
---

# L07 — Universe Selection

## 开篇故事：从"我的三只股票"到"我的 500 只股票"

你是个基金经理。

**第 1 年（小作坊）**：自己精心挑选 3 只股票（Apple、Microsoft、Google）
```python
def Initialize(self):
    self.AddEquity("AAPL")
    self.AddEquity("MSFT")
    self.AddEquity("GOOG")
```

**第 2 年（规模化）**：投资者问"为什么不涵盖整个科技板块？"你决定交易所有美国科技股（400+ 只）
```python
def Initialize(self):
    for ticker in NASDAQ_TECH_STOCKS:  # 哪里来的列表？
        self.AddEquity(ticker)
    # ❌ 代码爆炸！
```

**第 3 年（聪明化）**："让我的算法自动筛选。每天开盘前，选出市值前 500、PE < 20 的股票"
```python
def Initialize(self):
    # 用 Universe，让 LEAN 自动干这件事
    self.AddUniverse(self.SelectCoarseUniverse, self.SelectFineUniverse)

def SelectCoarseUniverse(self, coarse):
    # 筛 1：市值 >= 5 亿美金，日均成交量 >= 500 万
    return [x.Symbol for x in coarse 
            if x.MarketCap > 500_000_000 and x.DollarVolume > 500_000_000]

def SelectFineUniverse(self, fine):
    # 筛 2：PE < 20，资产负债率 < 0.5
    return [x.Symbol for x in fine 
            if x.ValuationRatios.PERatio < 20 
            and x.CompanyReference.DebtToEquity < 0.5][:100]  # 只取前 100
```

**这节课，你学怎么从"写死几只股票"跳到"动态筛选 50~500 只股票"。**

---

## Learning Objectives

学完这节课，你能：

- [ ] 区分清楚 4 种 Universe：静态 / Coarse Universe / Fine Universe / Custom Universe
- [ ] 理解 Universe Selection 的触发时机（每个交易日开盘前 1 小时）和生命周期
- [ ] 用 Coarse Universe 快速筛市值 / 成交量（1500+ 只全美股）
- [ ] 用 Fine Universe 二次筛选基本面指标（P/E / PB / ROE 等 50+ 个）
- [ ] 写出一个完整的"市值前 50 + PE < 20"的筛选逻辑
- [ ] 理解 `AddUniverse` vs `SetUniverseSelection` 的区别，以及何时用 Scheduled Events

---

## 直觉：Universe 就像股票市场的"分类广告"

想象股票市场是一个巨大的人才市场：

```
┌──────────────────────────────────┐
│  全美股票市场（3500+ 只股票）    │
│  包括：垃圾股、僵尸企业、微盘股  │
└──────────────────────────────────┘
                ↓ 筛选 1：Coarse Universe
                  （市值 > 5 亿，日均成交量 > 500 万）
        ┌───────────────────────┐
        │ 大盘股池（~500 只）   │
        │  S&P500、纳斯达克100  │
        └───────────────────────┘
                ↓ 筛选 2：Fine Universe
                  （PE < 20，负债率 < 50%）
        ┌───────────────────────┐
        │ 优质大盘股（~50 只）  │
        │ 你真正要交易的股票    │
        └───────────────────────┘
```

**为什么分两阶段？**
- **Coarse**（第一关）：快速、数据少。只看市场数据（价格、成交量），秒级完成
- **Fine**（第二关）：精细、数据多。看财报（PE、ROE、负债），需要联网查基本面，较慢

---

## 核心概念：Universe Selection 的生命周期

```
每个交易日的时间线：

T = -1:00  (开盘前 1 小时，如 8:30am 美股开盘)
    ↓
    ┌──────────────────────────────────────────────────┐
    │ LEAN Universe Selection Pipeline                │
    │                                                   │
    │ Step 1: 调用 SelectCoarseUniverse()             │
    │         输入：所有美股的(Symbol, MarketCap, Vol)│
    │         输出：筛选后的 Symbol 列表 (~500)       │
    │                                                   │
    │ Step 2: 调用 SelectFineUniverse()               │
    │         输入：Coarse 筛选后的 symbols + 基本面数据│
    │         输出：最终 symbols (~50-100)            │
    │                                                   │
    │ Step 3: 对比当前持仓 vs 新 universe             │
    │         - 新股票：自动 AddEquity()              │
    │         - 去掉的股票：自动 RemoveSecurity()     │
    └──────────────────────────────────────────────────┘
    ↓
T = 0:00 (9:30am 美股开盘)
    ↓
    OnData() 被调用，开始交易逻辑
    （此时新的 securities 已可用）
    ↓
T = 16:00 (4:00pm 美股收盘)
    ↓
    明天 8:30am，Universe Selection 再执行一次
```

**关键点**：
- Universe Selection **每个交易日执行一次**，在开盘前 ~1 小时
- **不是每根 K 线执行**（太频繁）
- 筛选结果确定后，LEAN 自动 AddEquity / RemoveSecurity

---

## 核心 1：Coarse Universe（市值 + 成交量筛选）

Coarse Universe 是"第一关"，极速筛选。LEAN 提供了 **1500+ 美股**的市场数据：

```python
from QuantConnect.Data.UniverseSelection import CoarseFundamental

class CoarseUniverseExample(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        
        # 添加 Coarse Universe 选择器
        self.AddUniverse(self.SelectCoarseUniverse)
    
    def SelectCoarseUniverse(self, coarse):
        """
        coarse = 所有美股的 CoarseFundamental 对象列表
        
        CoarseFundamental 有以下属性：
        - .Symbol           : 股票代码 (e.g., "AAPL")
        - .MarketCap        : 市值（美金）
        - .DollarVolume     : 日均成交金额（美金）
        - .Price            : 当前价格
        - .Volume           : 当前成交量
        """
        
        # 筛选 1：市值 > 5 亿美金（去掉微盘股）
        mega_cap = [x for x in coarse if x.MarketCap > 500_000_000]
        
        # 筛选 2：日均成交量 > 500 万美金（去掉冷门股）
        liquid = [x for x in mega_cap if x.DollarVolume > 5_000_000]
        
        # 筛选 3：按市值降序，取前 500 只
        top_500 = sorted(liquid, 
                        key=lambda x: x.MarketCap, 
                        reverse=True)[:500]
        
        # 返回 Symbol 列表
        symbols = [x.Symbol for x in top_500]
        
        self.Log(f"Coarse Universe: 筛选出 {len(symbols)} 只股票")
        return symbols
```

**CoarseFundamental 属性速查**：

| 属性 | 类型 | 用途 |
|---|---|---|
| `Symbol` | object | 股票代码 |
| `MarketCap` | float | 市值（百万美金 × 1,000,000） |
| `DollarVolume` | float | 日均成交金额 |
| `Price` | float | 当前价格 |
| `Volume` | float | 当前成交量（股数） |
| `HasFundamentalData` | bool | 是否有基本面数据（用于 Fine Universe） |

**常见筛选条件**：

```python
def SelectCoarseUniverse(self, coarse):
    # 筛 1：有基本面数据的股票（准备进入 Fine 阶段）
    with_fundamental = [x for x in coarse if x.HasFundamentalData]
    
    # 筛 2：市值范围（中等市值股最有机会，不要超小盘也不要超大盘）
    mid_cap = [x for x in with_fundamental 
               if 1_000_000_000 <= x.MarketCap <= 50_000_000_000]
    
    # 筛 3：流动性（日成交 > 100 万美金）
    liquid = [x for x in mid_cap 
              if x.DollarVolume > 1_000_000]
    
    # 筛 4：价格范围（> $5 避免仙股）
    above_5 = [x for x in liquid if x.Price > 5]
    
    return [x.Symbol for x in above_5[:300]]
```

---

## 核心 2：Fine Universe（基本面筛选）

Fine Universe 是"第二关"，在 Coarse 的基础上，用财务指标进一步筛选。

LEAN 提供了 **50+ 个基本面指标**（来自财报）：

```python
from QuantConnect.Data.Fundamental import *

class FineUniverseExample(QCAlgorithm):
    def Initialize(self):
        self.AddEquity("SPY")
        # 先 Coarse，再 Fine
        self.AddUniverse(self.SelectCoarseUniverse, 
                        self.SelectFineUniverse)
    
    def SelectCoarseUniverse(self, coarse):
        # 第一关：快速筛市值 + 流动性
        return [x.Symbol for x in coarse 
                if x.MarketCap > 1_000_000_000 
                and x.DollarVolume > 5_000_000][:1000]
    
    def SelectFineUniverse(self, fine):
        """
        fine = SelectCoarseUniverse 返回的 symbols 的 Fundamentals
        
        Fundamentals 有以下属性：
        - .ValuationRatios.PERatio
        - .ValuationRatios.PBRatio
        - .ValuationRatios.DividendYield
        - .OperationRatios.ROE
        - .CompanyReference.DebtToEquity
        - .AssetClassification.MorningstarSectorCode
        - ... 等 50+ 个
        """
        
        # 筛 1：PE < 20（估值合理）
        low_pe = [x for x in fine 
                  if x.ValuationRatios.PERatio is not None 
                  and x.ValuationRatios.PERatio < 20]
        
        # 筛 2：ROE > 15%（盈利能力强）
        high_roe = [x for x in low_pe 
                    if x.OperationRatios.ROE is not None 
                    and x.OperationRatios.ROE > 0.15]
        
        # 筛 3：负债率 < 0.5（财务稳健）
        low_debt = [x for x in high_roe 
                    if x.CompanyReference.DebtToEquity is not None 
                    and x.CompanyReference.DebtToEquity < 0.5]
        
        # 筛 4：按市值排序，取前 50
        by_market_cap = sorted(low_debt, 
                              key=lambda x: x.MarketCap, 
                              reverse=True)[:50]
        
        self.Log(f"Fine Universe: 筛选出 {len(by_market_cap)} 只优质股")
        return [x.Symbol for x in by_market_cap]
```

**关键基本面指标表**：

| 指标 | 代码 | 范围 | 含义 |
|---|---|---|---|
| **P/E 比率** | `ValuationRatios.PERatio` | 0~50 | 越低越便宜；< 20 通常不贵 |
| **P/B 比率** | `ValuationRatios.PBRatio` | 0~10 | 净资产溢价；< 2 较为合理 |
| **股息率** | `ValuationRatios.DividendYield` | 0~10% | 越高越能分钱 |
| **ROE（股本回报）** | `OperationRatios.ROE` | -1~+1 | > 15% 说明赚钱能力强 |
| **ROA（资产回报）** | `OperationRatios.ROA` | -1~+1 | > 5% 资产利用率高 |
| **负债率** | `CompanyReference.DebtToEquity` | 0~5+ | 越低越安全；> 1 说明杠杆大 |
| **流动比率** | `OperationRatios.CurrentRatio` | 0~10 | > 1.5 短期偿债能力强 |
| **毛利率** | `OperationRatios.GrossMargin` | 0~100% | > 30% 说明商业模式强 |
| **净利率** | `OperationRatios.NetMargin` | 0~100% | > 10% 很好；> 5% 还不错 |
| **增长率（收入）** | `OperationRatios.RevenueGrowth` | -1~+1 | > 10% 增长中；< 0 衰退中 |

**Fundamentals 对象结构**（简化）：

```
Fundamentals
├── Symbol              # 股票代码
├── ValuationRatios     # 估值类
│   ├── PERatio         # P/E
│   ├── PBRatio         # P/B
│   ├── DividendYield   # 股息率
│   └── ...
├── OperationRatios     # 经营指标
│   ├── ROE             # 股本回报率
│   ├── ROA             # 资产回报率
│   ├── GrossMargin     # 毛利率
│   ├── NetMargin       # 净利率
│   └── ...
├── CompanyReference    # 公司基本信息
│   ├── DebtToEquity    # 负债率
│   ├── IndustryCode    # 行业代码
│   └── ...
└── AssetClassification # 资产分类
    ├── MorningstarSectorCode  # 晨星行业码
    └── ...
```

---

## 核心 3：完整的二层筛选例子（市值前 50 + PE < 20）

这是本节的 **核心代码示例**：

```python
class ValueScreeningStrategy(QCAlgorithm):
    """
    策略逻辑：
    1. 每天开盘前 1 小时，自动筛选"市值前 50 + PE < 20"的股票
    2. 用 SMA 金叉作为买卖信号
    3. SetHoldings 动态再平衡
    """
    
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        
        # 添加 Coarse + Fine Universe
        self.AddUniverse(self.SelectCoarseUniverse, 
                        self.SelectFineUniverse)
        
        # 参数
        self.SetWarmUp(50)
        self.portfolio_size = 50  # 持仓多少只股票
        self.weight_per_stock = 1.0 / self.portfolio_size  # 均等权重
        
        # 追踪上一次 universe 更新
        self.last_universe = []
    
    def SelectCoarseUniverse(self, coarse):
        """
        第一关：快速筛市值 + 流动性
        """
        # 有基本面数据 + 市值 > 5 亿 + 日成交 > 500 万
        filtered = [x for x in coarse 
                    if x.HasFundamentalData
                    and x.MarketCap > 500_000_000
                    and x.DollarVolume > 5_000_000]
        
        # 按市值降序，取前 500（为 Fine 阶段节省计算量）
        top_500_by_market = sorted(filtered, 
                                   key=lambda x: x.MarketCap, 
                                   reverse=True)[:500]
        
        self.Log(f"[Coarse] 筛选出 {len(top_500_by_market)} 只股票（Coarse 阶段）")
        return [x.Symbol for x in top_500_by_market]
    
    def SelectFineUniverse(self, fine):
        """
        第二关：基本面筛选
        """
        # 初始化合格列表
        qualified = []
        
        for fundamentals in fine:
            # 安全检查：字段是否存在
            if fundamentals.ValuationRatios.PERatio is None:
                continue
            if fundamentals.CompanyReference.DebtToEquity is None:
                continue
            
            # 筛选条件 1：PE < 20
            pe = fundamentals.ValuationRatios.PERatio
            if pe <= 0 or pe > 20:  # 负数 PE 说明没利润
                continue
            
            # 筛选条件 2：负债率 < 50%
            debt_ratio = fundamentals.CompanyReference.DebtToEquity
            if debt_ratio > 0.5:
                continue
            
            # 筛选条件 3：ROE > 10%（可选但推荐）
            if fundamentals.OperationRatios.ROE is not None:
                if fundamentals.OperationRatios.ROE < 0.10:
                    continue
            
            # 通过所有筛选
            qualified.append(fundamentals)
        
        # 按市值排序，取前 50
        top_50 = sorted(qualified, 
                       key=lambda x: x.MarketCap, 
                       reverse=True)[:50]
        
        symbols = [x.Symbol for x in top_50]
        self.last_universe = symbols
        
        self.Log(f"[Fine] 筛选出 {len(symbols)} 只优质股票")
        return symbols
    
    def OnData(self, slice):
        """
        交易逻辑：在筛选出的股票上实施 SMA 金叉策略
        """
        if self.IsWarmingUp:
            return
        
        # 对每只股票，检查 SMA 状态
        for symbol in self.last_universe:
            if symbol not in slice:
                continue
            
            # 获取或创建这只股票的 SMA
            if not hasattr(self, f'sma_{symbol.Value}'):
                setattr(self, f'sma_{symbol.Value}', 
                       self.SMA(symbol, 20))
            
            sma = getattr(self, f'sma_{symbol.Value}')
            
            if not sma.IsReady:
                continue
            
            price = slice[symbol].Close
            
            # 简单逻辑：价格 > SMA，则持仓均等权重
            if price > sma.Current.Value:
                if symbol not in [s[0] for s in self.Portfolio.keys() 
                                 if self.Portfolio[s].Quantity > 0]:
                    # 还没持仓这只，加入
                    self.SetHoldings(symbol, self.weight_per_stock)
            else:
                # 价格 < SMA，卖出
                self.Liquidate(symbol)
```

**预期输出**：
```
2020-01-01 08:30: [Coarse] 筛选出 500 只股票（Coarse 阶段）
2020-01-01 08:35: [Fine] 筛选出 48 只优质股票
2020-01-01 09:30: 开盘，OnData 开始执行
2020-01-01 10:00: 买入 AAPL, 权重 2.0%
2020-01-01 10:05: 买入 MSFT, 权重 2.0%
...
2020-01-02 08:30: [Coarse] 筛选出 500 只股票
2020-01-02 08:35: [Fine] 筛选出 45 只优质股票（昨天 48 只，今天有 3 只不合格了）
2020-01-02 09:30: 卖出 3 只不在新 universe 中的股票
           买入 新的 3 只
```

---

## 核心 4：Custom Universe（自定义数据源）

有时 Coarse + Fine 不够，你想用自己的数据源（如因子库、算法打分）：

```python
class CustomUniverseExample(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        
        # 用自定义函数返回 symbols
        self.AddUniverse(self.CustomSelection)
    
    def CustomSelection(self, date):
        """
        自定义 Universe
        
        date = 当前日期
        返回值 = Symbol 列表
        """
        
        # 例子 1：固定列表
        if date.month == 1:
            return ["AAPL", "MSFT", "GOOG"]  # 1 月交易科技股
        else:
            return ["XLV", "XLF"]  # 其他月份交易金融医疗
        
        # 例子 2：从外部文件读取
        # my_stocks = pd.read_csv("my_screened_stocks.csv")
        # return [Symbol.Create(ticker, AssetType.Equity, "USA") 
        #         for ticker in my_stocks['ticker']]
        
        # 例子 3：根据日期动态决定
        if date.weekday() == 0:  # 周一
            return ["SPY"]  # 周一只交易 SPY
        else:
            return ["QQQ"]  # 其他日期交易 QQQ
```

**何时用 Custom Universe**：
- 你有自己的因子库或打分模型
- 想交易特定行业（需要自己维护行业列表）
- 想按时间表动态改策略（如季节性策略）

---

## 核心 5：Scheduled Events（定时任务）

有时你想在特定时间执行某个函数（不是每根 K 线）：

```python
class ScheduledEventsExample(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        
        # 定时任务 1：每天 9:35am 打印账户状态
        self.Schedule.On(
            self.DateRules.EveryDay(self.symbol),       # 日期规则
            self.TimeRules.At(9, 35),                   # 时间规则（9:35）
            self.PrintAccountStatus
        )
        
        # 定时任务 2：每周一 15:30 重新平衡
        self.Schedule.On(
            self.DateRules.Every(DayOfWeek.Monday),
            self.TimeRules.At(15, 30),
            self.Rebalance
        )
        
        # 定时任务 3：每个月的第一个交易日 10:00 重新选股
        self.Schedule.On(
            self.DateRules.MonthStart(self.symbol),
            self.TimeRules.At(10, 0),
            self.SelectStocks
    
    def PrintAccountStatus(self):
        """9:35am 执行"""
        self.Log(f"账户总值: ${self.Portfolio.TotalPortfolioValue:,.2f}")
    
    def Rebalance(self):
        """周一 15:30 执行"""
        self.Log("重新平衡持仓...")
        # 重新平衡逻辑
    
    def SelectStocks(self):
        """月初 10:00 执行"""
        self.Log("重新选股...")
        # 选股逻辑
```

**DateRules（日期规则）**：
- `EveryDay(symbol)` / `EveryDay()` — 每个交易日
- `Every(DayOfWeek.Monday)` — 每周一
- `MonthStart(symbol)` — 每个月的第一个交易日
- `MonthEnd(symbol)` — 每个月的最后一个交易日
- `YearStart(symbol)` — 每年的第一个交易日

**TimeRules（时间规则）**：
- `At(hour, minute)` — 固定时间（24 小时制）
- `BeforeMarketClose(symbol, minutes)` — 收盘前 N 分钟
- `AfterMarketOpen(symbol, minutes)` — 开盘后 N 分钟

---

## 核心 6：Universe 变更时的持仓优先逻辑（反向 Universe）

某些情况下，你希望**当股票被踢出 Universe 时，不强平它们**，而是让已有持仓自然持有。这被称为"持仓优先逻辑（Position-First Universe）"。

### 场景：为什么需要持仓优先逻辑？

假设你用"PE < 20 的成长股"作为 Universe：
- **今天**：AAPL PE=18，在 Universe 中 → 买入，持仓
- **明天**：市场反应后，AAPL PE=21，被踢出 Universe → 持仓会被强平

**问题**：如果你的策略是"长期持有"而不是"日内追踪最新选股"，强平会很烦人。

### 解决方案：RemoveUniverseMember 回调

```python
class PositionFirstUniverseStrategy(QCAlgorithm):
    """
    持仓优先逻辑：
    1. 新股票进入 Universe → 按信号买入
    2. 股票被踢出 Universe → 不立即卖出，而是"持仓优先"
    3. 只有当股票触发止损 / 达到目标收益时，才卖出
    """
    
    def Initialize(self):
        self.SetStartDate(2020, 1, 1)
        self.SetEndDate(2021, 12, 31)
        self.SetCash(100000)
        
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        
        # 添加 Universe，并注册"被踢出"回调
        self.AddUniverse(self.SelectUniverse)
        
        # ← 关键：添加这个回调
        self.UniverseSettings.UniverseFilter.AddRemoveUniverseMember += \
            self.OnRemoveUniverseMember
        
        self.current_universe = []
        self.stop_loss_levels = {}  # 追踪每只股票的止损价
    
    def SelectUniverse(self, coarse):
        """筛选 Universe"""
        filtered = [x for x in coarse
                   if x.HasFundamentalData
                   and x.MarketCap > 500_000_000][:100]
        
        symbols = [x.Symbol for x in filtered]
        self.current_universe = symbols
        return symbols
    
    def OnRemoveUniverseMember(self, universe, symbol):
        """
        当股票被踢出 Universe 时调用
        
        重点：这里不自动卖出，而是改变策略
        """
        self.Log(f"{symbol} 被踢出 Universe，但持仓保留")
        
        # 选项 1：保留持仓，不做任何事
        # （LEAN 会自动停止订阅新数据，但已有持仓保持）
        
        # 选项 2：改为只执行止损逻辑
        if self.Portfolio[symbol].Invested:
            entry_price = self.Portfolio[symbol].AveragePrice
            self.stop_loss_levels[symbol] = entry_price * 0.95  # 5% 止损
            self.Log(f"设置 {symbol} 的止损价为 {self.stop_loss_levels[symbol]:.2f}")
    
    def OnData(self, slice):
        """交易逻辑"""
        
        # 逻辑 1：新增持仓
        for symbol in self.current_universe:
            if symbol not in slice:
                continue
            
            if symbol not in self.Portfolio or not self.Portfolio[symbol].Invested:
                # 买入信号（简单起见，只要在 Universe 中就买）
                self.SetHoldings(symbol, 0.02)  # 每只 2% 权重
                entry_price = slice[symbol].Close
                self.stop_loss_levels[symbol] = entry_price * 0.95
        
        # 逻辑 2：执行止损（包括已被踢出但仍持有的股票）
        for symbol, stop_price in list(self.stop_loss_levels.items()):
            if symbol not in slice:
                continue
            
            price = slice[symbol].Close
            
            if price <= stop_price:
                self.Liquidate(symbol)
                self.Log(f"止损卖出 {symbol}，价格 {price:.2f}，止损价 {stop_price:.2f}")
                del self.stop_loss_levels[symbol]
```

### 持仓优先 vs Universe 强平对比

| 场景 | 常规 Universe（强平） | 持仓优先（反向 Universe） |
|---|---|---|
| 股票被踢出 | 立即卖出，清空持仓 | 保留持仓，执行止损 |
| 使用场景 | 日内追踪最新选股 | 中长线持有，避免频繁换仓 |
| 回测性能 | 换手率高，成本高 | 换手率低，收益可能更高 |
| 复杂度 | 低，LEAN 自动处理 | 高，需要手工维护止损 |

---

## 架构图：Universe Selection + Scheduled Events 的完整流程

```
交易日开始
    ↓
T = -1:00 (开盘前 1 小时)
    ↓
    ┌─────────────────────────────────────┐
    │ AddUniverse() 被触发                │
    │  SelectCoarseUniverse() → 500 只    │
    │  SelectFineUniverse() → 50 只       │
    │  LEAN 自动同步持仓                   │
    │  (移除不在新 universe 的股票)       │
    │  (添加新 universe 的股票)           │
    └─────────────────────────────────────┘
    ↓
T = 9:30am (美股开盘)
    ↓
    ┌─────────────────────────────────────┐
    │ 如果有 Scheduled Events，执行       │
    │ 如：9:35am Schedule.On() 函数       │
    └─────────────────────────────────────┘
    ↓
    OnData(slice) 被调用（每根 K 线）
    ↓
T = 10:00am (可能有另一个 Schedule)
    ↓
    执行对应的 Schedule 函数
    ↓
T = 15:30 (下午 3:30)
    ↓
    执行周一的 Rebalance() 或其他
    ↓
T = 16:00 (美股收盘)
    ↓
    交易日结束
```

---

## 常见坑

### 坑 1：Fundamentals 字段为 None，导致崩溃

```python
# ❌ 错误
def SelectFineUniverse(self, fine):
    return [x for x in fine if x.ValuationRatios.PERatio < 20]
    # 如果 PERatio = None，比较会崩溃

# 改正：检查 None
def SelectFineUniverse(self, fine):
    return [x for x in fine 
            if x.ValuationRatios.PERatio is not None 
            and x.ValuationRatios.PERatio < 20]
```

---

### 坑 2：Fine Universe 返回的 symbols 太少（< 10）

```python
# ❌ 错误：筛选条件太严格
def SelectFineUniverse(self, fine):
    # 返回只有 3 只股票
    return [x for x in fine 
            if x.ValuationRatios.PERatio < 5  # 太严格
            and x.OperationRatios.ROE > 0.5   # 太严格
            and x.CompanyReference.DebtToEquity < 0.1]  # 太严格

# 改正：放宽条件，或取前 N
def SelectFineUniverse(self, fine):
    qualified = [x for x in fine 
                 if x.ValuationRatios.PERatio < 20
                 and x.OperationRatios.ROE > 0.10
                 and x.CompanyReference.DebtToEquity < 0.5]
    
    # 确保至少有 10 只
    if len(qualified) < 10:
        self.Log("警告：合格股票数 < 10，考虑放宽条件")
    
    return [x.Symbol for x in qualified[:50]]  # 最多返回 50 只
```

---

### 坑 3：被踢出 Universe 的股票，持仓没有平掉

```python
# ❌ 错误：LEAN 虽然会自动移除 Security，但不会自动卖出
# 假设你持有 AAPL，但明天 AAPL 被踢出 universe
# OnData 里可能还会收到 AAPL 的数据，但它不在 self.last_universe

# 改正：在 SelectFineUniverse 中主动平仓
def SelectFineUniverse(self, fine):
    symbols = [x.Symbol for x in ...]
    
    # 检查被踢出的股票，平仓
    for symbol in self.Portfolio.Keys:
        if symbol not in symbols and self.Portfolio[symbol].Quantity > 0:
            self.Liquidate(symbol)
            self.Log(f"平仓 {symbol}（被踢出 universe）")
    
    return symbols
```

---

### 坑 4：Universe 变化时，没有新的 SMA

```python
# ❌ 错误：假设你为每只股票维护一个 SMA
# 今天有 50 只 symbols，你为这 50 只创建 SMA
# 明天 universe 变到 49 只（1 只踢出，2 只新加），但你的 SMA 没更新

# 改正：使用 dict，动态添加 SMA
def OnData(self, slice):
    for symbol in self.last_universe:
        if not hasattr(self, 'smas'):
            self.smas = {}
        
        if symbol not in self.smas:
            self.smas[symbol] = self.SMA(symbol, 20)
        
        sma = self.smas[symbol]
        if sma.IsReady:
            # 交易逻辑
```

---

## Expected Output

运行一个"市值前 50 + PE < 20"的策略，应该看到：

```
2020-01-01 08:30: [Coarse] 筛选出 500 只股票（Coarse 阶段）
2020-01-01 08:35: [Fine] 筛选出 48 只优质股票
2020-01-01 08:35: 新增 AAPL, MSFT, GOOG, ...
2020-01-01 09:30: 开盘

2020-01-02 08:30: [Coarse] 筛选出 500 只股票（Coarse 阶段）
2020-01-02 08:35: [Fine] 筛选出 50 只优质股票
2020-01-02 08:35: 新增 TSLA
2020-01-02 08:35: 移除 BA（PE 从 18 升到 22）

2020-01-03 08:30: [Coarse] 筛选出 500 只股票（Coarse 阶段）
2020-01-03 08:35: [Fine] 筛选出 49 只优质股票
（无变化）

2020-02-03 10:00: 账户总值: $100,250.00
             现金: $150.00
             持仓 47 只股票，平均权重 2.1%
```

---

## Try It Yourself

### 实验 1：验证 Coarse Universe 的筛选结果

```python
class CoarseVerificationTest(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        self.AddUniverse(self.SelectCoarse)
        self.coarse_symbols = []
    
    def SelectCoarse(self, coarse):
        # 分别记录不同筛选阶段的数量
        all_stocks = len(coarse)
        
        with_fundamental = len([x for x in coarse if x.HasFundamentalData])
        large_cap = len([x for x in coarse if x.MarketCap > 1_000_000_000])
        liquid = len([x for x in coarse if x.DollarVolume > 5_000_000])
        
        self.Log(f"总数: {all_stocks}")
        self.Log(f"有基本面数据: {with_fundamental}")
        self.Log(f"市值 > 10 亿: {large_cap}")
        self.Log(f"日成交 > 500 万: {liquid}")
        
        filtered = [x for x in coarse 
                   if x.HasFundamentalData 
                   and x.MarketCap > 1_000_000_000
                   and x.DollarVolume > 5_000_000][:100]
        
        self.coarse_symbols = [x.Symbol for x in filtered]
        return self.coarse_symbols
```

---

### 实验 2：比较不同 PE 阈值的筛选结果

```python
class PEThresholdTest(QCAlgorithm):
    def Initialize(self):
        self.symbol = "SPY"
        self.AddEquity(self.symbol)
        self.AddUniverse(self.SelectCoarse, self.SelectFine)
    
    def SelectCoarse(self, coarse):
        return [x.Symbol for x in coarse 
                if x.HasFundamentalData 
                and x.MarketCap > 500_000_000][:500]
    
    def SelectFine(self, fine):
        # 用不同 PE 阈值统计
        pe_10 = [x for x in fine if x.ValuationRatios.PERatio is not None 
                                  and x.ValuationRatios.PERatio < 10]
        pe_15 = [x for x in fine if x.ValuationRatios.PERatio is not None 
                                  and x.ValuationRatios.PERatio < 15]
        pe_20 = [x for x in fine if x.ValuationRatios.PERatio is not None 
                                  and x.ValuationRatios.PERatio < 20]
        
        self.Log(f"PE < 10: {len(pe_10)} 只")
        self.Log(f"PE < 15: {len(pe_15)} 只")
        self.Log(f"PE < 20: {len(pe_20)} 只")
        
        return [x.Symbol for x in pe_20[:50]]
```

---

## Self-Check

学完这节课，能回答这些问题吗？

- [ ] Coarse Universe 和 Fine Universe 的执行顺序和触发时机是什么？
- [ ] 什么时候返回 `[]`（空列表）？
- [ ] Fundamentals 中有哪些常用的估值指标？
- [ ] 怎样避免 Fundamentals 字段为 None 导致的崩溃？
- [ ] Custom Universe 何时用？
- [ ] Scheduled Events 和 Universe Selection 有什么区别？

---

## 总结表

| 概念 | 记住这个 |
|---|---|
| **Coarse Universe** | 快速筛市值 + 流动性（1500+ 美股） |
| **Fine Universe** | 二阶筛基本面（P/E / ROE / 负债率等） |
| **Custom Universe** | 自定义数据源，按需求筛选 |
| **触发时机** | 每个交易日开盘前 ~1 小时 |
| **生命周期** | Coarse → Fine → 自动同步持仓 |
| **Scheduled Events** | 定时执行函数（不在 OnData 里） |
| **None 检查** | 所有 Fundamentals 字段都要 `is not None` |

---

## Next Lesson

现在你知道怎么动态筛选 50~500 只股票了。但如果想用**多个 alpha 因子、Portfolio Manager、风控、执行算法**呢？

下一节 **L08 — Algorithm Framework 五件套**，你学：
- **Alpha Model**：因子打分
- **Portfolio Construction**：权重优化（最小方差、最大 Sharpe 等）
- **Execution Model**：怎样优雅地下单（VWAP / TWAP 等）
- **Risk Management**：止损、最大回撤、单股集中度控制
- **Universe Selection Model**：整合进框架

这是 LEAN 算法工程的"高级形态"。

继续 [[L08-Algorithm-Framework五件套]] 吧！

---

## 扩展阅读

- [LEAN Universe Selection 官方文档](https://www.quantconnect.com/docs/v2/writing-algorithms/universes/equity)
- [Fundamental Data 完整列表](https://www.quantconnect.com/docs/v2/writing-algorithms/universes/equity)
- [Scheduled Events](https://www.quantconnect.com/docs/v2/writing-algorithms/scheduling-events)

Related:
- [[L06-订单与持仓管理]]
- [[L08-Algorithm-Framework五件套]]
- [[L09-回测分析与优化]]

Tags:
#lean #universe-selection #coarse-universe #fine-universe #fundamental-analysis #screening #pe-ratio #market-cap #scheduled-events
