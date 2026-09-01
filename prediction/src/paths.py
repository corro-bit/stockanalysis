"""Repo root / prediction-root path resolution (US vs KR via PREDICTION_MARKET or explicit `market=`)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

_PRED_SRC = Path(__file__).resolve().parent
_PREDICTION_ROOT = _PRED_SRC.parent
if str(_PREDICTION_ROOT) not in sys.path:
    sys.path.insert(0, str(_PREDICTION_ROOT))
REPO_ROOT = _PREDICTION_ROOT.parent

_ENV_MARKET = "PREDICTION_MARKET"


def market_id(explicit: str | None = None) -> str:
    m = (explicit or os.environ.get(_ENV_MARKET, "us")).strip().lower()
    if m not in ("us", "kr"):
        raise ValueError(f"market must be 'us' or 'kr', got {m!r}")
    return m


def data_dir(market: str | None = None) -> Path:
    m = market_id(market)
    nested = REPO_ROOT / "data" / "markets" / m
    if m == "us":
        legacy = REPO_ROOT / "data"
        if nested.exists() and (nested / "universe.csv").is_file():
            return nested
        if (legacy / "universe.csv").is_file():
            return legacy
    return nested


def universe_csv(market: str | None = None) -> Path:
    return data_dir(market) / "universe.csv"


def ohlcv_dir(market: str | None = None) -> Path:
    return data_dir(market) / "ohlcv"


def macro_csv(market: str | None = None) -> Path:
    m = market_id(market)
    base = data_dir(market) / "macro"
    if m == "us":
        p = base / "macro_daily.csv"
        if p.is_file():
            return p
        leg = REPO_ROOT / "data" / "macro" / "macro_daily.csv"
        if leg.is_file():
            return leg
        return p
    return base / "macro_daily_kr.csv"


def artifacts_dir(market: str | None = None) -> Path:
    m = market_id(market)
    nested = _PREDICTION_ROOT / "artifacts" / m
    if m == "us":
        if (nested / "lgbm_mean.txt").is_file():
            return nested
        legacy = _PREDICTION_ROOT / "artifacts"
        if (legacy / "lgbm_mean.txt").is_file():
            return legacy
    return nested
