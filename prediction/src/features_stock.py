"""Stock numeric features 1–37 per spec (+ adj prices + r1 for macro join)."""

from __future__ import annotations

import numpy as np
import pandas as pd

import paths  # noqa: F401

from config import (
    ATR_PERIOD,
    BB_K,
    BB_PERIOD,
    EMA_FAST,
    EMA_SLOW,
    ILLIQ_WINDOW,
    MACD_SIGNAL,
    RSI_PERIOD,
    STOCH_D_PERIOD,
    STOCH_PERIOD,
    VOL_Z_WINDOW,
)

STOCK_NUMERIC_FEATURES = [
    "ret_1",
    "ret_5",
    "ret_10",
    "ret_20",
    "ret_60",
    "rv_10",
    "rv_20",
    "rv_60",
    "rv_ratio_10_60",
    "rv_ratio_20_60",
    "sma_5",
    "sma_20",
    "sma_60",
    "close_sma5",
    "close_sma20",
    "close_sma60",
    "ema12",
    "ema26",
    "macd",
    "macd_signal",
    "macd_hist",
    "linreg_slope_60",
    "linreg_slope_60_norm",
    "bb_mid",
    "bb_std",
    "bb_upper",
    "bb_lower",
    "bb_width",
    "z_close_20",
    "atr14_norm",
    "rsi_14",
    "stoch_k_14",
    "stoch_d_3",
    "log_volume",
    "log_dollar_volume",
    "vol_z_20",
    "amihud_illiquidity_20",
]


def _zero_div(num: pd.Series | float, den: pd.Series | float) -> pd.Series:
    """Elementwise num/den; den==0 → 0."""
    if isinstance(num, (int, float)) and isinstance(den, (int, float)):
        return pd.Series([0.0 if den == 0 else float(num / den)])
    num = pd.Series(num) if isinstance(num, (int, float)) else num
    den = pd.Series(den) if isinstance(den, (int, float)) else den.astype(float).replace(0, np.nan)
    out = num.astype(float) / den
    return out.replace([np.inf, -np.inf], np.nan).fillna(0.0)


def _linreg_slope_60(close_adj: pd.Series) -> pd.Series:
    x = np.arange(60, dtype=float)
    xmean = x.mean()
    xdm = x - xmean
    den = float(np.dot(xdm, xdm))
    if den == 0:
        return pd.Series(0.0, index=close_adj.index)
    slopes = []
    vals = close_adj.astype(float).values
    n = len(vals)
    out = np.full(n, np.nan)
    for i in range(59, n):
        y = vals[i - 59 : i + 1]
        ymean = y.mean()
        ydm = y - ymean
        out[i] = float(np.dot(xdm, ydm)) / den
    return pd.Series(out, index=close_adj.index)


def _wilder_rsi(close_adj: pd.Series, period: int = RSI_PERIOD) -> pd.Series:
    delta = close_adj.diff()
    gain = delta.clip(lower=0.0)
    loss = (-delta.clip(upper=0.0))
    n = len(close_adj)
    rsi = np.full(n, np.nan)
    avg_g = np.nan
    avg_l = np.nan
    for i in range(period, n):
        if i == period:
            avg_g = float(gain.iloc[i - period + 1 : i + 1].mean())
            avg_l = float(loss.iloc[i - period + 1 : i + 1].mean())
        else:
            avg_g = (avg_g * (period - 1) + float(gain.iloc[i])) / period
            avg_l = (avg_l * (period - 1) + float(loss.iloc[i])) / period
        if avg_l == 0 and avg_g == 0:
            rsi[i] = 0.0
        elif avg_l == 0:
            rsi[i] = 100.0
        else:
            rs = avg_g / avg_l
            rsi[i] = 100.0 - 100.0 / (1.0 + rs)
    return pd.Series(rsi, index=close_adj.index)


