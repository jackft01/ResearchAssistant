import unittest

from investment_intel.backtest.metrics import max_drawdown, simple_return, summarize_returns


class BacktestMetricsTest(unittest.TestCase):
    def test_simple_return_includes_slippage(self):
        result = simple_return(100.0, 110.0, slippage=0.01)
        self.assertEqual(round(result, 4), 0.0891)

    def test_max_drawdown_tracks_peak_to_trough(self):
        self.assertEqual(max_drawdown([100.0, 110.0, 99.0, 120.0]), -0.1)

    def test_summarize_returns(self):
        summary = summarize_returns([0.1, -0.05, 0.2, None])
        self.assertEqual(summary["count"], 3)
        self.assertEqual(summary["median"], 0.1)
        self.assertEqual(round(summary["win_rate"], 2), 0.67)


if __name__ == "__main__":
    unittest.main()
