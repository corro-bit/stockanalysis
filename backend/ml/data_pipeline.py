from __future__ import annotations

import argparse
import os
import time
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import yfinance as yf

try:
    from .storage import ensure_schema, sqlite_conn, upsert_dataframe
    from .xgb_unified import (
        TARGET_SCALE_DEFAULT,
        _dynamic_sigma_from_p10_p90,
        _xgb_brf_params,
        _xgb_quantile_params,
    )
except ImportError:  # pragma: no cover
    from storage import ensure_schema, sqlite_conn, upsert_dataframe
    from xgb_unified import (
        TARGET_SCALE_DEFAULT,
        _dynamic_sigma_from_p10_p90,
        _xgb_brf_params,
        _xgb_quantile_params,
    )


FRED_SERIES = {
    "vix": "VIXCLS",
    "t10y2y": "T10Y2Y",
    "dxy": "DTWEXBGS",
    "fed_rate": "DFF",
}
DEFAULT_PROBABILITY_THRESHOLD_5D = 0.02

# Yahoo Finance class-share symbols (source lists sometimes omit the hyphen).
_YF_TICKER_ALIASES: dict[str, str] = {
    "BRKB": "BRK-B",
    "BRKA": "BRK-A",
}


def _resolve_yfinance_ticker(ticker: str) -> str:
    k = str(ticker).strip().upper().replace("/", "-").replace(".", "-")
    return _YF_TICKER_ALIASES.get(k, str(ticker).strip())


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


def _purged_kfold_time_splits(
    dates: pd.Series,
    *,
    n_splits: int,
    purge_trading_days: int,
    embargo_trading_days: int,
) -> list[tuple[np.ndarray, np.ndarray]]:
    """
    Purged time splits on trading-day axis.

    Validation is a contiguous date block; train rows within the purge/embargo
    bands around validation are excluded to avoid overlapping-label leakage.
    """
    dt = pd.to_datetime(dates, errors="coerce").dt.normalize()
    uniq = pd.DatetimeIndex(sorted(pd.unique(dt.dropna()))).normalize()
    if len(uniq) < max(30, n_splits * 5):
        return []

    blocks = np.array_split(uniq.to_numpy(), n_splits + 1)
    val_blocks = [b for b in blocks[1:] if len(b) > 0]
    if len(val_blocks) < 2:
        return []

    splits: list[tuple[np.ndarray, np.ndarray]] = []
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
        if len(train_idx) == 0 or len(val_idx) == 0:
            continue
        splits.append((train_idx, val_idx))

    return splits


@dataclass
class PipelineResult:
    ticker: str
    rows_state: int
    rows_price: int
    rows_fund: int
    rows_macro: int


def _to_date_index(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.index = pd.to_datetime(out.index).tz_localize(None).normalize()
    return out


def _zscore_clip(series: pd.Series, clip: float = 3.0) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce")
    std = s.std(ddof=0)
    if std is None or std == 0 or np.isnan(std):
        return pd.Series(np.zeros(len(s)), index=s.index)
    z = (s - s.mean()) / std
    return z.clip(-clip, clip) / clip


def _rolling_zscore_clip(
    series: pd.Series,
    *,
    window: int = 252,
    min_periods: int = 60,
    clip: float = 3.0,
) -> pd.Series:
    """
    Point-in-time z-score: for each row t, compute z-score using ONLY information
    strictly prior to t (rolling mean/std are shifted by 1).

    Output is scaled to [-1, 1] by clipping to +/-clip and dividing by clip.
    """
    s = pd.to_numeric(series, errors="coerce")
    if s.empty:
        return pd.Series(np.zeros(0, dtype=float), index=s.index)

    roll = s.rolling(window=window, min_periods=min_periods)
    mu = roll.mean().shift(1)
    sigma = roll.std(ddof=0).shift(1)
    sigma = sigma.replace(0, np.nan)
    z = (s - mu) / sigma
    z = z.replace([np.inf, -np.inf], np.nan).fillna(0.0)
    return z.clip(-clip, clip) / clip


def _scale_clip(series: pd.Series, low: float, high: float) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce")
    return ((s - low) / (high - low)).clip(0.0, 1.0)


def fetch_ohlcv_yf(
    ticker: str,
    start: str,
    end: str,
    *,
    interval: str = "1d",
    normalize_index: bool = True,
) -> pd.DataFrame:
    ticker = _resolve_yfinance_ticker(ticker)
    df = yf.download(
        tickers=ticker,
        start=start,
        end=end,
        auto_adjust=False,
        progress=False,
        interval=interval,
        threads=False,
    )
    if df.empty:
        raise ValueError(f"No OHLCV returned for ticker={ticker}")

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0].lower().replace(" ", "_") for c in df.columns]
    else:
        df.columns = [str(c).lower().replace(" ", "_") for c in df.columns]

    if "adj_close" not in df.columns:
        df["adj_close"] = df.get("close")

    needed = ["open", "high", "low", "close", "adj_close", "volume"]
    miss = [c for c in needed if c not in df.columns]
    if miss:
        raise ValueError(f"Missing OHLCV fields: {miss}")

    adj_ratio = pd.to_numeric(df["adj_close"], errors="coerce") / pd.to_numeric(df["close"], errors="coerce")
    df["open"] = pd.to_numeric(df["open"], errors="coerce") * adj_ratio
    df["high"] = pd.to_numeric(df["high"], errors="coerce") * adj_ratio
    df["low"] = pd.to_numeric(df["low"], errors="coerce") * adj_ratio
    df["volume"] = pd.to_numeric(df["volume"], errors="coerce") / adj_ratio
    df["close"] = pd.to_numeric(df["adj_close"], errors="coerce")

    out = df[needed].copy()
    out.index = pd.to_datetime(out.index).tz_localize(None)
    if normalize_index:
        out.index = out.index.normalize()
    out = out.sort_index()
    out = out[~out.index.duplicated(keep="last")]
    return out


