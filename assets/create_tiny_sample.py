#!/usr/bin/env python3
"""
生成离线微型样本数据
用于无网络环境下的 LEAN 开发和测试
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import argparse

def generate_sample_data(
    tickers=['SPY', 'QQQ'],
    years=[2023, 2024],
    output_dir=None,
    seed=42
):
    """
    生成样本 OHLCV 数据
    
    Args:
        tickers: 股票代码列表
        years: 年份列表
        output_dir: 输出目录
        seed: 随机种子
    """
    
    if output_dir is None:
        output_dir = os.path.expanduser("~/Data")
    
    os.makedirs(f"{output_dir}/equity", exist_ok=True)
    
    np.random.seed(seed)
    
    total_rows = 0
    
    for ticker in tickers:
        for year in years:
            # 生成交易日期（排除周末和节假日）
            start_date = pd.Timestamp(f"{year}-01-01")
            end_date = pd.Timestamp(f"{year}-12-31")
            dates = pd.bdate_range(start_date, end_date)
            
            n = len(dates)
            
            # 生成价格数据（几何布朗运动）
            mu = 0.05 / 252  # 年化 5%
            sigma = 0.15 / np.sqrt(252)  # 年化 15% 波动率
            
            # 起始价格（基于代码的哈希）
            start_price = 100 + (hash(ticker) % 100)
            
            # 生成对数收益率
            log_returns = np.random.normal(mu, sigma, n)
            prices = start_price * np.exp(np.cumsum(log_returns))
            
            # OHLCV
            open_prices = prices + np.random.randn(n) * prices * 0.01
            close_prices = prices + np.random.randn(n) * prices * 0.01
            high_prices = np.maximum(open_prices, close_prices) + \
                         abs(np.random.randn(n) * prices * 0.02)
            low_prices = np.minimum(open_prices, close_prices) - \
                        abs(np.random.randn(n) * prices * 0.02)
            volumes = np.random.randint(500000, 5000000, n)
            
            # 创建 DataFrame
            df = pd.DataFrame({
                'time': dates,
                'open': open_prices,
                'high': high_prices,
                'low': low_prices,
                'close': close_prices,
                'volume': volumes
            })
            
            # 保存为 CSV
            ticker_dir = f"{output_dir}/equity/{ticker}"
            os.makedirs(ticker_dir, exist_ok=True)
            
            csv_path = f"{ticker_dir}/{year}.csv"
            df.to_csv(csv_path, index=False)
            
            total_rows += len(df)
            print(f"✓ {ticker} {year}: {csv_path} ({len(df)} 行)")
    
    print(f"\n总计: {total_rows} 行数据已生成")
    print(f"数据位置: {output_dir}")
    print("\n✓ 离线样本数据准备完成！")
    print("  可用于本地回测，但不是真实行情数据。")

def main():
    parser = argparse.ArgumentParser(
        description="生成 LEAN 离线微型样本数据"
    )
    parser.add_argument(
        '--tickers',
        type=str,
        default='SPY,QQQ',
        help='股票代码（逗号分隔）'
    )
    parser.add_argument(
        '--years',
        type=str,
        default='2023,2024',
        help='年份（逗号分隔）'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='输出目录（默认: ~/Data）'
    )
    
    args = parser.parse_args()
    
    tickers = args.tickers.split(',')
    years = [int(y) for y in args.years.split(',')]
    
    print("=" * 60)
    print("LEAN 离线样本数据生成工具")
    print("=" * 60)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"代码: {tickers}")
    print(f"年份: {years}")
    print()
    
    generate_sample_data(
        tickers=tickers,
        years=years,
        output_dir=args.output
    )

if __name__ == '__main__':
    main()
