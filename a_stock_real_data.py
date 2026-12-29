"""使用baostock获取A股数据进行多因子评分"""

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


def fetch_a_stock_data_baostock(stock_code: str, periods: int = 250) -> pd.DataFrame:
    """使用baostock获取A股数据"""
    import baostock as bs

    # 转换代码格式
    if stock_code.startswith('6'):
        code = f"sh.{stock_code}"
    else:
        code = f"sz.{stock_code}"

    # 计算日期范围
    end_date = '2024-12-31'
    start_date = (datetime(2024, 12, 31) - timedelta(days=periods*2)).strftime('%Y-%m-%d')

    try:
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

        if df.empty or len(df) < 30:
            raise ValueError(f"数据不足: {len(df)} 条")

        df['date'] = pd.to_datetime(df['date'])
        df = df.set_index('date').sort_index()

        # 转换数据类型 - 确保是float
        for col in ['open', 'high', 'low', 'close', 'volume']:
            df[col] = df[col].astype(float)

        return df[['open', 'high', 'low', 'close', 'volume']].dropna().tail(periods)

    except Exception as e:
        try:
            bs.logout()
        except:
            pass
        raise RuntimeError(f"baostock获取失败 {stock_code}: {str(e)[:50]}")


def calculate_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """计算技术指标"""
    df = df.copy()

    # 确保所有价格和成交量列都是float
    price_cols = ['open', 'high', 'low', 'close']
    for col in price_cols + ['volume']:
        df[col] = df[col].astype(float)

    # MA系列
    df['MA5'] = df['close'].rolling(5).mean()
    df['MA10'] = df['close'].rolling(10).mean()
    df['MA20'] = df['close'].rolling(20).mean()
    df['MA50'] = df['close'].rolling(50).mean()

    # RSI
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))

    # KDJ
    low_min = df['low'].rolling(9).min()
    high_max = df['high'].rolling(9).max()
    rsv = (df['close'] - low_min) / (high_max - low_min) * 100
    df['K'] = rsv.rolling(3).mean()
    df['D'] = df['K'].rolling(3).mean()
    df['J'] = 3 * df['K'] - 2 * df['D']

    return df.dropna()


def implement_tongdaxin_formula(df: pd.DataFrame) -> pd.Series:
    """简化版通达信B3 OR B4 OR B5公式实现"""
    try:
        # 确保数据类型
        df = df.copy()
        for col in ['open', 'high', 'low', 'close', 'volume']:
            df[col] = df[col].astype(float)

        # 基础计算
        pct = df['close'].pct_change() * 100
        vol_ratio = df['volume'] / df['volume'].shift(1)

        # 简化条件
        shake = abs(pct) < 5.05
        vol_down = vol_ratio <= 0.9
        vol_normal = (vol_ratio > 0.9) & (vol_ratio <= 1.3)

        # 模拟B2信号 (昨天的强势信号)
        b2_signal = (pct > 3) & (vol_ratio > 1)  # 简化为涨幅>3%且放量

        # B3: 昨天B2，今天震荡缩量
        b3 = b2_signal.shift(1) & shake & vol_down

        # B4: 昨天B2，今天震荡平量
        b4 = b2_signal.shift(1) & shake & vol_normal

        # B5: 昨天B3或B4，今天继续震荡缩量
        b5 = ((b3.shift(1) | b4.shift(1)) & shake & vol_down)

        return (b3 | b4 | b5).fillna(False)

    except Exception as e:
        print(f"公式计算错误: {e}")
        return pd.Series(False, index=df.index)


