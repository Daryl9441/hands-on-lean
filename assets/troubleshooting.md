# LEAN 故障排查指南

> 本指南涵盖 14+ 常见问题与解决方案。
> 
> **快速查找**：使用 Ctrl+F 搜索错误信息或症状关键词。

---

## 快速诊断流程图

```
遇到问题
    ↓
症状是什么？
    ├─→ "Cannot connect to Docker"
    │   └─→ 问题 1: Docker 未启动
    │
    ├─→ "Command not found: lean"
    │   └─→ 问题 2: LEAN CLI 未安装
    │
    ├─→ "Authentication failed"
    │   └─→ 问题 5: QC API 连接失败
    │
    ├─→ "Daily limit exceeded"
    │   └─→ 问题 3: 数据配额超出
    │
    ├─→ 回测卡住或超时
    │   └─→ 问题 4: 内存不足或算法无限循环
    │
    ├─→ "Permission denied"
    │   └─→ 问题 2: Data Folder 权限问题
    │
    ├─→ "OptionChain 为空"
    │   └─→ 问题 7: 期权数据缺失
    │
    ├─→ "IsReady = False"
    │   └─→ 问题 8: Indicator 预热不足
    │
    ├─→ 中文显示乱码
    │   └─→ 问题 9: Python 编码问题
    │
    ├─→ Windows 上 LEAN 出错
    │   └─→ 推荐用 WSL2 或 Anaconda
    │
    ├─→ M1/M2/M3 Mac Docker 错误
    │   └─→ 问题 15: Apple Silicon 仿真问题
    │
    └─→ 其他问题
        └─→ 运行 check_env.py 自动诊断
```

---

## 问题 1: Docker 未启动或未安装

### 症状
```
Error: Cannot connect to Docker daemon at unix:///var/run/docker.sock
lean backtest . 失败
docker: command not found
```

### 原因
- Docker daemon 未运行
- Docker Desktop 未安装（macOS/Windows）
- Docker 容器与主机无法通信（Linux）
- 用户权限不足（Linux）

### 解决方案

#### macOS

```bash
# 方法 1: 从 Applications 启动（推荐）
open -a Docker

# 等待 Docker 完全启动（通常 30 秒）
sleep 30

# 验证 Docker 运行
docker ps
# 输出：CONTAINER ID   IMAGE   COMMAND   CREATED   STATUS   PORTS   NAMES
# （列表可能为空，但命令应该成功）
```

#### Linux

```bash
# 启动 Docker 服务
sudo systemctl start docker

# 查看 Docker 状态
sudo systemctl status docker
# 应显示: active (running)

# 添加当前用户到 docker 组（避免每次都用 sudo）
sudo usermod -aG docker $USER
newgrp docker

# 验证
docker ps
```

#### Windows

```powershell
# 从开始菜单搜索 "Docker Desktop" 并启动
# 或在 PowerShell 中
Start-Process "C:\Program Files\Docker\Docker\Docker.exe"

# 等待 30 秒后验证
docker ps
```

---

## 问题 2: Data Folder 权限问题

### 症状
```
Error: Permission denied while trying to connect to /path/to/data
LEAN 无法读写数据文件
docker: Error response from daemon: Mounts denied
```

### 原因
- 数据文件夹权限不正确
- 数据文件夹被其他用户或应用锁定
- Docker 容器内无权限访问主机目录（Linux）

### 解决方案

#### 检查和修复权限

```bash
# 检查当前权限
ls -la ~/Data

# 修改权限为当前用户（macOS/Linux）
chmod -R u+rwx ~/Data

# 修改所有权（如被其他用户占用）
sudo chown -R $USER:$USER ~/Data

# Windows: 右键 → 属性 → 安全 → 编辑
# 选择当前用户 → 完全控制 → 应用
```

#### Docker 权限问题（Linux）

```bash
# 方法 1: 确保用户在 docker 组（推荐）
sudo usermod -aG docker $USER
newgrp docker

# 方法 2: 修改 Docker 文件夹所有权
sudo chown -R $USER:$USER ~/Data

# 方法 3: 使用明确的用户/组权限运行 Docker（高级）
docker run -u $(id -u):$(id -g) ...
```

---

## 问题 3: QC 数据配额超出（免费用户）

### 症状
```
Error: Daily data limit exceeded. Upgrade to pro account.
无法下载更多数据
配额消耗过快
```

### 原因
- 免费账号每天限制 5 GB 数据下载
- 已超过当日配额
- 重复下载相同数据或下载过多时间范围

