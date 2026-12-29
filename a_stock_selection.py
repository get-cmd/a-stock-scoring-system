"""A股多因子选股 - 获取今日选股结果。"""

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


def fetch_a_stock_data(stock_code: str, periods: int = 300) -> pd.DataFrame:
    """从网络获取A股数据。使用baostock接口。
    
    Args:
        stock_code: A股代码，如 '000001', '600000'
        periods: 获取交易日数
        
    Returns:
        OHLCV DataFrame
    """
    return fetch_a_stock_with_baostock(stock_code, periods)


def fetch_a_stock_with_baostock(stock_code: str, periods: int = 300) -> pd.DataFrame:
    """使用 baostock 获取A股数据。"""
    try:
        import baostock as bs
    except ImportError:
        raise ImportError("请安装 baostock: pip install baostock")
    
    try:
        # 转换A股代码格式 (000001 -> sz.000001 或 600000 -> sh.600000)
        if stock_code.startswith('6'):
            code = f"sh.{stock_code}"
        elif stock_code.startswith('0'):
            code = f"sz.{stock_code}"
        else:
            code = f"sh.{stock_code}"
        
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
        
        if df.empty or len(df) < 10:
            bs.logout()
            raise ValueError(f"数据不足: 仅获得 {len(df)} 条")
        
        df['date'] = pd.to_datetime(df['date'])
        df = df.set_index('date')
        df = df.sort_index()
        
        # 标准化列名
        for col in ['open', 'high', 'low', 'close', 'volume']:
            df[col] = df[col].astype(float)
        
        bs.logout()
        return df[['open', 'high', 'low', 'close', 'volume']].tail(periods)
    except Exception as e:
        try:
            bs.logout()
        except:
            pass
        raise RuntimeError(f"获取 {stock_code} 失败: {str(e)[:50]}")


def main():
    print("=" * 70)
    print("A股多因子选股策略 - 今日选股结果")
    print("=" * 70)
    print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # 选择A股样本（蓝筹股+成长股的组合）
    # 000001: 平安银行
    # 000858: 五粮液
    # 000333: 美的集团
    # 600000: 浦发银行
    # 600519: 贵州茅台
    # 600309: 万华化学
    # 000858: 五粮液
    # 600036: 招商银行
    
    stocks = [
        ('000001', '平安银行'),
        ('000858', '五粮液'),
        ('000333', '美的集团'),
        ('600000', '浦发银行'),
        ('600519', '贵州茅台'),
        ('600309', '万华化学'),
        ('600036', '招商银行'),
        ('600900', '长江电力'),
    ]

    data_map = {}
    print("正在获取A股数据...")
    
    for code, name in stocks:
        try:
            print(f"  {name:12} ({code}) ...", end=" ")
            data_map[code] = fetch_a_stock_data(code, periods=250)
            print(f"✓ ({len(data_map[code])} 条数据)")
        except Exception as e:
            print(f"✗ ({str(e)[:30]}...)")

    if not data_map:
        print("\n❌ 无法获取任何A股数据，请检查网络或安装依赖:")
        print("   pip install akshare baostock")
        return

    print()
    print("正在进行多因子分析...")

    # 使用多因子引擎生成信号
    engine = SignalEngine(top_n=3, rebalance_freq=20, momentum_window=20, vol_window=20)
    signals = engine.generate(data_map)

    # 获取最新日期的选股结果
    print()
    print("=" * 70)
    print("今日选股结果 (等权配置)")
    print("=" * 70)

    today_selected = []
    stock_map = {code: name for code, name in stocks}
    
    for code in sorted(signals.keys()):
        sig = signals[code]
        latest_date = sig.index[-1]
        latest_signal = sig.iloc[-1]

        if latest_signal > 0:
            name = stock_map.get(code, code)
            today_selected.append((code, name, latest_signal, latest_date))

    if today_selected:
        print(f"\n✓ 选中数量: {len(today_selected)} 只")
        print()
        for code, name, weight, date in today_selected:
            print(f"  ✓ {name:12} ({code}) | 权重: {weight*100:5.1f}% | 日期: {date.strftime('%Y-%m-%d')}")
        print()
        print("持仓建议: 等权配置上述股票")
    else:
        print("\n⚠ 今日无选中股票")

    print()
    print("=" * 70)
    print("其他股票信息")
    print("=" * 70)
    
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
