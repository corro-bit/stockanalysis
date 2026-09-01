"""Load universe, OHLCV, macro CSVs — no downloads."""

from __future__ import annotations

import re

import pandas as pd

import paths  # noqa: F401 — inserts prediction root on sys.path for `config`

from config import n_universe
from paths import macro_csv, ohlcv_dir, universe_csv

OHLCV_COLS = ["date", "open", "high", "low", "close", "adj_close", "volume"]

MACRO_INTERNAL_COLS = [
    "date",
    "vix_close",
    "dxy_close",
    "us10y_yield",
    "us2y_yield",
    "effr",
    "fear_greed",
]

# KR daily macro file uses Korean-labelled headers → same internal slots as US (features_macro unchanged).
COLUMN_MAP_KR: dict[str, str] = {
    "일자": "date",
    "거래일": "date",
    "국내변동성지수": "vix_close",
    "달러원종가": "dxy_close",
    "국고10년수익률_퍼센트": "us10y_yield",
    "국고3년수익률_퍼센트": "us2y_yield",
    "한국은행기준금리_퍼센트": "effr",
    "투자심리지수_0_100": "fear_greed",
}


def _market(m: str | None) -> str:
    return paths.market_id(m)


def normalize_ticker_file_key(ticker: str, market: str | None = None) -> str:
    """Universe ticker key and OHLCV basename (uppercase US; 6-digit KR)."""
    t = str(ticker).strip().upper()
    m = _market(market)
    if m == "kr":
        t = re.sub(r"\.(KS|KQ)$", "", t)
        if not re.fullmatch(r"[0-9]{1,6}", t):
            raise ValueError(f"KR ticker must be 1–6 digits (optional .KS/.KQ suffix), got {ticker!r}")
        return t.zfill(6)
    return t


def load_universe(market: str | None = None) -> pd.DataFrame:
    m = _market(market)
    uni_path = universe_csv(m)
    n_exp = n_universe(m)
    df = pd.read_csv(uni_path, dtype={"ticker": str, "sector": str})
    df["ticker"] = df["ticker"].apply(lambda x: normalize_ticker_file_key(str(x), m))
    if len(df) != n_exp:
        raise ValueError(f"universe.csv must have exactly {n_exp} rows (market={m}), got {len(df)}")
    if df["ticker"].duplicated().any():
        raise ValueError("universe.csv ticker must be unique")
    return df.reset_index(drop=True)


def apply_adjusted_prices(raw: pd.DataFrame) -> pd.DataFrame:
    """adj_factor = adj_close / close; scale OHLC."""
    df = raw.copy()
    cf = df["adj_close"].astype(float) / df["close"].astype(float).replace(0, float("nan"))
    df["open_adj"] = df["open"].astype(float) * cf
    df["high_adj"] = df["high"].astype(float) * cf
    df["low_adj"] = df["low"].astype(float) * cf
    df["close_adj"] = df["adj_close"].astype(float)
    return df


def load_ohlcv_ticker(ticker: str, market: str | None = None) -> pd.DataFrame:
    m = _market(market)
    file_key = normalize_ticker_file_key(ticker, m)
    path = ohlcv_dir(m) / f"{file_key}.csv"
    if not path.is_file():
        raise FileNotFoundError(f"missing OHLCV: {path}")
    df = pd.read_csv(path, dtype={"date": str})
    for c in OHLCV_COLS:
        if c not in df.columns:
            raise ValueError(f"{file_key}.csv missing column {c}")
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    df = df.dropna(subset=["open", "high", "low", "close", "adj_close", "volume"])
    df["volume"] = df["volume"].astype(float).clip(lower=0)
    return apply_adjusted_prices(df)


def _rename_kr_macro_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Map Korean-labelled macro headers to internal role columns."""
    rename_map: dict[str, str] = {}
    for kr_col, internal in COLUMN_MAP_KR.items():
        if kr_col not in df.columns:
            continue
        if internal in rename_map.values():
            raise ValueError(
                f"KR macro has multiple columns mapping to {internal!r}: "
                "use exactly one Korean header per internal role."
            )
        rename_map[kr_col] = internal

    out = df.rename(columns=rename_map)
    for need in MACRO_INTERNAL_COLS:
        if need not in out.columns:
            raise ValueError(f"KR macro_daily_kr.csv missing column for internal role '{need}'. See COLUMN_MAP_KR / README.")
    return out


def load_macro_raw(market: str | None = None) -> pd.DataFrame:
    m = _market(market)
    csv_path = macro_csv(m)
    if not csv_path.is_file():
        raise FileNotFoundError(f"missing macro file: {csv_path}")

    df = pd.read_csv(csv_path)

    if m == "kr" and not all(c in df.columns for c in MACRO_INTERNAL_COLS):
        df = _rename_kr_macro_columns(df)

    if MACRO_INTERNAL_COLS[0] not in df.columns:
        raise ValueError("macro CSV must include 'date' (or KR-mapped 일자/거래일)")
    df["date"] = pd.to_datetime(df["date"])
    for c in MACRO_INTERNAL_COLS[1:]:
        if c not in df.columns:
            raise ValueError(f"macro file missing column {c}")
        _ = df[c]
    df = df.sort_values("date").reset_index(drop=True)
    return df
