"""Date splits, sample masks, winsorization helpers."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import paths  # noqa: F401

from config import CALIBRATION_DAYS, MIN_CROSS_SECTION, MIN_TRAIN_DAYS, TEST_DAYS

from features_macro import MACRO_FEATURE_NAMES
from features_stock import STOCK_NUMERIC_FEATURES


def training_numeric_cols() -> list[str]:
    return STOCK_NUMERIC_FEATURES + MACRO_FEATURE_NAMES


def valid_sample_mask(panel: pd.DataFrame, eligible_dates: set | None = None) -> pd.Series:
    """Rows usable if all features + label + sigma60 complete and date in cs-eligible."""
    nc = training_numeric_cols()
    feat_ok = panel[nc].notna().all(axis=1)
    lbl_ok = panel[["y", "sigma60", "z", "up"]].notna().all(axis=1)
    sig_ok = panel["sigma60"] != 0
    if eligible_dates is not None:
        dd = panel["date"].isin(eligible_dates)
        return feat_ok & lbl_ok & sig_ok & dd
    return feat_ok & lbl_ok & sig_ok


def macro_warmup_eligible_dates(panel: pd.DataFrame) -> set:
    """Dates where merged macro rolling z252 exists (macro itself must have warmed up)."""
    ok = panel[MACRO_FEATURE_NAMES].notna().all(axis=1)
    return set(panel.loc[ok, "date"].unique())


def cs_eligible_dates(panel: pd.DataFrame) -> set:
    dates = sorted(panel["date"].unique())
    eligible = []
    for d in dates:
        sub = panel.loc[
            panel["date"] == d,
            STOCK_NUMERIC_FEATURES + ["ticker"],
        ].dropna(subset=STOCK_NUMERIC_FEATURES)
        if len(sub) >= MIN_CROSS_SECTION:
            eligible.append(d)
    return set(eligible)


def split_all_dates(unique_sorted_dates: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if len(unique_sorted_dates) < MIN_TRAIN_DAYS + CALIBRATION_DAYS + TEST_DAYS:
        raise ValueError(
            f"insufficient calendar — need >= {MIN_TRAIN_DAYS + CALIBRATION_DAYS + TEST_DAYS} dates, "
            f"have {len(unique_sorted_dates)}"
        )
    test_dates = unique_sorted_dates[-TEST_DAYS:]
    cal_dates = unique_sorted_dates[-TEST_DAYS - CALIBRATION_DAYS : -TEST_DAYS]
    train_dates_full = unique_sorted_dates[: -TEST_DAYS - CALIBRATION_DAYS]
    if len(train_dates_full) < MIN_TRAIN_DAYS:
        raise ValueError(
            f"train_dates_full length {len(train_dates_full)} < MIN_TRAIN_DAYS {MIN_TRAIN_DAYS} — need more history"
        )
    return train_dates_full, cal_dates, test_dates


def winsor_fit(panel_train: pd.DataFrame, cols: list[str]) -> dict[str, tuple[float, float]]:
    bounds: dict[str, tuple[float, float]] = {}
    for c in cols:
        s = pd.to_numeric(panel_train[c], errors="coerce").dropna()
        if s.empty:
            bounds[c] = (0.0, 0.0)
            continue
        lo = float(np.percentile(s, 0.5, method="linear"))
        hi = float(np.percentile(s, 99.5, method="linear"))
        bounds[c] = (lo, hi)
    return bounds


def winsor_apply(panel: pd.DataFrame, bounds: dict[str, tuple[float, float]], cols: list[str]) -> pd.DataFrame:
    out = panel.copy()
    for c in cols:
        lo, hi = bounds[c]
        out[c] = out[c].astype(float).clip(lower=lo, upper=hi)
    return out


def save_winsor_bounds(path: Path, bounds: dict[str, tuple[float, float]]) -> None:
    ser = {k: {"lo": v[0], "hi": v[1]} for k, v in bounds.items()}
    path.write_text(json.dumps(ser, indent=2))


def load_winsor_bounds(path: Path) -> dict[str, tuple[float, float]]:
    d = json.loads(path.read_text())
    return {k: (v["lo"], v["hi"]) for k, v in d.items()}


def winsor_row(row: pd.Series, bounds: dict[str, tuple[float, float]], cols: list[str]) -> pd.Series:
    out = row.copy()
    for c in cols:
        lo, hi = bounds[c]
        out[c] = float(np.clip(float(out[c]), lo, hi))
    return out


