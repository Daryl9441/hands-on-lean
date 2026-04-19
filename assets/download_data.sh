#!/bin/bash

# ================================================================
# LEAN 数据下载脚本
# ================================================================
# 说明：
#   此脚本支持在线下载 OHLCV 数据和离线生成样本数据
#   支持自动 fallback：如果在线下载失败，则生成本地样本数据
#
# 使用方法：
#   ./download_data.sh                    # 默认下载 SPY, QQQ, BTCUSD
#   ./download_data.sh --output ~/MyData  # 自定义输出目录
#
# ================================================================
# 免费用户数据配额（重要）
# ================================================================
# • 每日下载限制：5 GB/天
# • 并发请求限制：10 个
# • 数据保留期：7 天（后自动清除）
#
# 超过配额时：
#   1. 等待 24 小时（UTC 0:00 重置）
#   2. 使用本脚本生成的离线样本数据进行开发
#   3. 或升级到付费计划（$99/月）
# ================================================================

set -e

# 配置
DATA_FOLDER="${LEAN_DATA_FOLDER:-$HOME/Data}"
SYMBOLS=("SPY" "QQQ" "BTCUSD")
YEAR=2024

echo "=========================================="
echo "LEAN 数据下载与生成工具"
echo "=========================================="
echo "数据输出目录: $DATA_FOLDER"
echo "下载符号: ${SYMBOLS[@]}"
echo "时间范围: $YEAR"
echo "执行时间: $(date)"
echo ""
echo "⚠️  注意（免费用户）："
echo "   • 每日配额：5 GB"
echo "   • 如超过配额，脚本将自动生成离线样本数据"
echo "   • 离线数据仅用于学习，非真实行情"
echo ""

# 创建数据文件夹结构
mkdir -p "$DATA_FOLDER/equity"
mkdir -p "$DATA_FOLDER/crypto"

# ================================================================
# 函数 1: 在线下载数据
# ================================================================
download_with_lean() {
    symbol=$1
    year=$2

    echo "▶ 尝试在线下载: $symbol ($year)..."

    # 检查 LEAN CLI 是否可用
    if ! command -v lean &> /dev/null; then
        echo "  ⚠ LEAN CLI 未安装，跳过在线下载"
        return 1
    fi

    # 尝试下载
    if lean data download \
            --symbol "$symbol" \
            --start-date "$year-01-01" \
            --end-date "$year-12-31" \
            --resolution Daily \
            2>/dev/null; then
        echo "  ✓ $symbol 下载成功"
        return 0
    else
        echo "  ✗ $symbol 下载失败（可能原因：网络、配额、数据不可用）"
        return 1
    fi
}

# ================================================================
# 函数 2: 离线生成样本数据
# ================================================================
create_fallback_data() {
    symbol=$1
    year=$2

    echo "▶ 生成离线样本数据: $symbol ($year)..."

    # 使用内嵌 Python 脚本生成 CSV 数据
    python3 << PYEOF
import pandas as pd
import numpy as np
import os

symbol = "$symbol"
year = $year

# 生成交易日期（排除周末）
start = pd.Timestamp(f"{year}-01-01")
end = pd.Timestamp(f"{year}-12-31")
dates = pd.bdate_range(start, end)

# 生成 OHLCV 数据（基于几何布朗运动）
np.random.seed(hash(symbol) % 2**32)
n = len(dates)

# 起始价格（基于代码的哈希值）
start_price = 100 + (hash(symbol) % 100)

# 生成价格轨迹（几何布朗运动）
mu = 0.05 / 252  # 年化 5% 收益
sigma = 0.15 / np.sqrt(252)  # 年化 15% 波动率
log_returns = np.random.normal(mu, sigma, n)
prices = start_price * np.exp(np.cumsum(log_returns))

# 生成 OHLCV
open_price = prices + np.random.randn(n) * prices * 0.005
close_price = prices + np.random.randn(n) * prices * 0.005
high_price = np.maximum(open_price, close_price) + abs(np.random.randn(n) * prices * 0.01)
low_price = np.minimum(open_price, close_price) - abs(np.random.randn(n) * prices * 0.01)
volume = np.random.randint(1000000, 10000000, n)

df = pd.DataFrame({
    'time': dates,
    'open': open_price,
    'high': high_price,
    'low': low_price,
    'close': close_price,
    'volume': volume
})

# 确定输出目录
if symbol == "BTCUSD":
    base_dir = "$DATA_FOLDER/crypto"
    ticker = "BTCUSD"
else:
    base_dir = "$DATA_FOLDER/equity"
    ticker = symbol

# 创建目录并保存 CSV
out_dir = os.path.join(base_dir, ticker)
os.makedirs(out_dir, exist_ok=True)

csv_path = os.path.join(out_dir, f"{year}.csv")
df.to_csv(csv_path, index=False)

print(f"  ✓ 生成: {csv_path} ({len(df)} 行)")
PYEOF
}

# ================================================================
# 阶段 1: 尝试在线下载
# ================================================================
echo ""
echo "=========================================="
echo "阶段 1: 尝试在线下载数据"
echo "=========================================="
echo ""

download_success=0
for symbol in "${SYMBOLS[@]}"; do
    if download_with_lean "$symbol" "$YEAR"; then
        ((download_success++))
    fi
done

echo ""

# ================================================================
# 阶段 2: 根据结果决定下一步
# ================================================================
if [ $download_success -eq ${#SYMBOLS[@]} ]; then
    # 全部成功
    echo "✓ 全部数据下载成功！"
    echo ""
    echo "数据位置: $DATA_FOLDER"
    echo ""
    echo "下一步："
    echo "  lean init my_algo"
    echo "  cd my_algo"
    echo "  lean backtest ."
    exit 0
else
    # 部分或全部失败
    echo "⚠ 在线下载部分或全部失败"
    echo ""
    echo "可能原因："
    echo "  1. LEAN CLI 未安装"
    echo "  2. 超过每日配额（免费用户 5GB/天）"
    echo "  3. 网络连接问题"
    echo "  4. QuantConnect 服务暂不可用"
    echo ""
    echo "使用解决方案："
    echo "  ✓ 生成本地样本数据用于开发和学习"
    echo ""
    echo "=========================================="
    echo "阶段 2: 生成离线样本数据"
    echo "=========================================="
    echo ""

    # 生成所有符号的离线数据
    for symbol in "${SYMBOLS[@]}"; do
        create_fallback_data "$symbol" "$YEAR"
    done

    echo ""
    echo "=========================================="
    echo "离线数据生成完成"
    echo "=========================================="
    echo ""
    echo "✓ 样本数据已生成！"
    echo "  位置: $DATA_FOLDER"
    echo ""
    echo "⚠️  重要提示："
    echo "  • 这是生成的示例数据，不是真实行情"
    echo "  • 用途：本地算法开发和测试"
    echo "  • 不应用于实盘交易决策"
    echo ""
    echo "获取真实数据的方式："
    echo "  1. 等待 24 小时后重试在线下载（配额每日 UTC 0:00 重置）"
    echo "  2. 升级到付费 QuantConnect 账号（$99/月）"
    echo "  3. 使用云端回测（lean cloud push），无需本地数据"
    echo ""
    echo "快速开始（使用样本数据）："
    echo "  lean init my_algo"
    echo "  cd my_algo"
    echo "  lean backtest ."
    echo ""

    exit 0
fi
