---
title: L02 安装 LEAN CLI 与数据准备
module: M1 基础
type: lesson
est_time: 60min
prerequisites: [[L01-LEAN概览与算法交易范式]], Python 3.8+, Docker Desktop
updated: 2026-04-19
---

# L02 — 安装 LEAN CLI 与数据准备

## 开篇故事：环境折腾记

你对 LEAN 的热情高涨，翻出官方文档开始安装。

**15 分钟后**，你遇到了这些问题：

1. 不知道哪个 Python 版本兼容
2. Docker Desktop 装了但启动不了
3. 装好 `lean` CLI 后，跑 `lean backtest`，报错 "Provider not found"
4. 折腾了 1 小时，还是跑不起来第一个回测

**关键问题**：**安装 LEAN CLI 只是第一步，数据准备才是真正的瓶颈**。

这一课，我们就来彻底搞定环境。

---

## Learning Objectives

**学完这一课，你将能够：**

1. ✅ **在 macOS / Linux / Windows 三端完成 LEAN CLI 安装**，包含 Python、pip、Docker Desktop
2. ✅ **注册 QuantConnect 账号、获取 API Token**，并用 `lean login` 配置
3. ✅ **理解 Data Folder 的结构**：哪些数据来自 QC Cloud，哪些需要自己下载
4. ✅ **用 `lean research` 启动 Jupyter 环境**，快速验证数据可用性
5. ✅ **诊断常见错误**（Provider not found / Docker daemon is not running）并自主解决

---

## 直觉先行：LEAN 的"数据世界"

### 类比：电商物流体系

想象你要在网上开一个便利店，需要把商品上架。有两种来源：

**第一种（QC Cloud 免费数据）**："Amazon 专属物流"
- Amazon 的仓库（QuantConnect 云数据库）有现货
- 你不需要自己备货，直接从云端调用
- 带宽取决于你的 API Key 权限（免费账号有配额）

**第二种（本地 Data Folder）**："自己的仓库"
- 你把货存在自己的地下室（`~/.lean/data/`）
- 优点：快、不受云配额限制
- 缺点：需要自己下载、整理、验证

**LEAN 数据策略**：
```
首选：QC Cloud（免费美股、加密）
备选：本地 Data Folder（自定义数据、历史数据）
```

---

## 前置环境检查清单

在开始安装前，验证你已经有：

- [ ] **Python 3.8 或以上**（推荐 3.9~3.11；3.12 可能有兼容性问题）
- [ ] **pip 已正确配置**（`pip --version` 能看到版本号）
- [ ] **Git 已安装**（可选但推荐，用于版本管理）
- [ ] **Docker Desktop 已安装**（仅用于本地回测，云端回测无需）

**快速验证脚本**：

```bash
python3 --version        # 应该看到 3.8+
pip --version            # 应该能打出版本
which git                # 应该显示路径
docker --version         # Docker 版本（如果装了）
```

---

## 三端安装指南（macOS / Linux / Windows）

### 🍎 macOS 安装

**步骤 1：确保 Python 3.8+ 已装**

```bash
# 方法 A：用 Homebrew（推荐）
brew install python@3.11

# 方法 B：从 python.org 下载（备选）
# https://www.python.org/downloads/

# 验证
python3 --version  # 应该看到 3.8+
pip3 --version     # 应该看到 pip 20.0+
```

**步骤 2：装 LEAN CLI**

```bash
# 使用 pip 安装（最推荐）
pip3 install lean

# 验证安装
lean --version

# 如果 pip3 安装有问题，尝试 pip
pip install lean

# 再验证
lean --version  # 应该显示版本号如 "LEAN 2.x.x"
```

**步骤 3：可选但推荐 - 安装 Docker Desktop**

```bash
# 方法 A：用 Homebrew
brew install --cask docker

# 方法 B：从 Docker 官方网站下载
# https://www.docker.com/products/docker-desktop

# 安装后，启动 Docker Desktop（会在后台运行）
open /Applications/Docker.app

# 等待 30 秒左右，然后验证
docker --version  # 应该显示 "Docker version 20.0+"
```

**步骤 4：初始化 LEAN 项目**

```bash
# 创建项目目录
mkdir -p ~/MyLeanProject
cd ~/MyLeanProject

# 初始化（生成 lean.json、main.py 等）
lean init

# 验证生成的文件
ls -la  # 应该看到 lean.json, main.py, data/, logs/ 等
```

---

### 🐧 Linux 安装（Ubuntu 20.04 / 22.04 示例）

