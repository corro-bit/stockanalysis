"""Single-ticker inference using saved artifacts."""

from __future__ import annotations

import json
from math import exp
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

import paths  # noqa: F401

from config import FEAR_EXTREME, GREED_EXTREME, LOOKBACK_DAYS, REGIME_Z_TH

from calibration import load_iso

from conformal import adjusted_intervals, load_conformal_state, restore_y_scale

from cross_sectional import apply_cs_row, lookup_cs_stats_date

from data_provider import load_macro_raw, load_ohlcv_ticker, normalize_ticker_file_key

from dataset import load_winsor_bounds, training_numeric_cols, winsor_row

from features import FEATURE_COLUMNS_ORDER, universe_cat_mappings
from features_macro import MACRO_FEATURE_NAMES, build_macro_features, merge_macro_asof
from features_stock import STOCK_NUMERIC_FEATURES, compute_stock_features

from models import CATEGORICAL_FEATURES

from schemas import Diagnostics, MacroRegimeDiag, PredInterval, PredictResponse  # noqa: TC001

OOD_MACRO_FOR_SCORE = [
    "vix_log_z252",
    "dxy_log_z252",
    "yc_slope_z252",
    "fear_centered_z252",
]

_CACHE: dict[str, dict[str, object]] = {}


def _artifact(rel: Path | str, market: str) -> Path:
    return paths.artifacts_dir(market) / rel


def load_models_and_stats(market: str | None = None) -> None:
    """Load CSV/Parquet/boosters once per market (safe to repeat)."""
    m = paths.market_id(market)
    c = _CACHE.setdefault(m, {})
    if c.get("_ready"):
        return
    ad = paths.artifacts_dir(m)
    ad.mkdir(parents=True, exist_ok=True)
    cs_path = _artifact("cs_stats.parquet", m)
    if not cs_path.is_file():
        raise FileNotFoundError(f"missing artifacts — train first (market={m}): {cs_path}")
    c["cs_stats"] = pd.read_parquet(cs_path)
    c["bounds"] = load_winsor_bounds(_artifact("winsor_bounds.json", m))
    c["qhat"], rounds = load_conformal_state(_artifact("conformal_qhat.json", m))
    rounds = rounds or {}
    _fb = 4000
    c["rounds"] = {
        "mean": max(1, int(rounds.get("mean", _fb))),
        "q10": max(1, int(rounds.get("q10", _fb))),
        "q90": max(1, int(rounds.get("q90", _fb))),
        "bin": max(1, int(rounds.get("bin", _fb))),
    }
    c["iso"] = load_iso(_artifact("isotonic.pkl", m))
    meta_path = _artifact("report.json", m)
    c["W_ref"] = 1.0
    if meta_path.is_file():
        rep = json.loads(meta_path.read_text())
        wr = float(rep.get("calibration_W_ref_y", 0.0))
        c["W_ref"] = wr if wr > 0 else c["W_ref"]
    c["b_mean"] = lgb.Booster(model_file=str(_artifact("lgbm_mean.txt", m)))
    c["b_q10"] = lgb.Booster(model_file=str(_artifact("lgbm_q10.txt", m)))
    c["b_q90"] = lgb.Booster(model_file=str(_artifact("lgbm_q90.txt", m)))
    c["b_bin"] = lgb.Booster(model_file=str(_artifact("lgbm_bin.txt", m)))
    uni = load_universe(m)
    c["universe_set"] = set(uni["ticker"].str.strip().str.upper())
    c["univ_df"] = uni
    c["_ready"] = True


def _confidence(y_low: float, y_high: float, W_ref: float, feats_for_ood: dict[str, float]) -> tuple[float, float]:
    """Returns (confidence, ood_score)."""
    selected = STOCK_NUMERIC_FEATURES + OOD_MACRO_FOR_SCORE
    violations = 0
    for j in selected:
        v = feats_for_ood.get(j, 0.0)
        if abs(v) > 5:
            violations += 1
    ood_score = violations / max(len(selected), 1)
    W = y_high - y_low
    if W_ref <= 0:
        conf_interval = 0.0
    else:
        conf_interval = exp(-W / W_ref)
    conf = float(np.clip(conf_interval * (1.0 - ood_score), 0.0, 1.0))
    return conf, ood_score