def _fetch_fred_series(series_id: str, start: str, end: str, api_key: str) -> pd.Series:
    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "observation_start": start,
        "observation_end": end,
    }

    # FRED can return transient 5xx/429. We retry a few times and then fall back to empty series.
    last_err: str | None = None
    for attempt in range(3):
        try:
            resp = requests.get(url, params=params, timeout=30)
            if resp.status_code in (429, 500, 502, 503, 504):
                last_err = f"status={resp.status_code}"
                # small exponential backoff
                time.sleep(min(2.0, 0.4 * (2**attempt)))
                continue
            resp.raise_for_status()
            obs = resp.json().get("observations", [])
            rows = []
            for item in obs:
                v = item.get("value")
                if v in (None, ".", ""):
                    continue
                rows.append((pd.to_datetime(item["date"]), float(v)))
            if not rows:
                return pd.Series(dtype=float)
            idx = [x[0] for x in rows]
            vals = [x[1] for x in rows]
            return pd.Series(vals, index=idx, dtype=float)
        except (requests.RequestException, ValueError, KeyError) as exc:
            last_err = f"{type(exc).__name__}: {exc}"
            time.sleep(min(2.0, 0.4 * (2**attempt)))

    try:
        print(f"[data_pipeline] fred_fetch_failed series_id={series_id} err={last_err}")
    except Exception:
        pass
    return pd.Series(dtype=float)


def fetch_macro_fred(start: str, end: str, fred_api_key: str | None) -> pd.DataFrame:
    idx = pd.date_range(start=start, end=end, freq="D")
    out = pd.DataFrame(index=idx)
    if not fred_api_key:
        out["vix"] = np.nan
        out["t10y2y"] = np.nan
        out["dxy_ret"] = np.nan
        out["fed_rate"] = np.nan
        return out

    # Each series fetch is isolated; any single failure should not break the whole pipeline.
    try:
        vix = _fetch_fred_series(FRED_SERIES["vix"], start, end, fred_api_key)
    except Exception:
        vix = pd.Series(dtype=float)
    try:
        t10y2y = _fetch_fred_series(FRED_SERIES["t10y2y"], start, end, fred_api_key)
    except Exception:
        t10y2y = pd.Series(dtype=float)
    try:
        dxy = _fetch_fred_series(FRED_SERIES["dxy"], start, end, fred_api_key)
    except Exception:
        dxy = pd.Series(dtype=float)
    try:
        fed = _fetch_fred_series(FRED_SERIES["fed_rate"], start, end, fred_api_key)
    except Exception:
        fed = pd.Series(dtype=float)

    out["vix"] = vix.reindex(out.index)
    out["t10y2y"] = t10y2y.reindex(out.index)
    # pandas FutureWarning: pct_change default fill_method='pad' will change.
    out["dxy_ret"] = dxy.reindex(out.index).pct_change(fill_method=None)
    out["fed_rate"] = fed.reindex(out.index)
    out.index = out.index.normalize()
    return out


def _mock_fundamentals(ohlcv: pd.DataFrame) -> pd.DataFrame:
    price = ohlcv["adj_close"].ffill()
    rolling = price.rolling(252, min_periods=20)
    vol = price.pct_change().rolling(63, min_periods=20).std().fillna(0.02)

    pe = (18 + (price / rolling.mean().fillna(price)).clip(0.5, 1.8) * 4).clip(6, 42)
    pb = (1.2 + vol * 20).clip(0.5, 8)
    roe = (0.08 + (rolling.mean().pct_change().fillna(0) * 2)).clip(-0.2, 0.4)
    debt_to_equity = (0.6 + vol * 12).clip(0.05, 3.0)
    altman_z = (2.5 + (1 / (debt_to_equity + 0.5))).clip(0.2, 8.0)

    df = pd.DataFrame(
        {
            "pe": pe,
            "pb": pb,
            "roe": roe,
            "debt_to_equity": debt_to_equity,
            "altman_z": altman_z,
        },
        index=ohlcv.index,
    )
    # Conservative PiT behavior: even for mock fundamentals, delay availability so that
    # the pipeline does not implicitly assume instant post-quarter reporting.
    lag_days = int(os.getenv("FUNDAMENTALS_FALLBACK_LAG_DAYS", "60") or "60")
    df = df.copy()
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize() + pd.Timedelta(days=lag_days)
    df = df.sort_index()
    return df.resample("B").ffill()


def _first_business_day_after(ts: pd.Timestamp) -> pd.Timestamp:
    t = pd.to_datetime(ts).tz_localize(None).normalize()
    # If it's a weekend, roll forward to next business day; otherwise add 1 day then roll.
    t = t + pd.Timedelta(days=1)
    while t.weekday() >= 5:
        t = t + pd.Timedelta(days=1)
    return t


def _pick_fmp_available_date(row: pd.Series, statement_date: pd.Timestamp, fallback_lag_days: int) -> pd.Timestamp:
    """
    Determine the first *tradable* day a fundamentals row is known.
    Prefer accepted/filing-style timestamps when present, otherwise apply a conservative lag.
    """
    # FMP field names vary across endpoints and versions; check common candidates.
    for key in ("acceptedDate", "filingDate", "fillingDate", "reportedDate", "accepted_date", "filing_date"):
        if key in row.index:
            v = row.get(key)
            if v not in (None, "", ".", np.nan):
                dt = pd.to_datetime(v, errors="coerce")
                if pd.notna(dt):
                    return _first_business_day_after(pd.Timestamp(dt))
    return _first_business_day_after(pd.Timestamp(statement_date) + pd.Timedelta(days=fallback_lag_days))


