from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

try:
    import xgboost as xgb
except Exception:  # pragma: no cover
    xgb = None  # type: ignore[assignment]

try:
    from .. import resolve_ml_data_db_path
    from ..unified_universe import infer_ppo_market_region
    from ..xgb_unified import P10_P90_WIDTH_Z
except ImportError:  # pragma: no cover
    from backend.ml import resolve_ml_data_db_path
    from backend.ml.unified_universe import infer_ppo_market_region
    from backend.ml.xgb_unified import P10_P90_WIDTH_Z


DEFAULT_TICKER_FILE = Path(__file__).resolve().parent / "USKR_tickerlist.txt"
DEFAULT_RESULTS_DIR = Path(__file__).resolve().parent / "results"

IMPORTANT_CSV_COLUMNS = [
    "sample_index",
    "ticker_requested",
    "ticker_used",
    "region",
    "status",
    "reason",
    "date_start",
    "date_end",
    "n_rows_window",
    "predictive_ic_ppo_confidence_vs_fwd10d",
    "confidence_monotonicity_score",
    "confidence_monotonicity_pass",
    "confidence_ge_0_8_hit_rate_fwd10d_pos",
    "confidence_ge_0_8_forward_10d_mean",
    "confidence_ge_0_8_n",
    "confidence_decile_10_forward_10d_mean",
    "confidence_decile_10_hit_rate_fwd10d_pos",
    "confidence_decile_1_forward_10d_mean",
    "confidence_decile_1_hit_rate_fwd10d_pos",
    "rule_strategy_total_return",
    "rule_strategy_max_drawdown_pct",
    "rule_strategy_sharpe",
    "rule_strategy_exposure_pct",
    "rule_buy_signal_n",
    "rule_buy_forward_10d_mean",
    "rule_buy_hit_rate_fwd10d_pos",
    "rule_buy_hit_rate_fwd10d_ge_2pct",
    "rule_sell_signal_n",
    "rule_sell_forward_10d_mean",
    "rule_sell_hit_rate_fwd10d_nonpos",
    "rule_sell_hit_rate_fwd10d_lt_1pct",
    "ic_ppo_confidence_vs_fwd10d",
    "ic_xgb_prob_vs_fwd10d",
    "top_decile_forward_10d_mean",
    "top_decile_hit_rate_fwd10d_pos",
    "realistic_total_return",
    "realistic_max_drawdown_pct",
    "realistic_sharpe",
    "realistic_annualized_turnover_pct",
]


def _ml_load_state_daily_from_sqlite(*, ticker: str, db_path: Path, state_table: str, min_rows: int) -> pd.DataFrame:
    try:
        from ..env_stock_trading import load_state_daily_from_sqlite
    except ImportError:  # pragma: no cover
        from backend.ml.env_stock_trading import load_state_daily_from_sqlite
    return load_state_daily_from_sqlite(ticker=ticker, db_path=db_path, state_table=state_table, min_rows=min_rows)


def _ml_run_pipeline(*, ticker: str, start: str, end: str, db_path: Path, state_table: str) -> None:
    try:
        from ..data_pipeline import run_pipeline
    except ImportError:  # pragma: no cover
        from backend.ml.data_pipeline import run_pipeline
    run_pipeline(ticker=ticker, start=start, end=end, db_path=db_path, state_table=state_table, train_xgb=False)


def _ml_load_xgb_for_ticker(ticker: str):
    try:
        from ..inference_api import load_xgb_for_ticker
    except ImportError:  # pragma: no cover
        from backend.ml.inference_api import load_xgb_for_ticker
    return load_xgb_for_ticker(ticker)


def _ml_load_model_for_ticker(ticker: str):
    try:
        from ..inference_api import load_model_for_ticker
    except ImportError:  # pragma: no cover
        from backend.ml.inference_api import load_model_for_ticker
    return load_model_for_ticker(ticker)


def _ml_evaluate_ppo_rollout(model: Any, df: pd.DataFrame) -> dict[str, Any]:
    try:
        from ..ppo_evaluation import evaluate_ppo_rollout
    except ImportError:  # pragma: no cover
        from backend.ml.ppo_evaluation import evaluate_ppo_rollout
    return evaluate_ppo_rollout(model, df, deterministic=True)


def _ml_prepare_env_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    try:
        from ..env_stock_trading import STATE_COLUMNS, StockTradingEnv
    except ImportError:  # pragma: no cover
        from backend.ml.env_stock_trading import STATE_COLUMNS, StockTradingEnv
    env = StockTradingEnv(df, is_eval=True)
    try:
        return env.df.copy(), list(STATE_COLUMNS)
    finally:
        env.close()


