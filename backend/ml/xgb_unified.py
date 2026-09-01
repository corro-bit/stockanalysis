from __future__ import annotations

import json
import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Literal

import numpy as np
import pandas as pd

from .env_stock_trading import load_state_daily_from_sqlite
from .unified_universe import infer_ppo_market_region, ppo_tag_for_profile

# Scale clipped fractional returns for gradient stability; inverse-transform before DB/OOF storage.
TARGET_SCALE_DEFAULT = 100.0
# Normal approximation: P10–P90 interval width ≈ 2 * z_{0.90} * sigma = 2 * 1.281552 * sigma
P10_P90_WIDTH_Z = 2.0 * 1.281552

try:
    import xgboost as xgb
except Exception as exc:  # pragma: no cover
    xgb = None  # type: ignore[assignment]
    _XGB_IMPORT_ERROR = exc
else:
    _XGB_IMPORT_ERROR = None

def xgb_filenames_for_tag(tag: str) -> tuple[str, str, str, str, str, str, str]:
    t = (tag or "").strip().upper()
    if not t:
        raise ValueError("xgb tag must be non-empty")
    model = f"xgb_reg_UNIFIED_{t}.json"
    meta = f"xgb_reg_UNIFIED_{t}.meta.json"
    oof = f"xgb_oof_UNIFIED_{t}.csv"
    q10 = f"xgb_q10_UNIFIED_{t}.json"
    q25 = f"xgb_q25_UNIFIED_{t}.json"
    q75 = f"xgb_q75_UNIFIED_{t}.json"
    q90 = f"xgb_q90_UNIFIED_{t}.json"
    return model, meta, oof, q10, q25, q75, q90


# Backward-compatible constants retained for imports/status checks.
US55_XGB_FILENAME, US55_XGB_META_FILENAME, US55_XGB_OOF_FILENAME, US55_XGB_Q10_FILENAME, US55_XGB_Q25_FILENAME, US55_XGB_Q75_FILENAME, US55_XGB_Q90_FILENAME = xgb_filenames_for_tag(  # type: ignore[misc]
    "US55"
)
KR55_XGB_FILENAME, KR55_XGB_META_FILENAME, KR55_XGB_OOF_FILENAME, KR55_XGB_Q10_FILENAME, KR55_XGB_Q25_FILENAME, KR55_XGB_Q75_FILENAME, KR55_XGB_Q90_FILENAME = xgb_filenames_for_tag(  # type: ignore[misc]
    "KR55"
)
DEFAULT_PROBABILITY_THRESHOLD_5D = 0.02
# target_5d_voladj > 0.5 ⇔ meaningful move > 0.5×ATR over 5d
VOLADJ_UP_THRESHOLD = 0.5


def _exclude_cols() -> set[str]:
    # Keep this consistent with inference_api column selection.
    return {
        "ticker",
        "date",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "no_lookahead_pass",
        "missing_required_count",
        "target_10d_up",
        "target_10d_ret",
        "target_5d_ret",
        "target_5d_up",
        "xgb_prob_10d",
        "xgb_prob_5d",
        "xgb_mu_5d",
        "xgb_sigma_5d",
        # News disabled from RL/XGB pipeline
        "news_sentiment_score",
        "news_impact_magnitude",
        "news_urgency",
        "news_sentiment_ma3",
    }


def _feature_cols(df: pd.DataFrame) -> list[str]:
    ex = _exclude_cols()
    cols = [
        c
        for c in df.columns
        if c not in ex and not str(c).endswith("_label") and pd.api.types.is_numeric_dtype(df[c])
    ]
    # stable order
    return sorted(cols)


def _xgb_brf_params(*, n_jobs: int, random_state: int) -> dict[str, float | int | str]:
    """Legacy regression defaults (quantile/auxiliary helpers). Unified training uses `_xgb_binary_params`."""
    return {
        "n_estimators": 100,
        "max_depth": 3,
        "learning_rate": 0.03,
        "subsample": 0.6,
        "colsample_bytree": 0.6,
        "num_parallel_tree": 3,
        "reg_lambda": 2.0,
        "reg_alpha": 1.0,
        "objective": "reg:pseudohubererror",
        "random_state": int(random_state),
        "n_jobs": int(n_jobs),
    }


def _xgb_binary_params(*, n_jobs: int, random_state: int) -> dict[str, float | int | str]:
    """Unified single-stock screening: 5d forward return > threshold (binary)."""
    return {
        "n_estimators": 200,
        "max_depth": 4,
        "learning_rate": 0.05,
        "subsample": 0.8,
        "colsample_bytree": 0.8,
        "reg_lambda": 1.0,
        "reg_alpha": 0.0,
        "objective": "binary:logistic",
        "eval_metric": "logloss",
        "random_state": int(random_state),
        "n_jobs": int(n_jobs),
    }