### 解决方案

#### 方案 A: 使用本地生成的样本数据

```bash
# 生成离线样本数据（用于开发测试）
python3 create_tiny_sample.py \
    --tickers SPY,QQQ \
    --years 2023,2024 \
    --output ~/Data

# 此数据非真实行情，仅用于学习环境
```

#### 方案 B: 只下载必要的数据

```bash
# 精确指定时间范围
lean data download \
    --symbol SPY \
    --start-date 2024-01-01 \
    --end-date 2024-01-31 \
    --resolution Daily

# 避免一次下载多年数据
```

#### 方案 C: 使用云端回测（避免本地数据拉取）

```bash
# 推送到云端，使用 QC 云端数据
lean cloud push
lean cloud backtest --projectId <project_id>

# 云端有完整数据访问，不消耗本地配额
```

#### 方案 D: 升级或等待

- **升级到付费计划**（$99/月或按需付费）→ 100 GB/日配额
- **等待配额重置** → 每天 UTC 0:00 配额刷新

---

## 问题 4: 回测卡住或超时

### 症状
```
lean backtest . 运行数小时无进展
进程占用 100% CPU 但无输出
Backtest timeout (default: 3600s)
```

### 原因
- 算法陷入无限循环或性能问题
- Docker 内存不足，OOM Killer 杀死进程
- 数据处理过于复杂（数百万笔交易）
- 网络连接超时（下载数据时）

### 解决方案

#### 增加 Docker 内存

##### macOS/Windows（Docker Desktop）
```
Docker Desktop → Preferences → Resources
• Memory: 增加到 8GB 或更多（推荐 16GB）
• Swap: 设置为 2GB+
• 点击 "Apply & Restart"
```

##### Linux
```bash
# 编辑 Docker daemon 配置
sudo vim /etc/docker/daemon.json

# 添加或修改：
{
  "memory": "8g",
  "memory-swap": "10g"
}

# 重启 Docker
sudo systemctl restart docker
```

#### 优化算法性能

```python
# ❌ 不好：每次 OnData 都遍历全部历史（O(n²)）
def OnData(self, slice):
    for bar in self.historical_data:  # 太慢！
        ...

# ✓ 好：使用 RollingWindow（O(1) 访问）
self.window = RollingWindow[TradeBar](20)

def OnData(self, slice):
    self.window.Add(bar)
    if self.window.IsReady:
        recent = list(self.window)  # 仅最近 20 根 K 线
        ...
```

#### 增加超时时间

```bash
# LEAN CLI 默认超时 1 小时
# 设置更长的超时（2 小时）
timeout 7200 lean backtest .

# 或修改 config.json
{
  "backtest-timeout": "7200"
}
```

---

## 问题 5: 无法连接 QuantConnect API

### 症状
```
Error: Authentication failed
Error: Unable to reach quantconnect.com
lean login 失败
网络连接超时
```

### 原因
- QuantConnect 服务故障或维护
- 网络连接问题（防火墙、代理）
- QC 凭证过期或无效
- 用户账户被禁用

### 解决方案

#### 检查网络连接

```bash
# 测试与 QuantConnect 的连接
ping quantconnect.com
curl -I https://www.quantconnect.com

# Windows
Test-NetConnection -ComputerName quantconnect.com -Port 443
```

#### 重新登录

```bash
# 清除旧凭证
rm ~/.lean/credentials  # macOS/Linux
del %USERPROFILE%\.lean\credentials  # Windows

# 重新登录
lean login

# 按提示输入邮箱、密码、2FA 代码（如启用）
```

#### 检查凭证有效性

```bash
# 验证凭证文件存在且非空
cat ~/.lean/credentials  # macOS/Linux
type %USERPROFILE%\.lean\credentials  # Windows

# 输出应显示 api_token 和 api_user_id
```

#### 处理企业代理或防火墙

```bash
# 如在企业网络中，可能需要代理
lean login --proxy http://proxy.company.com:8080

# 或配置 Python requests 代理
export HTTP_PROXY=http://proxy:8080
export HTTPS_PROXY=http://proxy:8080
```

---

## 问题 7: OptionChain 数据缺失

### 症状
```
OptionChain 为空或长度为 0
"SPY" not in slice.OptionChains
期权合约无法找到
```

### 原因
- 期权数据未被正确订阅
- 数据源不支持该标的的期权
- 回测时间范围内没有期权交易
- 期权数据缺失（某些资产或时间段）

### 解决方案