@dataclass
class SampleResult:
    sample_index: int
    ticker_requested: str
    ticker_used: str | None
    region: str | None
    status: str
    reason: str | None
    date_start: str | None
    date_end: str | None
    n_rows_window: int | None
    metrics: dict[str, Any] | None


def parse_ticker_file(path: str | Path) -> list[str]:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    tokens = text.split()
    out: list[str] = []
    seen: set[str] = set()
    for token in tokens:
        t = token.strip().upper()
        if not t:
            continue
        if t not in seen:
            seen.add(t)
            out.append(t)
    if not out:
        raise ValueError(f"No tickers found in {p}")
    return out


def kr_db_candidates(ticker: str) -> list[str]:
    t = ticker.strip().upper()
    base = t.replace(".KS", "").replace(".KQ", "")
    if base.isdigit():
        base = base.zfill(6)
        return [base, f"{base}.KS", f"{base}.KQ"]
    return [t]


def date_filter(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce")
    out = out.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    s = pd.to_datetime(start, errors="coerce")
    e = pd.to_datetime(end, errors="coerce")
    if pd.isna(s) or pd.isna(e):
        raise ValueError(f"Invalid date range: start={start}, end={end}")
    out = out[(out["date"] >= s) & (out["date"] <= e)].reset_index(drop=True)
    return out


def choose_window(df: pd.DataFrame, window_days: int, rng: np.random.Generator) -> pd.DataFrame:
    if window_days <= 0:
        raise ValueError("window_days must be positive")
    n = len(df)
    if n < window_days:
        raise ValueError(f"Not enough rows for window: have {n}, need {window_days}")
    max_start = n - window_days
    start_idx = int(rng.integers(0, max_start + 1))
    return df.iloc[start_idx : start_idx + window_days].reset_index(drop=True)


def _xgb_features_for_prediction(df: pd.DataFrame, feature_order: list[str]) -> pd.DataFrame:
    aligned = df.copy()
    for col in feature_order:
        if col not in aligned.columns:
            aligned[col] = 0.0
    x_df = aligned.reindex(columns=feature_order).apply(pd.to_numeric, errors="coerce").fillna(0.0).astype(float)
    return x_df


def score_xgb_probabilities(df: pd.DataFrame, ticker: str, threshold: float = 0.02) -> pd.DataFrame:
    if xgb is None:
        raise RuntimeError("xgboost is not installed; cannot score XGB probabilities.")
    reg, q10, _q25, _q75, q90, feature_order = _ml_load_xgb_for_ticker(ticker)
    if not feature_order:
        raise ValueError(f"Missing XGB feature order for ticker={ticker}")
    x_df = _xgb_features_for_prediction(df, feature_order)
    dmat = xgb.DMatrix(x_df.to_numpy(), feature_names=feature_order)
    mu = np.asarray(reg.predict(dmat), dtype=float)
    probs: np.ndarray
    if q10 is not None and q90 is not None:
        p10 = np.asarray(q10.predict(dmat), dtype=float)
        p90 = np.asarray(q90.predict(dmat), dtype=float)
        sigma = (p90 - p10) / P10_P90_WIDTH_Z
        probs = np.zeros_like(mu, dtype=float)
        ok = np.isfinite(sigma) & (sigma > 1e-9)
        z = np.zeros_like(mu, dtype=float)
        z[ok] = (float(threshold) - mu[ok]) / sigma[ok]
        probs[ok] = np.asarray([0.5 * (1.0 - math.erf(float(v) / math.sqrt(2.0))) for v in z[ok]], dtype=float)
        probs[~ok] = 1.0 / (1.0 + np.exp(-(mu[~ok] - float(threshold)) * 18.0))
    else:
        probs = 1.0 / (1.0 + np.exp(-(mu - float(threshold)) * 18.0))
    probs = np.clip(probs, 0.0, 1.0)
    out = df.copy()
    out["xgb_mu_5d"] = mu
    out["xgb_prob_5d"] = probs
    # Backward-compat aliases used by existing reporting/test code paths.
    out["xgb_return_10d"] = mu
    out["xgb_prob_10d"] = probs
    return out


def max_drawdown_from_equity(equity: np.ndarray) -> float:
    e = np.asarray(equity, dtype=np.float64)
    if len(e) < 2:
        return 0.0
    peak = np.maximum.accumulate(e)
    dd = (e - peak) / np.maximum(peak, 1e-12)
    return float(dd.min())


def sharpe_ratio(daily_returns: np.ndarray, trading_days_per_year: int = 252) -> float:
    r = np.asarray(daily_returns, dtype=np.float64)
    r = r[np.isfinite(r)]
    if len(r) < 2:
        return float("nan")
    std = float(r.std())
    if std < 1e-15:
        return float("nan")
    return float((r.mean() / std) * np.sqrt(trading_days_per_year))


def pearson_corr(x: np.ndarray, y: np.ndarray) -> float:
    a = np.asarray(x, dtype=np.float64).ravel()
    b = np.asarray(y, dtype=np.float64).ravel()
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 3:
        return float("nan")
    a = a[m] - a[m].mean()
    b = b[m] - b[m].mean()
    denom = np.sqrt((a * a).sum()) * np.sqrt((b * b).sum())
    if denom < 1e-15:
        return float("nan")
    return float((a * b).sum() / denom)


def _confidence_predictive_metrics(confidences: np.ndarray, forward_10d_returns: np.ndarray) -> dict[str, Any]:
    conf = np.asarray(confidences, dtype=np.float64)
    fwd = np.asarray(forward_10d_returns, dtype=np.float64)
    finite = np.isfinite(conf) & np.isfinite(fwd)
    conf = conf[finite]
    fwd = fwd[finite]

    metrics: dict[str, Any] = {
        "predictive_ic_ppo_confidence_vs_fwd10d": pearson_corr(conf, fwd),
        "confidence_ge_0_8_n": 0,
        "confidence_ge_0_8_forward_10d_mean": float("nan"),
        "confidence_ge_0_8_hit_rate_fwd10d_pos": float("nan"),
        "confidence_monotonicity_score": float("nan"),
        "confidence_monotonicity_pass": False,
    }

    high = conf >= 0.8
    if high.any():
        high_fwd = fwd[high]
        metrics["confidence_ge_0_8_n"] = int(high_fwd.size)
        metrics["confidence_ge_0_8_forward_10d_mean"] = float(np.mean(high_fwd))
        metrics["confidence_ge_0_8_hit_rate_fwd10d_pos"] = float(np.mean(high_fwd > 0.0) * 100.0)

    decile_means: list[float] = []
    for i in range(10):
        lo = i / 10.0
        hi = (i + 1) / 10.0
        if i == 9:
            mask = (conf >= lo) & (conf <= hi)
        else:
            mask = (conf >= lo) & (conf < hi)
        label = i + 1
        metrics[f"confidence_decile_{label}_n"] = int(mask.sum())
        if mask.any():
            bucket = fwd[mask]
            mean_ret = float(np.mean(bucket))
            hit_rate = float(np.mean(bucket > 0.0) * 100.0)
        else:
            mean_ret = float("nan")
            hit_rate = float("nan")
        metrics[f"confidence_decile_{label}_forward_10d_mean"] = mean_ret
        metrics[f"confidence_decile_{label}_hit_rate_fwd10d_pos"] = hit_rate
        decile_means.append(mean_ret)

    valid_means = np.asarray([v for v in decile_means if np.isfinite(v)], dtype=np.float64)
    if valid_means.size >= 2:
        diffs = np.diff(valid_means)
        metrics["confidence_monotonicity_score"] = float(np.mean(diffs >= 0.0))
        metrics["confidence_monotonicity_pass"] = bool(np.all(diffs >= 0.0))
    return metrics


def evaluate_realistic_daily_execution(model: Any, df: pd.DataFrame) -> dict[str, Any]:
    """
    Simulate a daily long-only target-weight strategy from PPO confidence.

    This is intentionally separate from StockTradingEnv.step(), whose reward is a
    10-day screening objective. Here, equity uses only next-day realized returns
    and charges costs on target-weight changes.
    """
    work, state_columns = _ml_prepare_env_dataframe(df)
    if len(work) < 2:
        raise ValueError("Need at least 2 prepared rows for realistic daily evaluation.")

    close = pd.to_numeric(work["close"], errors="coerce").ffill().to_numpy(dtype=np.float64)
    equities: list[float] = [1.0]
    net_returns: list[float] = []
    confidences: list[float] = []
    forward_10d_returns: list[float] = []
    turnovers: list[float] = []
    last_weight = 0.0

    trade_cost_rate = 0.0015
    base_slippage = 0.0005
    vix_slippage_mult = 0.0020
    atr_slippage_mult = 0.0010

    for t in range(len(work) - 1):
        row = work.iloc[t]
        state = row[state_columns].to_numpy(dtype=np.float32)
        state = np.nan_to_num(state, nan=0.0, posinf=1.0, neginf=-1.0)
        state = np.clip(state, -1.0, 1.0)
        action, _ = model.predict(state, deterministic=True)
        arr = np.asarray(action, dtype=np.float32).reshape(-1)
        target_weight = float(np.clip(arr[0], 0.0, 1.0)) if arr.size else 0.0

        delta_weight = abs(target_weight - last_weight)
        vix_scaled = float(row.get("macro_vix_scaled", 0.0))
        vix01 = float(np.clip((vix_scaled + 1.0) / 2.0, 0.0, 1.0))
        atr_scaled = float(row.get("tech_atr_ratio", 0.0))
        atr01 = float(np.clip((atr_scaled + 1.0) / 2.0, 0.0, 1.0))
        trade_cost = trade_cost_rate * delta_weight
        slippage = delta_weight * (base_slippage + vix_slippage_mult * vix01 + atr_slippage_mult * atr01)

        daily_ret = (close[t + 1] - close[t]) / max(close[t], 1e-12)
        net_ret = float(target_weight * daily_ret - trade_cost - slippage)
        net_ret = float(np.clip(net_ret, -0.999999, None))
        equities.append(equities[-1] * (1.0 + net_ret))
        net_returns.append(net_ret)
        confidences.append(target_weight)
        fwd_ret = row.get("forward_ret_5d", row.get("forward_ret_10d"))
        forward_10d_returns.append(float(pd.to_numeric(fwd_ret, errors="coerce")))
        turnovers.append(delta_weight)
        last_weight = target_weight

    eq = np.asarray(equities, dtype=np.float64)
    net_arr = np.asarray(net_returns, dtype=np.float64)
    conf_arr = np.asarray(confidences, dtype=np.float64)
    turnover_arr = np.asarray(turnovers, dtype=np.float64)
    mdd = max_drawdown_from_equity(eq)
    metrics = {
        "realistic_total_return": float(eq[-1] / max(eq[0], 1e-12) - 1.0),
        "realistic_max_drawdown": mdd,
        "realistic_max_drawdown_pct": float(mdd * 100.0),
        "realistic_sharpe": sharpe_ratio(net_arr),
        "realistic_mean_daily_return": float(np.nanmean(net_arr)) if len(net_arr) else float("nan"),
        "realistic_mean_confidence": float(np.nanmean(conf_arr)) if len(conf_arr) else float("nan"),
        "realistic_annualized_turnover_pct": float(np.nanmean(turnover_arr) * 252.0 * 100.0) if len(turnover_arr) else float("nan"),
        "realistic_n_steps": int(len(net_returns)),
    }
    metrics.update(_confidence_predictive_metrics(conf_arr, np.asarray(forward_10d_returns, dtype=np.float64)))
    return metrics


def evaluate_rule_strategy(
    model: Any,
    df: pd.DataFrame,
    *,
    buy_confidence_min: float = 0.95,
    buy_xgb_prob_min: float = 0.50,
    sell_confidence_max: float = 0.10,
    sell_xgb_return_max: float = 0.01,
) -> dict[str, Any]:
    """
    Evaluate the user's explicit buy/sell rule:
    buy when PPO confidence >= 0.95 and XGB P(10d return >= +2%) >= 50%.
    sell when PPO confidence <= 0.10 and XGB expected 10d return < 1%.
    """
    work, state_columns = _ml_prepare_env_dataframe(df)
    source = df.copy().reset_index(drop=True).iloc[: len(work)].reset_index(drop=True)
    if len(work) < 2:
        raise ValueError("Need at least 2 prepared rows for rule strategy evaluation.")
    if "xgb_return_10d" not in source.columns:
        raise ValueError("rule strategy requires xgb_return_10d from XGB scoring.")
    if "xgb_prob_10d" not in source.columns and "xgb_prob_5d" not in source.columns:
        raise ValueError("rule strategy requires xgb_prob_5d (or legacy xgb_prob_10d) from XGB scoring.")

    close = pd.to_numeric(work["close"], errors="coerce").ffill().to_numpy(dtype=np.float64)
    prob_source = source["xgb_prob_5d"] if "xgb_prob_5d" in source.columns else source["xgb_prob_10d"]
    mu_source = source["xgb_mu_5d"] if "xgb_mu_5d" in source.columns else source["xgb_return_10d"]
    xgb_prob = pd.to_numeric(prob_source, errors="coerce").to_numpy(dtype=np.float64)
    xgb_ret = pd.to_numeric(mu_source, errors="coerce").to_numpy(dtype=np.float64)

    equities: list[float] = [1.0]
    net_returns: list[float] = []
    positions: list[float] = []
    turnovers: list[float] = []
    confidences: list[float] = []
    forward_10d_returns: list[float] = []
    buy_forward_returns: list[float] = []
    sell_forward_returns: list[float] = []
    last_weight = 0.0
    buy_count = 0
    sell_count = 0

    trade_cost_rate = 0.0015
    base_slippage = 0.0005
    vix_slippage_mult = 0.0020
    atr_slippage_mult = 0.0010

    for t in range(len(work) - 1):
        row = work.iloc[t]
        state = row[state_columns].to_numpy(dtype=np.float32)
        state = np.nan_to_num(state, nan=0.0, posinf=1.0, neginf=-1.0)
        state = np.clip(state, -1.0, 1.0)
        action, _ = model.predict(state, deterministic=True)
        arr = np.asarray(action, dtype=np.float32).reshape(-1)
        confidence = float(np.clip(arr[0], 0.0, 1.0)) if arr.size else 0.0
        fwd10 = float(pd.to_numeric(row.get("forward_ret_5d", row.get("forward_ret_10d")), errors="coerce"))

        buy_signal = bool(confidence >= buy_confidence_min and xgb_prob[t] >= buy_xgb_prob_min)
        sell_signal = bool(confidence <= sell_confidence_max and xgb_ret[t] < sell_xgb_return_max)
        target_weight = last_weight
        if buy_signal:
            target_weight = 1.0
            buy_count += 1
            buy_forward_returns.append(fwd10)
        elif sell_signal:
            target_weight = 0.0
            sell_count += 1
            sell_forward_returns.append(fwd10)

        delta_weight = abs(target_weight - last_weight)
        vix_scaled = float(row.get("macro_vix_scaled", 0.0))
        vix01 = float(np.clip((vix_scaled + 1.0) / 2.0, 0.0, 1.0))
        atr_scaled = float(row.get("tech_atr_ratio", 0.0))
        atr01 = float(np.clip((atr_scaled + 1.0) / 2.0, 0.0, 1.0))
        trade_cost = trade_cost_rate * delta_weight
        slippage = delta_weight * (base_slippage + vix_slippage_mult * vix01 + atr_slippage_mult * atr01)

        daily_ret = (close[t + 1] - close[t]) / max(close[t], 1e-12)
        net_ret = float(target_weight * daily_ret - trade_cost - slippage)
        net_ret = float(np.clip(net_ret, -0.999999, None))
        equities.append(equities[-1] * (1.0 + net_ret))
        net_returns.append(net_ret)
        positions.append(target_weight)
        turnovers.append(delta_weight)
        confidences.append(confidence)
        forward_10d_returns.append(fwd10)
        last_weight = target_weight

    eq = np.asarray(equities, dtype=np.float64)
    net_arr = np.asarray(net_returns, dtype=np.float64)
    pos_arr = np.asarray(positions, dtype=np.float64)
    turnover_arr = np.asarray(turnovers, dtype=np.float64)
    buy_arr = np.asarray(buy_forward_returns, dtype=np.float64)
    sell_arr = np.asarray(sell_forward_returns, dtype=np.float64)
    conf_arr = np.asarray(confidences, dtype=np.float64)
    fwd_arr = np.asarray(forward_10d_returns, dtype=np.float64)
    mdd = max_drawdown_from_equity(eq)

    return {
        "rule_buy_confidence_min": float(buy_confidence_min),
        "rule_buy_xgb_prob_min": float(buy_xgb_prob_min),
        "rule_sell_confidence_max": float(sell_confidence_max),
        "rule_sell_xgb_return_max": float(sell_xgb_return_max),
        "rule_strategy_total_return": float(eq[-1] / max(eq[0], 1e-12) - 1.0),
        "rule_strategy_max_drawdown": mdd,
        "rule_strategy_max_drawdown_pct": float(mdd * 100.0),
        "rule_strategy_sharpe": sharpe_ratio(net_arr),
        "rule_strategy_mean_daily_return": float(np.nanmean(net_arr)) if len(net_arr) else float("nan"),
        "rule_strategy_exposure_pct": float(np.nanmean(pos_arr) * 100.0) if len(pos_arr) else float("nan"),
        "rule_strategy_annualized_turnover_pct": float(np.nanmean(turnover_arr) * 252.0 * 100.0)
        if len(turnover_arr)
        else float("nan"),
        "rule_strategy_trade_count": int(np.sum(turnover_arr > 1e-12)),
        "rule_buy_signal_n": int(buy_count),
        "rule_buy_forward_10d_mean": float(np.nanmean(buy_arr)) if buy_arr.size else float("nan"),
        "rule_buy_hit_rate_fwd10d_pos": float(np.nanmean(buy_arr > 0.0) * 100.0) if buy_arr.size else float("nan"),
        "rule_buy_hit_rate_fwd10d_ge_2pct": float(np.nanmean(buy_arr >= 0.02) * 100.0) if buy_arr.size else float("nan"),
        "rule_sell_signal_n": int(sell_count),
        "rule_sell_forward_10d_mean": float(np.nanmean(sell_arr)) if sell_arr.size else float("nan"),
        "rule_sell_hit_rate_fwd10d_nonpos": float(np.nanmean(sell_arr <= 0.0) * 100.0) if sell_arr.size else float("nan"),
        "rule_sell_hit_rate_fwd10d_lt_1pct": float(np.nanmean(sell_arr < 0.01) * 100.0) if sell_arr.size else float("nan"),
        "rule_confidence_ic_vs_fwd10d": pearson_corr(conf_arr, fwd_arr),
    }


def _load_df_for_ticker(
    ticker_requested: str,
    *,
    db_path: Path,
    state_table: str,
    min_rows: int,
    auto_pipeline: bool,
    start: str,
    end: str,
) -> tuple[pd.DataFrame, str]:
    candidates = kr_db_candidates(ticker_requested)
    last_error: Exception | None = None
    for cand in candidates:
        try:
            df = _ml_load_state_daily_from_sqlite(ticker=cand, db_path=db_path, state_table=state_table, min_rows=min_rows)
            return df, cand
        except Exception as exc:
            last_error = exc
            continue
    if not auto_pipeline:
        raise ValueError(f"No DB data for {ticker_requested}. last_error={last_error}")

    for cand in candidates:
        try:
            _ml_run_pipeline(ticker=cand, start=start, end=end, db_path=db_path, state_table=state_table)
        except Exception:
            continue
        try:
            df = _ml_load_state_daily_from_sqlite(ticker=cand, db_path=db_path, state_table=state_table, min_rows=min_rows)
            return df, cand
        except Exception as exc:
            last_error = exc
            continue
    raise ValueError(f"Failed to prepare data for {ticker_requested}. last_error={last_error}")


def _build_aggregate(results: list[SampleResult]) -> dict[str, Any]:
    success = [r for r in results if r.status == "ok" and r.metrics]
    skipped = [r for r in results if r.status == "skipped"]
    failed = [r for r in results if r.status == "failed"]
    out: dict[str, Any] = {
        "total_samples": len(results),
        "success_count": len(success),
        "skipped_count": len(skipped),
        "failed_count": len(failed),
    }
    if not success:
        return out

    frame = pd.DataFrame([r.metrics for r in success if r.metrics])
    out["mean_total_return"] = float(pd.to_numeric(frame.get("total_return"), errors="coerce").mean())
    out["mean_realistic_total_return"] = float(pd.to_numeric(frame.get("realistic_total_return"), errors="coerce").mean())
    out["mean_sharpe"] = float(pd.to_numeric(frame.get("sharpe"), errors="coerce").mean())
    out["mean_realistic_sharpe"] = float(pd.to_numeric(frame.get("realistic_sharpe"), errors="coerce").mean())
    out["mean_max_drawdown"] = float(pd.to_numeric(frame.get("max_drawdown"), errors="coerce").mean())
    out["mean_realistic_max_drawdown"] = float(pd.to_numeric(frame.get("realistic_max_drawdown"), errors="coerce").mean())
    out["mean_ic_xgb_prob_vs_fwd10d"] = float(pd.to_numeric(frame.get("ic_xgb_prob_vs_fwd10d"), errors="coerce").mean())
    out["mean_ic_ppo_confidence_vs_fwd10d"] = float(
        pd.to_numeric(frame.get("ic_ppo_confidence_vs_fwd10d"), errors="coerce").mean()
    )
    out["mean_predictive_ic_ppo_confidence_vs_fwd10d"] = float(
        pd.to_numeric(frame.get("predictive_ic_ppo_confidence_vs_fwd10d"), errors="coerce").mean()
    )
    out["mean_confidence_monotonicity_score"] = float(
        pd.to_numeric(frame.get("confidence_monotonicity_score"), errors="coerce").mean()
    )
    out["mean_confidence_ge_0_8_hit_rate"] = float(
        pd.to_numeric(frame.get("confidence_ge_0_8_hit_rate_fwd10d_pos"), errors="coerce").mean()
    )
    out["mean_confidence_ge_0_8_forward_10d_mean"] = float(
        pd.to_numeric(frame.get("confidence_ge_0_8_forward_10d_mean"), errors="coerce").mean()
    )
    out["mean_rule_strategy_total_return"] = float(pd.to_numeric(frame.get("rule_strategy_total_return"), errors="coerce").mean())
    out["mean_rule_strategy_max_drawdown"] = float(pd.to_numeric(frame.get("rule_strategy_max_drawdown"), errors="coerce").mean())
    out["mean_rule_strategy_sharpe"] = float(pd.to_numeric(frame.get("rule_strategy_sharpe"), errors="coerce").mean())
    out["mean_rule_buy_hit_rate_fwd10d_ge_2pct"] = float(
        pd.to_numeric(frame.get("rule_buy_hit_rate_fwd10d_ge_2pct"), errors="coerce").mean()
    )
    out["mean_rule_buy_hit_rate_fwd10d_pos"] = float(
        pd.to_numeric(frame.get("rule_buy_hit_rate_fwd10d_pos"), errors="coerce").mean()
    )
    out["mean_rule_sell_hit_rate_fwd10d_lt_1pct"] = float(
        pd.to_numeric(frame.get("rule_sell_hit_rate_fwd10d_lt_1pct"), errors="coerce").mean()
    )
    out["mean_top_decile_hit_rate"] = float(pd.to_numeric(frame.get("top_decile_hit_rate_fwd10d_pos"), errors="coerce").mean())
    out["mean_mdd_defense_vs_xgb_pct"] = float(
        pd.to_numeric(frame.get("mdd_defense_vs_xgb_long_only_pct"), errors="coerce").mean()
    )
    region_counts: dict[str, int] = {}
    for r in success:
        region = (r.region or "unknown").lower()
        region_counts[region] = region_counts.get(region, 0) + 1
    out["region_success_counts"] = region_counts
    return out


def _print_sample_result(r: SampleResult) -> None:
    idx = r.sample_index
    if r.status != "ok":
        print(f"[{idx}] {r.ticker_requested} -> {r.status}: {r.reason}")
        return
    assert r.metrics is not None
    icp = float(r.metrics.get("predictive_ic_ppo_confidence_vs_fwd10d", float("nan")))
    buy_hit = float(r.metrics.get("rule_buy_hit_rate_fwd10d_ge_2pct", float("nan")))
    sell_hit = float(r.metrics.get("rule_sell_hit_rate_fwd10d_lt_1pct", float("nan")))
    rule_tr = float(r.metrics.get("rule_strategy_total_return", float("nan")))
    rule_mdd = float(r.metrics.get("rule_strategy_max_drawdown_pct", float("nan")))
    buy_n = int(r.metrics.get("rule_buy_signal_n", 0) or 0)
    sell_n = int(r.metrics.get("rule_sell_signal_n", 0) or 0)
    print(
        f"[{idx}] {r.ticker_requested} ({r.ticker_used}, {r.date_start}~{r.date_end}) "
        f"IC={icp:.4f} buy_hit2={buy_hit:.1f}% nB={buy_n} sell_hit1={sell_hit:.1f}% nS={sell_n} "
        f"ruleTR={rule_tr:.4f} ruleMDD%={rule_mdd:.2f}"
    )


def _resolve_output_path(raw: str | None, *, ext: str) -> Path | None:
    if raw is None:
        return None
    now = pd.Timestamp.utcnow().strftime("%Y%m%d_%H%M%S")
    if raw == "auto":
        return DEFAULT_RESULTS_DIR / f"random_backtest_{now}.{ext}"
    return Path(raw)


def _save_outputs(results: list[SampleResult], aggregate: dict[str, Any], json_path: Path | None, csv_path: Path | None) -> None:
    if json_path is not None:
        json_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "aggregate": aggregate,
            "samples": [asdict(r) for r in results],
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[save] json={json_path}")
    if csv_path is not None:
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        rows: list[dict[str, Any]] = []
        for r in results:
            base = asdict(r)
            metrics = base.pop("metrics") or {}
            rows.append({**base, **metrics})
        df = pd.DataFrame(rows)
        ordered_cols = [c for c in IMPORTANT_CSV_COLUMNS if c in df.columns]
        remaining_cols = [c for c in df.columns if c not in ordered_cols]
        df = df[ordered_cols + remaining_cols]
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"[save] csv={csv_path}")


