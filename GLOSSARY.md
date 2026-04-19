---
title: LEAN 课程术语表
type: glossary
updated: 2026-04-19
---

# LEAN 量化交易术语表

> 本术语表汇总课程中出现的 **45+ 核心 LEAN 概念**，按分类组织，包含英中对照、一句解释和首次出现位置。
>
> **使用方法**：用 Ctrl+F 搜索术语或中文解释；点击链接跳到相关 Lesson。

---

## 快速索引

| 分类 | 术语数 | 代表术语 |
|------|-------|---------|
| [核心对象](#核心对象) | 8 | QCAlgorithm, Slice, Resolution |
| [数据与订阅](#数据与订阅) | 7 | AddEquity, Consolidator, Universe |
| [订单与执行](#订单与执行) | 8 | MarketOrder, LimitOrder, Liquidation |
| [指标与分析](#指标与分析) | 6 | Indicator, RollingWindow, Warm Up |
| [Framework](#framework) | 5 | Alpha Model, Portfolio Model, Risk Model |
| [优化与回测](#优化与回测) | 5 | Parameter Optimization, Walk-Forward, Sharpe |
| [实盘部署](#实盘部署) | 6 | Brokerage, Live Trading, ObjectStore |

---

## 核心对象

### QCAlgorithm
**英文**：QCAlgorithm | **中文**：量化算法类  
**定义**：LEAN 框架中的基础类，用户自定义的算法都需继承此类，包含所有交易、数据、日志等方法。  
**首次出现**：[[lessons/L03-QCAlgorithm基础|L03]] | [[labs/Lab01-你的第一只SMA交叉策略|Lab01]]

```python
class MyAlgorithm(QCAlgorithm):
    def Initialize(self): ...
    def OnData(self, slice): ...
```

---

### Slice
**英文**：Slice | **中文**：数据切片  
**定义**：OnData 回调函数的参数，包含某一时刻（通常是一根 K 线）的所有行情数据、订单成交信息等；是事件驱动的核心数据容器。  
**首次出现**：[[lessons/L03-QCAlgorithm基础|L03]]

**结构示例**：
```
Slice
├── Bars（K线数据）
│   └── ["SPY"]: TradeBar(open, high, low, close, volume)
├── Ticks（Tick级数据）
├── OptionChains（期权链）
└── Dividends, Splits（公司事件）
```

---

### Initialize
**英文**：Initialize | **中文**：初始化方法  
**定义**：OnData 之前被调用的方法，用于设置回测参数（时间、现金、订阅、指标等），只执行一次。  
**首次出现**：[[lessons/L03-QCAlgorithm基础|L03]]

```python
def Initialize(self):
    self.SetStartDate(2020, 1, 1)
    self.SetCash(100000)
    self.AddEquity("SPY", Resolution.Daily)
```

---

### OnData
**英文**：OnData | **中文**：数据回调方法  
**定义**：每接收一个 Slice（通常是每个 bar 结束时）都被调用的事件处理方法；是策略逻辑的主体。  
**首次出现**：[[lessons/L03-QCAlgorithm基础|L03]]

```python
def OnData(self, slice):
    if "SPY" in slice.Bars:
        price = slice["SPY"].Close
        self.SetHoldings("SPY", 1.0)
```

---

### Resolution
**英文**：Resolution | **中文**：K 线周期/分辨率  
**定义**：数据时间粒度；LEAN 支持 Daily, Hour, Minute, Second, Tick 等多种分辨率。  
**首次出现**：[[lessons/L04-Securities与数据订阅|L04]]

**常用值**：
```
Resolution.Tick      # 逐笔数据
Resolution.Second    # 1 秒
Resolution.Minute    # 1 分钟
Resolution.Hour      # 1 小时
Resolution.Daily     # 日线（默认）
```

---

### Security
**英文**：Security | **中文**：证券/标的  
**定义**：代表某个可交易的对象（股票、期货、期权等）；订阅后可在 Slice 中获取其行情数据。  
**首次出现**：[[lessons/L04-Securities与数据订阅|L04]]

```python
self.AddEquity("SPY")              # 添加股票
self.AddCrypto("BTCUSD")           # 添加加密货币
self.AddOption("SPY")              # 添加期权
```

---

### Universe
**英文**：Universe | **中文**：证券宇宙/筛选集合  
**定义**：动态筛选可交易证券的规则集；使策略能适应不断变化的市场（如定期更新成分股）。  
**首次出现**：[[lessons/L07-Universe-Selection|L07]]

**三类 Universe**：
- **Coarse**：仅基于交易量、价格的快速筛选
- **Fine**：基于财务数据的精细筛选
- **Custom**：自定义规则的灵活筛选

---

### Portfolio
**英文**：Portfolio | **中文**：投资组合  
**定义**：算法持有的所有头寸、现金和损益的聚合视图；通过 `self.Portfolio` 访问。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

```python
self.Portfolio.Cash              # 当前现金
self.Portfolio["SPY"].Quantity   # SPY 持股数
self.Portfolio["SPY"].UnrealizedPNL  # SPY 未实现损益
self.Portfolio.Invested          # 是否有头寸
```

---

## 数据与订阅

### AddEquity
**英文**：AddEquity | **中文**：添加股票订阅  
**定义**：订阅特定股票的行情数据，指定 Resolution 和数据规范化方式。  
**首次出现**：[[lessons/L04-Securities与数据订阅|L04]]

```python
self.AddEquity("AAPL", Resolution.Daily)
self.AddEquity("TSLA", Resolution.Minute, dataNormalizationMode=DataNormalizationMode.Raw)
```

---

### AddCrypto
**英文**：AddCrypto | **中文**：添加加密货币订阅  
**定义**：订阅加密货币对（如 BTC/USD）的 24 小时交易行情；LEAN 原生支持多个交易所。  
**首次出现**：[[lessons/L04-Securities与数据订阅|L04]] | [[labs/Lab02-多资产配置与自定义Indicator|Lab02]]

```python
self.AddCrypto("BTCUSD")          # 比特币
self.AddCrypto("ETHUSD", Resolution.Hour)  # 以太坊，1小时线
```

---

### AddOption
**英文**：AddOption | **中文**：添加期权订阅  
**定义**：为某个股票或 ETF 订阅期权数据；在 OnData 时通过 `slice.OptionChains[symbol]` 访问。  
**首次出现**：[[lessons/L04-Securities与数据订阅|L04]] | [[labs/Lab04-期权策略Covered-Call与价差|Lab04]]

```python
self.AddOption("SPY")
# 在 OnData 中访问
if "SPY" in slice.OptionChains:
    chain = slice.OptionChains["SPY"]
```

---

### Consolidator
**英文**：Consolidator | **中文**：数据聚合器  
**定义**：将低分辨率数据聚合为高分辨率的中间件（如从 Minute 聚合为 Hour）；常用于自定义 K 线周期。  
**首次出现**：[[lessons/L04-Securities与数据订阅|L04]]

```python
consolidator = TradeBarConsolidator(timedelta(hours=4))  # 4小时线
self.SubscriptionManager.AddConsolidator("SPY", consolidator)
```

---

### DataNormalizationMode
**英文**：DataNormalizationMode | **中文**：数据规范化模式  
**定义**：历史价格如何处理企业事件（股票分割、股息）；Adjusted（默认）或 Raw。  
**首次出现**：[[lessons/L04-Securities与数据订阅|L04]]

```
DataNormalizationMode.Adjusted   # 历史价格自动调整（推荐）
DataNormalizationMode.Raw        # 不调整，保留原始价格
```

---

### Slice.Bars
**英文**：Slice.Bars | **中文**：Slice 中的 K 线数据  
**定义**：Slice 的子容器，包含本 bar 内所有订阅证券的 OHLCV 数据。  
**首次出现**：[[lessons/L03-QCAlgorithm基础|L03]]

```python
if "SPY" in slice.Bars:
    bar = slice["SPY"]
    open_price = bar.Open
    close_price = bar.Close
    volume = bar.Volume
```

---

## 订单与执行

### MarketOrder
**英文**：MarketOrder | **中文**：市价单  
**定义**：以当前市价立即成交的订单；成交价格不确定但成交概率高。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

```python
ticket = self.MarketOrder("SPY", 100)  # 买入 100 股 SPY
```

---

### LimitOrder
**英文**：LimitOrder | **中文**：限价单  
**定义**：指定最高/最低成交价格的订单；仅在价格满足条件时成交。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

```python
ticket = self.LimitOrder("SPY", 100, 150.00)  # 最高买入价 $150
```

---

### StopLoss
**英文**：StopLoss / Stop Order | **中文**：止损单  
**定义**：价格跌破某个水平时自动以市价卖出的保护性订单。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

```python
# LEAN 中通常使用 StopMarketOrder
ticket = self.StopMarketOrder("SPY", -100, 140)  # 跌到 $140 时卖出
```

---

### SetHoldings
**英文**：SetHoldings | **中文**：设置目标持仓  
**定义**：快速调整头寸至目标权重的便利方法；LEAN 会自动计算所需的交易量。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

```python
self.SetHoldings("SPY", 0.5)   # 持有 50% 投资组合权重的 SPY
self.SetHoldings("QQQ", 0.3)   # 持有 30% 的 QQQ
# 剩余 20% 现金
```

---

### Liquidation
**英文**：Liquidation | **中文**：清算/平仓  
**定义**：将所有头寸变现为现金；通常在策略结束时或危机时刻执行。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

```python
self.Liquidate()  # 卖出所有头寸，全部变现为现金
```

---

### OrderTicket
**英文**：OrderTicket | **中文**：订单凭证  
**定义**：订单的引用对象，用于追踪、修改或取消订单；调用如 `MarketOrder()` 会返回。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

```python
ticket = self.MarketOrder("SPY", 100)
print(ticket.OrderId)           # 订单 ID
print(ticket.Status)            # 订单状态
ticket.Cancel()                 # 取消订单
```

---

### Commission
**英文**：Commission | **中文**：佣金  
**定义**：每次交易需要支付的手续费；不同券商模型有不同佣金率。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

```python
self.SetBrokerageModel(BrokerageName.InteractiveBrokersBrokerage)
# 可查看该 Brokerage 的默认佣金率
```

---

## 指标与分析

### Indicator
**英文**：Indicator | **中文**：技术指标  
**定义**：基于历史价格/成交量的计算值，用于辅助交易决策（如 SMA、RSI、MACD）。  
**首次出现**：[[lessons/L05-Indicators与RollingWindow|L05]]

**内置指标家族**：
```
移动平均：SMA, EMA, WMA
振荡器：RSI, MACD, Stochastic
波动率：ATR, BollingerBands, StandardDeviation
其他：ROC, CCI, ADX, ...
```

---

### RollingWindow
**英文**：RollingWindow | **中文**：滑动窗口  
**定义**：固定大小的环形缓冲区，存储最近 N 根 K 线或指标值；支持 O(1) 时间复杂度访问历史数据。  
**首次出现**：[[lessons/L05-Indicators与RollingWindow|L05]]

```python
self.sma_window = RollingWindow[float](10)  # 存储最近 10 个 SMA 值

def OnData(self, slice):
    self.sma_window.Add(self.sma.Current.Value)
    
    if self.sma_window.IsReady:
        recent_values = list(self.sma_window)  # 最近 10 个值
        avg = sum(recent_values) / len(recent_values)
```

---

### SetWarmupPeriod
**英文**：SetWarmupPeriod | **中文**：预热周期  
**定义**：指定算法需要多少根 K 线的历史数据来初始化指标；超过预热期后才会真正执行交易逻辑。  
**首次出现**：[[lessons/L05-Indicators与RollingWindow|L05]]

```python
self.SetWarmupPeriod(200)  # 需要 200 根 K 线来预热
# LEAN 会自动拉取 200 根历史数据，然后从第 201 根开始交易
```

---

### IsReady
**英文**：IsReady | **中文**：是否就绪  
**定义**：指标的布尔属性，表示是否积累了足够的数据可以使用；在预热期间为 False。  
**首次出现**：[[lessons/L05-Indicators与RollingWindow|L05]]

```python
if self.sma.IsReady and self.rsi.IsReady:
    # 指标已准备好，可以使用其值进行交易逻辑
    signal = self.sma.Current.Value / self.rsi.Current.Value
```

---

### Custom Indicator
**英文**：Custom Indicator | **中文**：自定义指标  
**定义**：继承 Indicator 基类，用户实现的非标准技术指标。  
**首次出现**：[[lessons/L05-Indicators与RollingWindow|L05]] | [[labs/Lab02-多资产配置与自定义Indicator|Lab02]]

```python
class ATR(Indicator):
    def __init__(self, name, period):
        super().__init__(name)
        self.period = period
        self.highest = RollingWindow[float](period)
        self.lowest = RollingWindow[float](period)
    
    def Update(self, bar):
        # 计算逻辑
        pass
```

---

## Framework

### Alpha Model
**英文**：Alpha Model | **中文**：Alpha 模型  
**定义**：Framework 的第一个模块，生成价格方向预测或置信度评分，作为后续模块的输入。  
**首次出现**：[[lessons/L08-Algorithm-Framework五件套|L08]] | [[labs/Lab03-Algorithm-Framework重构|Lab03]]

```python
class MyAlphaModel(AlphaModel):
    def Update(self, algorithm, slice):
        insights = []
        for symbol in algorithm.Universe:
            # 生成预测：价格上升、下降或持平
            insights.append(Insight(...))
        return insights
```

---

### Portfolio Model
**英文**：Portfolio Model | **中文**：投资组合模型  
**定义**：Framework 的第二个模块，将 Alpha 转化为目标头寸权重分配。  
**首次出现**：[[lessons/L08-Algorithm-Framework五件套|L08]]

```python
class MyPortfolioModel(PortfolioModel):
    def CreateTargets(self, algorithm, insights):
        targets = []
        for insight in insights:
            # 根据 Alpha 强度，分配权重
            targets.append(PortfolioTarget(insight.Symbol, weight))
        return targets
```

---

### Execution Model
**英文**：Execution Model | **中文**：执行模型  
**定义**：Framework 的第三个模块，将目标权重转化为具体订单（市价、限价、分批等）。  
**首次出现**：[[lessons/L08-Algorithm-Framework五件套|L08]]

```python
class MyExecutionModel(ExecutionModel):
    def Execute(self, algorithm, targets):
        # 生成订单以达成目标权重
        # 可选：分批执行、动态调度等
        pass
```

---

### Risk Model
**英文**：Risk Model | **中文**：风险控制模型  
**定义**：Framework 的第四个模块，在执行订单前评估风险，可能阻止或修改订单。  
**首次出现**：[[lessons/L08-Algorithm-Framework五件套|L08]]

```python
class MyRiskModel(RiskModel):
    def ManageRisk(self, algorithm, targets):
        # 检查风险指标（如最大回撤、浓度风险）
        # 可修改或阻止某些订单
        return (modified_targets, failed_orders)
```

---

### Universe Selection Model
**英文**：Universe Selection Model | **中文**：Universe 筛选模型  
**定义**：Framework 的第五个模块，动态选择算法应该交易的证券集合。  
**首次出现**：[[lessons/L08-Algorithm-Framework五件套|L08]]

```python
class MyUniverseModel(UniverseSelectionModel):
    def CreateUniverses(self, algorithm):
        return [
            self.Coarse(self.CoarseSelectionFunction),
            self.Fine(self.FineSelectionFunction)
        ]
```

---

## 优化与回测

### Parameter Optimization
**英文**：Parameter Optimization | **中文**：参数优化  
**定义**：系统地调整策略参数（如 SMA 周期、仓位大小）以找到最优组合；常用方法有网格搜索、遗传算法等。  
**首次出现**：[[lessons/L09-回测分析与优化|L09]]

---

### Walk-Forward
**英文**：Walk-Forward Analysis | **中文**：向前滚动验证  
**定义**：在历史数据上进行滑动窗口验证，避免过度拟合；每期优化参数，然后在未来期验证。  
**首次出现**：[[lessons/L09-回测分析与优化|L09]]

---

### Sharpe Ratio
**英文**：Sharpe Ratio | **中文**：夏普比率  
**定义**：风险调整后的收益指标，计算方式为 (平均收益 - 无风险利率) / 收益标准差。  
**首次出现**：[[lessons/L09-回测分析与优化|L09]]

---

### Maximum Drawdown
**英文**：Maximum Drawdown | **中文**：最大回撤  
**定义**：从历史最高点到最低点的亏损百分比；反映策略的最坏情景风险。  
**首次出现**：[[lessons/L09-回测分析与优化|L09]]

---

### Backtest Statistics
**英文**：Backtest Statistics | **中文**：回测统计量  
**定义**：LEAN 输出的回测结果汇总，包含 Sharpe、Sortino、Returns、Drawdown、Win Rate 等。  
**首次出现**：[[lessons/L09-回测分析与优化|L09]]

---

## 实盘部署

### Brokerage
**英文**：Brokerage | **中文**：券商模型  
**定义**：与特定券商的集成配置，包含手续费、滑点、交易时间限制等；LEAN 支持 20+ 券商。  
**首次出现**：[[lessons/L10-实盘部署与扩展|L10]]

**常见券商**：
```
InteractiveBrokersBrokerage      # 盈透证券
AlpacaBrokerage                  # Alpaca
TradierBrokerage                 # Tradier
```

---

### Live Trading
**英文**：Live Trading | **中文**：实盘交易  
**定义**：使用真实资金进行真实交易，而不是回测；LEAN 可直接连接实盘账户执行订单。  
**首次出现**：[[lessons/L10-实盘部署与扩展|L10]]

```
lean live start --projectId <id> --brokerageName InteractiveBrokersBrokerage
```

---

### ObjectStore
**英文**：ObjectStore | **中文**：对象存储  
**定义**：LEAN 提供的持久化存储服务，用于在回测/实盘间共享状态（如训练好的模型参数）。  
**首次出现**：[[lessons/L10-实盘部署与扩展|L10]]

```python
self.ObjectStore.SaveData("my_model.pkl", model_bytes)
model = self.ObjectStore.ReadData("my_model.pkl")
```

---

### Research Environment
**英文**：QuantBook / Research | **中文**：研究环境  
**定义**：QuantConnect 提供的 Jupyter 环境，用于交互式数据分析和策略原型设计。  
**首次出现**：[[lessons/L10-实盘部署与扩展|L10]]

---

### Lean Cloud
**英文**：LEAN Cloud / Cloud Backtest | **中文**：云端回测  
**定义**：在 QuantConnect 服务器上运行回测，无需本地 Docker；适合大规模并行优化。  
**首次出现**：[[lessons/L02-安装LEAN-CLI与数据准备|L02]] | [[lessons/L10-实盘部署与扩展|L10]]

```bash
lean cloud push                           # 推送到云端
lean cloud backtest --projectId <id>      # 运行云端回测
```

---

### Custom Data
**英文**：Custom Data | **中文**：自定义数据  
**定义**：导入非标准金融数据（如宏观经济指标、另类数据）到 LEAN；支持 CSV、JSON 等多种格式。  
**首次出现**：[[lessons/L10-实盘部署与扩展|L10]]

```python
self.AddData(MyCustomData, "MY_DATA")
```

---

## 其他关键概念

### Tick/Bar
**英文**：Tick / Bar / Candle | **中文**：逐笔数据 / K 线  
**定义**：Tick 是单笔成交，Bar 是某时间周期内多个 Tick 的聚合（包含 Open, High, Low, Close, Volume）。  
**首次出现**：[[lessons/L03-QCAlgorithm基础|L03]]

---

### OHLCV
**英文**：OHLCV | **中文**：开高低收量  
**定义**：K 线的五个基本属性：Open（开盘价）、High（最高价）、Low（最低价）、Close（收盘价）、Volume（成交量）。  
**首次出现**：[[lessons/L03-QCAlgorithm基础|L03]]

---

### Self Financing
**英文**：Self Financing Constraint | **中文**：自融资约束  
**定义**：交易中持股权重之和不超过 100%（加杠杆除外）；确保账户不会透支。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

---

### Slippage
**英文**：Slippage | **中文**：滑点  
**定义**：实际成交价与预期价格的差异，由于流动性不足或市场波动；LEAN 回测中可模拟。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

---

### Leverage
**英文**：Leverage | **中文**：杠杆  
**定义**：使用借来的资金放大头寸；LEAN 支持保证金交易和杠杆设置。  
**首次出现**：[[lessons/L06-订单与持仓管理|L06]]

```python
self.SetSecurityInitializer(lambda x: x.SetLeverage(2.0))  # 2倍杠杆
```

---

### Benchmark
**英文**：Benchmark | **中文**：基准指数  
**定义**：用于比较策略表现的参考资产；通常是市场指数如 SPY（代表美国股市）。  
**首次出现**：[[lessons/L09-回测分析与优化|L09]]

```python
self.SetBenchmark("SPY")
# 回测结果会与 SPY 对比
```

---

### Data Folder
**英文**：Data Folder / LEAN_DATA_FOLDER | **中文**：数据文件夹  
**定义**：本地存储 LEAN 数据、缓存、项目的目录；通过环境变量 `LEAN_DATA_FOLDER` 指定，默认为 `~/Data`。  
**首次出现**：[[assets/setup_env.md|Setup Guide]]

---

### QC API
**英文**：QuantConnect API | **中文**：QuantConnect 应用编程接口  
**定义**：RESTful API 用于与 QuantConnect 服务交互（云端回测、数据获取、账户管理等）；LEAN CLI 通过此 API 通信。  
**首次出现**：[[lessons/L02-安装LEAN-CLI与数据准备|L02]]

---

### Event Driven
**英文**：Event Driven | **中文**：事件驱动  
**定义**：LEAN 的核心设计范式；策略通过响应 OnData、OnOrderEvent 等事件进行交易，与批处理框架（如 Qlib）形成对比。  
**首次出现**：[[lessons/L01-LEAN概览与算法交易范式|L01]]

---

### Backtesting
**英文**：Backtesting | **中文**：回测  
**定义**：用历史数据在计算机上模拟执行策略，评估其历史表现；LEAN 的主要用途。  
**首次出现**：[[lessons/L01-LEAN概览与算法交易范式|L01]]

---

### Paper Trading
**英文**：Paper Trading | **中文**：纸面交易 / 模拟交易  
**定义**：不使用真实资金，在模拟账户上练习交易；LEAN 支持通过 Paper Trading 模式进行实时模拟。  
**首次出现**：[[lessons/L01-LEAN概览与算法交易范式|L01]]

---

### Alpha
**英文**：Alpha | **中文**：超额收益  
**定义**：策略相对于基准指数的超额收益；Alpha > 0 表示跑赢市场。  
**首次出现**：[[lessons/L09-回测分析与优化|L09]]

---

### Beta
**英文**：Beta | **中文**：系统性风险/市场敏感度  
**定义**：策略收益对市场指数变化的敏感度；Beta = 1 表示与市场同步波动。  
**首次出现**：[[lessons/L09-回测分析与优化|L09]]

---

### Correlation
**英文**：Correlation | **中文**：相关性  
**定义**：两个资产价格变动的同步程度；用于评估组合多样化程度。  
**首次出现**：[[lessons/L05-Indicators与RollingWindow|L05]]（RSI, CORR 指标）

---

## 快速速查表

| 中文 | 英文 | 常用方法 | 所在 Lesson |
|------|------|--------|-----------|
| 量化算法类 | QCAlgorithm | Initialize(), OnData() | L03 |
| 数据切片 | Slice | slice.Bars, slice.OptionChains | L03 |
| 添加股票 | AddEquity | AddEquity("SPY", Resolution.Daily) | L04 |
| 添加期权 | AddOption | AddOption("SPY") | L04 |
| 市价单 | MarketOrder | MarketOrder("SPY", 100) | L06 |
| 限价单 | LimitOrder | LimitOrder("SPY", 100, 150.0) | L06 |
| 技术指标 | Indicator | self.SMA(), self.RSI() | L05 |
| 滑动窗口 | RollingWindow | RollingWindow[float](10) | L05 |
| 预热周期 | SetWarmupPeriod | SetWarmupPeriod(200) | L05 |
| 目标权重 | SetHoldings | SetHoldings("SPY", 0.5) | L06 |
| Alpha 模型 | Alpha Model | AlphaModel 子类 | L08 |
| 投资组合模型 | Portfolio Model | PortfolioModel 子类 | L08 |
| 参数优化 | Optimization | GridSearchParameter | L09 |
| 向前验证 | Walk-Forward | BacktestingAI | L09 |
| 实盘交易 | Live Trading | lean live start | L10 |
| 对象存储 | ObjectStore | ObjectStore.SaveData() | L10 |

---

## 索引按字母顺序

**A** | AddCrypto, AddEquity, AddOption, Alpha, Alpha Model

**B** | Backtest, Backtesting, Brokerage, Benchmark, Beta

**C** | Commission, Consolidator, Correlation, Custom Data, Custom Indicator

**D** | Data Folder, DataNormalizationMode

**E** | Event Driven, Execution Model

**I** | Initialize, Indicator, IsReady

**L** | Leverage, LimitOrder, Live Trading, Liquidation

**M** | MarketOrder, Maximum Drawdown

**O** | OHLCV, ObjectStore, OnData, OrderTicket

**P** | Paper Trading, Parameter Optimization, Portfolio, Portfolio Model, Portfolio Model, Prom

**Q** | QC API, QCAlgorithm

**R** | Resolution, Risk Model, RollingWindow

**S** | Security, Self Financing, Sharpe Ratio, SetHoldings, SetWarmupPeriod, Slice, Slippage

**T** | Tick/Bar

**U** | Universe, Universe Selection Model

**W** | Walk-Forward

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0 | 2026-04-19 | 初版，45+ 术语 |

---

**最后更新**：2026-04-19  
**LEAN 版本**：1.0.170+  
**术语总数**：45+ | **英文条目**：45+ | **中文翻译**：45+

---

## 使用建议

1. **初学者**：建议按 [[lessons/L01-LEAN概览与算法交易范式|L01]] - [[lessons/L10-实盘部署与扩展|L10]] 的顺序学习，逐步遇到并理解术语
2. **查询**：使用 Ctrl+F 快速搜索术语或中文解释
3. **跳转**：点击 Lesson 链接快速导航到首次出现的位置
4. **深入**：每个术语下的代码示例都可在对应 Lesson 和 Lab 中找到详细讲解

相关资源：
- [[README|课程首页]]
- [[RUBRIC|评分标准]]
- [[assets/troubleshooting.md|故障排查]]