```python
class MyAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.SetStartDate(2023, 1, 1)
        self.AddEquity("SPY", Resolution.Daily)
        
        # ✓ 正确：添加期权订阅
        self.AddOption("SPY")
        
        # ⚠️ 不要这样做（仅用于特定合约）
        # self.AddOptionContract(contract)
    
    def OnData(self, slice):
        # 始终先检查数据是否存在
        if "SPY" in slice.OptionChains:
            chain = slice.OptionChains["SPY"]
            print(f"期权合约数: {len(chain)}")
            
            # 过滤看涨期权
            calls = [c for c in chain if c.Right == OptionRight.Call]
            print(f"看涨期权: {len(calls)} 个")
        else:
            self.Log("⚠️ 本 bar 无期权数据")
```

#### 使用 QC Cloud 数据

```bash
# 本地数据可能不完整，改用云端
lean cloud push
lean cloud backtest

# QC Cloud 提供更完整的期权数据
```

---

## 问题 8: Indicator 不预热（Warm Up 问题）

### 症状
```
Indicator.IsReady = False
指标值为 NaN 或异常
策略早期无法使用指标
```

### 原因
- 指标需要足够的历史数据来初始化（如 SMA 需要 N 根 K 线）
- 未调用 `SetWarmupPeriod()`
- 回测开始日期离数据起点太近

### 解决方案

```python
class MyAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.SetStartDate(2020, 1, 1)
        self.SetEndDate(2020, 12, 31)
        
        self.AddEquity("SPY", Resolution.Daily)
        
        # ✓ 关键：预热 200 天数据
        # SMA(50) 需要 50 根 K 线，RSI(14) 需要 14 根
        # 为了安全，通常设置为最大周期的 4 倍
        self.SetWarmupPeriod(200)
        
        # 初始化指标
        self.sma50 = self.SMA("SPY", 50)
        self.sma200 = self.SMA("SPY", 200)
    
    def OnData(self, slice):
        # ✓ 预热期间，此方法仍会被调用
        # 但应检查指标是否就绪
        
        if self.sma50.IsReady and self.sma200.IsReady:
            # 指标已准备好
            ratio = self.sma50.Current.Value / self.sma200.Current.Value
            self.Log(f"SMA Ratio: {ratio:.4f}")
        else:
            self.Log(f"预热中... ({self.Time})")
```

#### 验证预热

```bash
# 回测输出中查找 "Warming up" 消息
lean backtest . 2>&1 | grep -i "warm"

# 应显示类似：
# 2020-01-01 00:00:00: Warming up data...
# 2020-02-05 00:00:00: Algorithm initialized
```

---

## 问题 9: Python 库导入失败

### 症状
```
ModuleNotFoundError: No module named 'pandas'
ImportError: cannot import name 'DataFrame'
缺失的库导致脚本无法运行
```

### 原因
- Python 依赖库未安装
- 虚拟环境配置不正确
- LEAN Docker 环境与本地 Python 环境版本不同步

### 解决方案

```bash
# 安装所有依赖
pip install -r requirements.txt

# 验证关键库
python3 -c "import pandas, numpy, scipy; print('All imports OK')"

# 如使用虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate (Windows)

pip install -r requirements.txt
```

---

## 问题 10: JSON 配置文件语法错误

### 症状
```
Error: config.json is invalid JSON
JSONDecodeError: ...
LEAN 无法解析配置
```

### 原因
- JSON 格式错误（缺少逗号、不匹配的引号）
- 尾部逗号（JSON 不允许）
- 注释（JSON 不原生支持）

### 解决方案

```bash
# 验证 JSON 有效性
python3 -m json.tool config.json

# 修复示例
# ❌ 错误
{
  "algorithm-language": "python",
  "algorithm-location": "main.py",  # ← 尾部逗号，无效！
}

# ✓ 正确
{
  "algorithm-language": "python",
  "algorithm-location": "main.py"
}
```

---

## 问题 11: 云端与本地回测结果不一致

### 症状
```
本地回测 Sharpe = 1.5
云端回测 Sharpe = 0.8
结果差异大（不仅是舍入误差）
```

### 原因
- 本地与云端数据不同步
- 滑点、手续费假设不同
- 时区处理差异
- 本地有前瞻偏差（lookahead bias）
- LEAN 版本不同

### 解决方案

#### 同步数据

```bash
# 确保本地和云端使用相同数据源
lean data download --symbol SPY --start-date 2020-01-01

# 验证数据完整性
lean data list --symbol SPY
```

#### 检查配置一致性