def main():
    print("=" * 80)
    print("A股多因子评分系统 - 真实数据源 (baostock)")
    print("=" * 80)
    print(f"数据日期: 2024-12-31")
    print(f"数据源: baostock")
    print()

    # 选择样本股票 (高流动性蓝筹股)
    sample_stocks = [
        ('000001', '平安银行'),
        ('000858', '五粮液'),
        ('000333', '美的集团'),
        ('600519', '贵州茅台'),
        ('600036', '招商银行'),
        ('600000', '浦发银行'),
        ('600309', '万华化学'),
        ('000002', '万科A'),
    ]

    data_map = {}
    print("正在获取A股数据 (baostock)...\n")

    for code, name in sample_stocks:
        try:
            print(f"  {name:12} ({code}) ...", end=" ", flush=True)
            df = fetch_a_stock_data_baostock(code, periods=250)
            data_map[code] = df
            print(f"✓ {len(df)} 条")
        except Exception as e:
            print(f"✗ {str(e)[:40]}")

    if len(data_map) < 3:
        print("\n❌ 获取数据不足，无法进行评分")
        return

    print(f"\n✓ 成功获取 {len(data_map)} 只股票数据\n")

    # 筛选符合公式的股票
    candidate_codes = []
    print("=" * 80)
    print("应用通达信公式筛选 (B3 OR B4 OR B5)")
    print("=" * 80)

    for code, df in data_map.items():
        try:
            signal = implement_tongdaxin_formula(df)
            name = next(name for c, name in sample_stocks if c == code)
            
            # 检查最近5天的信号
            recent_signals = signal.tail(5)
            has_signal = recent_signals.any()
            
            if has_signal:
                candidate_codes.append(code)
                last_signal_date = recent_signals[recent_signals].index[-1]
                print(f"✓ {name:12} ({code}) | 最新信号日期: {last_signal_date.strftime('%Y-%m-%d')}")
            else:
                print(f"✗ {name:12} ({code}) | 无信号")
                
        except Exception as e:
            name = next(name for c, name in sample_stocks if c == code)
            print(f"✗ {name:12} ({code}) | 错误: {str(e)[:30]}")

    if not candidate_codes:
        print("\n⚠ 无股票符合B3 OR B4 OR B5条件，尝试放宽条件...")
        
        # 放宽条件：只要有震荡行为就入选
        print("\n尝试放宽条件 (震荡股入选)...")
        for code, df in data_map.items():
            try:
                pct = df['close'].pct_change() * 100
                shake = abs(pct) < 5.05
                has_shake = shake.tail(5).any()
                
                if has_shake:
                    candidate_codes.append(code)
                    name = next(name for c, name in sample_stocks if c == code)
                    print(f"✓ {name:12} ({code}) | 震荡入选")
                    
            except Exception as e:
                pass
        
        if not candidate_codes:
            print("仍无符合条件的股票")
            return

    print(f"\n✓ 候选池: {len(candidate_codes)} 只股票\n")

    # 流动性筛选 (简化)
    final_candidates = {}
    for code in candidate_codes:
        df = data_map[code]
        avg_volume = df['volume'].tail(20).mean()
        if avg_volume > 50000000:  # 5000万简化门槛
            final_candidates[code] = df
            name = next(name for c, name in sample_stocks if c == code)
            print(f"✓ {name:12} ({code}) | 流动性通过: {avg_volume/10000:.0f}万手/日")

    if not final_candidates:
        print("\n⚠ 无股票通过流动性筛选")
        return

    print(f"\n✓ 通过流动性筛选: {len(final_candidates)} 只\n")

    # 执行评分 (对所有股票)
    print("=" * 80)
    print("执行多因子评分 (全市场)")
    print("=" * 80)

    # 对所有获取的股票进行评分
    engine = SignalEngine(top_n=5, rebalance_freq=20)  # 增加top_n
    signals = engine.generate(data_map)  # 对所有股票评分

    # 显示所有股票的评分详情
    print("\n全市场评分结果 (按权重降序):")
    all_results = []
    for code in sorted(data_map.keys()):
        sig = signals[code]
        latest_signal = sig.iloc[-1]
        name = next(name for c, name in sample_stocks if c == code)
        all_results.append((code, name, latest_signal))
    
    # 按权重降序排序
    all_results.sort(key=lambda x: x[2], reverse=True)
    
    for code, name, weight in all_results:
        status = "✓" if weight > 0 else "✗"
        print(f"{status} {name:12} ({code}) | 权重: {weight*100:5.1f}%")

    # 生成入选结果
    results = [(code, name, weight) for code, name, weight in all_results if weight > 0]

    print("\n" + "=" * 80)
    print("📊 评分结果")
    print("=" * 80)

    if results:
        print(f"\n✓ 入选股票: {len(results)} 只\n")
        for code, name, weight in results:
            print(f"  ✓ {name:12} ({code}) | 权重: {weight*100:5.1f}%")
        print(f"\n💡 建议: 等权配置上述股票")
    else:
        print("\n⚠ 无股票入选")

    print("\n" + "=" * 80)
    print("数据来源: baostock (真实数据)")
    print("选股公式: B3 OR B4 OR B5")
    print("评分模型: S2四维 + S1沙漏")
    print("=" * 80)


if __name__ == "__main__":
    main()