**步骤 1：确保 Python 3.8+ 已装**

```bash
# 更新包管理器
sudo apt update

# 安装 Python（如果没有）
sudo apt install -y python3.11 python3.11-venv python3.11-dev

# 验证
python3.11 --version
pip3 --version  # 如果没有 pip，运行 sudo apt install python3-pip
```

**步骤 2：装 LEAN CLI**

```bash
# 方法 A：使用 pip3（推荐）
pip3 install lean

# 方法 B：使用 apt（如果提供了包）
sudo apt install lean

# 验证
lean --version
```

**步骤 3：安装 Docker**

```bash
# 官方推荐的快速脚本
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 将当前用户加入 docker 组（无需 sudo 运行 docker）
sudo usermod -aG docker $USER
newgrp docker

# 验证
docker --version
```

**步骤 4：初始化 LEAN 项目**

```bash
mkdir -p ~/MyLeanProject
cd ~/MyLeanProject
lean init

# 验证
ls -la
```

---

### 🪟 Windows 安装（Windows 10/11 x64 推荐）

**步骤 1：安装 Python 3.8+**

**方法 A：从 python.org 下载安装程序（推荐新手）**
1. 访问 https://www.python.org/downloads/
2. 下载 "Windows installer (64-bit)"，选 Python 3.11 或 3.10
3. 双击安装，**勾选 "Add Python 3.x to PATH"**（重要！）
4. 完成安装

**方法 B：用 Chocolatey**（如果装过）
```powershell
choco install python311
```

**验证**（在 PowerShell 或 cmd 中）：
```powershell
python --version  # 应该看到 3.8+
pip --version     # 应该看到版本
```

**步骤 2：装 LEAN CLI**

在 PowerShell 或 cmd 中：
```powershell
pip install lean

# 验证
lean --version
```

**步骤 3：安装 Docker Desktop**

1. 访问 https://www.docker.com/products/docker-desktop
2. 选 "Download for Windows (x64)"
3. 双击安装程序，按默认选项继续
4. 安装完后**重启电脑**
5. 启动 Docker Desktop（会在系统托盘出现）
6. 等待 30 秒，Docker 引擎启动完毕

**验证**（在 PowerShell 中）：
```powershell
docker --version  # 应该显示版本
docker ps         # 应该成功执行（如果失败，检查 Docker Desktop 是否运行）
```

**步骤 4：初始化 LEAN 项目**

在 PowerShell 中：
```powershell
mkdir MyLeanProject
cd MyLeanProject
lean init

# 验证
ls  # 应该看到 lean.json, main.py, data/, logs/
```

---

## QuantConnect 账号设置

即使你用本地 LEAN CLI，也需要一个 QuantConnect 账号来：
- 获取免费数据（美股、加密货币等）
- 进行纸面交易验证
- 访问 Research QuantBook 环境

### 步骤 1：注册 QuantConnect 账号

1. 访问 https://www.quantconnect.com/
2. 点击 "Sign Up"
3. 用邮箱注册，**邮箱不要用公司邮箱，用私人邮箱**（避免离职后无法访问）
4. 验证邮箱
5. 完成基本信息填写

### 步骤 2：获取 API Token 和 User ID