def _xgb_regression_params(*, n_jobs: int, random_state: int) -> dict[str, float | int | str]:
    """Unified pooled regression on volatility-adjusted target (target_5d_voladj)."""
    return {
        "n_estimators": 800,
        "max_depth": 6,
        "learning_rate": 0.03,
        "subsample": 0.8,
        "colsample_bytree": 0.5,
        "reg_lambda": 2.0,
        "reg_alpha": 0.0,
        "objective": "reg:pseudohubererror",
        "random_state": int(random_state),
        "n_jobs": int(n_jobs),
    }


def _xgb_quantile_params(*, n_jobs: int, random_state: int, quantile_alpha: float) -> dict[str, float | int | str]:
    base = _xgb_brf_params(n_jobs=n_jobs, random_state=random_state)
    out = dict(base)
    out["objective"] = "reg:quantileerror"
    out["quantile_alpha"] = float(quantile_alpha)
    return out


def _jitter_mask(cols: list[str]) -> np.ndarray:
    return np.asarray([str(c).startswith("tech_") or str(c).startswith("macro_") for c in cols], dtype=bool)


def _purged_kfold_time_splits(
    dates: pd.Series,
    *,
    n_splits: int,
    purge_trading_days: int,
    embargo_trading_days: int,
) -> list[tuple[np.ndarray, np.ndarray]]:
    """
    Purged time splits on trading-day axis.

    - Validation is a contiguous block of dates.
    - Train set excludes any dates within purge/embargo bands around validation.
    - Train includes both past and future dates outside embargo (Lopez de Prado style).
    """
    dt = pd.to_datetime(dates, errors="coerce").dt.normalize()
    uniq = pd.DatetimeIndex(sorted(pd.unique(dt.dropna()))).normalize()
    if len(uniq) < max(30, n_splits * 5):
        return []

    # First block is "warmup"; remaining blocks are validation folds.
    blocks = np.array_split(uniq.to_numpy(), n_splits + 1)
    val_blocks = [b for b in blocks[1:] if len(b) > 0]
    if len(val_blocks) < 2:
        return []

    splits: list[tuple[np.ndarray, np.ndarray]] = []
    # Map each unique date to its position for trading-day offsets.
    pos = {pd.Timestamp(d): i for i, d in enumerate(uniq)}

    for vb in val_blocks:
        vstart = pd.Timestamp(vb[0]).normalize()
        vend = pd.Timestamp(vb[-1]).normalize()
        vstart_pos = pos.get(vstart, 0)
        vend_pos = pos.get(vend, vstart_pos)

        train_left_end = max(0, vstart_pos - int(purge_trading_days))
        train_right_start = min(len(uniq), vend_pos + 1 + int(embargo_trading_days))

        train_dates = set(uniq[:train_left_end]).union(set(uniq[train_right_start:]))
        val_dates = set(pd.DatetimeIndex(vb).normalize())

        train_idx = np.where(dt.isin(train_dates).to_numpy())[0]
        val_idx = np.where(dt.isin(val_dates).to_numpy())[0]
        # Keep this splitter generic: do not enforce absolute sample thresholds here.
        # Callers can decide whether they have enough rows to train/evaluate.
        if len(train_idx) == 0 or len(val_idx) == 0:
            continue
        splits.append((train_idx, val_idx))

    return splits


def _sigmoid_np(x: np.ndarray | float) -> np.ndarray:
    z = np.asarray(x, dtype=float)
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


def _prob_to_logit_np(p: np.ndarray, *, eps: float = 1e-7) -> np.ndarray:
    p2 = np.clip(np.asarray(p, dtype=float), eps, 1.0 - eps)
    return np.log(p2 / (1.0 - p2))


def _build_target_5d_up(
    df: pd.DataFrame,
    *,
    horizon_days: int = 5,
    threshold: float = DEFAULT_PROBABILITY_THRESHOLD_5D,
) -> pd.Series:
    """Binary label: 1 iff open-to-open horizon return strictly exceeds `threshold`."""
    open_px = pd.to_numeric(df.get("open"), errors="coerce")
    if open_px.isna().all():
        open_px = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
    fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
    fwd = pd.to_numeric(fwd_ret, errors="coerce")
    out = pd.Series(np.nan, index=df.index, dtype=float)
    m = fwd.notna()
    out.loc[m] = (fwd.loc[m] > float(threshold)).astype(float)
    return out


