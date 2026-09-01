import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd


class TestPitRollingZScore(unittest.TestCase):
    def test_rolling_zscore_is_point_in_time(self):
        from backend.ml.data_pipeline import _rolling_zscore_clip

        idx = pd.date_range("2020-01-01", periods=300, freq="B")
        s = pd.Series(np.linspace(0, 10, len(idx)), index=idx)

        z1 = _rolling_zscore_clip(s, window=252, min_periods=60, clip=3.0)

        # Append "future" data and recompute; past outputs must be identical.
        idx2 = pd.date_range(idx[-1] + pd.Timedelta(days=1), periods=50, freq="B")
        s2 = pd.concat([s, pd.Series(np.linspace(100, 120, len(idx2)), index=idx2)])
        z2 = _rolling_zscore_clip(s2, window=252, min_periods=60, clip=3.0)

        # Compare only the original period.
        a = z1.reindex(idx).to_numpy()
        b = z2.reindex(idx).to_numpy()
        np.testing.assert_allclose(a, b, rtol=0, atol=0)


class TestFundamentalsAvailability(unittest.TestCase):
    def test_first_business_day_after(self):
        from backend.ml.data_pipeline import _first_business_day_after

        # 2024-03-08 is Friday, +1 day => Saturday -> roll to Monday (2024-03-11)
        out = _first_business_day_after(pd.Timestamp("2024-03-08 13:00:00"))
        self.assertEqual(out, pd.Timestamp("2024-03-11"))

    def test_pick_fmp_available_date_prefers_acceptedDate(self):
        from backend.ml.data_pipeline import _pick_fmp_available_date

        row = pd.Series({"acceptedDate": "2024-03-08 17:30:00"})
        statement_date = pd.Timestamp("2024-02-29")
        out = _pick_fmp_available_date(row, statement_date, fallback_lag_days=60)
        self.assertEqual(out, pd.Timestamp("2024-03-11"))

    def test_pick_fmp_available_date_fallback_lag(self):
        from backend.ml.data_pipeline import _pick_fmp_available_date

        row = pd.Series({"date": "2024-02-29"})
        statement_date = pd.Timestamp("2024-02-29")
        out = _pick_fmp_available_date(row, statement_date, fallback_lag_days=60)
        # fallback is statement_date + lag, then "first business day after" (adds +1 day)
        self.assertEqual(out, pd.Timestamp("2024-04-30"))


class TestPurgedCV(unittest.TestCase):
    def test_purged_splits_respect_bands(self):
        from backend.ml.xgb_unified import _purged_kfold_time_splits

        uniq = pd.date_range("2022-01-03", periods=220, freq="B")
        df_dates = pd.Series([d.strftime("%Y-%m-%d") for d in uniq for _ in range(3)])

        purge = 10
        embargo = 10
        splits = _purged_kfold_time_splits(df_dates, n_splits=5, purge_trading_days=purge, embargo_trading_days=embargo)
        self.assertTrue(len(splits) >= 2)

        all_dt = pd.to_datetime(df_dates).dt.normalize()
        uniq2 = pd.DatetimeIndex(sorted(pd.unique(all_dt))).normalize()
        pos = {pd.Timestamp(d): i for i, d in enumerate(uniq2)}

        for tr, va in splits:
            tr_dates = pd.DatetimeIndex(all_dt.iloc[tr].unique()).normalize()
            va_dates = pd.DatetimeIndex(all_dt.iloc[va].unique()).normalize()
            vstart = pd.Timestamp(min(va_dates))
            vend = pd.Timestamp(max(va_dates))
            vstart_pos = pos[vstart]
            vend_pos = pos[vend]

            left_ok = {d for d in tr_dates if pos[d] < vstart_pos}
            right_ok = {d for d in tr_dates if pos[d] > vend_pos}

            if left_ok:
                self.assertLessEqual(max(pos[d] for d in left_ok), vstart_pos - purge - 1)
            if right_ok:
                self.assertGreaterEqual(min(pos[d] for d in right_ok), vend_pos + embargo + 1)


