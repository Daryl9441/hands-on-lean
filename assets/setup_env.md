# LEAN CLI 环境安装与配置指南

> 本指南覆盖 **macOS、Linux、Windows** 上的完整安装流程，包括 Docker、LEAN CLI、QuantConnect 账号和本地数据配置。
> 
> 预计耗时：30-45 分钟（取决于网络和操作系统）

---

## 目录

1. [前置要求](#前置要求)
2. [Part 1: Docker Desktop 安装](#part-1-docker-desktop-安装)
3. [Part 2: LEAN CLI 安装](#part-2-lean-cli-安装)
4. [Part 3: QuantConnect 账号与 API Token](#part-3-quantconnect-账号与-api-token)
5. [Part 4: 数据文件夹配置](#part-4-数据文件夹配置)
6. [Part 5: 首次项目初始化](#part-5-首次项目初始化)
7. [Part 6: 运行回测](#part-6-运行回测)
8. [Part 7: 环境验证](#part-7-环境验证)
9. [免费用户 vs 付费用户数据配额](#免费用户-vs-付费用户数据配额)
10. [常见安装问题 FAQ](#常见安装问题-faq)
11. [进阶配置](#进阶配置)

---

## 前置要求

- **计算机**：Intel/Apple Silicon (Mac)、x86-64 (Linux/Windows)
- **RAM**：至少 8GB（推荐 16GB）；Docker 容器需 4GB+ 分配
- **磁盘**：至少 20GB 空闲空间（LEAN Docker image 约 8GB）
- **网络**：稳定的互联网连接（初次拉取 Docker image）
- **账号**：免费的 QuantConnect 账号（用于云端回测和数据）

---

## Part 1: Docker Desktop 安装

LEAN 在 Docker 容器中运行，必须先安装 Docker Desktop。

### macOS

#### 1. 下载 Docker Desktop
- 访问 https://docs.docker.com/desktop/install/mac-install/
- 选择对应芯片：
  - **Apple Silicon (M1/M2/M3)**：`Docker.dmg (Apple Silicon)`
  - **Intel**：`Docker.dmg (Intel)`
- 下载 `.dmg` 文件

#### 2. 安装步骤
```bash
# 双击 Docker.dmg，将 Docker 图标拖到 Applications 文件夹
# 完成后，从 Applications → Docker 启动
```

#### 3. 验证安装
```bash
docker --version
# 输出：Docker version 27.X.Y, build abc123
```

---

### Linux (Ubuntu/Debian)

```bash
# 1. 卸载旧版本（如有）
sudo apt-get remove docker docker-engine docker.io containerd runc

# 2. 更新包管理器
sudo apt-get update
sudo apt-get install ca-certificates curl gnupg lsb-release

# 3. 添加 Docker 官方 GPG 密钥
sudo mkdir -m 0755 -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
  sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# 4. 添加 Docker 源
echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list

# 5. 安装 Docker
sudo apt-get update
sudo apt-get install docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin

# 6. 启动 Docker 服务
sudo systemctl start docker
sudo systemctl enable docker

# 7. 验证
docker --version
```

---

### Windows

1. **系统要求**：
   - Windows 10（Version 2004+）或 Windows 11
   - Hyper-V 或 WSL2 启用（通常默认启用）
   - 至少 4GB RAM 分配给 Docker

2. **下载**：https://docs.docker.com/desktop/install/windows-install/

3. **安装**：双击 `.exe` 文件，按提示完成安装

4. **验证**：
   ```powershell
   docker --version
   ```

---

## Part 2: LEAN CLI 安装

### macOS & Linux

```bash
# 1. 安装 Homebrew（macOS 用户）
# 访问 https://brew.sh 或运行：
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. 用 Homebrew 安装 LEAN CLI
brew tap quantconnect/lean
brew install lean

# 3. 验证安装
lean version
# 输出：LEAN 1.0.170+ ...
```

### Linux (apt 包管理)

```bash
# 添加 QuantConnect 源
sudo add-apt-repository ppa:quantconnect/lean
sudo apt-get update

# 安装 LEAN CLI
sudo apt-get install lean

# 验证
lean version
```

### Windows (Chocolatey)

```powershell
# 1. 安装 Chocolatey（如未安装）
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# 2. 安装 LEAN
choco install lean

# 3. 验证
lean version
```

---

## Part 3: QuantConnect 账号与 API Token

### 步骤 1: 创建免费账号

1. 访问 https://www.quantconnect.com
2. 点击右上角 **"Sign Up"** 或 **"Register"**
3. 输入邮箱、密码、用户名
4. 验证邮箱（检查垃圾箱）
5. 登录 QuantConnect Web Dashboard

### 步骤 2: 在 QC Web UI 获取 API Token

1. **登录 QuantConnect**：https://www.quantconnect.com/account
2. **导航到设置**：点击右上角用户头像 → **"Account Settings"**
3. **找到 API 密钥部分**：左侧菜单 → **"API Tokens"** 或 **"Credentials"**
4. **复制 User ID 和 API Token**
   - `User ID`：示例 `u12345`（用户唯一标识）
   - `API Token`：示例 `abc123def456...`（长字符串密钥）
   - ⚠️ **不要分享此 Token**

### 步骤 3: 用 LEAN CLI 登录

```bash
# 运行登录命令
lean login

# 按提示输入：
# • Email: your.email@example.com
# • Password: your_password
# • 如启用了 2FA，输入验证码

# 登录成功后，凭证自动保存到 ~/.lean/credentials
# 验证凭证
cat ~/.lean/credentials  # macOS/Linux
type %USERPROFILE%\.lean\credentials  # Windows
```

---

## Part 4: 数据文件夹配置

LEAN 需要一个本地数据文件夹来存储历史数据、缓存和项目文件。

### 创建数据文件夹结构

```bash
# macOS/Linux
mkdir -p ~/Data
mkdir -p ~/Data/equity
mkdir -p ~/Data/crypto
mkdir -p ~/Data/forex

# Windows
mkdir %USERPROFILE%\Data
mkdir %USERPROFILE%\Data\equity
mkdir %USERPROFILE%\Data\crypto
mkdir %USERPROFILE%\Data\forex
```

### 配置环境变量

#### macOS/Linux

```bash
# 临时设置（仅当前 shell 会话）
export LEAN_DATA_FOLDER=~/Data

# 永久设置（追加到 shell 配置文件）
# 对于 Zsh（macOS 默认）：
echo 'export LEAN_DATA_FOLDER=~/Data' >> ~/.zshrc
source ~/.zshrc

# 对于 Bash：
echo 'export LEAN_DATA_FOLDER=~/Data' >> ~/.bashrc
source ~/.bashrc

# 验证
echo $LEAN_DATA_FOLDER  # 应输出: ~/Data
```

#### Windows（PowerShell）

```powershell
# 永久设置环境变量
[Environment]::SetEnvironmentVariable("LEAN_DATA_FOLDER", "$env:USERPROFILE\Data", "User")

# 重启 PowerShell 后验证
echo $env:LEAN_DATA_FOLDER  # 应输出: C:\Users\YourUsername\Data
```

### 验证数据文件夹

```bash
# 列出可用的数据集
lean data list

# 应返回可下载的数据源列表（需有网络连接）
```

---

## Part 5: 首次项目初始化

### 创建 LEAN 项目

```bash
# 创建一个新项目
lean init my_first_algo

# 进入项目目录
cd my_first_algo

# 查看项目结构
# my_first_algo/
# ├── main.py           # 算法代码
# ├── config.json       # 配置文件
# ├── data/             # 本地数据文件夹（可选）
# └── requirements.txt  # Python 依赖
```

### 编写简单算法示例

```python
# main.py
from AlgorithmImports import *

class MyAlgorithm(QCAlgorithm):
    def Initialize(self):
        # 设置回测时间范围
        self.SetStartDate(2020, 1, 1)
        self.SetEndDate(2020, 12, 31)
        
        # 初始现金
        self.SetCash(100000)
        
        # 添加 SPY（标普 500 ETF）
        self.AddEquity("SPY", Resolution.Daily)
    
    def OnData(self, slice):
        # 简单策略：首次进入时买入并持仓
        if not self.Portfolio.Invested:
            self.SetHoldings("SPY", 1.0)  # 买入 100% SPY
            self.Log(f"买入 SPY 于 {self.Time}")
```

---

## Part 6: 运行回测

### 本地 CLI 回测（使用 Docker）

```bash
# 进入项目目录
cd my_first_algo

# 运行回测
lean backtest .

# Docker 会自动拉取最新 LEAN 镜像并运行
# 输出：
# Docker container started...
# Backtest running...
# Backtest complete!
# Results saved to: result.json
```

### 云端回测（QC Cloud）

```bash
# 推送项目到 QC Cloud
lean cloud push

# 查看云端运行状态
lean cloud status

# 下载回测结果
lean cloud pull
```

---

## Part 7: 环境验证

运行环境自检脚本来验证所有依赖是否正确安装：

```bash
# 进入课程 assets 目录
cd path/to/lean-course/assets

# 运行自检脚本
python3 check_env.py

# 输出示例：
# ============================================================
# LEAN 环境自检工具
# ============================================================
# ✓ LEAN CLI: 1.0.170
# ✓ Docker: 已运行
# ✓ QC 凭证: 已配置
# ✓ Data Folder: ~/Data
# ✓ Python 环境: 3.10.5
# ✓ 互联网连接: 可用
# ✓ 磁盘空间: 45.3 GB
#
# 总计: 8/8 项通过
# ✓ 环境就绪！可以开始 LEAN 开发。
```

---

## 免费用户 vs 付费用户数据配额

### 免费账号限制

| 功能 | 限制 |
|------|------|
| **每日数据下载配额** | 5 GB/天 |
| **回测历史数据保留** | 7 天 |
| **同时运行回测数量** | 1 个 |
| **云计算资源** | 共享（可能变慢） |
| **支持的数据种类** | US Equity, Forex, Crypto |
| **API 请求限制** | 1000 请求/小时 |

**超过配额时的解决方案**：
1. 等待 24 小时后重试（每日 UTC 0:00 重置）
2. 使用 `create_tiny_sample.py` 生成离线样本数据进行开发测试
3. 使用云端回测避免本地数据拉取（需配额）
4. 升级到付费计划（$99/月或按需付费）

### 付费账号优势

| 功能 | 优势 |
|------|------|
| **每日数据下载配额** | 100 GB/日，无限期保留 |
| **同时回测** | 5 个并行 |
| **数据类型** | 所有资产类（期权、期货、债券等） |
| **优先队列** | 快速计算 |
| **研究环境** | 高优先级 |
| **高频数据** | Tick 级数据访问 |

**推荐路径**：
- 初学者：用免费账号 + 本地样本数据（`create_tiny_sample.py`）学习
- 研究阶段：免费账号，按需升级以获取更多数据
- 实盘前：升级到付费，确保数据完整性和回测准确性

---

## 常见安装问题 FAQ

### Q1: Docker 无法启动

**问题**：`Error: Cannot connect to Docker daemon`

**解决方案**：

**macOS**：
```bash
# 方法 1: 从 Applications 启动
open -a Docker

# 方法 2: 等待 Docker 完全启动（通常需要 30 秒）
sleep 30
docker ps  # 应返回容器列表
```

**Linux**：
```bash
sudo systemctl start docker
sudo systemctl status docker  # 验证状态
docker ps  # 应返回容器列表
```

**Windows**：
- 从开始菜单搜索 "Docker Desktop" 并启动
- 或在 PowerShell 中：`Start-Process "C:\Program Files\Docker\Docker\Docker.exe"`

---

### Q2: `lean` 命令找不到

**问题**：`Command not found: lean`

**解决方案**：

```bash
# 验证安装
which lean  # macOS/Linux
where.exe lean  # Windows

# 如果未找到，重新安装
brew install lean  # macOS
sudo apt-get install lean  # Linux
choco install lean  # Windows

# 重启 Terminal/PowerShell 后重试
```

---

### Q3: QC 登录失败

**问题**：`Authentication failed` 或 `Invalid credentials`

**解决方案**：

```bash
# 清除旧凭证
rm ~/.lean/credentials  # macOS/Linux
del %USERPROFILE%\.lean\credentials  # Windows

# 重新登录
lean login

# 按提示输入邮箱和密码
# 如启用了两步验证 (2FA)，输入验证码
```

---

### Q4: 数据下载超过免费配额

**问题**：`Error: Daily data limit exceeded`

**解决方案**：

```bash
# 方法 1: 使用本地生成的样本数据
python3 create_tiny_sample.py --tickers SPY,QQQ --years 2023,2024

# 方法 2: 只下载必要的数据
lean data download --symbol SPY --start-date 2020-01-01 --end-date 2020-12-31

# 方法 3: 使用云端回测（避免本地数据拉取）
lean cloud push
lean cloud backtest

# 方法 4: 等待 24 小时后重试（每日 UTC 0:00 重置）
```

---

### Q5: Docker 内存不足

**问题**：回测过程中 Docker 容器被杀死或进程挂起

**解决方案**：

**macOS/Windows（Docker Desktop）**：
```
Docker Desktop → Preferences → Resources
• Memory: 增加到 8GB 或更多
• Swap: 建议 2GB+
```

**Linux**：
```bash
sudo vi /etc/docker/daemon.json
# 添加或修改：
{
  "memory": "8g",
  "memory-swap": "10g"
}

# 重启 Docker
sudo systemctl restart docker
```

---

### Q6: 中文显示乱码

**问题**：回测输出中中文显示为 `\u4e2d\u6587`

**解决方案**：

```bash
# 设置系统语言环境
export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8

# 或更新 shell 配置文件
echo 'export LANG=en_US.UTF-8' >> ~/.bashrc
source ~/.bashrc
```

---

### Q7: M1/M2/M3 Mac 上 Docker in Docker 问题

**问题**：在 Apple Silicon Mac 上运行 LEAN 回测时出现架构错误

**原因**：LEAN Docker 镜像基于 x86-64，在 ARM64 (Apple Silicon) 上需要仿真

**解决方案**：

1. **方法 1: 使用 Rosetta 仿真（推荐）**
   ```bash
   # Docker Desktop 设置：
   # Docker Desktop → Settings → Features in Development
   # 启用 "Use Rosetta for x86/amd64 emulation on Apple Silicon"
   ```

2. **方法 2: 强制 x86 构建**
   ```bash
   docker run --platform linux/amd64 quantconnect/lean:latest
   ```

3. **方法 3: 使用云端回测**
   ```bash
   lean cloud push
   # 避免本地 Docker 仿真问题
   ```

---

## 进阶配置

### 配置 IDE（推荐 VS Code）

```bash
# 1. 安装 VS Code Python 扩展
code --install-extension ms-python.python
code --install-extension ms-python.vscode-pylance

# 2. 创建 .vscode/settings.json
cat > .vscode/settings.json << 'EOF'
{
  "python.defaultInterpreterPath": "python3",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "ms-python.python",
  "[python]": {
    "editor.formatOnSave": true,
    "editor.defaultFormatter": "ms-python.python"
  }
}
EOF
```

### 性能优化

- **增加 Docker 内存**：≥ 8GB（见 Q5）
- **使用 SSD**：数据文件夹应在 SSD 上，提升数据读写速度
- **本地数据优先**：下载常用数据到本地，减少云端 API 调用

### 多项目管理

```bash
# 为不同策略创建独立项目
lean init equity_strategy
lean init crypto_strategy
lean init options_strategy

# 每个项目有独立的 config.json 和 main.py
cd equity_strategy
lean backtest .
```

### 云端与本地切换

```bash
# 本地回测（完全离线，需要数据下载）
lean backtest . --local

# 云端回测（需要 QC 账号，无需本地数据）
lean cloud push
lean cloud backtest

# 查看历史回测
lean cloud list --type backtests
```

---

## 总结：安装检查清单

- [ ] Docker Desktop 已安装且运行
- [ ] LEAN CLI 已安装，`lean version` 返回版本号
- [ ] QuantConnect 免费账号已创建
- [ ] 从 QC Web UI 获取了 API Token
- [ ] `lean login` 成功，凭证已保存
- [ ] 数据文件夹已创建（`~/Data` 或自定义路径）
- [ ] `LEAN_DATA_FOLDER` 环境变量已设置
- [ ] `lean init my_first_algo` 项目创建成功
- [ ] `python3 check_env.py` 返回全部 ✓
- [ ] 本地或云端回测已成功运行

---

**最后更新**：2026-04-19  
**LEAN 版本**：1.0.170+  
**维护者**：QuantConnect & Claude Code

如有问题，参考 `troubleshooting.md` 或访问 https://www.quantconnect.com/support
