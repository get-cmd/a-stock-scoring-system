"""A股多因子选股 - 简化版。"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Add the skill module to path
sys.path.insert(0, str(Path(__file__).resolve().parent / "multi-factor"))
from example_signal_engine import SignalEngine


def fetch_a_stock_data(stock_code: str, periods: int = 250) -> pd.DataFrame:
    """使用 baostock 获取A股数据。"""
    import baostock as bs
    
    # 转换A股代码格式
    if stock_code.startswith('6'):
        code = f"sh.{stock_code}"
    else:
        code = f"sz.{stock_code}"
    
    # 计算开始日期
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=periods*2)).strftime('%Y-%m-%d')
    
    bs.login()
    
    rs = bs.query_history_k_data_plus(
        code,
        fields="date,open,high,low,close,volume",
        start_date=start_date,
        end_date=end_date,
        frequency="d",
        adjustflag="2"  # 前复权
    )
    
    df = rs.get_data()
    bs.logout()
    
    if df.empty:
        raise ValueError("无数据")
    
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date')
    
    for col in ['open', 'high', 'low', 'close', 'volume']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    return df[['open', 'high', 'low', 'close', 'volume']].dropna().tail(periods)


def main():
    print("=" * 70)
    print("A股多因子选股策略 - 今日选股结果")
    print("=" * 70)
    print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # 选择高流动性蓝筹股
    stocks = [
        ('000001', '平安银行'),
        ('000858', '五粮液'),
        ('000333', '美的集团'),
        ('600519', '贵州茅台'),
        ('600036', '招商银行'),
    ]

    data_map = {}
    print("正在获取A股数据...\n")
    
    for code, name in stocks:
        try:
            print(f"  {name:12} ({code}) ...", end=" ", flush=True)
            df = fetch_a_stock_data(code, periods=250)
            data_map[code] = df
            print(f"✓ {len(df)} 条")
        except Exception as e:
            print(f"✗ {str(e)[:40]}")

    if len(data_map) < 2:
        print("\n❌ 获取数据不足，需要至少2只股票进行截面分析")
        return

    print(f"\n✓ 成功获取 {len(data_map)} 只股票数据\n")
    print("=" * 70)
    print("正在进行多因子分析...")
    print("=" * 70)

    # 使用多因子引擎生成信号
    engine = SignalEngine(top_n=2, rebalance_freq=20)
    signals = engine.generate(data_map)

    # 获取最新日期的选股结果
    print()

    today_selected = []
    stock_map = {code: name for code, name in stocks}
    
    for code in sorted(signals.keys()):
        sig = signals[code]
        latest_date = sig.index[-1]
        latest_signal = sig.iloc[-1]

        if latest_signal > 0:
            name = stock_map.get(code, code)
            today_selected.append((code, name, latest_signal, latest_date))

    print("=" * 70)
    print("📊 今日选股结果")
    print("=" * 70)

    if today_selected:
        print(f"\n✓ 入选数量: {len(today_selected)} 只\n")
        for code, name, weight, date in today_selected:
            print(f"  ✓ {name:12} ({code}) | 权重: {weight*100:5.1f}% | 日期: {date.strftime('%Y-%m-%d')}")
        print(f"\n💡 建议: 等权配置上述 {len(today_selected)} 只股票")
    else:
        print("\n⚠ 今日无选中股票")

    print()
    print("=" * 70)
    print("其他股票信息")
    print("=" * 70)
    print()
    
    not_selected = []
    for code in sorted(signals.keys()):
        sig = signals[code]
        latest_signal = sig.iloc[-1]
        if latest_signal == 0:
            name = stock_map.get(code, code)
            not_selected.append((code, name))
    
    if not_selected:
        for code, name in not_selected:
            print(f"  ✗ {name:12} ({code}) | 未入选")

    print()


if __name__ == "__main__":
    main()