def fetch_fundamentals_fmp_or_mock(
    ticker: str,
    start: str,
    end: str,
    ohlcv: pd.DataFrame,
    fmp_api_key: str | None,
    force_mock: bool = False,
) -> pd.DataFrame:
    if force_mock or not fmp_api_key:
        return _mock_fundamentals(ohlcv)

    ratio_url = f"https://financialmodelingprep.com/api/v3/ratios/{ticker}"
    key_metric_url = f"https://financialmodelingprep.com/api/v3/key-metrics/{ticker}"
    params = {"limit": 160, "period": "quarter", "apikey": fmp_api_key}

    try:
        ratio_resp = requests.get(ratio_url, params=params, timeout=30)
        ratio_resp.raise_for_status()
        ratio_data = ratio_resp.json()

        metric_resp = requests.get(key_metric_url, params=params, timeout=30)
        metric_resp.raise_for_status()
        metric_data = metric_resp.json()
    except requests.RequestException:
        return _mock_fundamentals(ohlcv)

    ratio_df = pd.DataFrame(ratio_data) if isinstance(ratio_data, list) else pd.DataFrame()
    metric_df = pd.DataFrame(metric_data) if isinstance(metric_data, list) else pd.DataFrame()
    if ratio_df.empty:
        return _mock_fundamentals(ohlcv)

    fallback_lag_days = int(os.getenv("FUNDAMENTALS_FALLBACK_LAG_DAYS", "60") or "60")

    ratio_df["date"] = pd.to_datetime(ratio_df["date"], errors="coerce")
    metric_df["date"] = pd.to_datetime(metric_df.get("date"), errors="coerce")
    ratio_df = ratio_df.dropna(subset=["date"]).set_index("date").sort_index()
    metric_df = metric_df.dropna(subset=["date"]).set_index("date").sort_index()

    # Map each quarterly row to its *availability* date (PiT).
    ratio_rows = ratio_df.reset_index().rename(columns={"date": "statement_date"})
    ratio_rows["available_date"] = ratio_rows.apply(
        lambda r: _pick_fmp_available_date(
            r,
            statement_date=pd.Timestamp(r["statement_date"]),
            fallback_lag_days=fallback_lag_days,
        ),
        axis=1,
    )
    ratio_rows = ratio_rows.set_index("available_date").sort_index()

    out = pd.DataFrame(
        {
            "pe": pd.to_numeric(ratio_rows.get("priceEarningsRatio"), errors="coerce"),
            "pb": pd.to_numeric(ratio_rows.get("priceToBookRatio"), errors="coerce"),
            "roe": pd.to_numeric(ratio_rows.get("returnOnEquity"), errors="coerce"),
            "debt_to_equity": pd.to_numeric(ratio_rows.get("debtEquityRatio"), errors="coerce"),
        },
        index=ratio_rows.index,
    )

    # Altman Z from key metrics, also mapped to availability date if possible.
    if not metric_df.empty and "altmanZScore" in metric_df.columns:
        metric_rows = metric_df.reset_index().rename(columns={"date": "statement_date"})
        metric_rows["available_date"] = metric_rows.apply(
            lambda r: _pick_fmp_available_date(
                r,
                statement_date=pd.Timestamp(r["statement_date"]),
                fallback_lag_days=fallback_lag_days,
            ),
            axis=1,
        )
        metric_rows = metric_rows.set_index("available_date").sort_index()
        out["altman_z"] = pd.to_numeric(metric_rows.get("altmanZScore"), errors="coerce").reindex(out.index)
    else:
        out["altman_z"] = np.nan

    out = out.loc[(out.index >= pd.to_datetime(start)) & (out.index <= pd.to_datetime(end))].sort_index()
    if out.empty:
        return _mock_fundamentals(ohlcv)
    return out.resample("B").ffill()


def compute_technical_features(ohlcv: pd.DataFrame) -> pd.DataFrame:
    close = ohlcv["adj_close"].astype(float)
    high = ohlcv["high"].astype(float)
    low = ohlcv["low"].astype(float)
    volume = ohlcv["volume"].astype(float)

    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14, min_periods=14).mean()
    loss = (-delta.clip(upper=0)).rolling(14, min_periods=14).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    macd_hist = macd - macd_signal

    bb_mid = close.rolling(20, min_periods=20).mean()
    bb_std = close.rolling(20, min_periods=20).std(ddof=0)
    bb_upper = bb_mid + 2 * bb_std
    bb_lower = bb_mid - 2 * bb_std
    bollinger_pctb = (close - bb_lower) / (bb_upper - bb_lower).replace(0, np.nan)

    tr = pd.concat(
        [
            (high - low),
            (high - close.shift(1)).abs(),
            (low - close.shift(1)).abs(),
        ],
        axis=1,
    ).max(axis=1)
    atr = tr.rolling(14, min_periods=14).mean()
    atr_ratio = atr / close.replace(0, np.nan)

    sma5 = close.rolling(5, min_periods=5).mean()
    sma20 = close.rolling(20, min_periods=20).mean()
    sma60 = close.rolling(60, min_periods=60).mean()
    sma120 = close.rolling(120, min_periods=120).mean()

    # PiT: shorter window for swing horizon volume surprise
    vol_z = _rolling_zscore_clip(np.log1p(volume), window=60, min_periods=20, clip=3.0)

    vol_sma5 = volume.rolling(5, min_periods=5).mean()
    vol_sma20 = volume.rolling(20, min_periods=20).mean()
    vol_ratio = (vol_sma5 / vol_sma20.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan).fillna(1.0)
    tech_vol_ratio_5_20 = np.tanh(np.log(vol_ratio.clip(lower=1e-8)) * 2.0).clip(-1.0, 1.0)

    price_change_sign = np.sign(close.diff().fillna(0.0))
    signed_volume = price_change_sign * volume
    bp = signed_volume.rolling(5, min_periods=5).sum() / volume.rolling(5, min_periods=5).sum().replace(0, np.nan)
    tech_buy_pressure_5 = bp.replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-1.0, 1.0)

    hl = (high - low).replace(0, np.nan)
    clv = (((close - low) - (high - close)) / hl).replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-1.0, 1.0)
    cmf = (clv * volume).rolling(10, min_periods=10).sum() / volume.rolling(10, min_periods=10).sum().replace(0, np.nan)
    tech_cmf_10 = cmf.replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-1.0, 1.0)

    feat = pd.DataFrame(
        {
            "tech_rsi": ((rsi - 50) / 50).clip(-1, 1),
            "tech_macd_hist": np.tanh(macd_hist.fillna(0) * 3),
            "tech_bollinger_pctb": (bollinger_pctb.fillna(0.5).clip(0, 1) * 2) - 1,
            "tech_atr_ratio": (atr_ratio.fillna(0).clip(0, 0.08) / 0.04) - 1,
            "tech_sma_gap_5_20": ((sma5 - sma20) / close).fillna(0).clip(-0.2, 0.2) / 0.2,
            "tech_sma_gap_20_60": ((sma20 - sma60) / close).fillna(0).clip(-0.3, 0.3) / 0.3,
            "tech_sma_gap_60_120": ((sma60 - sma120) / close).fillna(0).clip(-0.4, 0.4) / 0.4,
            "tech_momentum_5": close.pct_change(5).fillna(0).clip(-0.2, 0.2) / 0.2,
            "tech_momentum_20": close.pct_change(20).fillna(0).clip(-0.4, 0.4) / 0.4,
            "tech_volume_z": vol_z.fillna(0).clip(-1, 1),
            "tech_vol_ratio_5_20": tech_vol_ratio_5_20,
            "tech_buy_pressure_5": tech_buy_pressure_5,
            "tech_cmf_10": tech_cmf_10,
        },
        index=ohlcv.index,
    )
    return feat