def predict_ticker(
    ticker: str,
    as_of_date: str | None = None,
    market: str | None = None,
) -> PredictResponse:
    m = paths.market_id(market)
    load_models_and_stats(m)
    c = _CACHE[m]

    tku = normalize_ticker_file_key(ticker, m)
    if tku not in c["universe_set"]:
        raise ValueError("ticker not in universe")

    uni = c["univ_df"]  # type: ignore[assignment]
    sec = str(uni.loc[uni["ticker"].str.strip().str.upper() == tku, "sector"].iloc[0])
    tid_map, sid_map, _, _ = universe_cat_mappings(uni)

    ohlc = load_ohlcv_ticker(tku, m)
    if as_of_date:
        as_of = pd.Timestamp(as_of_date)
    else:
        as_of = pd.Timestamp(ohlc["date"].max())
    ohlc = ohlc.loc[ohlc["date"] <= as_of].reset_index(drop=True)
    if ohlc.empty:
        raise ValueError("no OHLCV on or before as_of_date")
    as_of_eff = pd.Timestamp(ohlc["date"].max())

    if len(ohlc) < LOOKBACK_DAYS + 5:
        raise ValueError("insufficient OHLCV history for feature windows")

    sub_oh = ohlc[["open_adj", "high_adj", "low_adj", "close_adj", "volume"]].copy()
    feats = compute_stock_features(sub_oh)
    feats["date"] = ohlc["date"].values
    sigma60 = (
        feats["r1"]
        .pow(2)
        .rolling(LOOKBACK_DAYS, min_periods=LOOKBACK_DAYS)
        .sum()
        .pow(0.5)
    )
    feats["sigma60"] = sigma60

    macro_raw = load_macro_raw(m)
    macro_f = build_macro_features(macro_raw)
    blk = merge_macro_asof(feats.sort_values("date"), macro_f.sort_values("date")).reset_index(drop=True)

    row = blk.loc[blk["date"] == as_of_eff]
    if row.empty:
        row = blk.iloc[[-1]]
        as_of_eff = pd.Timestamp(row["date"].iloc[0])
    else:
        row = row.iloc[[0]]

    r0 = row.iloc[0]
    miss = [col for col in STOCK_NUMERIC_FEATURES + MACRO_FEATURE_NAMES if pd.isna(r0.get(col, np.nan))]
    missing_msg = f"missing features: {','.join(miss[:12])}" + ("…" if len(miss) > 12 else "") if miss else None
    if miss:
        raise ValueError(missing_msg or "missing features")

    sig60 = float(r0["sigma60"])
    if sig60 == 0 or np.isnan(sig60):
        raise ValueError("sigma60 unavailable at as_of_date")

    raw = pd.Series({**{c: float(r0[c]) for c in STOCK_NUMERIC_FEATURES}, **{c: float(r0[c]) for c in MACRO_FEATURE_NAMES}})
    raw["ticker_id"] = int(tid_map[tku])
    raw["sector_id"] = int(sid_map[sec])

    cs_stats: pd.DataFrame = c["cs_stats"]  # type: ignore[assignment]
    cs_d = lookup_cs_stats_date(as_of_eff, cs_stats)
    if cs_d is None:
        raise ValueError("no cross-sectional stats on or before as_of_date")
    cs_row = cs_stats.loc[cs_d]
    cs_applied = apply_cs_row(raw, cs_row)
    bounds = c["bounds"]  # type: ignore[assignment]
    win = winsor_row(cs_applied, bounds, training_numeric_cols())

    X = win[FEATURE_COLUMNS_ORDER].to_frame().T.copy()
    for name in FEATURE_COLUMNS_ORDER:
        if name in CATEGORICAL_FEATURES:
            X[name] = X[name].astype("int32")
        else:
            X[name] = X[name].astype("float64")

    Rm = c["rounds"]["mean"]  # type: ignore[index]
    R10 = c["rounds"]["q10"]  # type: ignore[index]
    R90 = c["rounds"]["q90"]  # type: ignore[index]
    Rb = c["rounds"]["bin"]  # type: ignore[index]

    zm = c["b_mean"].predict(X, num_iteration=Rm)  # type: ignore[union-attr]
    q10 = c["b_q10"].predict(X, num_iteration=R10)  # type: ignore[union-attr]
    q90 = c["b_q90"].predict(X, num_iteration=R90)  # type: ignore[union-attr]
    qhat_val = float(c["qhat"])  # type: ignore[arg-type]
    lz, uz = adjusted_intervals(np.array([q10[0]]), np.array([q90[0]]), qhat_val)
    y_mean, y_lo, y_hi = restore_y_scale(lz, uz, np.array([zm[0]]), np.array([sig60]))

    raw_bin = c["b_bin"].predict(X, num_iteration=Rb)  # type: ignore[union-attr]
    iso = c["iso"]  # type: ignore[assignment]
    p_up = float(np.clip(iso.predict(raw_bin.astype(float)), 0.0, 1.0)[0])

    ood_feats = {k: float(win[k]) for k in STOCK_NUMERIC_FEATURES + OOD_MACRO_FOR_SCORE}
    W_ref = float(c["W_ref"])  # type: ignore[arg-type]
    conf, ood = _confidence(float(y_lo[0]), float(y_hi[0]), W_ref, ood_feats)

    fg = float(r0.get("diag_fear_greed", np.nan))
    yc = float(r0.get("diag_yc_slope", np.nan))
    vz = float(r0["vix_log_z252"])
    dz = float(r0["dxy_log_z252"])

    diag = Diagnostics(
        ood_score=float(ood),
        used_cs_stats_date=str(cs_d.date()),
        missing_data_warning=missing_msg,
        macro_regime=MacroRegimeDiag(
            vix_high=bool(vz > REGIME_Z_TH),
            dxy_strong=bool(dz > REGIME_Z_TH),
            curve_inverted=bool(yc < 0),
            extreme_fear=bool(fg <= FEAR_EXTREME) if np.isfinite(fg) else False,
            extreme_greed=bool(fg >= GREED_EXTREME) if np.isfinite(fg) else False,
        ),
    )

    return PredictResponse(
        ticker=tku,
        as_of_date=str(as_of_eff.date()),
        horizon_days=5,
        pred_return_5d=float(y_mean[0]),
        pred_interval_80=PredInterval(lower=float(y_lo[0]), upper=float(y_hi[0])),
        p_up=p_up,
        confidence=conf,
        diagnostics=diag,
    )