def compute_stock_features(ohlcv_adj: pd.DataFrame) -> pd.DataFrame:
    """
    Input: daily OHLCV with open_adj, high_adj, low_adj, close_adj, volume (>=0).
    Output: same index, feature columns + r1 (for labels).
    """
    c = ohlcv_adj["close_adj"].astype(float)
    h = ohlcv_adj["high_adj"].astype(float)
    lo = ohlcv_adj["low_adj"].astype(float)
    vol = ohlcv_adj["volume"].astype(float).clip(lower=0.0)

    r1 = np.log(c / c.shift(1).replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)

    def sum_logret(w: int) -> pd.Series:
        return r1.rolling(w, min_periods=w).sum()

    ret_1 = r1
    ret_5 = sum_logret(5)
    ret_10 = sum_logret(10)
    ret_20 = sum_logret(20)
    ret_60 = sum_logret(60)

    def rv(w: int) -> pd.Series:
        return (r1.pow(2).rolling(w, min_periods=w).sum()).pow(0.5)

    rv_10 = rv(10)
    rv_20 = rv(20)
    rv_60 = rv(60)
    rv_ratio_10_60 = _zero_div(rv_10, rv_60)
    rv_ratio_20_60 = _zero_div(rv_20, rv_60)

    sma_5 = c.rolling(5, min_periods=5).mean()
    sma_20 = c.rolling(20, min_periods=20).mean()
    sma_60 = c.rolling(60, min_periods=60).mean()
    close_sma5 = _zero_div(c, sma_5) - 1.0
    close_sma20 = _zero_div(c, sma_20) - 1.0
    close_sma60 = _zero_div(c, sma_60) - 1.0

    ema12 = c.ewm(span=EMA_FAST, adjust=False).mean()
    ema26 = c.ewm(span=EMA_SLOW, adjust=False).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=MACD_SIGNAL, adjust=False).mean()
    macd_hist = macd - macd_signal

    linreg_slope_60 = _linreg_slope_60(c)
    linreg_slope_60_norm = _zero_div(linreg_slope_60, c)

    bb_mid = sma_20
    bb_std = c.rolling(BB_PERIOD, min_periods=BB_PERIOD).std(ddof=1)
    bb_upper = bb_mid + BB_K * bb_std
    bb_lower = bb_mid - BB_K * bb_std
    bb_width = _zero_div(bb_upper - bb_lower, bb_mid)
    z_close_20 = _zero_div(c - bb_mid, bb_std)

    tr1 = h - lo
    tr2 = (h - c.shift(1)).abs()
    tr3 = (lo - c.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr_14 = tr.rolling(ATR_PERIOD, min_periods=ATR_PERIOD).mean()
    atr14_norm = _zero_div(atr_14, c)

    rsi_14 = _wilder_rsi(c, RSI_PERIOD)

    ll = lo.rolling(STOCH_PERIOD, min_periods=STOCH_PERIOD).min()
    hh = h.rolling(STOCH_PERIOD, min_periods=STOCH_PERIOD).max()
    rng = hh - ll
    stoch_k_14 = _zero_div(100.0 * (c - ll), rng)
    stoch_d_3 = stoch_k_14.rolling(STOCH_D_PERIOD, min_periods=STOCH_D_PERIOD).mean()

    log_volume = np.log1p(vol)
    log_dollar_volume = np.log1p(c * vol)
    lv_mean = log_volume.rolling(VOL_Z_WINDOW, min_periods=VOL_Z_WINDOW).mean()
    lv_std = log_volume.rolling(VOL_Z_WINDOW, min_periods=VOL_Z_WINDOW).std(ddof=1)
    vol_z_20 = _zero_div(log_volume - lv_mean, lv_std.replace(0, np.nan))

    abs_r1 = r1.abs()
    denom = c * vol + 1e-12
    illiq_u = _zero_div(abs_r1, denom)
    amihud_illiquidity_20 = illiq_u.rolling(ILLIQ_WINDOW, min_periods=ILLIQ_WINDOW).mean()

    feat = pd.DataFrame(
        {
            "ret_1": ret_1,
            "ret_5": ret_5,
            "ret_10": ret_10,
            "ret_20": ret_20,
            "ret_60": ret_60,
            "rv_10": rv_10,
            "rv_20": rv_20,
            "rv_60": rv_60,
            "rv_ratio_10_60": rv_ratio_10_60,
            "rv_ratio_20_60": rv_ratio_20_60,
            "sma_5": sma_5,
            "sma_20": sma_20,
            "sma_60": sma_60,
            "close_sma5": close_sma5,
            "close_sma20": close_sma20,
            "close_sma60": close_sma60,
            "ema12": ema12,
            "ema26": ema26,
            "macd": macd,
            "macd_signal": macd_signal,
            "macd_hist": macd_hist,
            "linreg_slope_60": linreg_slope_60,
            "linreg_slope_60_norm": linreg_slope_60_norm,
            "bb_mid": bb_mid,
            "bb_std": bb_std,
            "bb_upper": bb_upper,
            "bb_lower": bb_lower,
            "bb_width": bb_width,
            "z_close_20": z_close_20,
            "atr14_norm": atr14_norm,
            "rsi_14": rsi_14,
            "stoch_k_14": stoch_k_14,
            "stoch_d_3": stoch_d_3,
            "log_volume": log_volume,
            "log_dollar_volume": log_dollar_volume,
            "vol_z_20": vol_z_20,
            "amihud_illiquidity_20": amihud_illiquidity_20,
            "r1": r1,
        },
        index=ohlcv_adj.index,
    )
    return feat