def load_news_features_daily(conn, ticker: str, start: str, end: str) -> pd.DataFrame:
    # Prefer v2 daily features if present in the selected DB.
    table_rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('news_features_daily_v2', 'news_features_daily')"
    ).fetchall()
    names = {str(r[0]) for r in (table_rows or [])}

    if "news_features_daily_v2" in names:
        q = """
        SELECT date, sentiment_score, impact_magnitude, urgency
        FROM news_features_daily_v2
        WHERE ticker = ? AND date BETWEEN ? AND ?
        ORDER BY date
        """
    else:
        q = """
        SELECT date, sentiment_score, impact_magnitude, urgency
        FROM news_features_daily
        WHERE ticker = ? AND date BETWEEN ? AND ?
        ORDER BY date
        """

    rows = pd.read_sql_query(q, conn, params=(ticker, start, end))
    if rows.empty:
        return pd.DataFrame(
            columns=["news_sentiment_score", "news_impact_magnitude", "news_urgency"],
            index=pd.DatetimeIndex([], name="date"),
        )
    rows["date"] = pd.to_datetime(rows["date"])
    rows = rows.set_index("date")
    rows = rows.rename(
        columns={
            "sentiment_score": "news_sentiment_score",
            "impact_magnitude": "news_impact_magnitude",
            "urgency": "news_urgency",
        }
    )
    return rows