class TestPpoEvaluationRisk(unittest.TestCase):
    def test_max_drawdown_recovery_days(self):
        from backend.ml.ppo_evaluation import max_drawdown_recovery_days

        equity = np.array([1.00, 1.10, 0.90, 1.05, 1.10, 1.12])
        self.assertEqual(max_drawdown_recovery_days(equity), 2.0)

    def test_max_drawdown_recovery_days_unrecovered(self):
        from backend.ml.ppo_evaluation import max_drawdown_recovery_days

        equity = np.array([1.00, 1.10, 0.90, 1.00, 1.05])
        self.assertIsNone(max_drawdown_recovery_days(equity))


class TestScreeningCriticalFixes(unittest.TestCase):
    def _build_minimal_aligned_inputs(self, n: int = 220):
        idx = pd.date_range("2020-01-01", periods=n, freq="B")
        ohlcv = pd.DataFrame(
            {
                "open": np.linspace(100, 120, n),
                "high": np.linspace(101, 121, n),
                "low": np.linspace(99, 119, n),
                "close": np.linspace(100, 120, n),
                "adj_close": np.linspace(100, 120, n),
                "volume": np.full(n, 1_000_000.0),
            },
            index=idx,
        )
        tech = pd.DataFrame(
            {
                "tech_rsi": np.zeros(n),
                "tech_macd_hist": np.zeros(n),
                "tech_bollinger_pctb": np.zeros(n),
                "tech_atr_ratio": np.zeros(n),
                "tech_sma_gap_5_20": np.zeros(n),
                "tech_sma_gap_20_60": np.zeros(n),
                "tech_sma_gap_60_120": np.zeros(n),
                "tech_momentum_5": np.zeros(n),
                "tech_momentum_20": np.zeros(n),
                "tech_volume_z": np.zeros(n),
                "tech_vol_ratio_5_20": np.zeros(n),
                "tech_buy_pressure_5": np.zeros(n),
                "tech_cmf_10": np.zeros(n),
            },
            index=idx,
        )
        fund = pd.DataFrame(
            {
                "pe": np.full(n, 10.0),
                "pb": np.full(n, 2.0),
                "roe": np.full(n, 0.1),
                "debt_to_equity": np.full(n, 0.5),
                "altman_z": np.full(n, 3.0),
            },
            index=idx,
        )
        macro = pd.DataFrame(
            {
                "vix": np.full(n, 20.0),
                "t10y2y": np.full(n, 1.0),
                "dxy_ret": np.zeros(n),
                "fed_rate": np.full(n, 2.0),
            },
            index=idx,
        )
        news = pd.DataFrame(index=idx)
        return ohlcv, tech, fund, macro, news

    def test_meta_mcap_removed_from_state_columns_and_pipeline_output(self):
        from backend.ml.data_pipeline import align_and_impute
        from backend.ml.env_stock_trading import BASE_STATE_COLUMNS

        self.assertNotIn("meta_mcap_scaled", BASE_STATE_COLUMNS)
        ohlcv, tech, fund, macro, news = self._build_minimal_aligned_inputs()
        aligned = align_and_impute(
            ticker="AAPL",
            ohlcv=ohlcv,
            tech_df=tech,
            fund_df=fund,
            macro_df=macro,
            news_df=news,
            benchmark_ohlcv=ohlcv,
        )
        self.assertNotIn("meta_mcap_scaled", aligned.columns)

    def test_xgb_gate_soft_and_hard(self):
        from backend.ml.env_stock_trading import RewardConfig, StockTradingEnv

        n = 80
        idx = pd.date_range("2021-01-01", periods=n, freq="B")
        close = np.linspace(100.0, 110.0, n)
        df = pd.DataFrame(
            {
                "date": idx.strftime("%Y-%m-%d"),
                "open": close,
                "close": close,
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
                "xgb_prob_5d": 0.20,
                "portfolio_position": 0.0,
                "portfolio_balance_ratio": 0.0,
            }
        )
        env_s = StockTradingEnv(df, reward_config=RewardConfig(gate_mode="soft"))
        env_s.reset()
        _o, _r, _term, _trunc, info_s = env_s.step(np.array([0.5], dtype=np.float32))
        self.assertLess(info_s["action"], 0.21)

        env_h = StockTradingEnv(df, reward_config=RewardConfig(gate_mode="hard"))
        env_h.reset()
        _o2, _r2, _term2, _trunc2, info_h = env_h.step(np.array([0.9], dtype=np.float32))
        self.assertAlmostEqual(info_h["action"], 0.0, places=6)

    def test_stock_env_is_box_and_uses_daily_return_reward(self):
        from backend.ml.env_stock_trading import StockTradingEnv

        n = 120
        idx = pd.date_range("2021-01-01", periods=n, freq="B")
        close = np.exp(np.linspace(0, 0.3, n))
        open_px = close * 0.999
        df = pd.DataFrame(
            {
                "date": idx.strftime("%Y-%m-%d"),
                "open": open_px,
                "close": close,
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
        env = StockTradingEnv(df, is_eval=True)
        self.assertEqual(env.action_space.__class__.__name__, "Box")
        _obs, _info = env.reset()
        _obs2, reward, _terminated, _truncated, info = env.step(np.array([1.0], dtype=np.float32))
        self.assertIsInstance(reward, float)
        self.assertAlmostEqual(float(info["step_return"]), float(env.df.iloc[0]["daily_return"]), places=10)

    def test_xgb_oof_training_raises_without_target_column(self):
        from backend.ml.data_pipeline import _train_xgb_oof_probabilities

        df = pd.DataFrame({"date": ["2022-01-01", "2022-01-02"], "feature_a": [0.1, 0.2]})
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                _train_xgb_oof_probabilities(
                    ticker="AAPL",
                    aligned_with_target=df,
                    artifacts_dir=Path(tmp),
                )

    def test_train_agent_mdp_gamma_and_gae(self):
        from backend.ml import train_agent

        src = Path(train_agent.__file__).read_text(encoding="utf-8")
        self.assertIn("gamma=0.99", src)
        self.assertIn("gae_lambda=0.95", src)

    def test_unified_backfill_train_oof_updates_only_oof_rows(self):
        from backend.ml.xgb_unified import backfill_unified_xgb_probabilities

        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            db_path = tmp_path / "tmp.db"
            import sqlite3

            conn = sqlite3.connect(db_path)
            try:
                conn.execute(
                    """
                    CREATE TABLE state_daily_v2 (
                        ticker TEXT,
                        date TEXT,
                        xgb_prob_5d REAL,
                        xgb_mu_5d REAL
                    )
                    """
                )
                conn.executemany(
                    "INSERT INTO state_daily_v2(ticker, date, xgb_prob_5d, xgb_mu_5d) VALUES (?, ?, ?, ?)",
                    [
                        ("AAPL", "2024-01-02", 0.5, 0.0),
                        ("AAPL", "2024-01-03", 0.5, 0.0),
                        ("AAPL", "2024-01-04", 0.5, 0.0),
                    ],
                )
                conn.commit()
            finally:
                conn.close()

            oof = pd.DataFrame(
                {
                    "ticker": ["AAPL", "AAPL"],
                    "date": ["2024-01-02", "2024-01-04"],
                    "xgb_prob_5d": [0.8, 0.2],
                    "xgb_mu_5d": [0.03, -0.01],
                }
            )
            oof.to_csv(tmp_path / "xgb_oof_UNIFIED_US55.csv", index=False, encoding="utf-8")

            bf = backfill_unified_xgb_probabilities(
                db_path=db_path,
                tickers=["AAPL"],
                region="us",
                state_table="state_daily_v2",
                artifacts_dir=tmp_path,
                mode="train_oof",
            )
            self.assertEqual(bf.mode, "train_oof")
            self.assertEqual(bf.rows_updated, 2)

            conn = sqlite3.connect(db_path)
            try:
                got = pd.read_sql_query(
                    "SELECT date, xgb_prob_5d, xgb_mu_5d FROM state_daily_v2 WHERE ticker='AAPL' ORDER BY date",
                    conn,
                )
            finally:
                conn.close()
            vals = dict(zip(got["date"], got["xgb_prob_5d"]))
            self.assertAlmostEqual(float(vals["2024-01-02"]), 0.8, places=8)
            self.assertAlmostEqual(float(vals["2024-01-03"]), 0.5, places=8)
            self.assertAlmostEqual(float(vals["2024-01-04"]), 0.2, places=8)
            mu_vals = dict(zip(got["date"], got["xgb_mu_5d"]))
            self.assertAlmostEqual(float(mu_vals["2024-01-02"]), 0.03, places=8)
            self.assertAlmostEqual(float(mu_vals["2024-01-03"]), 0.0, places=8)
            self.assertAlmostEqual(float(mu_vals["2024-01-04"]), -0.01, places=8)

    def test_p10_p90_width_matches_two_tail_normal_quantiles(self):
        from backend.ml.xgb_unified import P10_P90_WIDTH_Z

        self.assertAlmostEqual(float(P10_P90_WIDTH_Z), 2.0 * 1.281552, places=6)

    def test_binary_params_and_jitter_mask(self):
        from backend.ml.xgb_unified import _jitter_mask, _xgb_binary_params

        params = _xgb_binary_params(n_jobs=4, random_state=123)
        self.assertEqual(params["objective"], "binary:logistic")
        self.assertEqual(params["eval_metric"], "logloss")
        self.assertEqual(params["max_depth"], 4)
        mask = _jitter_mask(["tech_rsi", "macro_vix_scaled", "fund_pe_z", "abs_vol_20", "xgb_prob_5d"])
        self.assertEqual(mask.tolist(), [True, True, False, False, False])

    def test_inference_full_requires_ensemble_models(self):
        from backend.ml.xgb_unified import backfill_unified_xgb_probabilities

        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            db_path = tmp_path / "tmp2.db"
            import sqlite3

            conn = sqlite3.connect(db_path)
            try:
                conn.execute("CREATE TABLE state_daily_v2 (ticker TEXT, date TEXT, xgb_prob_5d REAL, xgb_mu_5d REAL)")
                conn.execute("INSERT INTO state_daily_v2(ticker,date,xgb_prob_5d,xgb_mu_5d) VALUES ('AAPL','2024-01-02',0.5,0.0)")
                conn.commit()
            finally:
                conn.close()
            (tmp_path / "xgb_reg_UNIFIED_US55.meta.json").write_text(
                '{"feature_names":["tech_rsi"],"target_kind":"x"}',
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                backfill_unified_xgb_probabilities(
                    db_path=db_path,
                    tickers=["AAPL"],
                    region="us",
                    state_table="state_daily_v2",
                    artifacts_dir=tmp_path,
                    mode="inference_full",
                )


class TestPpoFrameStack(unittest.TestCase):
    def test_flat_stacked_dim_and_builder(self):
        from backend.ml.env_stock_trading import STATE_COLUMNS
        from backend.ml.ppo_obs import build_flat_stacked_observation, flat_stacked_obs_dim

        k = len(STATE_COLUMNS)
        stack = 5
        self.assertEqual(flat_stacked_obs_dim(stack), stack * k)
        idx = pd.date_range("2021-01-01", periods=20, freq="B")
        df = pd.DataFrame({"date": idx.strftime("%Y-%m-%d")})
        for c in STATE_COLUMNS:
            df[c] = 0.1
        flat = build_flat_stacked_observation(df, stack)
        self.assertEqual(flat.shape, (stack * k,))

    def test_wrap_frame_stack_matches_flattened_shape(self):
        from backend.ml.env_stock_trading import STATE_COLUMNS, StockTradingEnv
        from backend.ml.ppo_obs import wrap_ppo_frame_stack

        n = 120
        idx = pd.date_range("2021-01-01", periods=n, freq="B")
        close = np.exp(np.linspace(0, 0.3, n))
        open_px = close * 0.999
        df = pd.DataFrame(
            {
                "date": idx.strftime("%Y-%m-%d"),
                "open": open_px,
                "close": close,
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
        base = StockTradingEnv(df, is_eval=True)
        env = wrap_ppo_frame_stack(base, 5)
        try:
            obs, _ = env.reset()
            self.assertEqual(int(obs.shape[0]), 5 * len(STATE_COLUMNS))
        finally:
            env.close()

    def test_infer_stack_size_for_legacy_and_flattened_stack(self):
        """predict_v2 exposes ppo_stack_depth from the same mapping as train/inference."""
        from backend.ml.ppo_obs import infer_stack_size_from_obs_dim, state_feature_dim

        k = state_feature_dim()
        self.assertEqual(infer_stack_size_from_obs_dim(k, k), 1)
        self.assertEqual(infer_stack_size_from_obs_dim(5 * k, k), 5)
        self.assertIsNone(infer_stack_size_from_obs_dim(k + 1, k))
        self.assertIsNone(infer_stack_size_from_obs_dim(2 * k + 3, k))


if __name__ == "__main__":
    unittest.main()