def run_random_backtest(args: argparse.Namespace) -> tuple[list[SampleResult], dict[str, Any]]:
    rng = np.random.default_rng(args.seed)
    tickers = parse_ticker_file(args.ticker_file)
    db_path = resolve_ml_data_db_path(args.db_path)
    min_rows = max(int(args.min_rows), int(args.window_days) + 10)
    print(f"[init] ticker_count={len(tickers)} db={db_path} state_table={args.state_table}")

    results: list[SampleResult] = []
    for i in range(1, int(args.samples) + 1):
        requested = str(rng.choice(tickers))
        try:
            raw_df, used_symbol = _load_df_for_ticker(
                requested,
                db_path=db_path,
                state_table=args.state_table,
                min_rows=min_rows,
                auto_pipeline=(not bool(args.no_auto_pipeline)),
                start=args.start,
                end=args.end,
            )
            df = date_filter(raw_df, args.start, args.end)
            if len(df) < min_rows:
                raise ValueError(f"rows_after_date_filter={len(df)} < min_rows={min_rows}")
            window_df = choose_window(df, int(args.window_days), rng)
            scored_df = score_xgb_probabilities(window_df, used_symbol, threshold=float(args.prob_threshold))
            model = _ml_load_model_for_ticker(used_symbol)
            metrics = _ml_evaluate_ppo_rollout(model, scored_df)
            metrics.update(evaluate_realistic_daily_execution(model, scored_df))
            metrics.update(evaluate_rule_strategy(model, scored_df))
            r = SampleResult(
                sample_index=i,
                ticker_requested=requested,
                ticker_used=used_symbol,
                region=infer_ppo_market_region(used_symbol),
                status="ok",
                reason=None,
                date_start=str(pd.to_datetime(window_df["date"]).min().date()),
                date_end=str(pd.to_datetime(window_df["date"]).max().date()),
                n_rows_window=int(len(window_df)),
                metrics=metrics,
            )
        except Exception as exc:
            status = "skipped" if any(
                key in str(exc).lower()
                for key in ["not enough rows", "no db data", "need at least", "failed to prepare data", "rows_after_date_filter"]
            ) else "failed"
            r = SampleResult(
                sample_index=i,
                ticker_requested=requested,
                ticker_used=None,
                region=None,
                status=status,
                reason=str(exc),
                date_start=None,
                date_end=None,
                n_rows_window=None,
                metrics=None,
            )
        results.append(r)
        _print_sample_result(r)

    aggregate = _build_aggregate(results)
    print("\n=== Random Backtest Summary ===")
    for k, v in aggregate.items():
        print(f"- {k}: {v}")
    return results, aggregate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Randomized reliability backtest for unified XGB + PPO.")
    parser.add_argument("--ticker-file", default=str(DEFAULT_TICKER_FILE), help="Ticker list txt path (whitespace separated).")
    parser.add_argument("--db-path", default=None, help="SQLite path. Default resolves to backend/ml/data_lake_v2.db.")
    parser.add_argument("--state-table", default="state_daily_v2", choices=["state_daily", "state_daily_v2"])
    parser.add_argument("--samples", type=int, default=50, help="Number of random ticker-window samples.")
    parser.add_argument("--window-days", type=int, default=252, help="Trading rows per sampled window.")
    parser.add_argument("--min-rows", type=int, default=260, help="Minimum rows required before sampling.")
    parser.add_argument("--start", default="2014-01-01", help="Date filter start (YYYY-MM-DD).")
    parser.add_argument("--end", default=str(date.today()), help="Date filter end (YYYY-MM-DD).")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--prob-threshold", type=float, default=0.02, help="XGB probability threshold for P(fwd10d >= threshold).")
    parser.add_argument(
        "--output-json",
        nargs="?",
        const="auto",
        default=None,
        help="Optional JSON output path. If omitted value is used, auto path under backtest_xgbppo/results.",
    )
    parser.add_argument(
        "--output-csv",
        nargs="?",
        const="auto",
        default=None,
        help="Optional CSV output path. If omitted value is used, auto path under backtest_xgbppo/results.",
    )
    parser.add_argument("--no-auto-pipeline", action="store_true", help="Disable automatic data_pipeline fallback for missing tickers.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    results, aggregate = run_random_backtest(args)
    json_path = _resolve_output_path(args.output_json, ext="json")
    csv_path = _resolve_output_path(args.output_csv, ext="csv")
    _save_outputs(results, aggregate, json_path, csv_path)


if __name__ == "__main__":
    main()