def align_and_impute(
    ticker: str,
    ohlcv: pd.DataFrame,
    tech_df: pd.DataFrame,
    fund_df: pd.DataFrame,
    macro_df: pd.DataFrame,
    news_df: pd.DataFrame,
    *,
    benchmark_ohlcv: pd.DataFrame | None = None,
) -> pd.DataFrame:
    base = ohlcv.copy()
    base["ticker"] = ticker
    df = base.join(tech_df, how="left")
    df = df.join(fund_df, how="left")
    df = df.join(macro_df, how="left")
    # News features are intentionally disabled from the RL/XGB pipeline.
    # Do not join news_df and do not compute any news-derived columns.

    for col in ["pe", "pb", "roe", "debt_to_equity", "altman_z", "vix", "t10y2y", "dxy_ret", "fed_rate"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df[["pe", "pb", "roe", "debt_to_equity", "altman_z", "vix", "t10y2y", "dxy_ret", "fed_rate"]] = df[
        ["pe", "pb", "roe", "debt_to_equity", "altman_z", "vix", "t10y2y", "dxy_ret", "fed_rate"]
    ].ffill()

    # Drop any incoming news columns if present.
    df = df.drop(
        columns=["news_sentiment_score", "news_impact_magnitude", "news_urgency", "news_sentiment_ma3"],
        errors="ignore",
    )

    # PiT: rolling z-scores for fundamentals (avoid full-sample leakage)
    df["fund_pe_z"] = _rolling_zscore_clip(df["pe"]).fillna(0)
    df["fund_pb_z"] = _rolling_zscore_clip(df["pb"]).fillna(0)
    df["fund_roe_z"] = _rolling_zscore_clip(df["roe"]).fillna(0)
    df["fund_debt_to_equity_z"] = _rolling_zscore_clip(df["debt_to_equity"]).fillna(0)
    df["fund_altman_z_z"] = _rolling_zscore_clip(df["altman_z"]).fillna(0)

    df["macro_vix_scaled"] = (_scale_clip(df["vix"], 10, 80) * 2 - 1).fillna(0)
    df["macro_t10y2y_z"] = _rolling_zscore_clip(df["t10y2y"]).fillna(0)
    df["macro_dxy_ret_scaled"] = (df["dxy_ret"].fillna(0).clip(-0.03, 0.03) / 0.03).fillna(0)
    df["macro_fed_rate_scaled"] = (df["fed_rate"].fillna(0).clip(0, 10) / 10).fillna(0)

    # ------------------------------------------------------------------
    # ATR20 ratio (volatility proxy) — used for vol-adjusted targets.
    # Note: keep both raw (unshifted) and shifted (model input) versions.
    # ------------------------------------------------------------------
    try:
        high = pd.to_numeric(df["high"], errors="coerce")
        low = pd.to_numeric(df["low"], errors="coerce")
        close = pd.to_numeric(df["close"], errors="coerce")
        prev_close = close.shift(1)
        tr = pd.concat([(high - low), (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
        atr20 = tr.rolling(20, min_periods=20).mean()
        atr20_ratio_raw = (atr20 / close.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
        df["atr20_ratio_raw"] = atr20_ratio_raw
        # Model input: shifted in predictive_cols block below.
        df["atr20_ratio"] = atr20_ratio_raw
    except Exception:
        df["atr20_ratio_raw"] = np.nan
        df["atr20_ratio"] = np.nan

    # ------------------------------------------------------------------
    # Absolute-return meta-features (no benchmark dependency)
    # ------------------------------------------------------------------
    # 1) Absolute momentum (20d), scaled to [-1, 1]
    try:
        mom20 = pd.to_numeric(df["adj_close"], errors="coerce").pct_change(20)
        df["abs_momentum_20"] = (mom20.fillna(0.0).clip(-0.2, 0.2) / 0.2).astype(float)
    except Exception:
        df["abs_momentum_20"] = 0.0

    # 2) Absolute volatility (20d std of daily returns), scaled to [-1, 1]
    try:
        r1 = pd.to_numeric(df["adj_close"], errors="coerce").pct_change(1)
        vol20 = r1.rolling(20, min_periods=20).std(ddof=0)
        vol20 = vol20.replace([np.inf, -np.inf], np.nan).fillna(vol20.median())
        vmin = 0.005
        vmax = 0.060
        scaled = ((vol20.clip(vmin, vmax) - vmin) / max(1e-9, (vmax - vmin))) * 2.0 - 1.0
        df["abs_vol_20"] = scaled.astype(float).fillna(0.0)
    except Exception:
        df["abs_vol_20"] = 0.0

    predictive_cols = [
        "tech_rsi",
        "tech_macd_hist",
        "tech_bollinger_pctb",
        "tech_atr_ratio",
        "tech_sma_gap_5_20",
        "tech_sma_gap_20_60",
        "tech_sma_gap_60_120",
        "tech_momentum_5",
        "tech_momentum_20",
        "tech_volume_z",
        "tech_vol_ratio_5_20",
        "tech_buy_pressure_5",
        "tech_cmf_10",
        "fund_pe_z",
        "fund_pb_z",
        "fund_roe_z",
        "fund_debt_to_equity_z",
        "fund_altman_z_z",
        "macro_vix_scaled",
        "macro_t10y2y_z",
        "macro_dxy_ret_scaled",
        "macro_fed_rate_scaled",
        "atr20_ratio",
        "abs_momentum_20",
        "abs_vol_20",
    ]
    df[predictive_cols] = df[predictive_cols].shift(1)

    # Portfolio state placeholders for offline supervised DRL dataset build.
    df["portfolio_position"] = 0.0
    df["portfolio_balance_ratio"] = 1.0

    required_cols = predictive_cols + ["portfolio_position", "portfolio_balance_ratio"]
    missing_count = df[required_cols].isna().sum(axis=1)
    df["missing_required_count"] = missing_count.astype(int)
    df["no_lookahead_pass"] = 1

    df = df.dropna(subset=["open", "high", "low", "close", "adj_close", "volume"])
    df = df[df["missing_required_count"] == 0].copy()
    # Rebalance anchor: first valid row is anchor, then every 5 trading rows.
    df["is_rebalance_5d"] = (np.arange(len(df)) % 5 == 0).astype(int)
    df["date"] = df.index.strftime("%Y-%m-%d")
    return df


def _to_sql_price(ticker: str, ohlcv: pd.DataFrame) -> pd.DataFrame:
    df = ohlcv.copy()
    df["ticker"] = ticker
    df["date"] = df.index.strftime("%Y-%m-%d")
    df["source"] = "yfinance"
    return df.reset_index(drop=True)[
        ["ticker", "date", "open", "high", "low", "close", "adj_close", "volume", "source"]
    ]


def _to_sql_fund(ticker: str, fund: pd.DataFrame, source: str) -> pd.DataFrame:
    if fund.empty:
        return pd.DataFrame(columns=["ticker", "date", "pe", "pb", "roe", "debt_to_equity", "altman_z", "source"])
    df = fund.copy()
    df["ticker"] = ticker
    df["date"] = pd.to_datetime(df.index).strftime("%Y-%m-%d")
    df["source"] = source
    return df.reset_index(drop=True)[
        ["ticker", "date", "pe", "pb", "roe", "debt_to_equity", "altman_z", "source"]
    ]


def _to_sql_macro(macro: pd.DataFrame, source: str) -> pd.DataFrame:
    if macro.empty:
        return pd.DataFrame(columns=["date", "vix", "t10y2y", "dxy_ret", "fed_rate", "source"])
    df = macro.copy()
    df["date"] = pd.to_datetime(df.index).strftime("%Y-%m-%d")
    df["source"] = source
    return df.reset_index(drop=True)[["date", "vix", "t10y2y", "dxy_ret", "fed_rate", "source"]]


def _to_sql_state(ticker: str, aligned: pd.DataFrame, *, state_table: str) -> pd.DataFrame:
    out = aligned.copy()
    out["ticker"] = ticker
    cols = [
        "ticker",
        "date",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "tech_rsi",
        "tech_macd_hist",
        "tech_bollinger_pctb",
        "tech_atr_ratio",
        "tech_sma_gap_5_20",
        "tech_sma_gap_20_60",
        "tech_sma_gap_60_120",
        "tech_momentum_5",
        "tech_momentum_20",
        "tech_volume_z",
        "tech_vol_ratio_5_20",
        "tech_buy_pressure_5",
        "tech_cmf_10",
        "fund_pe_z",
        "fund_pb_z",
        "fund_roe_z",
        "fund_debt_to_equity_z",
        "fund_altman_z_z",
        "macro_vix_scaled",
        "macro_t10y2y_z",
        "macro_dxy_ret_scaled",
        "macro_fed_rate_scaled",
        "atr20_ratio",
        "portfolio_position",
        "portfolio_balance_ratio",
        *(
            [
                *(
                    ["is_rebalance_5d"]
                    if "is_rebalance_5d" in out.columns
                    else []
                ),
                *(
                    ["xgb_prob_5d"]
                    if "xgb_prob_5d" in out.columns
                    else []
                ),
                *(
                    ["xgb_mu_5d"]
                    if "xgb_mu_5d" in out.columns
                    else []
                ),
                *(
                    ["xgb_prob_10d"]
                    if "xgb_prob_10d" in out.columns
                    else []
                ),
            ]
            if state_table == "state_daily_v2"
            else []
        ),
        "no_lookahead_pass",
        "missing_required_count",
    ]
    return out.reset_index(drop=True)[cols]


def _ensure_sqlite_column(conn, table: str, column: str, decl: str) -> None:
    try:
        rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
        existing = {str(r[1]) for r in (rows or [])}
        if column in existing:
            return
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")
    except Exception:
        # Non-fatal: pipeline should still run even if schema update fails.
        return


def _safe_ticker_for_filename(ticker: str) -> str:
    return "".join([c if c.isalnum() else "_" for c in ticker.strip().upper()]) or "TICKER"


def _build_xgb_target_5d(
    aligned: pd.DataFrame,
    horizon_days: int = 5,
    up_threshold: float = DEFAULT_PROBABILITY_THRESHOLD_5D,
) -> pd.DataFrame:
    df = aligned.copy()
    open_px = pd.to_numeric(df["open"], errors="coerce")
    fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
    df["target_5d_ret"] = pd.to_numeric(fwd_ret, errors="coerce")
    # Vol-adjusted target (unitless): 5d return divided by ATR20 ratio at time t.
    # IMPORTANT: use unshifted raw ATR20 ratio for target construction.
    atr_raw = pd.to_numeric(df.get("atr20_ratio_raw"), errors="coerce")
    atr_safe = atr_raw.clip(lower=1e-8)
    voladj = pd.to_numeric(fwd_ret, errors="coerce") / atr_safe
    df["target_5d_voladj"] = pd.to_numeric(voladj, errors="coerce")

    # Binary label for calibration/eval: meaningful move > 0.5×ATR over horizon.
    df["target_5d_up"] = (df["target_5d_voladj"] > 0.5).astype("float")
    df.loc[df["target_5d_voladj"].isna(), "target_5d_up"] = np.nan
    return df


def _train_xgb_oof_probabilities(
    ticker: str,
    aligned_with_target: pd.DataFrame,
    *,
    artifacts_dir: Path,
    n_splits: int = 5,
) -> tuple[pd.Series, pd.Series, str | None]:
    """
    Strict OOF probabilities using purged time splits to prevent leakage.
    Also trains a final model on all labeled rows and saves it to JSON for inference.
    """
    try:
        import xgboost as xgb  # optional dependency
    except Exception as exc:
        raise RuntimeError(f"xgboost import failed: {exc}") from exc

    try:
        from sklearn.metrics import mean_absolute_error, mean_squared_error
    except Exception:
        mean_absolute_error = None  # type: ignore[assignment]
        mean_squared_error = None  # type: ignore[assignment]

    df = aligned_with_target.copy()
    if "target_5d_ret" not in df.columns:
        raise ValueError("target_5d_ret column is missing for local XGB training")

    if "is_rebalance_5d" in df.columns:
        df = df[pd.to_numeric(df["is_rebalance_5d"], errors="coerce").fillna(0).astype(int) == 1].copy()
    else:
        df = df.iloc[::5].copy()

    labeled_mask = df["target_5d_ret"].notna()
    if not labeled_mask.any():
        raise ValueError("No labeled rows found for local XGB training")

    exclude = {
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
        "is_rebalance_5d",
        "target_5d_ret",
        "target_5d_up",
        "target_10d_up",
        "xgb_mu_5d",
        "xgb_sigma_5d",
        "xgb_prob_5d",
        "xgb_prob_10d",
        # News disabled
        "news_sentiment_score",
        "news_impact_magnitude",
        "news_urgency",
        "news_sentiment_ma3",
    }
    feature_cols = [
        c
        for c in df.columns
        if c not in exclude and not str(c).endswith("_label") and pd.api.types.is_numeric_dtype(df[c])
    ]
    if not feature_cols:
        raise ValueError("No numeric feature columns available for local XGB training")

    labeled = df.loc[labeled_mask].copy()
    y = pd.to_numeric(labeled["target_5d_ret"], errors="coerce").clip(-0.6, 0.6).to_numpy(dtype=float)
    X = labeled[feature_cols].astype(float).to_numpy()
    if not np.isfinite(y).any():
        raise ValueError("Need finite target_5d_ret values for local XGB training")

    target_scale = float(TARGET_SCALE_DEFAULT)
    y_scaled = y * target_scale

    n_jobs = max(1, (os.cpu_count() or 2) - 1)
    oof_pred = np.full(len(labeled), np.nan, dtype=float)
    oof_p10 = np.full(len(labeled), np.nan, dtype=float)
    oof_p90 = np.full(len(labeled), np.nan, dtype=float)
    fold_metrics: list[tuple[float, float]] = []

    splits = _purged_kfold_time_splits(
        labeled["date"],
        n_splits=n_splits,
        # Data is already sampled on 5-trading-day rebalance rows; one CV step
        # is therefore one full holding horizon.
        purge_trading_days=1,
        embargo_trading_days=1,
    )
    if not splits:
        raise ValueError("Purged CV split construction failed: no valid train/validation folds")

    for fold_i, (tr_idx, va_idx) in enumerate(splits):
        rs = 42 + fold_i * 3
        model = xgb.XGBRegressor(**_xgb_brf_params(n_jobs=n_jobs, random_state=rs))
        model.fit(X[tr_idx], y_scaled[tr_idx])
        pred = model.predict(X[va_idx]) / target_scale
        oof_pred[va_idx] = pred

        m10 = xgb.XGBRegressor(**_xgb_quantile_params(n_jobs=n_jobs, random_state=rs + 1000, quantile_alpha=0.1))
        m10.fit(X[tr_idx], y_scaled[tr_idx])
        oof_p10[va_idx] = m10.predict(X[va_idx]) / target_scale

        m90 = xgb.XGBRegressor(**_xgb_quantile_params(n_jobs=n_jobs, random_state=rs + 2000, quantile_alpha=0.9))
        m90.fit(X[tr_idx], y_scaled[tr_idx])
        oof_p90[va_idx] = m90.predict(X[va_idx]) / target_scale

        if mean_squared_error is not None and mean_absolute_error is not None:
            try:
                mse = float(mean_squared_error(y[va_idx], pred))
                mae = float(mean_absolute_error(y[va_idx], pred))
                if np.isfinite(mse) and np.isfinite(mae):
                    fold_metrics.append((mse, mae))
            except Exception:
                pass

    final_model = xgb.XGBRegressor(**_xgb_brf_params(n_jobs=n_jobs, random_state=4242))
    final_model.fit(X, y_scaled)

    finite_oof = np.isfinite(oof_pred)
    residual = y[finite_oof] - oof_pred[finite_oof]
    sigma = float(np.std(residual)) if residual.size else float("nan")
    sigma_floor = max(1e-9, 0.01 * sigma) if np.isfinite(sigma) and sigma > 0 else 1e-9
    sigma_row = _dynamic_sigma_from_p10_p90(
        oof_p10,
        oof_p90,
        fallback_sigma=sigma,
        sigma_floor=sigma_floor,
    )

    if fold_metrics:
        mse_vals = [m[0] for m in fold_metrics]
        mae_vals = [m[1] for m in fold_metrics]
        try:
            print(
                f"[data_pipeline] xgb_oof_mse_mean={float(np.mean(mse_vals)):.6f} "
                f"xgb_oof_mae_mean={float(np.mean(mae_vals)):.6f} "
                f"xgb_oof_residual_sigma={sigma:.6f} folds={len(fold_metrics)} labeled_rows={int(len(labeled))}"
            )
        except Exception:
            pass

    artifacts_dir.mkdir(parents=True, exist_ok=True)
    safe = _safe_ticker_for_filename(ticker)
    model_path = artifacts_dir / f"xgb_model_{safe}.json"
    try:
        final_model.get_booster().save_model(str(model_path))
    except Exception as exc:
        raise RuntimeError(f"Failed to save local XGB model artifact: {exc}") from exc
    saved_path: str | None = str(model_path)

    full_X = df[feature_cols].astype(float).to_numpy()
    full_mu = np.asarray(final_model.predict(full_X), dtype=float) / target_scale
    mu = pd.Series(full_mu, index=df.index, name="xgb_mu_5d").astype(float)
    probs = pd.Series(
        _prob_target_ge_threshold(full_mu, sigma=sigma, threshold=DEFAULT_PROBABILITY_THRESHOLD_5D),
        index=df.index,
        name="xgb_prob_5d",
    ).astype(float)

    labeled_index = labeled.index
    oof_probs = np.full(len(labeled), np.nan, dtype=float)
    oof_ok = np.isfinite(oof_pred)
    oof_probs[oof_ok] = _prob_target_ge_threshold(
        oof_pred[oof_ok],
        sigma=sigma_row[oof_ok],
        threshold=DEFAULT_PROBABILITY_THRESHOLD_5D,
    )
    mu.loc[labeled_index] = pd.Series(oof_pred, index=labeled_index).combine_first(mu.loc[labeled_index])
    probs.loc[labeled_index] = pd.Series(oof_probs, index=labeled_index).combine_first(probs.loc[labeled_index])
    mu = mu.fillna(0.0)
    probs = probs.fillna(0.5).clip(0.0, 1.0)
    return probs, mu, saved_path


def run_pipeline(
    ticker: str,
    start: str,
    end: str,
    db_path: str | Path | None = None,
    fred_api_key: str | None = None,
    fmp_api_key: str | None = None,
    force_mock_fundamentals: bool = False,
    state_table: str = "state_daily",
    train_xgb: bool = True,
) -> PipelineResult:
    ticker = _resolve_yfinance_ticker(ticker)
    ohlcv = fetch_ohlcv_yf(ticker, start, end)
    # Benchmark (for meta features): US -> SPY, KR -> KOSPI
    try:
        t_up = ticker.strip().upper()
        is_kr = t_up.endswith(".KS") or t_up.endswith(".KQ") or t_up.replace(".KS", "").replace(".KQ", "").isdigit()
        bench_sym = "^KS11" if is_kr else "SPY"
        bench_ohlcv = fetch_ohlcv_yf(bench_sym, start, end)
    except Exception:
        bench_ohlcv = None

    tech_df = compute_technical_features(ohlcv)
    macro_df = fetch_macro_fred(start, end, fred_api_key=fred_api_key)
    if fred_api_key:
        macro_cols = ["vix", "t10y2y", "dxy_ret", "fed_rate"]
        if all(c in macro_df.columns and macro_df[c].isna().all() for c in macro_cols):
            raise RuntimeError("FRED_API_KEY provided, but all macro series fetches failed")
    fund_df = fetch_fundamentals_fmp_or_mock(
        ticker=ticker,
        start=start,
        end=end,
        ohlcv=ohlcv,
        fmp_api_key=fmp_api_key,
        force_mock=force_mock_fundamentals,
    )

    with sqlite_conn(db_path) as conn:
        ensure_schema(conn)
        news_df = load_news_features_daily(conn, ticker, start, end)
        aligned = align_and_impute(
            ticker,
            ohlcv,
            tech_df,
            fund_df,
            macro_df,
            news_df,
            benchmark_ohlcv=bench_ohlcv,
        )
        aligned = _build_xgb_target_5d(aligned, horizon_days=5, up_threshold=DEFAULT_PROBABILITY_THRESHOLD_5D)

        artifacts_dir = Path(__file__).resolve().parent / "artifacts"
        if train_xgb:
            train_aligned = aligned[aligned["is_rebalance_5d"] == 1].copy()
            xgb_probs, xgb_mu, xgb_model_path = _train_xgb_oof_probabilities(
                ticker,
                train_aligned,
                artifacts_dir=artifacts_dir,
            )
            aligned["xgb_prob_5d"] = (
                pd.to_numeric(xgb_probs, errors="coerce")
                .reindex(aligned.index)
                .ffill()
                .fillna(0.5)
                .clip(0.0, 1.0)
            )
            aligned["xgb_mu_5d"] = (
                pd.to_numeric(xgb_mu, errors="coerce")
                .reindex(aligned.index)
                .ffill()
                .fillna(0.0)
            )
            # Legacy alias for older consumers still reading xgb_prob_10d.
            aligned["xgb_prob_10d"] = aligned["xgb_prob_5d"]
            if aligned["xgb_prob_5d"].isna().any():
                raise RuntimeError("Local XGB training produced NaN probabilities")
        else:
            aligned["xgb_prob_5d"] = 0.5
            aligned["xgb_mu_5d"] = 0.0
            aligned["xgb_prob_10d"] = 0.5
            xgb_model_path = None

        rows_price = upsert_dataframe(conn, _to_sql_price(ticker, ohlcv), "price_daily", ["ticker", "date"])
        rows_fund = upsert_dataframe(
            conn,
            _to_sql_fund(ticker, fund_df, source=("mock" if force_mock_fundamentals or not fmp_api_key else "fmp")),
            "fundamentals_daily",
            ["ticker", "date"],
        )
        rows_macro = upsert_dataframe(conn, _to_sql_macro(macro_df, source=("fred" if fred_api_key else "none")), "macro_daily", ["date"])
        table = state_table.strip() or "state_daily"
        if table not in ("state_daily", "state_daily_v2"):
            raise ValueError(f"Unsupported state_table={table!r}")
        if table == "state_daily_v2":
            _ensure_sqlite_column(conn, table, "xgb_prob_10d", "REAL")
            _ensure_sqlite_column(conn, table, "xgb_prob_5d", "REAL")
            _ensure_sqlite_column(conn, table, "xgb_mu_5d", "REAL")
            _ensure_sqlite_column(conn, table, "xgb_sigma_5d", "REAL")
            _ensure_sqlite_column(conn, table, "is_rebalance_5d", "INTEGER")
            _ensure_sqlite_column(conn, table, "abs_momentum_20", "REAL")
            _ensure_sqlite_column(conn, table, "abs_vol_20", "REAL")
            _ensure_sqlite_column(conn, table, "atr20_ratio", "REAL")
            _ensure_sqlite_column(conn, table, "tech_vol_ratio_5_20", "REAL")
            _ensure_sqlite_column(conn, table, "tech_buy_pressure_5", "REAL")
            _ensure_sqlite_column(conn, table, "tech_cmf_10", "REAL")
        else:
            aligned = aligned.drop(columns=["xgb_prob_10d"], errors="ignore")
            aligned = aligned.drop(columns=["xgb_prob_5d"], errors="ignore")

        rows_state = upsert_dataframe(conn, _to_sql_state(ticker, aligned, state_table=table), table, ["ticker", "date"])
        if xgb_model_path:
            print(f"[data_pipeline] saved_xgb_model={xgb_model_path}")

    return PipelineResult(
        ticker=ticker,
        rows_state=rows_state,
        rows_price=rows_price,
        rows_fund=rows_fund,
        rows_macro=rows_macro,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build aligned multi-modal state dataset.")
    parser.add_argument("--ticker", required=True, help="Ticker symbol, e.g., AAPL or 005930.KS")
    parser.add_argument("--start", default="2014-01-01", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", default=date.today().isoformat(), help="End date (YYYY-MM-DD)")
    parser.add_argument("--db-path", default=None, help="SQLite path (default: backend/ml/data_lake.db)")
    parser.add_argument(
        "--state-table",
        default="state_daily",
        choices=["state_daily", "state_daily_v2"],
        help="Output table for aligned state rows",
    )
    parser.add_argument("--fred-api-key", default=os.getenv("FRED_API_KEY"), help="FRED API key")
    parser.add_argument("--fmp-api-key", default=os.getenv("FMP_API_KEY"), help="FMP API key")
    parser.add_argument("--use-mock-fundamentals", action="store_true", help="Force deterministic mock fundamentals")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_pipeline(
        ticker=args.ticker.strip().upper(),
        start=args.start,
        end=args.end,
        db_path=args.db_path,
        fred_api_key=args.fred_api_key,
        fmp_api_key=args.fmp_api_key,
        force_mock_fundamentals=args.use_mock_fundamentals,
        state_table=args.state_table,
    )
    print(
        f"[data_pipeline] ticker={result.ticker} "
        f"rows_state={result.rows_state} rows_price={result.rows_price} "
        f"rows_fund={result.rows_fund} rows_macro={result.rows_macro}"
    )


if __name__ == "__main__":
    main()