def _atr20_ratio_from_ohlc(df: pd.DataFrame) -> pd.Series:
    """ATR20/Close ratio from OHLC (PiT)."""
    high = pd.to_numeric(df.get("high"), errors="coerce")
    low = pd.to_numeric(df.get("low"), errors="coerce")
    close = pd.to_numeric(df.get("close"), errors="coerce")
    prev_close = close.shift(1)
    tr = pd.concat([(high - low), (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
    atr20 = tr.rolling(20, min_periods=20).mean()
    ratio = (atr20 / close.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
    return pd.to_numeric(ratio, errors="coerce")


def _build_target_5d_voladj(df: pd.DataFrame, *, horizon_days: int = 5) -> pd.Series:
    """Vol-adjusted target: open-to-open horizon return divided by ATR20/Close ratio at time t."""
    open_px = pd.to_numeric(df.get("open"), errors="coerce")
    if open_px.isna().all():
        open_px = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
    fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
    atr_ratio = _atr20_ratio_from_ohlc(df).clip(lower=1e-8)
    out = pd.to_numeric(fwd_ret, errors="coerce") / pd.to_numeric(atr_ratio, errors="coerce")
    return pd.to_numeric(out, errors="coerce")


def _build_target_5d_open_return(df: pd.DataFrame, *, horizon_days: int = 5) -> pd.Series:
    open_px = pd.to_numeric(df.get("open"), errors="coerce")
    if open_px.isna().all():
        open_px = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
    fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
    out = pd.to_numeric(fwd_ret, errors="coerce")
    out.loc[out.isna()] = np.nan
    return out


def _build_target_5d_beta_adjusted_excess_return(
    df: pd.DataFrame,
    *,
    bench_open: pd.Series,
    horizon_days: int = 5,
    beta_window_days: int = 60,
) -> pd.Series:
    """
    Beta-adjusted excess return target (PiT):

      target(t) = stock_fwd_ret(t) - beta(t) * bench_fwd_ret(t)

    beta(t) is estimated from daily returns using a rolling window and shifted by 1
    so that beta(t) uses only information strictly prior to t.
    """
    if df.empty:
        return pd.Series(dtype=float)

    idx = pd.to_datetime(df["date"], errors="coerce")
    open_raw = pd.to_numeric(df.get("open"), errors="coerce")
    if open_raw.isna().all():
        open_raw = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
    open_px = pd.Series(open_raw.to_numpy(dtype=float), index=idx).sort_index()

    bidx = pd.to_datetime(bench_open.index, errors="coerce")
    bopen = pd.Series(pd.to_numeric(bench_open, errors="coerce").to_numpy(dtype=float), index=bidx).sort_index()
    bopen = bopen.reindex(open_px.index).ffill()

    stock_r1 = open_px.pct_change(1)
    bench_r1 = bopen.pct_change(1)

    cov = stock_r1.rolling(beta_window_days, min_periods=beta_window_days).cov(bench_r1)
    var = bench_r1.rolling(beta_window_days, min_periods=beta_window_days).var(ddof=0)
    beta = (cov / var.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan).shift(1)
    beta = beta.fillna(1.0).clip(-3.0, 3.0)

    stock_fwd = (open_px.shift(-horizon_days) / open_px) - 1.0
    bench_fwd = (bopen.shift(-horizon_days) / bopen) - 1.0
    target = (stock_fwd - beta * bench_fwd).replace([np.inf, -np.inf], np.nan)

    # IMPORTANT: return a Series indexed like df (positional index) to avoid
    # pandas alignment issues when assigning back into df.
    aligned = target.reindex(pd.to_datetime(df["date"], errors="coerce"))
    aligned = pd.to_numeric(aligned, errors="coerce")
    aligned = aligned.replace([np.inf, -np.inf], np.nan)
    return pd.Series(aligned.to_numpy(), index=df.index, dtype=float)


@dataclass
class UnifiedXgbTrainResult:
    region: Literal["us", "kr"]
    model_path: str
    meta_path: str
    rows_labeled: int
    rows_total: int
    feature_count: int
    y_mean: float
    y_std: float


@dataclass
class UnifiedXgbBackfillResult:
    region: Literal["us", "kr"]
    tickers_seen: int
    tickers_updated: int
    rows_updated: int
    target_kind: str
    probability_threshold: float
    mode: str


def _norm_cdf(x: float) -> float:
    z = float(x)
    t = 1.0 / (1.0 + 0.2316419 * abs(z))
    d = 0.3989423 * np.exp(-z * z / 2.0)
    p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))))
    cdf = 1.0 - p
    return float(cdf if z >= 0 else 1.0 - cdf)


def _prob_target_ge_threshold(
    mu: np.ndarray, *, sigma: float | np.ndarray, threshold: float
) -> np.ndarray:
    mu_arr = np.asarray(mu, dtype=float)
    s = np.asarray(sigma, dtype=float)
    if s.ndim == 0:
        s = np.full_like(mu_arr, float(s), dtype=float)
    elif s.shape != mu_arr.shape:
        s = np.broadcast_to(s, mu_arr.shape)
    out = np.zeros_like(mu_arr, dtype=float)
    bad = ~np.isfinite(s) | (s <= 1e-9)
    out[bad] = np.where(mu_arr[bad] >= float(threshold), 1.0, 0.0)
    ok = ~bad
    if np.any(ok):
        z = (float(threshold) - mu_arr[ok]) / s[ok]
        out[ok] = np.asarray([1.0 - _norm_cdf(float(v)) for v in z], dtype=float)
    return np.clip(out, 0.0, 1.0)