1. 登录后，点击右上角 **Account → API** (或直接访问 https://www.quantconnect.com/account)
2. 在页面上找到 **User ID** 和 **API Token**
3. **复制 User ID** 和 **API Token**（将它们保存在安全的地方，比如密码管理器）

### 步骤 3：用 `lean login` 配置本地 CLI

在你的项目目录中：

```bash
lean login

# 会提示输入
# ? User ID: [输入你的 User ID]
# ? API Token: [输入你的 API Token，不会显示]

# 如果出现 "Successfully logged in."，说明成功了
```

**验证配置**：

```bash
cat ~/.lean/credentials  # macOS / Linux
# 或
type %USERPROFILE%\.lean\credentials  # Windows

# 应该能看到 user-id 和 api-token
```

---

## Data Folder 的结构与数据来源

LEAN 的数据来自两个渠道：

### 🌐 第一渠道：QuantConnect Cloud

当你的 API Key 配置正确后，LEAN 会**自动从 QC Cloud 拉取数据**：

```python
# 你的策略代码中
self.AddEquity("SPY", Resolution.Daily)

# LEAN 会自动查询 QC Cloud：
# "用户 ID xxx 要 SPY 的 Daily 数据吗? 有配额吗?"
# 如果有配额，自动下载到本地缓存 (~/.lean/data/)
```

**免费数据覆盖**：
- ✅ 美国股票（NYSE / NASDAQ，约 8000+ 只）
- ✅ 比特币、以太坊、主流加密
- ❌ 期货（需要数据订阅）
- ❌ 期权（需要高级账号）
- ❌ 非美股（中国 A 股、港股等）

### 💾 第二渠道：本地 Data Folder

`~/.lean/data/` 是 LEAN 的本地数据仓库，结构如下：

```
~/.lean/data/
├── equity/
│   ├── usa/              # 美股数据
│   │   ├── daily/        # 日线
│   │   │   ├── SPY.zip
│   │   │   ├── QQQ.zip
│   │   │   └── ...
│   │   ├── minute/       # 分钟线（如果有）
│   │   │   └── ...
│   │   └── ...
│   ├── cfd/              # 外汇数据
│   └── ...
├── crypto/               # 加密数据
│   ├── daily/
│   │   ├── BTCUSD.zip
│   │   └── ...
│   └── minute/
│       └── ...
└── future/               # 期货数据
    └── ...
```

**数据文件格式**：`.zip` 压缩，内含 CSV 数据

---

## 第一次回测：诊断环境

现在让我们跑一个最小化的回测，诊断环境是否完整。

### 步骤 1：检查 `main.py` 内容

进入项目目录，查看 `lean init` 生成的默认代码：

```bash
cd ~/MyLeanProject
cat main.py  # macOS / Linux
# 或
type main.py  # Windows
```

你应该看到一个空壳算法。

### 步骤 2：用 Hello SPY 策略替换

打开 `main.py`，用这个代码替换：

```python
from AlgorithmImports import *

class HelloAlgorithm(QCAlgorithm):
    def Initialize(self):
        self.SetStartDate(2023, 1, 1)
        self.SetEndDate(2023, 12, 31)
        self.SetCash(100000)
        
        self.AddEquity("SPY", Resolution.Daily)
        self.SetBenchmark("SPY")
    
    def OnData(self, slice):
        if not self.Portfolio.Invested:
            self.SetHoldings("SPY", 1.0)
            self.Log(f"BUY SPY at {self.Securities['SPY'].Close}")
```

**代码解析**：
- **Initialize()** 里：设置时间段、资金、订阅 SPY
- **OnData()** 里：如果还没持仓，就 100% 持仓 SPY

这个策略就是"买入并持有 SPY 一整年"——最简单的基准。

### 步骤 3：本地回测

```bash
lean backtest

# 第一次运行会比较慢（Docker 启动 + 数据下载）
# 预期输出：
# Initializing...
# Running...
# Backtest Complete.
# 输出目录：Results/ 或类似位置
```

**如果成功了**：
- 你会看到一个性能报告（年化收益、Sharpe 等）
- 在 `./logs/` 或 `./results/` 里有详细日志

**如果报错**：

| 错误信息 | 原因 | 解决 |
|---|---|---|
| `Provider not found` | 没配置 API Token，或 Token 无效 | 运行 `lean login` 重新配置 |
| `Docker daemon is not running` | Docker 没启动 | 启动 Docker Desktop 或 `docker daemon` |
| `No such file or directory: main.py` | 没有 main.py 文件 | 运行 `lean init` |
| `Error: Could not find LEAN` | LEAN CLI 没装好 | 运行 `pip install lean` |

### 步骤 4：查看回测结果

回测完成后，查看结果文件：

```bash
# macOS / Linux
ls -la results/  # 应该看到回测输出

# Windows
dir results\

# 寻找这些文件：
# - results.json  （完整数据）
# - backtest_result.json
# - performance.json
```

你也可以在 QuantConnect Cloud 上看结果：

1. 登录 https://www.quantconnect.com/
2. 点击左侧菜单 **Projects → [你的项目名]**（或自动创建）
3. 在 **Backtests** 标签页里，应该能看到刚刚跑的回测

---

## 用 `lean research` 探索数据

除了 `lean backtest`，LEAN CLI 还提供了 Jupyter 环境来快速探索数据。

### 启动 Jupyter

```bash
lean research

# 输出类似：
# Starting LEAN Research environment...
# [I 14:25:30.435 LabApp] Jupyter Lab is running at:
#     http://localhost:8888/?token=...
# [I 14:25:30.435 LabApp] Use Ctrl+C twice to quit.
```

打开浏览器，访问 `http://localhost:8888` 并输入 token。

### 在 Jupyter 里探索数据

创建一个新 Notebook，输入：

```python
# 在 QuantBook 中初始化
from AlgorithmImports import *

qb = QuantBook()

# 拉取 SPY 的一年日线数据
history = qb.History(['SPY'], '2023-01-01', '2023-12-31', Resolution.Daily)

# 查看数据形状
print(f"数据行数: {len(history)}")
print(history.head())

# 计算简单指标
history['sma_50'] = history['close'].rolling(50).mean()

# 绘制 K 线图
import matplotlib.pyplot as plt
plt.figure(figsize=(12, 6))
plt.plot(history.index, history['close'], label='SPY Close', linewidth=2)
plt.plot(history.index, history['sma_50'], label='SMA(50)', alpha=0.7)
plt.legend()
plt.title('SPY 日线及 50 日均线')
plt.xlabel('日期')
plt.ylabel('价格')
plt.grid(True, alpha=0.3)
plt.show()
```

**预期输出**：
```
数据行数: 252
       open    high     low   close     volume
2023-01-03  374.04  383.49  373.45  381.29  41160500
2023-01-04  380.39  380.61  377.88  379.25  41760700
...

（以及一张 K 线图）
```

---

## 配置 `lean.json`（可选优化）

`lean init` 生成的 `lean.json` 控制回测的基本参数。你可以修改以加快迭代：

```json
{
  "data-folder": "data",
  "results-folder": "results",
  "logs-folder": "logs",
  "docker-image-source": "quantconnect/lean:latest",
  "python-venv": null,
  "lean-engine-image": "quantconnect/lean:latest"
}
```

**常用修改**：

```json
{
  "data-folder": "/Users/yourname/.lean/data",  // 指向全局数据目录
  "docker-image-source": "quantconnect/lean:latest-3.11"  // 指定 Python 版本
}
```

---

## 常见错误排查表

| 问题 | 原因 | 解决办法 |
|---|---|---|
| `Provider not found` | API Token 没配或无效 | `lean login` 重新输入 Token |
| `Error: Docker daemon is not running` | Docker Desktop 没启动 | 启动 Docker Desktop（macOS 从 Launchpad；Windows 从开始菜单；Linux `sudo systemctl start docker`） |
| `No space left on device` | 硬盘满了 | 清理空间或指定其他 data-folder |
| `Timeout waiting for data` | 网络慢或 QC Cloud 故障 | 等待 5 分钟再试，或用本地数据 |
| `ModuleNotFoundError: No module named AlgorithmImports` | Python 环境不对 | 确保 `python --version` 是 3.8+，重装 lean |
| `Permission denied: './main.py'` | 文件权限问题 | `chmod +x main.py` (macOS/Linux) |

---

## 最小可行检查清单

完成以下所有项目，才算环境搭好：

- [ ] `python --version` 显示 3.8+
- [ ] `pip --version` 能正常显示
- [ ] `lean --version` 显示版本号
- [ ] `docker --version` 显示版本号（如果装了）
- [ ] `lean login` 成功（显示 "Successfully logged in"）
- [ ] `lean init` 生成了 main.py, lean.json 等文件
- [ ] `lean backtest` 成功完成（没有 Provider / Docker 错误）
- [ ] `lean research` 能启动 Jupyter
- [ ] 能在 Jupyter 里拉取 SPY 历史数据并绘图

如果全部打勾，**恭喜，你的环境完全就绪了！**

---

## 数据管理最佳实践

### 1. 备份你的 API Token

```bash
# 保存 Token（不要 commit 到 git）
# macOS / Linux
cat ~/.lean/credentials

# 截图或复制到安全位置（1Password / LastPass 等）
```

### 2. 定期清理缓存数据

```bash
# 查看 data 文件夹大小
du -sh ~/.lean/data

# 如果超过 50GB，可以清理掉旧的分钟线数据
rm -rf ~/.lean/data/equity/usa/minute/*
```

### 3. 多项目管理

如果你有多个策略项目：

```bash
mkdir -p ~/LeanStrategies/strategy_1
mkdir -p ~/LeanStrategies/strategy_2

# 每个项目独立管理，共享全局 ~/.lean/ 数据和配置
cd ~/LeanStrategies/strategy_1
lean init

cd ~/LeanStrategies/strategy_2
lean init
```

---

## 本节 Checkpoint ✅

学完这节，你应该能回答以下 5 个问题：

- [ ] **用一句话解释 LEAN CLI、Docker、QuantConnect 三者的关系**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  LEAN CLI 是本地开发工具，调用 Docker 容器执行回测，容器内的引擎从 QuantConnect Cloud 拉取数据。
  </details>

- [ ] **为什么必须装 Docker Desktop？如果不装会怎样？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  Docker 提供了隔离的回测执行环境（包含 C# LEAN 引擎）。不装的话，`lean backtest` 无法运行本地回测；但可以在 QC Cloud 网页上回测。
  </details>

- [ ] **QuantConnect API Token 的作用是什么？如果 Token 过期了怎么办？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  Token 用于认证，允许你的 CLI 访问 QC Cloud 的数据库。如果过期，登录 QC 账号，在 Account → API 页面重新生成，再用 `lean login` 更新。
  </details>

- [ ] **`~/.lean/data/` 和 QC Cloud 数据库的区别是什么？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  `~/.lean/data/` 是本地缓存目录（离线高速），QC Cloud 是云端主数据库。LEAN 先查本地，没有就从云端下载到本地。
  </details>

- [ ] **回测报错 "Provider not found" 通常说明什么？如何快速诊断？**
  
  <details>
  <summary>✓ 参考答案</summary>
  
  说明 API Token 没配或无效。快速诊断：`lean login` 重新输入 Token，或用 `lean research` 拉数据测试连接。
  </details>

---

## Quick Check：快速自测

**Q1**：如果你在 Windows 上安装 Python 时没有勾选 "Add Python to PATH"，会发生什么？

<details>
<summary>💡 提示</summary>

想想：Windows CMD/PowerShell 怎样才能找到 python 命令？（提示：PATH 环境变量）
</details>

**Q2**：为什么 LEAN 需要这么多不同的组件？能不能简化？

<details>
<summary>💡 提示</summary>

想想：Python 是跨平台的，但 LEAN 引擎的核心是 C# 的，怎样才能在 Python 里跑 C# 代码？（提示：Docker 容器隔离）
</details>

---

## 总结与下一步

### 本节要点

- **三端安装统一套路**：Python 3.8+ → pip install lean → lean init → docker（可选但推荐）
- **QuantConnect 账号**：必须有，用来认证 + 获取免费数据
- **API Token 是关键**：没它，`lean backtest` 会报 "Provider not found"
- **Data Folder 理解**：本地缓存 (~/.lean/data) + 云端主库 (QC Cloud)
- **第一次 `lean backtest` 是诊断**：成功说明环境完整；失败是三种常见问题（Docker / Token / 文件）

### 下一步

下一节（[[L03-QCAlgorithm基础]]）会深入讲解 QCAlgorithm 类的骨架：
- Initialize() 初始化逻辑
- OnData(slice) 事件处理
- Slice 对象的内部结构
- Log / Debug 日志管理

到那时，你已经有了完整的环境，可以写出实际可运行的策略了。

---

## 附录：环境自检脚本

把以下代码保存为 `check_env.py`，在项目目录里运行：

```python
#!/usr/bin/env python3
"""LEAN 环境自检脚本"""

import subprocess
import sys
import os

def run_cmd(cmd):
    """执行命令并返回输出"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    except Exception as e:
        return -1, "", str(e)

def check():
    print("=" * 60)
    print("LEAN 环境自检")
    print("=" * 60)
    
    # Python 版本
    code, out, err = run_cmd("python3 --version")
    if code == 0:
        print(f"✅ Python: {out}")
    else:
        print(f"❌ Python: 未找到或错误 ({err})")
    
    # pip
    code, out, err = run_cmd("pip3 --version")
    if code == 0:
        print(f"✅ pip: {out}")
    else:
        print(f"❌ pip: 未找到或错误")
    
    # LEAN CLI
    code, out, err = run_cmd("lean --version")
    if code == 0:
        print(f"✅ LEAN CLI: {out}")
    else:
        print(f"❌ LEAN CLI: 未装或未在 PATH 中")
    
    # Docker
    code, out, err = run_cmd("docker --version")
    if code == 0:
        print(f"✅ Docker: {out}")
    else:
        print(f"⚠️  Docker: 未装（可选，仅用于本地回测）")
    
    # 检查 lean 配置文件
    credentials_path = os.path.expanduser("~/.lean/credentials")
    if os.path.exists(credentials_path):
        print(f"✅ LEAN 配置: 已找到 {credentials_path}")
    else:
        print(f"⚠️  LEAN 配置: {credentials_path} 不存在，需要 `lean login`")
    
    # 检查项目文件
    if os.path.exists("main.py"):
        print("✅ main.py: 存在")
    else:
        print("⚠️  main.py: 不存在，需要 `lean init`")
    
    if os.path.exists("lean.json"):
        print("✅ lean.json: 存在")
    else:
        print("⚠️  lean.json: 不存在，需要 `lean init`")
    
    print("=" * 60)

if __name__ == "__main__":
    check()
```

**使用方法**：

```bash
python3 check_env.py

# 输出类似：
# ============================================================
# LEAN 环境自检
# ============================================================
```

### check_env.py 的实际运行结果示例（三端对比）

#### 🍎 macOS（M1 芯片，Homebrew 安装）

```bash
$ python3 check_env.py
============================================================
LEAN 环境自检
============================================================
✅ Python: Python 3.11.8
✅ pip: pip 24.0 from /opt/homebrew/lib/python3.11/site-packages/pip (python 3.11)
✅ LEAN CLI: lean, version 2.24.2
✅ Docker: Docker version 27.0.0, build c9f6b58
✅ LEAN 配置: 已找到 /Users/yourname/.lean/credentials
✅ main.py: 存在
✅ lean.json: 存在
============================================================

# 环境状态：完全 OK，可以跑回测
```

#### 🐧 Linux（Ubuntu 22.04，apt + pip）

```bash
$ python3 check_env.py
============================================================
LEAN 环境自检
============================================================
✅ Python: Python 3.11.5
✅ pip: pip 23.3.2 from /usr/local/lib/python3.11/dist-packages/pip (python 3.11)
✅ LEAN CLI: lean, version 2.24.2
✅ Docker: Docker version 27.0.1, build 17298e6
✅ LEAN 配置: 已找到 /root/.lean/credentials
✅ main.py: 存在
✅ lean.json: 存在
============================================================

# 环境状态：完全 OK
```

#### 🪟 Windows（PowerShell，python.org 安装）

```powershell
PS C:\MyLeanProject> python check_env.py
============================================================
LEAN 环境自检
============================================================
✅ Python: Python 3.11.8
✅ pip: pip 24.0 from C:\Users\yourname\AppData\Local\Programs\Python\Python311\lib\site-packages\pip (python 3.11)
✅ LEAN CLI: lean, version 2.24.2
✅ Docker: Docker version 27.0.0, build c9f6b58
✅ LEAN 配置: 已找到 C:\Users\yourname\.lean\credentials
✅ main.py: 存在
✅ lean.json: 存在
============================================================

# 环境状态：完全 OK
```

### 环境不完整的几个常见例子

**情况 1：没有装 LEAN CLI**

```bash
$ python3 check_env.py
...
❌ LEAN CLI: 未装或未在 PATH 中
...

# 解决：pip3 install lean
```

**情况 2：Docker 未启动（macOS）**

```bash
$ python3 check_env.py
...
✅ Python: Python 3.11.8
✅ LEAN CLI: lean, version 2.24.2
✅ Docker: Docker version 27.0.0, build c9f6b58  ← Docker 装了
⚠️  LEAN 配置: /Users/yourname/.lean/credentials 不存在，需要 `lean login`
...

# 实际跑 lean backtest 时会报错："Cannot connect to Docker daemon"
# 解决：open /Applications/Docker.app（macOS），或从 Docker Desktop 启动
```

**情况 3：API Token 没配置**

```bash
$ python3 check_env.py
...
✅ Python: Python 3.11.8
✅ LEAN CLI: lean, version 2.24.2
⚠️  LEAN 配置: /Users/yourname/.lean/credentials 不存在，需要 `lean login`
...

# 实际跑 lean backtest 时会报："Provider not found" 错误
# 解决：lean login，输入 User ID 和 API Token
```
# ✅ Python: Python 3.11.0
# ✅ pip: pip 23.0 from ...
# ✅ LEAN CLI: 2.0.x
# ✅ Docker: Docker version 20.10.x
# ✅ LEAN 配置: 已找到 /Users/xxx/.lean/credentials
# ✅ main.py: 存在
# ✅ lean.json: 存在
# ============================================================
```

---

Related:
- [[L01-LEAN概览与算法交易范式|L01 — LEAN 概览与算法交易范式]]
- [[L03-QCAlgorithm基础|L03 — QCAlgorithm 基础]]
- [[README|课程索引]]

Tags:
#lean #安装配置 #环境搭建 #lesson #QuantConnect-CLI
