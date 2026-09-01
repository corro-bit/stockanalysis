"""Cross-sectional mean/std for stock numeric features (1–37 only)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from config import MIN_CROSS_SECTION
from features_stock import STOCK_NUMERIC_FEATURES


def compute_cs_stats(panel: pd.DataFrame) -> pd.DataFrame:
    """Uses rows where all STOCK_NUMERIC_FEATURES are non-null per (date, ticker)."""
    dates = sorted(panel["date"].unique())
    rows = []
    for d in dates:
        g = panel.loc[panel["date"] == d, STOCK_NUMERIC_FEATURES].dropna(how="any")
        if len(g) < MIN_CROSS_SECTION:
            continue
        mu = g.mean(axis=0, numeric_only=True)
        sig = g.std(axis=0, ddof=0, numeric_only=True).replace(0, np.nan).fillna(0.0)
        rec = {"date": d}
        for f in STOCK_NUMERIC_FEATURES:
            rec[f"{f}__mu"] = float(mu[f])
            s = float(sig[f])
            rec[f"{f}__sigma"] = s
        rows.append(rec)
    if not rows:
        raise ValueError("no dates with MIN_CROSS_SECTION valid rows for CS stats")
    return pd.DataFrame(rows).set_index("date").sort_index()


def apply_cs_row(row: pd.Series, cs_row: pd.Series) -> pd.Series:
    out = row.copy()
    for f in STOCK_NUMERIC_FEATURES:
        mu = float(cs_row[f"{f}__mu"])
        sd = float(cs_row[f"{f}__sigma"])
        if sd == 0 or np.isnan(sd):
            out[f] = 0.0
        else:
            v = float(row[f])
            out[f] = 0.0 if np.isnan(v) else (v - mu) / sd
            if np.isnan(out[f]) or np.isinf(out[f]):
                out[f] = 0.0
    return out


def lookup_cs_stats_date(as_of: pd.Timestamp, cs_stats: pd.DataFrame) -> pd.Timestamp | None:
    if as_of in cs_stats.index:
        return as_of
    prior = cs_stats.index[cs_stats.index <= as_of]
    if len(prior) == 0:
        return None
    return prior.max()


def apply_cs(panel: pd.DataFrame, cs_stats: pd.DataFrame) -> pd.DataFrame:
    df = panel.merge(cs_stats, left_on="date", right_index=True, how="left")
    for f in STOCK_NUMERIC_FEATURES:
        mu = df[f"{f}__mu"].astype(float)
        sig = df[f"{f}__sigma"].astype(float)
        sig_safe = sig.replace(0, np.nan)
        x = df[f].astype(float)
        df[f] = ((x - mu) / sig_safe).replace([np.inf, -np.inf], np.nan).fillna(0.0)
        df.drop(columns=[f"{f}__mu", f"{f}__sigma"], inplace=True)
    return df
