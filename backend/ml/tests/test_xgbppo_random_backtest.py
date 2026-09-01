import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd


class TestXgbPpoRandomBacktestHelpers(unittest.TestCase):
    def _minimal_state_df(self, n: int = 100) -> pd.DataFrame:
        idx = pd.date_range("2022-01-03", periods=n, freq="B")
        df = pd.DataFrame(
            {
                "date": idx.strftime("%Y-%m-%d"),
                "open": np.linspace(100.0, 120.0, n),
                "close": np.linspace(100.0, 120.0, n),
                "tech_rsi": 0.0,
                "tech_macd_hist": 0.0,
                "tech_bollinger_pctb": 0.0,
                "tech_atr_ratio": 0.0,
                "tech_sma_gap_5_20": 0.0,
                "tech_sma_gap_20_60": 0.0,
                "tech_sma_gap_60_120": 0.0,
                "tech_momentum_5": 0.0,
                "tech_momentum_20": 0.0,
                "tech_volume_z": 0.0,
                "tech_vol_ratio_5_20": 0.0,
                "tech_buy_pressure_5": 0.0,
                "tech_cmf_10": 0.0,
                "fund_pe_z": 0.0,
                "fund_pb_z": 0.0,
                "fund_roe_z": 0.0,
                "fund_debt_to_equity_z": 0.0,
                "fund_altman_z_z": 0.0,
                "macro_vix_scaled": 0.0,
                "macro_t10y2y_z": 0.0,
                "macro_dxy_ret_scaled": 0.0,
                "macro_fed_rate_scaled": 0.0,
                "abs_momentum_20": 0.0,
                "abs_vol_20": 0.0,
                "xgb_prob_5d": 0.5,
                "portfolio_position": 0.0,
                "portfolio_balance_ratio": 0.0,
            }
        )
        return df

    def _rule_state_df(self, n: int = 100) -> pd.DataFrame:
        df = self._minimal_state_df(n)
        # Make 5-trading-day forward returns exceed +2% in the early trend regime.
        growth = 100.0 * np.power(1.005, np.arange(50))
        flat = np.full(n - 50, growth[-1])
        path = np.concatenate([growth, flat])
        df["close"] = path
        df["open"] = path
        df["xgb_prob_5d"] = np.concatenate([np.full(80, 0.60), np.full(n - 80, 0.40)])
        df["xgb_return_10d"] = np.concatenate([np.full(12, 0.03), np.full(n - 12, 0.00)])
        return df

    def test_parse_ticker_file_dedup_and_upper(self):
        from backend.ml.backtest_xgbppo.random_backtest import parse_ticker_file

        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "tickers.txt"
            p.write_text("aapl msft\nAAPL 005930 brk.b BRK.B\n", encoding="utf-8")
            got = parse_ticker_file(p)
            self.assertEqual(got, ["AAPL", "MSFT", "005930", "BRK.B"])

    def test_kr_db_candidates_fallback_order(self):
        from backend.ml.backtest_xgbppo.random_backtest import kr_db_candidates

        self.assertEqual(kr_db_candidates("5930"), ["005930", "005930.KS", "005930.KQ"])
        self.assertEqual(kr_db_candidates("005930"), ["005930", "005930.KS", "005930.KQ"])
        self.assertEqual(kr_db_candidates("AAPL"), ["AAPL"])

    def test_choose_window_is_seed_reproducible(self):
        from backend.ml.backtest_xgbppo.random_backtest import choose_window

        df = pd.DataFrame({"date": pd.date_range("2020-01-01", periods=500, freq="B"), "x": np.arange(500)})
        rng1 = np.random.default_rng(123)
        rng2 = np.random.default_rng(123)
        w1 = choose_window(df, 120, rng1)
        w2 = choose_window(df, 120, rng2)
        self.assertEqual(len(w1), 120)
        self.assertTrue(w1.equals(w2))

    def test_aggregate_counts_include_skips(self):
        from backend.ml.backtest_xgbppo.random_backtest import SampleResult, _build_aggregate

        results = [
            SampleResult(
                sample_index=1,
                ticker_requested="AAPL",
                ticker_used=None,
                region=None,
                status="skipped",
                reason="No DB data",
                date_start=None,
                date_end=None,
                n_rows_window=None,
                metrics=None,
            ),
            SampleResult(
                sample_index=2,
                ticker_requested="MSFT",
                ticker_used=None,
                region=None,
                status="failed",
                reason="unexpected",
                date_start=None,
                date_end=None,
                n_rows_window=None,
                metrics=None,
            ),
        ]
        agg = _build_aggregate(results)
        self.assertEqual(agg["total_samples"], 2)
        self.assertEqual(agg["success_count"], 0)
        self.assertEqual(agg["skipped_count"], 1)
        self.assertEqual(agg["failed_count"], 1)

    def test_realistic_daily_execution_uses_daily_returns(self):
        from backend.ml.backtest_xgbppo.random_backtest import evaluate_realistic_daily_execution

        class ConstantModel:
            def predict(self, state, deterministic=True):
                return np.array([0.5], dtype=np.float32), None

        metrics = evaluate_realistic_daily_execution(ConstantModel(), self._minimal_state_df())
        self.assertIn("realistic_total_return", metrics)
        self.assertIn("realistic_max_drawdown_pct", metrics)
        self.assertGreater(metrics["realistic_n_steps"], 0)
        self.assertGreater(metrics["realistic_total_return"], 0.0)
        self.assertLessEqual(metrics["realistic_max_drawdown"], 0.0)

    def test_predictive_metrics_capture_monotonic_confidence(self):
        from backend.ml.backtest_xgbppo.random_backtest import _confidence_predictive_metrics

        conf = np.repeat(np.linspace(0.05, 0.95, 10), 10)
        fwd = np.repeat(np.linspace(-0.05, 0.05, 10), 10)
        metrics = _confidence_predictive_metrics(conf, fwd)

        self.assertGreater(metrics["predictive_ic_ppo_confidence_vs_fwd10d"], 0.9)
        self.assertEqual(metrics["confidence_monotonicity_score"], 1.0)
        self.assertTrue(metrics["confidence_monotonicity_pass"])
        self.assertEqual(metrics["confidence_ge_0_8_n"], 20)
        self.assertEqual(metrics["confidence_ge_0_8_hit_rate_fwd10d_pos"], 100.0)
        self.assertGreater(metrics["confidence_decile_10_forward_10d_mean"], metrics["confidence_decile_1_forward_10d_mean"])

    def test_csv_output_prioritizes_predictive_columns(self):
        from backend.ml.backtest_xgbppo.random_backtest import SampleResult, _save_outputs

        with TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "out.csv"
            result = SampleResult(
                sample_index=1,
                ticker_requested="AAPL",
                ticker_used="AAPL",
                region="us",
                status="ok",
                reason=None,
                date_start="2024-01-01",
                date_end="2024-12-31",
                n_rows_window=252,
                metrics={
                    "predictive_ic_ppo_confidence_vs_fwd10d": 0.1,
                    "confidence_monotonicity_score": 1.0,
                    "confidence_ge_0_8_hit_rate_fwd10d_pos": 70.0,
                    "rule_strategy_total_return": 0.03,
                    "rule_buy_hit_rate_fwd10d_ge_2pct": 80.0,
                    "rule_sell_hit_rate_fwd10d_lt_1pct": 90.0,
                    "realistic_total_return": 0.02,
                    "total_return": 9.99,
                },
            )
            _save_outputs([result], {}, None, csv_path)
            cols = list(pd.read_csv(csv_path, nrows=0).columns)

        self.assertLess(cols.index("predictive_ic_ppo_confidence_vs_fwd10d"), cols.index("realistic_total_return"))
        self.assertLess(cols.index("confidence_ge_0_8_hit_rate_fwd10d_pos"), cols.index("total_return"))
        self.assertLess(cols.index("rule_strategy_total_return"), cols.index("realistic_total_return"))

    def test_rule_strategy_reports_buy_sell_reliability(self):
        from backend.ml.backtest_xgbppo.random_backtest import evaluate_rule_strategy

        class SequenceModel:
            def __init__(self):
                self.i = 0

            def predict(self, state, deterministic=True):
                # Buy during uptrend, then switch to sells only after `_rule_state_df` flat segment
                # so 5d forward returns at sell rows are near zero (daily flat close path).
                if self.i < 60:
                    value = 0.96
                elif self.i < 62:
                    value = 0.50
                else:
                    value = 0.05
                self.i += 1
                return np.array([value], dtype=np.float32), None

        metrics = evaluate_rule_strategy(SequenceModel(), self._rule_state_df())
        self.assertEqual(metrics["rule_buy_signal_n"], 60)
        self.assertGreater(metrics["rule_buy_hit_rate_fwd10d_ge_2pct"], 70.0)
        self.assertGreater(metrics["rule_sell_signal_n"], 0)
        self.assertGreater(metrics["rule_sell_hit_rate_fwd10d_lt_1pct"], 85.0)
        self.assertIn("rule_strategy_total_return", metrics)
        self.assertIn("rule_strategy_max_drawdown_pct", metrics)


if __name__ == "__main__":
    unittest.main()