```python
# 确保这些设置在本地和云端相同
class MyAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.SetStartDate(2020, 1, 1)
        self.SetEndDate(2020, 12, 31)
        self.SetCash(100000)
        self.SetBenchmark("SPY")
        
        # 佣金、滑点必须相同
        self.SetBrokerageModel(BrokerageName.InteractiveBrokersBrokerage)
        self.AddEquity("SPY", Resolution.Daily)
```

#### 禁用特殊功能排查

```python
# 临时禁用某些功能以隔离问题
self.SetWarmupPeriod(0)  # 禁用预热
self.Log = lambda msg: None  # 禁用日志（如日志开销导致时间差异）
```

---

## 问题 15: M1/M2/M3 Mac 上 Docker in Docker 问题

### 症状
```
standard_init_linux.go:219: exec user process caused: exec format error
Docker image for x86-64 but running on ARM64
Platform mismatch error
```

### 原因
- LEAN Docker 镜像基于 x86-64 架构
- Apple Silicon (ARM64) 上的 x86 仿真出现问题
- Rosetta 仿真未启用或发生兼容性错误

### 解决方案

#### 方法 1: 启用 Rosetta 仿真（推荐）

```
Docker Desktop → Settings → Features in Development
☑️ "Use Rosetta for x86/amd64 emulation on Apple Silicon"
点击 "Apply & Restart"
```

这是官方推荐方案，性能最佳。

#### 方法 2: 强制运行为 x86-64

```bash
# 明确指定架构（性能较差）
docker run --platform linux/amd64 quantconnect/lean:latest
```

#### 方法 3: 使用云端回测（避免本地 Docker）

```bash
# 推送到云端运行，完全避免本地 Docker 问题
lean cloud push
lean cloud backtest --projectId <project_id>

# 云端服务器使用 x86-64，无架构兼容性问题
```

#### 方法 4: 检查 Docker 版本和设置

```bash
# 检查 Docker 版本是否最新
docker --version

# 升级 Docker Desktop 到最新版
# 从 App Store 或 https://www.docker.com/products/docker-desktop

# 检查系统级设置
uname -m  # 应显示 arm64（Apple Silicon）
docker info | grep Architecture  # 应显示 x86_64
```

---

## 总结表：快速查询

| 问题 | 症状 | 快速修复 | 详细指南 |
|------|------|---------|--------|
| Docker 未启动 | "Cannot connect to Docker" | `open -a Docker` (Mac) 或启动 Docker Desktop | 问题 1 |
| LEAN 未装 | "lean: command not found" | 重新安装：`brew install lean` | 问题 2 |
| 权限问题 | "Permission denied" | `chmod -R u+rwx ~/Data` | 问题 2 |
| 配额超限 | "Daily limit exceeded" | `python3 create_tiny_sample.py` | 问题 3 |
| 内存不足 | 回测卡住，CPU 100% | Docker 增加到 8GB 内存 | 问题 4 |
| 无法登录 | "Authentication failed" | `lean login` 重新登录 | 问题 5 |
| 期权缺失 | "OptionChain 为空" | `self.AddOption("SPY")` | 问题 7 |
| 指标无效 | "IsReady = False" | `self.SetWarmupPeriod(200)` | 问题 8 |
| 库导入错误 | "ModuleNotFoundError" | `pip install -r requirements.txt` | 问题 9 |
| JSON 错误 | "invalid JSON" | 用 `python3 -m json.tool` 验证 | 问题 10 |
| M1/M2 Mac 错误 | "exec format error" | 启用 Rosetta 或用云端 | 问题 15 |

---

## 寻求更多帮助

### 1. 查看详细日志

```bash
# 运行回测时显示详细日志
lean backtest . --verbose

# 查看 Docker 容器日志
docker logs <container_id>
docker ps  # 先找容器 ID
```

### 2. 运行自动诊断

```bash
python3 check_env.py
# 会自动检查所有环境依赖
```

### 3. 检查官方资源

- **QuantConnect 社区论坛**：https://www.quantconnect.com/forum
  - 搜索相似问题
  - 发帖提问时带上 `check_env.py` 输出

- **官方文档**：https://www.quantconnect.com/docs/v2
  - API 参考
  - 教程和示例

- **LEAN GitHub**：https://github.com/QuantConnect/Lean
  - Issue Tracker
  - 源码浏览

- **QC 官方支持**：https://www.quantconnect.com/support
  - 付费用户优先支持

---

**最后更新**：2026-04-19  
**LEAN 版本**：1.0.170+  
**维护者**：QuantConnect & Claude Code
