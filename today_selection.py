"""Get today's stock selection results from multi-factor strategy."""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add the skill module to path
sys.path.insert(0, str(Path(__file__).resolve().parent / "multi-factor"))
from example_signal_engine import SignalEngine
import requests


def fetch_okx(inst_id: str, bar: str = "1D", limit: int = 300) -> pd.DataFrame:
    """Fetch OHLCV data from OKX API."""
    resp = requests.get(
        "https://www.okx.com/api/v5/market/candles",
        params={"instId": inst_id, "bar": bar, "limit": str(limit)},
    )
    candles = resp.json()["data"]
    columns = ["ts", "open", "high", "low", "close", "vol", "volCcy", "volCcyQuote", "confirm"]
    df = pd.DataFrame(reversed(candles), columns=columns)
    df["ts"] = pd.to_datetime(df["ts"].astype("int64"), unit="ms")
    df = df.set_index("ts")
    for col in ["open", "high", "low", "close"]:
        df[col] = df[col].astype(float)
    df["volume"] = df["vol"].astype(float)
    return df


def main():
    print("=" * 60)
    print("多因子选股策略 - 今日选股结果")
    print("=" * 60)
    print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # 获取加密资产数据（示例资产）
    symbols = ["BTC-USDT", "ETH-USDT", "SOL-USDT", "DOGE-USDT", "ADA-USDT", "XRP-USDT"]
    data_map = {}

    print("正在获取市场数据...")
    for sym in symbols:
        try:
            print(f"  正在获取 {sym} ...", end=" ")
            data_map[sym] = fetch_okx(sym, bar="1D", limit=300)
            print("✓")
        except Exception as e:
            print(f"✗ (错误: {e})")

    if not data_map:
        print("无法获取任何数据，请检查网络连接。")
        return

    print()
    print("正在进行多因子分析...")

    # 使用多因子引擎生成信号
    engine = SignalEngine(top_n=2, rebalance_freq=20, momentum_window=20, vol_window=20)
    signals = engine.generate(data_map)

    # 获取最新日期的选股结果
    print()
    print("=" * 60)
    print("今日选股结果 (等权配置)")
    print("=" * 60)

    today_selected = []
    for sym in sorted(signals.keys()):
        sig = signals[sym]
        latest_date = sig.index[-1]
        latest_signal = sig.iloc[-1]

        if latest_signal > 0:
            today_selected.append((sym, latest_signal, latest_date))

    if today_selected:
        print(f"\n选中数量: {len(today_selected)}")
        for sym, weight, date in today_selected:
            print(f"  ✓ {sym:12} | 权重: {weight*100:5.1f}% | 日期: {date.strftime('%Y-%m-%d')}")
        print()
        print("持仓建议: 等权持有上述资产")
    else:
        print("\n今日无选中资产")

    print()
    print("=" * 60)
    print("其他资产信息")
    print("=" * 60)
    for sym in sorted(signals.keys()):
        sig = signals[sym]
        latest_signal = sig.iloc[-1]
        if latest_signal == 0:
            print(f"  ✗ {sym:12} | 未入选")

    print()


if __name__ == "__main__":
    main()
