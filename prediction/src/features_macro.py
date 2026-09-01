"""Macro / regime features 40–60 on macro calendar; merge as-of later."""

from __future__ import annotations

import numpy as np
import pandas as pd

import paths  # noqa: F401

from config import MACRO_RET_1, MACRO_RET_20, MACRO_RET_5, MACRO_Z_WINDOW

MACRO_FEATURE_NAMES = [
    "vix_log",
    "vix_ret_1",
    "vix_ret_5",
    "vix_ret_20",
    "dxy_log",
    "dxy_ret_1",
    "dxy_ret_5",
    "dxy_ret_20",
    "us10y_level",
    "us2y_level",
    "effr_level",
    "yc_slope",
    "us10y_chg_5",
    "us2y_chg_5",
    "effr_chg_20",
    "fear_centered",
    "fear_chg_5",
    "vix_log_z252",
    "dxy_log_z252",
    "yc_slope_z252",
    "fear_centered_z252",
]


def _ts_z252(s: pd.Series, window: int = MACRO_Z_WINDOW) -> pd.Series:
    m = s.rolling(window, min_periods=window).mean()
    sd = s.rolling(window, min_periods=window).std(ddof=1)
    out = (s - m) / sd.replace(0, np.nan)
    return out.replace([np.inf, -np.inf], np.nan).fillna(0.0)


def build_macro_features(macro: pd.DataFrame) -> pd.DataFrame:
    """Expect sorted macro by date; returns same index with 40–60 columns."""
    df = macro.sort_values("date").copy()
    vix = df["vix_close"].astype(float)
    dxy = df["dxy_close"].astype(float)
    us10y = df["us10y_yield"].astype(float) / 100.0
    us2y = df["us2y_yield"].astype(float) / 100.0
    effr_d = df["effr"].astype(float) / 100.0
    fear = df["fear_greed"].astype(float)

    vix_log = np.log(vix.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
    dxy_log = np.log(dxy.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)

    def logret(series: pd.Series, lag: int) -> pd.Series:
        prev = series.shift(lag)
        return np.log(series / prev.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)

    vix_ret_1 = logret(vix, MACRO_RET_1)
    vix_ret_5 = logret(vix, MACRO_RET_5)
    vix_ret_20 = logret(vix, MACRO_RET_20)
    dxy_ret_1 = logret(dxy, MACRO_RET_1)
    dxy_ret_5 = logret(dxy, MACRO_RET_5)
    dxy_ret_20 = logret(dxy, MACRO_RET_20)

    us10y_level = us10y
    us2y_level = us2y
    effr_level = effr_d
    yc_slope = us10y - us2y
    us10y_chg_5 = us10y - us10y.shift(MACRO_RET_5)
    us2y_chg_5 = us2y - us2y.shift(MACRO_RET_5)
    effr_chg_20 = effr_d - effr_d.shift(MACRO_RET_20)
    fear_centered = (fear - 50.0) / 50.0
    fear_chg_5 = fear - fear.shift(MACRO_RET_5)

    vix_log_z252 = _ts_z252(vix_log)
    dxy_log_z252 = _ts_z252(dxy_log)
    yc_slope_z252 = _ts_z252(yc_slope)
    fear_centered_z252 = _ts_z252(fear_centered)

    diag_vix_close = vix.astype(float)
    diag_dxy_close = dxy.astype(float)
    diag_fear_greed = fear.astype(float)

    out = pd.DataFrame(
        {
            "vix_log": vix_log,
            "vix_ret_1": vix_ret_1,
            "vix_ret_5": vix_ret_5,
            "vix_ret_20": vix_ret_20,
            "dxy_log": dxy_log,
            "dxy_ret_1": dxy_ret_1,
            "dxy_ret_5": dxy_ret_5,
            "dxy_ret_20": dxy_ret_20,
            "us10y_level": us10y_level,
            "us2y_level": us2y_level,
            "effr_level": effr_level,
            "yc_slope": yc_slope,
            "us10y_chg_5": us10y_chg_5,
            "us2y_chg_5": us2y_chg_5,
            "effr_chg_20": effr_chg_20,
            "fear_centered": fear_centered,
            "fear_chg_5": fear_chg_5,
            "vix_log_z252": vix_log_z252,
            "dxy_log_z252": dxy_log_z252,
            "yc_slope_z252": yc_slope_z252,
            "fear_centered_z252": fear_centered_z252,
            "diag_vix_close": diag_vix_close,
            "diag_dxy_close": diag_dxy_close,
            "diag_fear_greed": diag_fear_greed,
            "diag_yc_slope": yc_slope.astype(float),
            "diag_vix_log_z252": vix_log_z252.astype(float),
            "diag_dxy_log_z252": dxy_log_z252.astype(float),
        },
        index=df.index,
    )
    out["date"] = df["date"].values
    return out


def merge_macro_asof(stock_dates: pd.DataFrame, macro_feat: pd.DataFrame) -> pd.DataFrame:
    """Left: rows with column 'date'; right: macro_feat with 'date'."""
    left = stock_dates.sort_values("date").copy()
    right = macro_feat.sort_values("date").copy()
    merged = pd.merge_asof(left, right, on="date", direction="backward")
    return merged