def _dynamic_sigma_from_p10_p90(
    p10: np.ndarray,
    p90: np.ndarray,
    *,
    fallback_sigma: float,
    sigma_floor: float,
) -> np.ndarray:
    """
    Per-row sigma from quantile spread; invalid spread uses fallback_sigma.
    """
    p10a = np.asarray(p10, dtype=float)
    p90a = np.asarray(p90, dtype=float)
    spread = p90a - p10a
    raw = spread / P10_P90_WIDTH_Z
    valid = np.isfinite(raw) & np.isfinite(spread) & (spread > 1e-12)
    sigma_out = np.full(spread.shape[0], float(fallback_sigma), dtype=float)
    if np.any(valid):
        sigma_out[valid] = np.maximum(raw[valid], float(sigma_floor))
    sigma_out[~valid] = float(fallback_sigma)
    return sigma_out


def backfill_unified_xgb_probabilities(
    *,
    db_path: str | Path,
    tickers: Iterable[str],
    region: Literal["us", "kr"],
    state_table: str = "state_daily_v2",
    artifacts_dir: str | Path | None = None,
    probability_threshold: float = DEFAULT_PROBABILITY_THRESHOLD_5D,
    mode: Literal["train_oof", "inference_full"] = "train_oof",
    tag: str | None = None,
) -> UnifiedXgbBackfillResult:
    """
    Write unified XGB probabilities back into state_daily_v2.xgb_prob_5d.

    This is required before PPO training: PPO consumes xgb_prob_5d from SQLite, so
    training must not leave the column at pipeline fallback 0.5 after unified XGB is trained.
    """
    if state_table not in ("state_daily", "state_daily_v2"):
        raise ValueError(f"Unsupported state_table={state_table!r}")
    if state_table != "state_daily_v2":
        raise ValueError("Unified XGB backfill requires state_daily_v2 because PPO expects xgb_prob_5d")

    resolved_artifacts = Path(artifacts_dir) if artifacts_dir else (Path(__file__).resolve().parent / "artifacts")
    resolved_tag = (tag or ppo_tag_for_profile(None, region)).strip().upper()
    _model_fn, meta_fn, oof_fn, _q10, _q25, _q75, _q90 = xgb_filenames_for_tag(resolved_tag)
    meta_path = resolved_artifacts / meta_fn
    oof_path = resolved_artifacts / oof_fn

    boosters: list[object] = []
    boosters_q10: list[object] = []
    boosters_q90: list[object] = []
    meta: dict[str, object] = {}
    cols: list[str] = []
    target_scale_inf = 1.0
    is_classification = False
    isotonic_rel = ""
    sigma_cap_f = float("nan")
    sigma_conformal = float("nan")
    if mode == "inference_full":
        if xgb is None:  # pragma: no cover
            raise RuntimeError(f"xgboost import failed: {_XGB_IMPORT_ERROR}")
        if not meta_path.is_file():
            raise FileNotFoundError(f"Unified XGB meta artifact missing for region={region}: {meta_path.name}")
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        cols = list(meta.get("feature_names") or [])
        if not cols:
            raise ValueError(f"Unified XGB meta has no feature_names: {meta_path}")
        model_type = str(meta.get("model_type", "")).strip()
        is_classification = model_type == "binary_classification"
        isotonic_rel = str(meta.get("isotonic_model") or "").strip()
        try:
            sigma_cap_f = float(meta.get("sigma_cap"))  # type: ignore[arg-type]
        except Exception:
            sigma_cap_f = float("nan")
        try:
            sigma_conformal = float(meta.get("sigma_conformal"))  # type: ignore[arg-type]
        except Exception:
            sigma_conformal = float("nan")
        try:
            target_scale_inf = float(meta.get("target_scale", 1.0) or 1.0)
        except Exception:
            target_scale_inf = 1.0
        if not np.isfinite(target_scale_inf) or target_scale_inf <= 0:
            target_scale_inf = 1.0
        ensemble_models = [str(x) for x in list(meta.get("ensemble_models") or []) if str(x).strip()]
        if not ensemble_models:
            raise ValueError("Unified XGB meta has no ensemble_models for inference_full mode")
        for rel in ensemble_models:
            p = resolved_artifacts / rel
            if not p.is_file():
                raise FileNotFoundError(f"Unified XGB ensemble model missing: {p}")
            b = xgb.Booster()
            b.load_model(str(p))
            boosters.append(b)
        if not is_classification:
            for rel in [str(x) for x in list(meta.get("ensemble_models_q10") or []) if str(x).strip()]:
                p = resolved_artifacts / rel
                if p.is_file():
                    bq = xgb.Booster()
                    bq.load_model(str(p))
                    boosters_q10.append(bq)
            for rel in [str(x) for x in list(meta.get("ensemble_models_q90") or []) if str(x).strip()]:
                p = resolved_artifacts / rel
                if p.is_file():
                    bq = xgb.Booster()
                    bq.load_model(str(p))
                    boosters_q90.append(bq)
    else:
        if not oof_path.is_file():
            raise FileNotFoundError(
                f"Unified XGB OOF artifact missing for region={region}: {oof_path.name}. "
                "Run train_unified_xgb_from_state_table first."
            )
        oof_df = pd.read_csv(oof_path)
        required = {"ticker", "date", "xgb_prob_5d", "xgb_mu_5d"}
        if not required.issubset(set(oof_df.columns)):
            raise ValueError(f"OOF artifact missing required columns: {sorted(required)}")
        oof_df["ticker"] = oof_df["ticker"].astype(str).str.strip().str.upper()
        oof_df["date"] = pd.to_datetime(oof_df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
        oof_df["xgb_prob_5d"] = pd.to_numeric(oof_df["xgb_prob_5d"], errors="coerce")
        oof_df["xgb_mu_5d"] = pd.to_numeric(oof_df["xgb_mu_5d"], errors="coerce")
        if "xgb_sigma_5d" in oof_df.columns:
            oof_df["xgb_sigma_5d"] = pd.to_numeric(oof_df["xgb_sigma_5d"], errors="coerce")
        oof_df = oof_df.dropna(subset=["date", "xgb_prob_5d", "xgb_mu_5d"]).copy()
        if oof_df.empty:
            raise ValueError(f"OOF artifact has no valid rows: {oof_path}")

    tickers_seen = 0
    tickers_updated = 0
    rows_updated = 0
    path = Path(db_path)
    conn = sqlite3.connect(path)
    try:
        conn.execute(f"ALTER TABLE {state_table} ADD COLUMN xgb_prob_5d REAL")
    except Exception:
        pass
    try:
        conn.execute(f"ALTER TABLE {state_table} ADD COLUMN xgb_mu_5d REAL")
    except Exception:
        pass
    try:
        conn.execute(f"ALTER TABLE {state_table} ADD COLUMN xgb_sigma_5d REAL")
    except Exception:
        pass
    try:
        for t in tickers:
            try:
                if infer_ppo_market_region(t) != region:
                    continue
            except Exception:
                continue
            tickers_seen += 1
            df = pd.read_sql_query(
                f"SELECT rowid, * FROM {state_table} WHERE ticker = ? ORDER BY date ASC",
                conn,
                params=(str(t).strip().upper(),),
            )
            if df.empty:
                continue
            if mode == "inference_full":
                if not boosters:
                    raise RuntimeError("No ensemble boosters loaded for inference_full mode")
                X = df.reindex(columns=cols).apply(pd.to_numeric, errors="coerce").fillna(0.0).astype(float).to_numpy()
                dmat = xgb.DMatrix(X, feature_names=cols)
                if is_classification:
                    margins = [np.asarray(b.predict(dmat), dtype=float) for b in boosters]
                    margin_mean = np.mean(np.vstack(margins), axis=0)
                    probs = _sigmoid_np(margin_mean)
                    logits = _prob_to_logit_np(np.clip(probs, 1e-7, 1.0 - 1e-7))
                    rows = [
                        (float(p), float(lo), int(rowid))
                        for p, lo, rowid in zip(probs, logits, df["rowid"].to_numpy(), strict=False)
                    ]
                    sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ? WHERE rowid = ?"
                else:
                    preds = [np.asarray(b.predict(dmat), dtype=float) for b in boosters]
                    mu = np.mean(np.vstack(preds), axis=0) / target_scale_inf
                    sigma = float(sigma_conformal) if np.isfinite(sigma_conformal) and sigma_conformal > 0 else 1.0
                    if np.isfinite(sigma_cap_f) and sigma_cap_f > 0:
                        sigma = float(np.clip(sigma, 1e-9, sigma_cap_f))

                    z = (float(VOLADJ_UP_THRESHOLD) - mu) / float(max(sigma, 1e-9))
                    p_raw = np.asarray([1.0 - _norm_cdf(float(v)) for v in z], dtype=float)
                    p_raw = np.clip(p_raw, 0.0, 1.0)

                    p_cal = p_raw
                    if isotonic_rel:
                        iso_path = resolved_artifacts / isotonic_rel
                        if iso_path.is_file():
                            try:
                                from joblib import load as joblib_load  # type: ignore
                            except Exception:  # pragma: no cover
                                joblib_load = None  # type: ignore
                            if joblib_load is not None:
                                iso = joblib_load(str(iso_path))
                            else:
                                import pickle

                                iso = pickle.loads(iso_path.read_bytes())
                            try:
                                p_cal = np.asarray(iso.predict(p_raw), dtype=float)
                            except Exception:
                                p_cal = p_raw
                            p_cal = np.clip(p_cal, 0.0, 1.0)

                    rows = [
                        (float(p), float(m), float(sigma), int(rowid))
                        for p, m, rowid in zip(p_cal, mu, df["rowid"].to_numpy(), strict=False)
                    ]
                    sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ?, xgb_sigma_5d = ? WHERE rowid = ?"
            else:
                key = df[["ticker", "date", "rowid"]].copy()
                key["ticker"] = key["ticker"].astype(str).str.strip().str.upper()
                key["date"] = pd.to_datetime(key["date"], errors="coerce").dt.strftime("%Y-%m-%d")
                m = key.merge(oof_df, how="inner", on=["ticker", "date"])
                if "xgb_sigma_5d" in m.columns:
                    rows = [
                        (float(p), float(mu), float(sig), int(rid))
                        for p, mu, sig, rid in zip(
                            m["xgb_prob_5d"].to_numpy(),
                            m["xgb_mu_5d"].to_numpy(),
                            m["xgb_sigma_5d"].to_numpy(),
                            m["rowid"].to_numpy(),
                            strict=False,
                        )
                    ]
                    sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ?, xgb_sigma_5d = ? WHERE rowid = ?"
                else:
                    rows = [
                        (float(p), float(mu), int(rid))
                        for p, mu, rid in zip(
                            m["xgb_prob_5d"].to_numpy(),
                            m["xgb_mu_5d"].to_numpy(),
                            m["rowid"].to_numpy(),
                            strict=False,
                        )
                    ]
                    sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ? WHERE rowid = ?"
                if not rows:
                    continue
            conn.executemany(sql_up, rows)
            rows_updated += len(rows)
            tickers_updated += 1
        conn.commit()
    finally:
        conn.close()

    return UnifiedXgbBackfillResult(
        region=region,
        tickers_seen=tickers_seen,
        tickers_updated=tickers_updated,
        rows_updated=rows_updated,
        target_kind=str(meta.get("target_kind") or ""),
        probability_threshold=float(probability_threshold),
        mode=str(mode),
    )


def train_unified_xgb_from_state_table(
    *,
    db_path: str | Path,
    tickers: Iterable[str],
    region: Literal["us", "kr"],
    state_table: str = "state_daily_v2",
    artifacts_dir: str | Path | None = None,
    horizon_days: int = 5,
    tag: str | None = None,
) -> UnifiedXgbTrainResult:
    if xgb is None:  # pragma: no cover
        raise RuntimeError(f"xgboost import failed: {_XGB_IMPORT_ERROR}")

    resolved_artifacts = Path(artifacts_dir) if artifacts_dir else (Path(__file__).resolve().parent / "artifacts")
    resolved_artifacts.mkdir(parents=True, exist_ok=True)
    resolved_tag = (tag or ppo_tag_for_profile(None, region)).strip().upper()
    model_filename, meta_filename, oof_filename, q10_fn, q25_fn, q75_fn, q90_fn = xgb_filenames_for_tag(resolved_tag)
    meta_path = resolved_artifacts / meta_filename
    oof_path = resolved_artifacts / oof_filename

    loaded: list[pd.DataFrame] = []
    min_dt: pd.Timestamp | None = None
    max_dt: pd.Timestamp | None = None

    for t in tickers:
        try:
            if infer_ppo_market_region(t) != region:
                continue
        except Exception:
            continue
        try:
            df = load_state_daily_from_sqlite(ticker=t, db_path=db_path, state_table=state_table, min_rows=260)
        except Exception:
            continue
        if df.empty:
            continue
        df = df.copy()
        df["ticker"] = str(t).strip().upper()
        dt = pd.to_datetime(df["date"], errors="coerce")
        if dt.notna().any():
            dmin = pd.Timestamp(dt.min())
            dmax = pd.Timestamp(dt.max())
            min_dt = dmin if min_dt is None else min(min_dt, dmin)
            max_dt = dmax if max_dt is None else max(max_dt, dmax)
        loaded.append(df)

    if not loaded:
        raise ValueError(f"Unified XGB: no tickers produced valid state rows for region={region}")

    # Absolute-return regime: keep benchmark symbol for metadata only.
    bench_sym = "SPY" if region == "us" else "^KS11"

    frames: list[pd.DataFrame] = []
    for df in loaded:
        if df.empty:
            continue

        # IMPORTANT: build daily targets first, then downsample to non-overlapping
        # rebalance rows. Filtering first would turn shift(-5) into ~25 trading days.
        if "is_rebalance_5d" in df.columns:
            rebalance_mask = pd.to_numeric(df["is_rebalance_5d"], errors="coerce").fillna(0).astype(int) == 1
        else:
            rebalance_mask = None

        df["target_5d_voladj"] = _build_target_5d_voladj(df, horizon_days=horizon_days)
        df["target_5d_up"] = (pd.to_numeric(df["target_5d_voladj"], errors="coerce") > float(VOLADJ_UP_THRESHOLD)).astype(float)
        df.loc[pd.to_numeric(df["target_5d_voladj"], errors="coerce").isna(), "target_5d_up"] = np.nan

        if rebalance_mask is not None:
            df = df[rebalance_mask].copy()
        else:
            df = df.iloc[::5].copy()
        if df.empty:
            continue
        frames.append(df)

    if not frames:
        raise ValueError(f"Unified XGB: no rows remain after 5d rebalance filtering for region={region}")

    pooled = pd.concat(frames, ignore_index=True)
    pooled = pooled.dropna(subset=["date", "target_5d_voladj", "target_5d_up"]).copy()
    if pooled.empty:
        raise ValueError(f"Unified XGB: no labeled rows after target build for region={region}")

    pooled["target_5d_voladj"] = pd.to_numeric(pooled["target_5d_voladj"], errors="coerce")
    pooled["target_5d_up"] = pd.to_numeric(pooled["target_5d_up"], errors="coerce").astype(int).clip(0, 1)
    pooled = pooled.dropna(subset=["target_5d_voladj"]).copy()

    cols = _feature_cols(pooled)
    if not cols:
        raise ValueError("Unified XGB: no numeric feature columns available")

    y_vol = pooled["target_5d_voladj"].to_numpy(dtype=float)
    y_up = pooled["target_5d_up"].to_numpy(dtype=int)
    if len(np.unique(y_up)) < 2:
        raise ValueError("Unified XGB: target_5d_up has only one class after filtering")
    X_orig = pooled[cols].apply(pd.to_numeric, errors="coerce").fillna(0.0).astype(float).to_numpy()

    rng_seed = 4242 if region == "us" else 4342

    n_jobs = max(1, (os.cpu_count() or 2) - 1)
    cv_results: list[dict[str, float]] = []
    fold_artifacts: list[str] = []
    fold_artifacts_q10: list[str] = []
    fold_artifacts_q90: list[str] = []
    try:
        from sklearn.metrics import mean_absolute_error
        from sklearn.isotonic import IsotonicRegression
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(f"sklearn is required for unified regression+isotonic: {exc}") from exc

    splits = _purged_kfold_time_splits(
        pooled["date"],
        n_splits=5,
        purge_trading_days=1,
        embargo_trading_days=1,
    )
    if not splits:
        raise ValueError("Unified XGB: failed to create purged CV splits; OOF backfill cannot proceed")

    oof_mu = np.full(len(pooled), np.nan, dtype=float)
    oof_y = np.full(len(pooled), np.nan, dtype=float)
    oof_up = np.full(len(pooled), np.nan, dtype=float)
    fold_prefix = model_filename.replace(".json", "")
    for i, (tr, va) in enumerate(splits, start=1):
        rs = (4242 + i) if region == "us" else (4342 + i)
        m_cv = xgb.XGBRegressor(**_xgb_regression_params(n_jobs=n_jobs, random_state=rs))
        m_cv.fit(X_orig[tr], y_vol[tr])
        mu_va = np.asarray(m_cv.predict(X_orig[va]), dtype=float)
        oof_mu[va] = mu_va
        oof_y[va] = y_vol[va]
        oof_up[va] = y_up[va].astype(float)

        fold_name = f"{fold_prefix}_fold{i}.json"
        m_cv.get_booster().save_model(str(resolved_artifacts / fold_name))
        fold_artifacts.append(fold_name)

        mae = float(mean_absolute_error(y_vol[va], mu_va))
        cv_results.append(
            {
                "fold": float(i),
                "mae": mae,
                "rows_train": float(len(tr)),
                "rows_val": float(len(va)),
            }
        )

    oof_mask = np.isfinite(oof_mu) & np.isfinite(oof_y) & np.isfinite(oof_up)
    # Tag-based quantile filenames (kept for legacy compatibility; may be unused).
    q10_fn = q10_fn
    q90_fn = q90_fn
    full_rs = 5142 if region == "us" else 5242
    m_full = xgb.XGBRegressor(**_xgb_regression_params(n_jobs=n_jobs, random_state=full_rs))
    m_full.fit(X_orig, y_vol)
    m_full.get_booster().save_model(str(resolved_artifacts / model_filename))

    oof_df = pooled.loc[oof_mask, ["ticker", "date"]].copy()
    mu_hat = oof_mu[oof_mask]
    y_hat = oof_y[oof_mask]
    up_true = oof_up[oof_mask].astype(int)
    resid = np.abs(y_hat - mu_hat)
    q = float(np.nanquantile(resid, 0.90)) if np.isfinite(resid).any() else 1.0
    sigma_raw = float(q) / 1.281552
    sigma = float(np.clip(sigma_raw, 0.5, 5.0))
    if not np.isfinite(sigma) or sigma <= 0:
        sigma = 1.0
    z = (float(VOLADJ_UP_THRESHOLD) - mu_hat) / float(max(sigma, 1e-9))
    p_raw = np.asarray([1.0 - _norm_cdf(float(v)) for v in z], dtype=float)
    p_raw = np.clip(p_raw, 0.0, 1.0)

    iso = IsotonicRegression(out_of_bounds="clip")
    iso.fit(p_raw, up_true)
    p_cal = np.asarray(iso.predict(p_raw), dtype=float)
    p_cal = np.clip(p_cal, 0.0, 1.0)

    oof_df["xgb_prob_5d"] = p_cal
    oof_df["xgb_mu_5d"] = mu_hat
    oof_df["xgb_sigma_5d"] = float(sigma)
    oof_df["ticker"] = oof_df["ticker"].astype(str).str.strip().str.upper()
    oof_df["date"] = pd.to_datetime(oof_df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    oof_df = oof_df.dropna(subset=["date", "xgb_prob_5d", "xgb_mu_5d"]).copy()
    if oof_df.empty:
        raise ValueError("Unified XGB: OOF predictions are empty after purged CV")
    if not fold_artifacts:
        raise ValueError("Unified XGB: no fold ensemble artifacts were produced")
    oof_df.to_csv(oof_path, index=False, encoding="utf-8")

    iso_filename = f"isotonic_UNIFIED_{resolved_tag}.pkl"
    iso_path = resolved_artifacts / iso_filename
    try:
        from joblib import dump as joblib_dump  # type: ignore
    except Exception:  # pragma: no cover
        joblib_dump = None  # type: ignore
    if joblib_dump is not None:
        joblib_dump(iso, str(iso_path))
    else:
        import pickle

        iso_path.write_bytes(pickle.dumps(iso))

    pos_rate = float(np.mean(up_true))
    prob_vals = p_cal
    meta_path.write_text(
        json.dumps(
            {
                "schema_version": 3,
                "model_type": "voladj_regression",
                "region": region,
                "model_file": model_filename,
                "ensemble_models": fold_artifacts,
                "ensemble_models_q10": fold_artifacts_q10,
                "ensemble_models_q90": fold_artifacts_q90,
                "quantile_models": {},
                "feature_names": cols,
                "horizon_days": int(horizon_days),
                "target_kind": f"voladj_open_to_open_{int(horizon_days)}d_div_atr20_ratio",
                "benchmark_symbol": bench_sym,
                "beta_window_days": None,
                "beta_target_tickers": 0,
                "fallback_target_tickers": [],
                "fallback_target_ticker_count": 0,
                "probability_threshold": float(VOLADJ_UP_THRESHOLD),
                "sigma_conformal": float(sigma),
                "sigma_cap": 5.0,
                "target_scale": 1.0,
                "target_scale_applied": False,
                "quantile_alpha_10": None,
                "quantile_alpha_90": None,
                "dynamic_sigma_floor": None,
                "sigma_source": "conformal_abs_residual_q90_constant_cap",
                "cv_kind": "purged_kfold_time",
                "cv_purge_trading_days": 1,
                "cv_embargo_trading_days": 1,
                "cv_results": cv_results,
                "rows_labeled": int(len(pooled)),
                "positive_class_rate": pos_rate,
                "y_mean": float(np.nanmean(y_hat)),
                "y_std": float(np.nanstd(y_hat)),
                "oof_prob_mean": float(np.nanmean(prob_vals)),
                "oof_prob_min": float(np.nanmin(prob_vals)),
                "oof_prob_max": float(np.nanmax(prob_vals)),
                "oof_file": oof_filename,
                "isotonic_model": iso_filename,
                "jitter_scope": "none",
                "jitter_std": 0.0,
                "xgb_regression_params": _xgb_regression_params(n_jobs=n_jobs, random_state=rng_seed),
                "brf_params": _xgb_brf_params(n_jobs=n_jobs, random_state=rng_seed),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    return UnifiedXgbTrainResult(
        region=region,
        model_path=str(resolved_artifacts / model_filename),
        meta_path=str(meta_path),
        rows_labeled=int(len(pooled)),
        rows_total=int(sum(len(f) for f in frames)),
        feature_count=len(cols),
        y_mean=float(np.nanmean(y_vol)),
        y_std=float(np.nanstd(y_vol)),
    )

