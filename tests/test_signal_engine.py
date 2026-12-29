import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "multi-factor"))

from example_signal_engine import SignalEngine, zscore_cross_section


def make_ohlcv(start: float, drift: float, periods: int = 60) -> pd.DataFrame:
    index = pd.date_range("2026-01-01", periods=periods, freq="B")
    close = start * np.power(1.0 + drift, np.arange(periods))
    return pd.DataFrame(
        {
            "open": close,
            "high": close * 1.01,
            "low": close * 0.99,
            "close": close,
            "volume": np.linspace(1_000_000, 1_200_000, periods),
        },
        index=index,
    )


class SignalEngineTest(unittest.TestCase):
    def test_zscore_cross_section_is_centered(self):
        scores = zscore_cross_section({"A": 1.0, "B": 2.0, "C": 3.0})
        self.assertAlmostEqual(sum(scores.values()), 0.0, places=10)
        self.assertLess(scores["A"], scores["B"])
        self.assertLess(scores["B"], scores["C"])

    def test_generate_selects_top_n_with_equal_weights(self):
        data = {
            "A": make_ohlcv(10.0, 0.004),
            "B": make_ohlcv(10.0, 0.001),
            "C": make_ohlcv(10.0, -0.002),
        }
        engine = SignalEngine(momentum_window=20, vol_window=20, top_n=2, rebalance_freq=20)

        signals = engine.generate(data)
        last_weights = {code: float(series.iloc[-1]) for code, series in signals.items()}

        self.assertEqual(set(signals), {"A", "B", "C"})
        self.assertAlmostEqual(sum(last_weights.values()), 1.0, places=10)
        self.assertEqual(sum(weight > 0 for weight in last_weights.values()), 2)


if __name__ == "__main__":
    unittest.main()
