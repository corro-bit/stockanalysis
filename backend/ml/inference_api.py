from __future__ import annotations

import os
import re
import json
import warnings
from datetime import date, timedelta, datetime, time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import requests
from fastapi import APIRouter, FastAPI, HTTPException
from pydantic import BaseModel
from datetime import timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from dateutil import tz as dateutil_tz

try:
    from stable_baselines3 import PPO  # type: ignore
except Exception as exc:  # pragma: no cover
    PPO = None  # type: ignore[assignment]
    _PPO_IMPORT_ERROR = exc
else:
    _PPO_IMPORT_ERROR = None

try:
    from .unified_universe import (
        ppo_model_filename_for_profile,
        ppo_tag_for_profile,
        infer_ppo_market_region,
    )
    from .xgb_unified import (
        P10_P90_WIDTH_Z,
        xgb_filenames_for_tag,
    )
    from .data_pipeline import (
        align_and_impute,
        compute_technical_features,
        fetch_fundamentals_fmp_or_mock,
        fetch_macro_fred,
        fetch_ohlcv_yf,
    )
    from .env_stock_trading import LEGACY_STATE_COLUMNS_V1, STATE_COLUMNS
    try:
        from .kronos_predictor import KronosPredictor  # type: ignore
    except Exception as exc:  # pragma: no cover
        KronosPredictor = None  # type: ignore[assignment]
        _KRONOS_IMPORT_ERROR = exc
    else:
        _KRONOS_IMPORT_ERROR = None
    from .ppo_obs import build_flat_stacked_observation, infer_stack_size_from_obs_dim, state_feature_dim
except ImportError as exc:  # pragma: no cover
    # Only fall back to absolute imports when this module is executed outside the package.
    # If a nested dependency import fails (e.g., missing yfinance), surface the real error.
    if "attempted relative import" not in str(exc):
        raise
    from data_pipeline import (
        align_and_impute,
        compute_technical_features,
        fetch_fundamentals_fmp_or_mock,
        fetch_macro_fred,
        fetch_ohlcv_yf,
    )
    from unified_universe import (
        ppo_model_filename_for_profile,
        ppo_tag_for_profile,
        infer_ppo_market_region,
    )
    from xgb_unified import (
        P10_P90_WIDTH_Z,
        xgb_filenames_for_tag,
    )
    from env_stock_trading import LEGACY_STATE_COLUMNS_V1, STATE_COLUMNS
    try:
        from kronos_predictor import KronosPredictor  # type: ignore
    except Exception as exc2:  # pragma: no cover
        KronosPredictor = None  # type: ignore[assignment]
        _KRONOS_IMPORT_ERROR = exc2
    else:
        _KRONOS_IMPORT_ERROR = None
    from ppo_obs import build_flat_stacked_observation, infer_stack_size_from_obs_dim, state_feature_dim  # type: ignore

try:
    from naver_mobile_api import fetch_naver_mobile_enrichment
except ImportError:
    fetch_naver_mobile_enrichment = None  # type: ignore[assignment,misc]

try:
    import pandas_market_calendars as mcal
except ImportError:
    mcal = None  # type: ignore[assignment]


router = APIRouter(tags=["drl-inference"])
app = FastAPI(title="StockLens DRL Inference API")

_MODEL_CACHE: dict[str, Any] = {}
_XGB_CACHE: dict[str, Any] = {}
_XGB_META_CACHE: dict[str, list[str]] = {}
_XGB_METAINFO_CACHE: dict[str, dict[str, Any]] = {}
# 6-digit KR code -> (yahoo_symbol, market, resolution_source)
_KR_YAHOO_RESOLVE_CACHE: dict[str, tuple[str, str, str]] = {}


class FeatureImportanceItem(BaseModel):
    feature_name: str
    weight: float


class PredictResponse(BaseModel):
    ticker: str
    latest_price: float | None = None
    action_index: int
    action: str
    action_probabilities: dict[str, float]
    confidence: float
    # Back-compat: derived P(target >= threshold), with model metadata below.
    xgb_probability: float
    # Additive metadata (do not break existing clients)
    xgb_probability_threshold: float = 0.02
    xgb_probability_target_kind: str = "p(target>=threshold)"
    xgb_horizon_days: int | None = None
    xgb_target_kind: str | None = None
    xgb_benchmark_symbol: str | None = None
    # New: regression outputs for the model horizon.
    xgb_return_10d: float
    xgb_sigma: float | None = None
    xgb_variance: float | None = None
    xgb_return_p10: float | None = None
    xgb_return_p25: float | None = None
    xgb_return_p75: float | None = None
    xgb_return_p90: float | None = None
    xgb_feature_importance: list[FeatureImportanceItem]
    state_vector: list[float]
    asof_date: str
    feature_cutoff_date: str
    ppo_market: str = ""
    ppo_model_filename: str = ""
    # PPO observation layout (flattened frame stack N×K or legacy K); mirrors loaded policy.
    ppo_observation_dim: int = 0
    ppo_state_feature_dim: int = 0
    ppo_stack_depth: int = 1


class KronosPredictResponse(BaseModel):
    ticker: str
    asof_date: str
    prediction_length: int
    fan_chart: dict
    metrics: dict
    history: list[dict[str, Any]]
    forecast_timestamps: list[str]


class KronosCandleCompareSummary(BaseModel):
    ticker: str
    interval: str
    range_param: str
    chosen_symbol: str
    n_tail: int
    true_rows: int
    kronos_input_rows: int
    overlap_rows: int
    mean_abs_diff: float
    max_abs_diff: float
    true_last_ts: str | None = None
    input_last_ts: str | None = None
    sample_mismatches: list[dict[str, Any]]


_YAHOO_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def _env_float(name: str, default: float, *, min_value: float | None = None) -> float:
    raw = os.getenv(name, str(default)).strip()
    try:
        v = float(raw)
    except Exception:
        v = float(default)
    if min_value is not None:
        v = max(float(min_value), v)
    return v


def _env_int(name: str, default: int, *, min_value: int | None = None) -> int:
    raw = os.getenv(name, str(default)).strip()
    try:
        v = int(raw)
    except Exception:
        v = int(default)
    if min_value is not None:
        v = max(int(min_value), v)
    return v


_YAHOO_CHART_TIMEOUT_SEC = _env_float("YAHOO_CHART_TIMEOUT_SEC", 12.0, min_value=2.0)
_YAHOO_SEARCH_TIMEOUT_SEC = _env_float("YAHOO_SEARCH_TIMEOUT_SEC", 8.0, min_value=2.0)
# Short: 15m input context for N trading days; 15m-output forecast steps over M trading days.
_KRONOS_MIN_CONTEXT_BARS = _env_int("KRONOS_MIN_CONTEXT_BARS", 400, min_value=80)
_KRONOS_HISTORY_DAYS = 5
_KRONOS_SHORT_FORECAST_DAYS = 3
_KRONOS_LONG_FORECAST_DAYS = 20
_KRONOS_SHORT_CONTEXT_TRADING_DAYS = _env_int("KRONOS_SHORT_CONTEXT_TRADING_DAYS", 25, min_value=5)
# Ultra-short: raw 5m context for 22 trading days, forecast one full trading day.
_KRONOS_5M_HISTORY_DAYS = 3
_KRONOS_5M_FORECAST_DAYS = 1
_KRONOS_5M_CONTEXT_TRADING_DAYS = _env_int("KRONOS_5M_CONTEXT_TRADING_DAYS", 22, min_value=5)
_KRONOS_5M_BPD_FETCH_CAP = _env_int("KRONOS_5M_BPD_FETCH_CAP", 90, min_value=20)
# Fetch sizing upper bound (~bars/session for 15m × target days); real tail uses measured bps.
_KRONOS_SHORT_BPD_FETCH_CAP = _env_int("KRONOS_SHORT_BPD_FETCH_CAP", 36, min_value=8)
# Legacy debug/compare: old 30m context size (kept for /api/debug/kronos/compare intraday slice).
_KRONOS_CONTEXT_BARS = 42 * 48
# Long (swing) daily setup: 63 daily bars → 20 trading days forecast.
_KRONOS_LONG_HISTORY_DAYS_UI = 20
_KRONOS_LONG_DAILY_CONTEXT_BARS = 63
_KRONOS_LONG_MODEL_ID = os.getenv("KRONOS_LONG_MODEL_ID", "NeoQuasar/Kronos-base").strip()
_KRONOS_LONG_SAMPLE_MULT = _env_float("KRONOS_LONG_SAMPLE_MULT", 2.5, min_value=0.1)


def _market_tz_for_ticker(ticker: str):
    """
    Conservative market timezone inference for 'market-close-aware' as-of dates.
    We reuse the existing region classifier to avoid re-implementing symbol parsing.
    """
    try:
        region = infer_ppo_market_region(ticker.strip().upper())
    except Exception:
        region = "us"
    name = "Asia/Seoul" if region != "us" else "America/New_York"
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        # Windows/packaging edge cases: fall back to dateutil (handles many environments).
        dtz = dateutil_tz.gettz(name)
        if dtz is not None:
            return dtz
        # Final fallback: fixed offsets (no DST for US in this mode).
        return timezone(timedelta(hours=9)) if region != "us" else timezone(timedelta(hours=-5))


def _market_close_local_time(ticker: str) -> time:
    # Conservative close cutoffs (local time). We avoid claiming 'today' is complete during auctions/delays.
    try:
        region = infer_ppo_market_region(ticker.strip().upper())
    except Exception:
        region = "us"
    # KR: 15:30 KST (use 15:35 buffer). US: 16:00 ET (use 16:05 buffer).
    return time(15, 35) if region != "us" else time(16, 5)


def _market_open_close_local_times(ticker: str) -> tuple[time, time]:
    try:
        region = infer_ppo_market_region(ticker.strip().upper())
    except Exception:
        region = "us"
    if region != "us":
        return time(9, 0), time(15, 30)
    return time(9, 30), time(16, 0)


def _market_calendar_name_for_ticker(ticker: str) -> str:
    try:
        region = infer_ppo_market_region(ticker.strip().upper())
    except Exception:
        region = "us"
    return "XKRX" if region != "us" else "NYSE"


def _generate_session_future_timestamps(
    ticker: str,
    last_ts: pd.Timestamp,
    *,
    periods: int,
    step: pd.Timedelta,
) -> list[pd.Timestamp]:
    """
    Build future timestamps inside the exchange's regular sessions only.
    Uses pandas-market-calendars when installed; falls back to weekday sessions.
    Returned timestamps are timezone-aware UTC timestamps.
    """
    n = max(0, int(periods))
    if n == 0:
        return []

    last = pd.Timestamp(last_ts)
    if last.tzinfo is None:
        last = last.tz_localize("UTC")
    else:
        last = last.tz_convert("UTC")

    out: list[pd.Timestamp] = []
    cal_name = _market_calendar_name_for_ticker(ticker)

    if mcal is not None:
        try:
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message=".*break_start.*break_end.*", category=UserWarning)
                cal = mcal.get_calendar(cal_name)
            horizon_days = max(14, int(n * 4))
            start_day = last.tz_convert("UTC").date()
            while len(out) < n:
                end_day = start_day + timedelta(days=horizon_days)
                sched = cal.schedule(start_date=start_day, end_date=end_day)
                for _idx, row in sched.iterrows():
                    session_open = pd.Timestamp(row["market_open"]).tz_convert("UTC")
                    session_close = pd.Timestamp(row["market_close"]).tz_convert("UTC")
                    ts = session_open
                    while ts < session_close:
                        if ts > last:
                            out.append(ts)
                            if len(out) >= n:
                                return out
                        ts = ts + step
                horizon_days *= 2
                if horizon_days > 365 * 3:
                    break
        except Exception:
            out = []

    # Fallback: weekdays only, with conservative regular-session hours.
    if len(out) < n:
        tz = _market_tz_for_ticker(ticker)
        open_t, close_t = _market_open_close_local_times(ticker)
        cursor_day = last.astimezone(tz).date()
        while len(out) < n:
            if cursor_day.weekday() < 5:
                session_open = pd.Timestamp(datetime.combine(cursor_day, open_t, tzinfo=tz)).tz_convert("UTC")
                session_close = pd.Timestamp(datetime.combine(cursor_day, close_t, tzinfo=tz)).tz_convert("UTC")
                ts = session_open
                while ts < session_close:
                    if ts > last:
                        out.append(ts)
                        if len(out) >= n:
                            return out
                    ts = ts + step
            cursor_day = cursor_day + timedelta(days=1)
    return out


def _roll_back_to_weekday(d: date) -> date:
    # 0=Mon .. 6=Sun
    if d.weekday() == 5:  # Sat
        return d - timedelta(days=1)
    if d.weekday() == 6:  # Sun
        return d - timedelta(days=2)
    return d


def _last_completed_trading_day(ticker: str, *, now_utc: datetime | None = None) -> date:
    """
    Compute the last completed *daily* bar date for the ticker's market.
    - Weekend: roll back to Friday.
    - Weekday before market close: roll back to previous weekday.
    Holiday calendars are intentionally not modeled in this first pass.
    """
    tz = _market_tz_for_ticker(ticker)
    close_t = _market_close_local_time(ticker)

    now = now_utc or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    local = now.astimezone(tz)

    local_d = local.date()
    # Weekend: the latest completed daily bar is Friday, regardless of clock time.
    if local_d.weekday() >= 5:
        return _roll_back_to_weekday(local_d)

    d = local_d
    # Weekday before market close: today's daily candle isn't complete yet.
    if local.time() < close_t:
        d = _roll_back_to_weekday(d - timedelta(days=1))
    return _roll_back_to_weekday(d)


def _inference_start_end_dates(ticker: str, *, lookback_days: int = 800, now_utc: datetime | None = None) -> tuple[str, str]:
    """
    Return (start_iso, end_iso_exclusive) for yfinance download.
    end is set to (last_completed_trading_day + 1) to make the completed day inclusive in practice.
    """
    bar_date = _last_completed_trading_day(ticker, now_utc=now_utc)
    start_d = bar_date - timedelta(days=int(lookback_days))
    end_excl = bar_date + timedelta(days=1)
    return start_d.isoformat(), end_excl.isoformat()


def _yahoo_chart_json(symbol: str, *, interval: str, range_param: str) -> dict[str, Any] | None:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    try:
        r = requests.get(
            url,
            params={"interval": interval, "range": range_param, "includePrePost": "false", "events": "div,split"},
            headers={"User-Agent": _YAHOO_UA},
            timeout=_YAHOO_CHART_TIMEOUT_SEC,
        )
        if r.status_code != 200:
            return None
        return r.json()
    except requests.RequestException:
        return None


def _parse_yahoo_chart_to_df(js: dict[str, Any]) -> pd.DataFrame:
    res = js.get("chart", {}).get("result")
    if not res:
        return pd.DataFrame()
    r0 = res[0]
    ts = r0.get("timestamp") or []
    quote = (r0.get("indicators") or {}).get("quote", [{}])[0]
    if not ts or not quote:
        return pd.DataFrame()
    rows: list[tuple[int, float, float, float, float, float]] = []
    opens = quote.get("open", [])
    highs = quote.get("high", [])
    lows = quote.get("low", [])
    closes = quote.get("close", [])
    vols = quote.get("volume", [])
    n = min(len(ts), len(closes))

    # Keep a continuous time grid by filling missing candles with the previous close.
    # Kronos official predictor expects consistent sequence lengths; yfinance/yahoo may
    # return None-filled holes even if timestamps remain.
    prev_close: float | None = None
    for i in range(n):
        raw_c = closes[i]
        if raw_c is None:
            c = prev_close if prev_close is not None else 0.0
        else:
            c = float(raw_c)

        raw_o = opens[i] if i < len(opens) else None
        raw_h = highs[i] if i < len(highs) else None
        raw_l = lows[i] if i < len(lows) else None
        o = float(raw_o) if raw_o is not None else c
        h = float(raw_h) if raw_h is not None else c
        l = float(raw_l) if raw_l is not None else c
        v_raw = vols[i] if i < len(vols) else 0
        v = float(v_raw or 0.0)
        if not np.isfinite(v):
            v = 0.0

        rows.append((int(ts[i]), o, h, l, c, v))
        prev_close = c

    if not rows:
        return pd.DataFrame()

    idx = [pd.Timestamp(datetime.fromtimestamp(t, tz=timezone.utc)) for (t, *_rest) in rows]
    df = pd.DataFrame(
        {
            "open": [r[1] for r in rows],
            "high": [r[2] for r in rows],
            "low": [r[3] for r in rows],
            "close": [r[4] for r in rows],
            "adj_close": [r[4] for r in rows],  # Yahoo chart doesn't provide adj_close in this payload
            "volume": [r[5] for r in rows],
        },
        index=pd.DatetimeIndex(idx),
    )
    # Keep UTC-aware timestamps all the way to the response to avoid local-time misinterpretation.
    df = df.sort_index()
    df = df[~df.index.duplicated(keep="last")]
    return df


def fetch_ohlcv_yahoo_chart(symbol: str, *, interval: str, range_param: str) -> pd.DataFrame:
    js = _yahoo_chart_json(symbol, interval=interval, range_param=range_param)
    if not js:
        return pd.DataFrame()
    return _parse_yahoo_chart_to_df(js)


def _bars_per_trading_day(df: pd.DataFrame, fallback: int) -> int:
    if df is None or df.empty:
        return fallback
    counts: dict[str, int] = {}
    for ts in pd.DatetimeIndex(pd.to_datetime(df.index)):
        key = ts.tz_convert("Asia/Seoul").strftime("%Y-%m-%d") if ts.tzinfo else ts.strftime("%Y-%m-%d")
        counts[key] = counts.get(key, 0) + 1
    vals = sorted(v for v in counts.values() if v > 0)
    if len(vals) < 3:
        return fallback
    mid = len(vals) // 2
    median = int(round((vals[mid - 1] + vals[mid]) / 2)) if len(vals) % 2 == 0 else int(vals[mid])
    return max(1, median)


def _log_kronos_fetch(kind: str, ticker: str, chosen_symbol: str, df: pd.DataFrame, fetch_meta: dict[str, Any], bars_per_day: int, forecast_days: int) -> None:
    try:
        last_ts = pd.Timestamp(df.index[-1]).to_pydatetime().isoformat() if len(df) else "n/a"
        print(
            "[KronosFetch]",
            f"kind={kind}",
            f"ticker={ticker}",
            f"chosen_symbol={chosen_symbol}",
            f"source_interval={fetch_meta.get('source_interval')}",
            f"range={fetch_meta.get('range_param')}",
            f"resample={fetch_meta.get('resample_rule')}",
            f"rows={len(df)}",
            f"bars_per_day={bars_per_day}",
            f"history_days={_KRONOS_HISTORY_DAYS}",
            f"forecast_days={forecast_days}",
            f"history_bars={_KRONOS_HISTORY_DAYS * bars_per_day}",
            f"forecast_bars={forecast_days * bars_per_day}",
            f"last_ts={last_ts}",
            f"kr_market={fetch_meta.get('kr_resolved_market')}",
            f"kr_resolution={fetch_meta.get('kr_resolution_source')}",
        )
        attempts = fetch_meta.get("attempts") or []
        if attempts:
            print("[KronosFetchAttempts]", f"ticker={ticker}", "attempts=", attempts)
    except Exception:
        return


def _yahoo_symbol_looks_valid(symbol: str) -> bool:
    js = _yahoo_chart_json(symbol, interval="1d", range_param="5d")
    if not js:
        return False
    res = js.get("chart", {}).get("result")
    if not res:
        return False
    returned = ((res[0].get("meta") or {}).get("symbol") or "").upper()
    # If meta.symbol is missing, still treat as valid if we have timestamps/quotes.
    if returned and returned != symbol.upper():
        return False
    df = _parse_yahoo_chart_to_df(js)
    return not df.empty


def _kr_market_from_exchange_kor(label: str | None) -> str | None:
    """Naver polling `stockExchangeType.nameKor` → KOSPI / KOSDAQ."""
    if not label:
        return None
    s = str(label).strip()
    if "코스닥" in s or "코넥스" in s:
        return "KOSDAQ"
    if "코스피" in s:
        return "KOSPI"
    return None


def _kr_yahoo_symbol_from_yahoo_search(code: str) -> str | None:
    """Yahoo finance/search: first quote whose symbol is this 6-digit code + .KS/.KQ."""
    c = code.zfill(6)
    url = "https://query2.finance.yahoo.com/v1/finance/search"
    try:
        r = requests.get(
            url,
            params={"q": c, "quotesCount": 25, "newsCount": 0},
            headers={"User-Agent": _YAHOO_UA},
            timeout=_YAHOO_SEARCH_TIMEOUT_SEC,
        )
        if r.status_code != 200:
            return None
        js = r.json()
    except requests.RequestException:
        return None
    for qu in js.get("quotes") or []:
        sym = (qu.get("symbol") or "").strip().upper()
        if not sym.endswith(".KS") and not sym.endswith(".KQ"):
            continue
        base = sym.split(".")[0].zfill(6)
        if base == c:
            return sym
    return None


def _resolve_kr_yahoo_symbol(code: str) -> tuple[str, str, str] | None:
    """
    Map a bare 6-digit KR code to the single Yahoo listing symbol.
    Order: Naver listing (코스피/코스닥) → Yahoo search → chart meta validation (.KS/.KQ).
    """
    c = code.zfill(6)
    hit = _KR_YAHOO_RESOLVE_CACHE.get(c)
    if hit:
        return hit

    if fetch_naver_mobile_enrichment is not None:
        try:
            mob = fetch_naver_mobile_enrichment(c)
            mk = _kr_market_from_exchange_kor(mob.exchange_kor)
            if mk == "KOSDAQ":
                sym = f"{c}.KQ"
                if _yahoo_symbol_looks_valid(sym):
                    tup = (sym, "KOSDAQ", "naver")
                    _KR_YAHOO_RESOLVE_CACHE[c] = tup
                    return tup
            elif mk == "KOSPI":
                sym = f"{c}.KS"
                if _yahoo_symbol_looks_valid(sym):
                    tup = (sym, "KOSPI", "naver")
                    _KR_YAHOO_RESOLVE_CACHE[c] = tup
                    return tup
        except Exception:
            pass

    sr = _kr_yahoo_symbol_from_yahoo_search(c)
    if sr and _yahoo_symbol_looks_valid(sr):
        mk = "KOSDAQ" if sr.endswith(".KQ") else "KOSPI"
        tup = (sr, mk, "yahoo_search")
        _KR_YAHOO_RESOLVE_CACHE[c] = tup
        return tup

    for suf in (".KS", ".KQ"):
        sym = f"{c}{suf}"
        if _yahoo_symbol_looks_valid(sym):
            mk = "KOSPI" if suf == ".KS" else "KOSDAQ"
            tup = (sym, mk, "yahoo_chart_probe")
            _KR_YAHOO_RESOLVE_CACHE[c] = tup
            return tup
    return None


def fetch_ohlcv_yahoo_chart_with_fallback(symbol: str, *, interval: str, range_params: list[str]) -> pd.DataFrame:
    for rp in range_params:
        df = fetch_ohlcv_yahoo_chart(symbol, interval=interval, range_param=rp)
        if df is not None and not df.empty:
            return df
    return pd.DataFrame()


def _resample_intraday_ohlcv_keep_tz(ohlcv: pd.DataFrame, rule: str) -> pd.DataFrame:
    df = ohlcv.copy()
    idx = pd.DatetimeIndex(pd.to_datetime(df.index))
    df.index = idx
    agg = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "adj_close": "last",
        "volume": "sum",
    }
    out = df.resample(rule).agg(agg).dropna(subset=["open", "high", "low", "close", "adj_close"])
    out = out[out["volume"].notna()].copy()
    return out


def _fetch_kronos_context_ohlcv(
    ticker: str,
    *,
    target_interval: str,
    expected_delta: pd.Timedelta,
    need: int,
) -> tuple[pd.DataFrame, str, dict[str, Any]]:
    """
    Keep context length fixed while expanding the input calendar window dynamically.
    For KR/KQ, the market has fewer bars/day, so we may need a wider date window
    or a finer source interval (e.g. 15m -> 30m) to reach the target context bar count.
    """
    attempts_meta: list[str] = []
    best_short: tuple[pd.DataFrame, str, dict[str, Any]] | None = None
    best_short_len = 0
    candidates, kr_meta = _kr_market_symbols_and_meta(ticker)

    def _interval_to_delta(interval: str) -> pd.Timedelta:
        s = interval.strip().lower()
        if s.endswith("m"):
            return pd.Timedelta(minutes=int(s[:-1]))
        if s.endswith("h"):
            return pd.Timedelta(hours=int(s[:-1]))
        if s.endswith("d"):
            return pd.Timedelta(days=int(s[:-1]))
        return expected_delta

    def _try(interval: str, ranges: list[str], *, resample_rule: str | None = None) -> tuple[pd.DataFrame, str, dict[str, Any]] | None:
        nonlocal best_short, best_short_len
        for sym in candidates:
            for rp in ranges:
                df = fetch_ohlcv_yahoo_chart(sym, interval=interval, range_param=rp)
                if df is None or df.empty:
                    attempts_meta.append(f"{sym}:{interval}:{rp}:empty")
                    continue
                if resample_rule:
                    df = _resample_intraday_ohlcv_keep_tz(df, resample_rule)
                validate_delta = expected_delta if resample_rule else _interval_to_delta(interval)
                if not _validate_intraday_cadence(df, validate_delta):
                    attempts_meta.append(f"{sym}:{interval}:{rp}:bad_cadence")
                    continue
                if len(df) < need:
                    attempts_meta.append(f"{sym}:{interval}:{rp}:short({len(df)})")
                    if len(df) > best_short_len:
                        best_short_len = int(len(df))
                        best_short = (
                            df.sort_index(),
                            sym,
                            {
                                "source_interval": interval,
                                "range_param": rp,
                                "resample_rule": resample_rule,
                                "attempts": attempts_meta[-12:],
                                **kr_meta,
                            },
                        )
                    continue
                return (
                    df.sort_index().tail(need),
                    sym,
                    {
                        "source_interval": interval,
                        "range_param": rp,
                        "resample_rule": resample_rule,
                        "attempts": attempts_meta[-12:],
                        **kr_meta,
                    },
                )
        return None

    if target_interval == "30m":
        # Short Kronos: prefer native 30m, then resample 15m/5m to 30m.
        # Keep ladders compact to avoid long waits on unsupported large intraday ranges.
        hit = _try("30m", ["60d", "30d", "14d", "7d"])
        if hit:
            return hit
        hit = _try("15m", ["60d", "30d"], resample_rule="30min")
        if hit:
            return hit
        hit = _try("5m", ["60d", "30d", "7d"], resample_rule="30min")
        if hit:
            return hit
        # Final compatibility fallback: use raw 5m sequence when 30m-resampled context
        # cannot reach `need` (common on symbols with sparse intraday history).
        hit = _try("5m", ["60d", "30d", "7d"])
        if hit:
            return hit
    elif target_interval == "15m":
        # Yahoo Chart rejects 15m ranges longer than 60d. Start with the
        # longest supported range so normal success does not emit noisy failures.
        hit = _try("15m", ["60d", "30d", "14d"])
        if hit:
            return hit
        hit = _try("5m", ["60d", "30d", "7d"], resample_rule="15min")
        if hit:
            return hit
    elif target_interval == "5m":
        # Yahoo Chart supports 5m only on recent intraday ranges; 60d is enough
        # for the 22 trading-day context on normal US/KR sessions.
        hit = _try("5m", ["60d", "30d", "14d", "7d"])
        if hit:
            return hit
    elif target_interval == "60m":
        # 1h context for ~120 trading days needs a wide calendar window (~6–8 bars/day * 120).
        hit = _try("60m", ["2y", "1y", "6mo", "3mo", "60d", "30d", "14d"])
        if hit:
            return hit
        # Fallback: resample 30m → 1h when native 1h is short or unavailable.
        hit = _try("30m", ["2y", "1y", "6mo", "60d", "30d"], resample_rule="1h")
        if hit:
            return hit

    # Graceful degradation: if strict context length can't be met, still run Kronos with
    # the longest validated sequence to avoid hard 500s on sparse-history symbols.
    if best_short is not None and best_short_len >= int(_KRONOS_MIN_CONTEXT_BARS):
        df_short, sym_short, meta_short = best_short
        meta = {
            **meta_short,
            "context_degraded": True,
            "requested_context_bars": int(need),
            "selected_context_bars": int(best_short_len),
            "min_context_bars": int(_KRONOS_MIN_CONTEXT_BARS),
        }
        return (df_short.tail(best_short_len), sym_short, meta)

    raise ValueError(f"Failed to fetch enough {target_interval} candles for {ticker}. attempts={attempts_meta[-12:]}")


def _fetch_kronos_daily_context_ohlcv(
    ticker: str,
    *,
    need: int,
) -> tuple[pd.DataFrame, str, dict[str, Any]]:
    """
    Fetch daily candles for swing-horizon prediction.
    We keep timestamps UTC-aware (from Yahoo chart) but the Kronos predictor will
    convert them to the market's local timezone for TemporalEmbedding.
    """
    attempts_meta: list[str] = []
    candidates, kr_meta = _kr_market_symbols_and_meta(ticker)

    for sym in candidates:
        for rp in ["5y", "2y", "1y", "6mo", "3mo"]:
            df = fetch_ohlcv_yahoo_chart(sym, interval="1d", range_param=rp)
            if df is None or df.empty:
                attempts_meta.append(f"{sym}:1d:{rp}:empty")
                continue
            # Basic cadence sanity: daily bars should have ~1d median spacing.
            if not _validate_intraday_cadence(df, pd.Timedelta(days=1)):
                attempts_meta.append(f"{sym}:1d:{rp}:bad_cadence")
                continue
            if len(df) < need:
                attempts_meta.append(f"{sym}:1d:{rp}:short({len(df)})")
                continue
            return (
                df.sort_index().tail(need),
                sym,
                {
                    "source_interval": "1d",
                    "range_param": rp,
                    "resample_rule": None,
                    "attempts": attempts_meta[-12:],
                    **kr_meta,
                },
            )

    raise ValueError(f"Failed to fetch enough 1d candles for {ticker}. attempts={attempts_meta[-12:]}")


def _validate_intraday_cadence(df: pd.DataFrame, expected: pd.Timedelta) -> bool:
    """
    yfinance may silently return coarser candles (e.g. daily) even when an intraday
    interval was requested. We treat that as a fetch failure so we can try the next
    symbol candidate (e.g. .KS vs .KQ).
    """
    if df is None or df.empty:
        return False
    idx = pd.DatetimeIndex(pd.to_datetime(df.index))
    if len(idx) < 3:
        return False
    deltas = pd.Series(idx).diff().dropna()
    if deltas.empty:
        return False
    median = deltas.median()
    if not isinstance(median, pd.Timedelta):
        return False
    # Require the median cadence to be close to the expected cadence.
    # This filters out silent fallbacks to daily candles.
    return (expected * 0.75) <= median <= (expected * 1.25)


def _resample_ohlcv(ohlcv: pd.DataFrame, rule: str) -> pd.DataFrame:
    df = ohlcv.copy()
    df.index = pd.to_datetime(df.index).tz_localize(None)
    agg = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "adj_close": "last",
        "volume": "sum",
    }
    out = df.resample(rule).agg(agg).dropna(subset=["open", "high", "low", "close", "adj_close"])
    out = out[out["volume"].notna()].copy()
    return out


def _action_label(action_index: int) -> str:
    mapping = {
        0: "sell",
        1: "hold",
        2: "buy",
    }
    return mapping.get(action_index, "hold")


def _is_kr_numeric_ticker(ticker: str) -> bool:
    base = ticker.strip().upper().replace(".KS", "").replace(".KQ", "")
    return bool(re.fullmatch(r"\d{1,6}", base))


def _kr_base_code(ticker: str) -> str:
    base = ticker.strip().upper().replace(".KS", "").replace(".KQ", "")
    return base.zfill(6)


def _model_ticker_candidates(ticker: str) -> list[str]:
    t = ticker.strip().upper()
    out = [t]
    if _is_kr_numeric_ticker(t):
        base = _kr_base_code(t)
        out.extend([base, f"{base}.KS", f"{base}.KQ"])
    # preserve order while removing duplicates
    seen: set[str] = set()
    dedup: list[str] = []
    for x in out:
        if x not in seen:
            seen.add(x)
            dedup.append(x)
    return dedup


def _safe_ticker_for_filename(ticker: str) -> str:
    t = ticker.strip().upper()
    return "".join([c if c.isalnum() else "_" for c in t]) or "TICKER"


def _xgb_unified_paths_for_region(region: str) -> tuple[Path, Path, Path | None, Path | None, Path | None, Path | None]:
    artifacts = Path(__file__).resolve().parent / "artifacts"
    prof = (os.getenv("SECTOR_MODEL_PROFILE") or "markets").strip().lower()
    tag = ppo_tag_for_profile(prof, "us" if region == "us" else "kr")
    model, meta, _oof, q10, q25, q75, q90 = xgb_filenames_for_tag(tag)
    return (
        artifacts / model,
        artifacts / meta,
        artifacts / q10,
        artifacts / q25,
        artifacts / q75,
        artifacts / q90,
    )


class _XgbMeanEnsembleBooster:
    """
    Mean prediction across several XGBoost JSON boosters (purged-CV fold models).

    Matches ``xgb_unified.backfill_unified_xgb_probabilities(..., mode="inference_full")``:
    live inference must not use only ``model_file`` (full-data retrain) when fold
    ensemble artifacts are present, or outputs diverge from OOF / SQLite backfill.
    """

    __slots__ = ("_boosters",)

    def __init__(self, boosters: list[Any]):
        if not boosters:
            raise ValueError("ensemble requires at least one booster")
        self._boosters = boosters

    def predict(self, dmat: Any) -> Any:
        stacked = np.vstack([np.asarray(b.predict(dmat), dtype=float) for b in self._boosters])
        return np.mean(stacked, axis=0)

    def get_score(self, importance_type: str = "gain") -> dict[str, Any]:
        return self._boosters[0].get_score(importance_type=importance_type) or {}


def _resolved_artifact_path(artifacts: Path, rel: str) -> Path:
    p = Path(rel.strip())
    return p if p.is_absolute() else (artifacts / p)


def load_xgb_for_ticker(ticker: str) -> tuple[Any, Any | None, Any | None, Any | None, Any | None, list[str]]:
    """
    Load unified regional XGBoost Booster(s) + feature order meta.
    Region selection matches PPO (infer_ppo_market_region).

    When ``ensemble_models`` in the meta JSON lists fold boosters and all files exist,
    regression and (if present) fold quantile boosters are loaded as **means across folds**,
    consistent with ``xgb_unified.backfill_unified_xgb_probabilities(..., mode="inference_full")``.
    Otherwise falls back to ``model_file`` and path-based Q10/Q25/Q75/Q90 files.
    """
    t = ticker.strip().upper()
    region = infer_ppo_market_region(t)
    model_path, meta_path, q10_path, q25_path, q75_path, q90_path = _xgb_unified_paths_for_region(region)
    artifacts = _artifacts_dir()
    try:
        raw_meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
        meta = raw_meta if isinstance(raw_meta, dict) else {}
    except OSError:
        meta = {}
    except Exception:
        meta = {}

    model_file = str(meta.get("model_file") or "").strip()
    resolved_model_path = _resolved_artifact_path(artifacts, model_file) if model_file else model_path
    if not resolved_model_path.is_absolute():
        resolved_model_path = artifacts / resolved_model_path

    ensemble_rel = [str(x).strip() for x in (meta.get("ensemble_models") or []) if str(x).strip()]
    ensemble_paths = [_resolved_artifact_path(artifacts, rel) for rel in ensemble_rel]
    use_ensemble = bool(ensemble_paths) and all(p.is_file() for p in ensemble_paths)

    sig_paths: list[Path] = list(ensemble_paths) if use_ensemble else [resolved_model_path]
    try:
        artifact_sig = "_".join(str(int(p.stat().st_mtime)) for p in sig_paths) + f"_{int(meta_path.stat().st_mtime)}"
    except OSError:
        artifact_sig = "0_0"
    cache_key = f"__XGB_REG__{region}__{artifact_sig}"
    q10_key = f"__XGB_Q10__{region}__{artifact_sig}"
    q25_key = f"__XGB_Q25__{region}__{artifact_sig}"
    q75_key = f"__XGB_Q75__{region}__{artifact_sig}"
    q90_key = f"__XGB_Q90__{region}__{artifact_sig}"
    meta_key = f"__XGB_META__{region}__{artifact_sig}"
    if cache_key in _XGB_CACHE and meta_key in _XGB_META_CACHE:
        return (
            _XGB_CACHE[cache_key],
            _XGB_CACHE.get(q10_key),
            _XGB_CACHE.get(q25_key),
            _XGB_CACHE.get(q75_key),
            _XGB_CACHE.get(q90_key),
            _XGB_META_CACHE[meta_key],
        )

    try:
        import xgboost as xgb  # optional dependency
    except Exception as exc:
        raise FileNotFoundError(f"xgboost not installed: {exc}") from exc

    if not meta_path.is_file():
        raise FileNotFoundError(
            f"Unified XGB missing for region={region}: expected {meta_path.name} under {_artifacts_dir()}"
        )
    if not use_ensemble and not resolved_model_path.is_file():
        raise FileNotFoundError(
            f"Unified XGB missing for region={region}: expected {resolved_model_path.name} and {meta_path.name} under {_artifacts_dir()}"
        )

    _XGB_METAINFO_CACHE[meta_key] = meta if isinstance(meta, dict) else {}
    cols = list(meta.get("feature_names") or [])
    if not cols:
        raise FileNotFoundError(f"Unified XGB meta has no feature_names: {meta_path.name}")

    if use_ensemble:
        fold_boosters: list[Any] = []
        for p in ensemble_paths:
            b = xgb.Booster()
            b.load_model(str(p))
            fold_boosters.append(b)
        reg: Any = _XgbMeanEnsembleBooster(fold_boosters)
    else:
        reg = xgb.Booster()
        reg.load_model(str(resolved_model_path))
    _XGB_CACHE[cache_key] = reg
    _XGB_META_CACHE[meta_key] = cols

    q10_booster = None
    q25_booster = None
    q75_booster = None
    q90_booster = None

    n_fold = len(ensemble_paths) if use_ensemble else 0
    q10_rels = [str(x).strip() for x in (meta.get("ensemble_models_q10") or []) if str(x).strip()]
    q90_rels = [str(x).strip() for x in (meta.get("ensemble_models_q90") or []) if str(x).strip()]
    q10_ens_paths = [_resolved_artifact_path(artifacts, rel) for rel in q10_rels]
    q90_ens_paths = [_resolved_artifact_path(artifacts, rel) for rel in q90_rels]
    use_q_ensemble = (
        use_ensemble
        and n_fold > 0
        and len(q10_rels) == n_fold
        and len(q90_rels) == n_fold
        and all(p.is_file() for p in q10_ens_paths)
        and all(p.is_file() for p in q90_ens_paths)
    )
    try:
        if use_q_ensemble:
            b10 = []
            for p in q10_ens_paths:
                b = xgb.Booster()
                b.load_model(str(p))
                b10.append(b)
            q10_booster = _XgbMeanEnsembleBooster(b10)
            _XGB_CACHE[q10_key] = q10_booster
        elif q10_path is not None and q10_path.is_file():
            q10_booster = xgb.Booster()
            q10_booster.load_model(str(q10_path))
            _XGB_CACHE[q10_key] = q10_booster
    except Exception:
        q10_booster = None
    try:
        if q25_path is not None and q25_path.is_file():
            q25_booster = xgb.Booster()
            q25_booster.load_model(str(q25_path))
            _XGB_CACHE[q25_key] = q25_booster
    except Exception:
        q25_booster = None
    try:
        if q75_path is not None and q75_path.is_file():
            q75_booster = xgb.Booster()
            q75_booster.load_model(str(q75_path))
            _XGB_CACHE[q75_key] = q75_booster
    except Exception:
        q75_booster = None
    try:
        if use_q_ensemble:
            b90 = []
            for p in q90_ens_paths:
                b = xgb.Booster()
                b.load_model(str(p))
                b90.append(b)
            q90_booster = _XgbMeanEnsembleBooster(b90)
            _XGB_CACHE[q90_key] = q90_booster
        elif q90_path is not None and q90_path.is_file():
            q90_booster = xgb.Booster()
            q90_booster.load_model(str(q90_path))
            _XGB_CACHE[q90_key] = q90_booster
    except Exception:
        q90_booster = None

    return reg, q10_booster, q25_booster, q75_booster, q90_booster, cols


def load_xgb_metainfo_for_ticker(ticker: str) -> dict[str, Any]:
    """
    Return the unified XGB meta JSON dict for the ticker's region.
    Safe: returns {} on failure.
    """
    t = ticker.strip().upper()
    region = infer_ppo_market_region(t)
    _model_path, meta_path, _q10, _q25, _q75, _q90 = _xgb_unified_paths_for_region(region)
    try:
        artifact_sig = str(int(meta_path.stat().st_mtime))
    except OSError:
        artifact_sig = "0"
    meta_key = f"__XGB_METAINFO__{region}__{artifact_sig}"
    if meta_key in _XGB_METAINFO_CACHE:
        return _XGB_METAINFO_CACHE[meta_key]
    try:
        if not meta_path.is_file():
            return {}
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if not isinstance(meta, dict):
            meta = {}
        _XGB_METAINFO_CACHE[meta_key] = meta
        return meta
    except Exception:
        return {}


def _xgb_feature_columns_from_aligned(aligned: pd.DataFrame, allowlist: list[str] | None) -> list[str]:
    if allowlist:
        return [c for c in allowlist if c in aligned.columns]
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
        "target_10d_up",
        "target_5d_ret",
        "target_5d_up",
        "xgb_prob_10d",
        "xgb_prob_5d",
        "xgb_mu_5d",
        "xgb_sigma_5d",
        # News disabled
        "news_sentiment_score",
        "news_impact_magnitude",
        "news_urgency",
        "news_sentiment_ma3",
    }
    return [
        c
        for c in aligned.columns
        if c not in exclude and not str(c).endswith("_label") and pd.api.types.is_numeric_dtype(aligned[c])
    ]


def _norm_cdf(x: float) -> float:
    # Abramowitz-Stegun approximation (good enough for UI probability mapping).
    z = float(x)
    t = 1.0 / (1.0 + 0.2316419 * abs(z))
    d = 0.3989423 * np.exp(-z * z / 2.0)
    p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))))
    cdf = 1.0 - p
    return float(cdf if z >= 0 else 1.0 - cdf)


def _xgb_sigma_from_meta(ticker: str) -> float | None:
    meta = load_xgb_metainfo_for_ticker(ticker)
    try:
        sigma = float(meta.get("oof_residual_sigma", np.nan))
    except Exception:
        return None
    if not np.isfinite(sigma) or sigma <= 1e-9:
        return None
    return sigma


def _xgb_effective_sigma_for_probability(
    ticker: str, p10: float | None, p90: float | None
) -> float | None:
    """
    Prefer dynamic spread (p90-p10) / (2 * z_0.9) when quantiles are valid;
    otherwise fall back to global OOF residual sigma from meta.
    """
    meta = load_xgb_metainfo_for_ticker(ticker)
    try:
        floor = float(meta.get("dynamic_sigma_floor", 1e-9))
    except Exception:
        floor = 1e-9
    if not np.isfinite(floor) or floor <= 0:
        floor = 1e-9
    if (
        p10 is not None
        and p90 is not None
        and np.isfinite(p10)
        and np.isfinite(p90)
        and float(p90) > float(p10)
    ):
        raw = (float(p90) - float(p10)) / float(P10_P90_WIDTH_Z)
        if np.isfinite(raw):
            return float(max(raw, floor))
    return _xgb_sigma_from_meta(ticker)


def _xgb_probability_from_distribution(mu: float, *, sigma: float | None, threshold: float) -> float:
    if sigma is not None and np.isfinite(sigma) and sigma > 1e-9:
        return float(np.clip(1.0 - _norm_cdf((float(threshold) - float(mu)) / float(sigma)), 0.0, 1.0))
    return float(np.clip(1.0 / (1.0 + np.exp(-(float(mu) - float(threshold)) * 18.0)), 0.0, 1.0))


def _xgb_predict_regression_and_importance(
    aligned: pd.DataFrame, *, ticker: str
) -> tuple[float, float | None, float | None, float | None, float | None, list[FeatureImportanceItem]]:
    """
    Predict model-horizon forward return (continuous) with optional quantile interval, plus gain top features.
    Robust fallback: (0.0, None, None, []).
    """
    try:
        import xgboost as xgb  # optional dependency
    except Exception:
        return 0.0, None, None, None, None, []

    try:
        reg, q10, q25, q75, q90, cols_all = load_xgb_for_ticker(ticker)
        meta_inf = load_xgb_metainfo_for_ticker(ticker)
        cols = _xgb_feature_columns_from_aligned(aligned, cols_all)
        if not cols:
            return 0.0, None, None, None, None, []
        last = aligned.iloc[-1]
        # Enforce unified feature order; missing columns are filled with 0.0.
        x = (
            pd.to_numeric(last.reindex(cols_all), errors="coerce")
            .fillna(0.0)
            .astype(float)
            .to_numpy()
            .reshape(1, -1)
        )
        # Unified boosters are saved from numpy matrices, so they may not carry
        # feature names. Keep the column order from meta, but avoid name checks.
        dmat = xgb.DMatrix(x)
        is_clf = str(meta_inf.get("model_type", "")).strip() == "binary_classification"
        if is_clf:
            margin = float(np.asarray(reg.predict(dmat), dtype=float).ravel()[0])
            prob_pos = float(1.0 / (1.0 + np.exp(-np.clip(margin, -30.0, 30.0))))
            score = reg.get_score(importance_type="gain") or {}
            mapped: list[tuple[str, float]] = []
            for k, v in score.items():
                name = k
                if k.startswith("f") and k[1:].isdigit():
                    i = int(k[1:])
                    if 0 <= i < len(cols_all):
                        name = cols_all[i]
                try:
                    mapped.append((str(name), float(v)))
                except Exception:
                    continue
            mapped.sort(key=lambda t: t[1], reverse=True)
            top = mapped[:3]
            denom = sum(w for _n, w in top) or 1.0
            imp = [FeatureImportanceItem(feature_name=n, weight=float(w / denom)) for n, w in top]
            return prob_pos, None, None, None, None, imp
        try:
            target_scale = float(meta_inf.get("target_scale", 1.0)) or 1.0
        except Exception:
            target_scale = 1.0
        if not np.isfinite(target_scale) or target_scale <= 0:
            target_scale = 1.0
        mu = float(reg.predict(dmat)[0]) / target_scale
        try:
            p10 = float(q10.predict(dmat)[0]) / target_scale if q10 is not None else None
        except Exception:
            p10 = None
        try:
            p25 = float(q25.predict(dmat)[0]) / target_scale if q25 is not None else None
        except Exception:
            p25 = None
        try:
            p75 = float(q75.predict(dmat)[0]) / target_scale if q75 is not None else None
        except Exception:
            p75 = None
        try:
            p90 = float(q90.predict(dmat)[0]) / target_scale if q90 is not None else None
        except Exception:
            p90 = None

        if p10 is None or p25 is None or p75 is None or p90 is None:
            sigma = _xgb_sigma_from_meta(ticker)
            if sigma is not None:
                p10 = p10 if p10 is not None else float(mu - 1.281552 * sigma)
                p25 = p25 if p25 is not None else float(mu - 0.674490 * sigma)
                p75 = p75 if p75 is not None else float(mu + 0.674490 * sigma)
                p90 = p90 if p90 is not None else float(mu + 1.281552 * sigma)

        score = reg.get_score(importance_type="gain") or {}
        # Map f{idx} -> feature name if necessary.
        mapped: list[tuple[str, float]] = []
        for k, v in score.items():
            name = k
            if k.startswith("f") and k[1:].isdigit():
                i = int(k[1:])
                if 0 <= i < len(cols_all):
                    name = cols_all[i]
            try:
                mapped.append((str(name), float(v)))
            except Exception:
                continue
        mapped.sort(key=lambda t: t[1], reverse=True)
        top = mapped[:3]
        denom = sum(w for _n, w in top) or 1.0
        imp = [FeatureImportanceItem(feature_name=n, weight=float(w / denom)) for n, w in top]
        return mu, p10, p25, p75, p90, imp
    except Exception:
        return 0.0, None, None, None, None, []


def _kr_market_symbols_and_meta(ticker: str) -> tuple[list[str], dict[str, Any]]:
    """
    Bare 6-digit KR codes: resolve KOSPI vs KOSDAQ first (Naver listing, then Yahoo search),
    then use that Yahoo symbol as the primary fetch target — not a blind .KS/.KQ ordering.
    """
    t = ticker.strip().upper()
    meta: dict[str, Any] = {}
    if not _is_kr_numeric_ticker(t):
        return [t], meta
    base = _kr_base_code(t)
    if t.endswith(".KS"):
        meta["kr_resolved_market"] = "KOSPI"
        meta["kr_resolution_source"] = "explicit_suffix"
        meta["kr_yahoo_symbol"] = t
        return [t, f"{base}.KQ", base], meta
    if t.endswith(".KQ"):
        meta["kr_resolved_market"] = "KOSDAQ"
        meta["kr_resolution_source"] = "explicit_suffix"
        meta["kr_yahoo_symbol"] = t
        return [t, f"{base}.KS", base], meta

    resolved = _resolve_kr_yahoo_symbol(base)
    if resolved:
        sym, mk, src = resolved
        meta["kr_resolved_market"] = mk
        meta["kr_resolution_source"] = src
        meta["kr_yahoo_symbol"] = sym
        return [sym, base], meta

    meta["kr_resolved_market"] = None
    meta["kr_resolution_source"] = "unresolved_legacy_list"
    return [f"{base}.KS", f"{base}.KQ", base], meta


def _market_symbol_candidates(ticker: str) -> list[str]:
    cands, _ = _kr_market_symbols_and_meta(ticker)
    return cands


def _artifacts_dir() -> Path:
    return Path(__file__).resolve().parent / "artifacts"


def _ppo_model_path_for_region(region: str) -> Path:
    prof = (os.getenv("SECTOR_MODEL_PROFILE") or "markets").strip().lower()
    fn = ppo_model_filename_for_profile(prof, "us" if region == "us" else "kr")
    return _artifacts_dir() / fn


def _r55_cache_key(region: str, model_path: Path) -> str:
    """Include file mtime so a retrained zip invalidates the in-process PPO cache."""
    try:
        mt = int(model_path.stat().st_mtime)
    except OSError:
        mt = 0
    return f"__R55_{region}__{mt}"


def _purge_stale_r55_cache(region: str, keep_key: str) -> None:
    prefix = f"__R55_{region}__"
    for k in list(_MODEL_CACHE.keys()):
        if k.startswith(prefix) and k != keep_key:
            del _MODEL_CACHE[k]


def _expand_state_for_model(
    model: Any,
    state: np.ndarray,
    ticker: str,
    *,
    aligned: pd.DataFrame | None = None,
) -> np.ndarray:
    """Match observation vector to loaded policy: legacy K-dim or flattened frame-stack (N*K)."""
    exp = int(model.observation_space.shape[0])
    k = state_feature_dim()
    stacks = infer_stack_size_from_obs_dim(exp, k)
    if stacks is None:
        # Legacy PPO models (pre abs_* features and without balance ratio) used 24-dim obs.
        try:
            legacy_cols = list(LEGACY_STATE_COLUMNS_V1)
        except Exception:
            legacy_cols = []
        legacy_k = int(len(legacy_cols)) if legacy_cols else 0
        legacy_stacks = infer_stack_size_from_obs_dim(exp, legacy_k) if legacy_k > 0 else None
        if legacy_stacks is None:
            raise ValueError(
                f"Observation dim mismatch: model expects {exp}, feature_dim={k} (not divisible) (ticker={ticker!r})."
            )
        # Build legacy latest-row vector or legacy stacked obs.
        if aligned is None or len(aligned) == 0:
            raise ValueError(
                f"Legacy PPO expects {exp} features (legacy_feature_dim={legacy_k}, stack_frames={legacy_stacks}); "
                f"pass aligned history for {ticker!r}."
            )
        # Ensure required placeholders exist.
        last = aligned.iloc[-1].copy()
        if "portfolio_position" not in last.index:
            last["portfolio_position"] = 0.0
        vec_legacy = last.reindex(legacy_cols).to_numpy(dtype=np.float32)
        vec_legacy = np.nan_to_num(vec_legacy, nan=0.0, posinf=1.0, neginf=-1.0)
        vec_legacy = np.clip(vec_legacy, -1.0, 1.0)
        if legacy_stacks == 1:
            if int(vec_legacy.shape[0]) != exp:
                raise ValueError(
                    f"Legacy observation dim mismatch: built {vec_legacy.shape[0]} != model {exp} (ticker={ticker!r})."
                )
            return vec_legacy.astype(np.float32)
        # For legacy stacked policies, reuse the existing stack builder by temporarily projecting aligned to legacy cols.
        proj = aligned.copy()
        for c in legacy_cols:
            if c not in proj.columns:
                proj[c] = 0.0
        # Build N×K by taking last N rows of legacy columns and flattening C-order.
        ss = int(legacy_stacks)
        tail = proj.iloc[-ss:][legacy_cols].to_numpy(dtype=np.float32)
        tail = np.nan_to_num(tail, nan=0.0, posinf=1.0, neginf=-1.0)
        tail = np.clip(tail, -1.0, 1.0)
        if tail.shape[0] < ss:
            pad = ss - tail.shape[0]
            first = tail[0:1, :] if tail.shape[0] else np.zeros((1, legacy_k), dtype=np.float32)
            tail = np.vstack([np.repeat(first, pad, axis=0), tail])
        flat = np.clip(tail.reshape(-1), -1.0, 1.0).astype(np.float32)
        if int(flat.shape[0]) != exp:
            raise ValueError(
                f"Legacy stacked obs length {flat.shape[0]} != model {exp} (ticker={ticker!r})."
            )
        return flat
    flat = np.asarray(state, dtype=np.float32).reshape(-1)
    if flat.shape[0] == exp:
        return np.clip(flat, -1.0, 1.0).astype(np.float32)
    if stacks == 1:
        if flat.shape[0] != k:
            raise ValueError(
                f"Observation dim mismatch: model expects {exp}, state has {flat.shape[0]} (ticker={ticker!r}). "
                "Retrain PPO or align pipeline STATE_COLUMNS."
            )
        return np.clip(flat, -1.0, 1.0).astype(np.float32)
    if flat.shape[0] == k:
        if aligned is None:
            raise ValueError(
                f"Stacked PPO expects {exp} features ({stacks} frames); pass aligned history for {ticker!r}."
            )
        out = build_flat_stacked_observation(aligned, stacks)
        if int(out.shape[0]) != exp:
            raise ValueError(
                f"Built stacked obs length {out.shape[0]} != model {exp} (ticker={ticker!r})."
            )
        return out
    raise ValueError(
        f"Observation dim mismatch: model expects {exp} (stack_frames={stacks}), state has {flat.shape[0]} "
        f"(ticker={ticker!r}). Retrain PPO with frame stacking or fix inference."
    )


def load_model_for_ticker(ticker: str, explicit_path: str | None = None) -> PPO:
    """Load US55 or KR55 unified PPO from sector membership of the ticker."""
    if PPO is None:  # pragma: no cover
        raise RuntimeError(f"stable_baselines3/torch import failed: {_PPO_IMPORT_ERROR}")
    key = f"{ticker.upper()}::{explicit_path or ''}"
    if key in _MODEL_CACHE:
        return _MODEL_CACHE[key]

    if explicit_path:
        p = Path(explicit_path)
        if not p.exists():
            raise FileNotFoundError(f"Explicit model path not found: {p}")
        model = PPO.load(str(p))
        _MODEL_CACHE[key] = model
        return model

    region = infer_ppo_market_region(ticker)
    model_path = _ppo_model_path_for_region(region)
    prof = (os.getenv("SECTOR_MODEL_PROFILE") or "markets").strip().lower()
    label = ppo_model_filename_for_profile(prof, "us" if region == "us" else "kr")

    if not model_path.is_file():
        raise FileNotFoundError(
            f"Regional PPO not found for {region.upper()} market: expected {label} under {_artifacts_dir()}"
        )

    cache_key = _r55_cache_key(region, model_path)
    _purge_stale_r55_cache(region, cache_key)
    if cache_key in _MODEL_CACHE:
        model = _MODEL_CACHE[cache_key]
    else:
        model = PPO.load(str(model_path))
        _MODEL_CACHE[cache_key] = model
    # Do not cache under per-ticker key: mtime-based region key must be the single source of truth
    # after retraining, otherwise stale PPO instances would be returned forever.
    return model


def _collect_latest_news(ticker: str) -> list[dict[str, Any]]:
    # News features are disabled from the RL/XGB pipeline.
    return []


def _build_news_feature_frame(ticker: str, model_name: str, ollama_url: str) -> pd.DataFrame:
    # News features are disabled. Keep an empty frame for align_and_impute compatibility.
    return pd.DataFrame()


def load_aligned_with_latest_xgb(ticker: str) -> tuple[pd.DataFrame, str]:
    """
    Full aligned daily feature frame with latest-row XGB-derived `xgb_prob_5d` on [-1, 1].
    Shared by legacy single-day inference and swing execution stacking.
    """
    t = ticker.strip().upper()
    start, end = _inference_start_end_dates(t, lookback_days=800)
    fred_api_key = os.getenv("FRED_API_KEY")
    fmp_api_key = os.getenv("FMP_API_KEY")

    ohlcv = None
    last_err: Exception | None = None
    chosen_symbol = t
    for sym in _market_symbol_candidates(t):
        try:
            ohlcv = fetch_ohlcv_yf(sym, start, end)
            chosen_symbol = sym
            break
        except Exception as exc:  # pragma: no cover
            last_err = exc
            continue
    if ohlcv is None:
        raise ValueError(f"Failed to fetch OHLCV for {ticker}: {last_err}")

    tech = compute_technical_features(ohlcv)
    macro = fetch_macro_fred(start, end, fred_api_key)
    fund = fetch_fundamentals_fmp_or_mock(
        ticker=chosen_symbol,
        start=start,
        end=end,
        ohlcv=ohlcv,
        fmp_api_key=fmp_api_key,
        force_mock=not bool(fmp_api_key),
    )
    news = _build_news_feature_frame(t, model_name="", ollama_url="")
    try:
        reg = infer_ppo_market_region(t)
        bench_sym = "SPY" if reg == "us" else "^KS11"
        bench = fetch_ohlcv_yf(bench_sym, start, end)
    except Exception:
        bench = None
    aligned = align_and_impute(
        ticker=t,
        ohlcv=ohlcv,
        tech_df=tech,
        fund_df=fund,
        macro_df=macro,
        news_df=news,
        benchmark_ohlcv=bench,
    )
    if aligned.empty:
        raise ValueError("Aligned state dataframe is empty for inference.")

    last = aligned.iloc[-1].copy()
    if "news_sentiment_ma3" not in last.index:
        last["news_sentiment_ma3"] = float(last.get("news_sentiment_score", 0.0))

    xgb_mu, xgb_p10, xgb_p25, xgb_p75, xgb_p90, _imp = _xgb_predict_regression_and_importance(
        aligned, ticker=t
    )
    try:
        meta_xgb = load_xgb_metainfo_for_ticker(t)
        threshold = float(meta_xgb.get("probability_threshold", 0.005))
        if not np.isfinite(threshold):
            threshold = 0.005
    except Exception:
        meta_xgb = {}
        threshold = 0.005
    is_bin = str(meta_xgb.get("model_type", "")).strip() == "binary_classification"
    if is_bin:
        prob = float(np.clip(xgb_mu, 0.0, 1.0))
        last["xgb_prob_5d"] = float(prob * 2.0 - 1.0)
        eps = 1e-7
        pc = float(np.clip(prob, eps, 1.0 - eps))
        last["xgb_mu_5d"] = float(np.log(pc / (1.0 - pc)))
    else:
        prob = _xgb_probability_from_distribution(
            xgb_mu,
            sigma=_xgb_effective_sigma_for_probability(t, xgb_p10, xgb_p90),
            threshold=threshold,
        )
        last["xgb_prob_5d"] = float(prob * 2.0 - 1.0)
        last["xgb_mu_5d"] = float(xgb_mu)

    aligned = aligned.copy()
    if "xgb_prob_5d" not in aligned.columns:
        if "xgb_prob_10d" in aligned.columns:
            aligned["xgb_prob_5d"] = pd.to_numeric(aligned["xgb_prob_10d"], errors="coerce").fillna(0.0)
        else:
            aligned["xgb_prob_5d"] = 0.0
    if "xgb_mu_5d" not in aligned.columns:
        aligned["xgb_mu_5d"] = 0.0
    aligned.iloc[-1, aligned.columns.get_loc("xgb_prob_5d")] = last["xgb_prob_5d"]
    aligned.iloc[-1, aligned.columns.get_loc("xgb_mu_5d")] = last["xgb_mu_5d"]
    if "news_sentiment_ma3" in last.index and "news_sentiment_ma3" in aligned.columns:
        aligned.iloc[-1, aligned.columns.get_loc("news_sentiment_ma3")] = last["news_sentiment_ma3"]

    asof = str(last["date"])
    return aligned, asof


def build_latest_state_vector(ticker: str) -> tuple[np.ndarray, str]:
    """
    Latest row only: length K = len(STATE_COLUMNS).

    Stacked N×K vectors for MlpPolicy are built in predict_v2 via _expand_state_for_model /
    build_flat_stacked_observation; do not use this helper for that path (no callers today).
    """
    aligned, _asof = load_aligned_with_latest_xgb(ticker)
    last = aligned.iloc[-1]
    vector = last[STATE_COLUMNS].to_numpy(dtype=np.float32)
    vector = np.clip(vector, -1.0, 1.0)
    asof = str(last["date"])
    return vector, asof


def _predict_action_with_probs(model: PPO, state: np.ndarray) -> tuple[int, str, dict[str, float], float]:
    """
    Return (action_index, action_label, prob_map, confidence).

    Continuous PPO models emit a direct buy-confidence score in [0, 1].
    Discrete legacy models fall back to softmax action probabilities.
    """
    action, _ = model.predict(state, deterministic=True)
    if model.action_space.__class__.__name__ == "Box":
        try:
            arr = np.asarray(action, dtype=np.float32).reshape(-1)
            conf = float(np.clip(arr[0], 0.0, 1.0)) if arr.size else 0.0
        except Exception:
            conf = 0.0
        idx = 2 if conf >= 0.5 else 0
        label = _action_label(idx)
        prob_map = {"sell": float(1.0 - conf), "hold": 0.0, "buy": float(conf)}
        return idx, label, prob_map, conf

    try:
        arr = np.asarray(action).reshape(-1)
        idx = int(arr[0]) if arr.size else 1
    except Exception:
        idx = 1
    idx = int(np.clip(idx, 0, 2))
    label = _action_label(idx)

    prob_map: dict[str, float] = {"sell": 0.0, "hold": 0.0, "buy": 0.0}
    conf = 1.0 / 3.0
    try:
        obs_tensor, _ = model.policy.obs_to_tensor(state.reshape(1, -1))
        dist = model.policy.get_distribution(obs_tensor)
        probs = dist.distribution.probs.detach().cpu().numpy().reshape(-1)
        if probs.size >= 3:
            prob_map = {"sell": float(probs[0]), "hold": float(probs[1]), "buy": float(probs[2])}
            conf = float(prob_map.get(label, float(np.max(probs))))
    except Exception:
        prob_map = {"sell": 0.0, "hold": 1.0, "buy": 0.0}
        conf = float(prob_map[label])
    conf = float(np.clip(conf, 0.0, 1.0))
    return idx, label, prob_map, conf


@router.get("/api/predict/v2/{ticker}", response_model=PredictResponse)
def predict_v2(ticker: str):
    t = ticker.strip().upper()
    try:
        model = load_model_for_ticker(ticker=t)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"Failed to load model: {exc}") from exc

    try:
        aligned, asof = load_aligned_with_latest_xgb(t)
        last = aligned.iloc[-1].copy()

        latest_price = None
        for price_col in ("adj_close", "close"):
            if price_col not in last.index:
                continue
            try:
                if pd.notna(last[price_col]):
                    latest_price = float(last[price_col])
                    break
            except Exception:
                continue

        xgb_mu, xgb_p10, xgb_p25, xgb_p75, xgb_p90, xgb_imp = _xgb_predict_regression_and_importance(aligned, ticker=t)
        xgb_meta = load_xgb_metainfo_for_ticker(t)
        xgb_target_kind = str(xgb_meta.get("target_kind") or "") or None
        xgb_benchmark_symbol = str(xgb_meta.get("benchmark_symbol") or "") or None
        try:
            xgb_horizon_days = int(xgb_meta.get("horizon_days"))
        except Exception:
            xgb_horizon_days = None
        try:
            prob_threshold = float(xgb_meta.get("probability_threshold", 0.005))
            if not np.isfinite(prob_threshold):
                prob_threshold = 0.005
        except Exception:
            prob_threshold = 0.005
        is_bin_meta = str(xgb_meta.get("model_type", "")).strip() == "binary_classification"
        if is_bin_meta:
            xgb_prob = float(np.clip(xgb_mu, 0.0, 1.0))
            xgb_sigma = None
            xgb_variance = None
            prob_kind = "Pr(y=1)_binary_5d"
            xgb_return_legacy = float(xgb_prob)
        else:
            xgb_sigma = _xgb_effective_sigma_for_probability(t, xgb_p10, xgb_p90)
            xgb_variance = float(xgb_sigma * xgb_sigma) if xgb_sigma is not None else None
            xgb_prob = _xgb_probability_from_distribution(xgb_mu, sigma=xgb_sigma, threshold=prob_threshold)
            prob_kind = "p(target>=threshold)"
            xgb_return_legacy = float(xgb_mu)

        state = last[STATE_COLUMNS].to_numpy(dtype=np.float32)
        state = np.clip(state, -1.0, 1.0)
        try:
            state = _expand_state_for_model(model, state, t, aligned=aligned)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        try:
            feature_cutoff = str(aligned.iloc[-2]["date"]) if len(aligned) >= 2 else asof
        except Exception:
            feature_cutoff = asof
        action_idx, action_label, prob_map, confidence = _predict_action_with_probs(model, state)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Inference failed: {exc}") from exc

    reg = infer_ppo_market_region(t)
    prof = (os.getenv("SECTOR_MODEL_PROFILE") or "markets").strip().lower()
    ppo_fn = ppo_model_filename_for_profile(prof, "us" if reg == "us" else "kr")
    k_feat = state_feature_dim()
    obs_exp = int(model.observation_space.shape[0])
    stack_n = infer_stack_size_from_obs_dim(obs_exp, k_feat)
    if stack_n is None:
        stack_n = 1
    return PredictResponse(
        ticker=t,
        latest_price=latest_price,
        action_index=action_idx,
        action=action_label,
        action_probabilities=prob_map,
        confidence=confidence,
        xgb_probability=float(xgb_prob),
        xgb_probability_threshold=float(prob_threshold),
        xgb_probability_target_kind=prob_kind,
        xgb_horizon_days=xgb_horizon_days,
        xgb_target_kind=xgb_target_kind,
        xgb_benchmark_symbol=xgb_benchmark_symbol,
        xgb_return_10d=float(xgb_return_legacy),
        xgb_sigma=(float(xgb_sigma) if xgb_sigma is not None else None),
        xgb_variance=xgb_variance,
        xgb_return_p10=(float(xgb_p10) if xgb_p10 is not None else None),
        xgb_return_p25=(float(xgb_p25) if xgb_p25 is not None else None),
        xgb_return_p75=(float(xgb_p75) if xgb_p75 is not None else None),
        xgb_return_p90=(float(xgb_p90) if xgb_p90 is not None else None),
        xgb_feature_importance=xgb_imp,
        state_vector=[float(x) for x in state.tolist()],
        asof_date=asof,
        feature_cutoff_date=feature_cutoff,
        ppo_market=reg,
        ppo_model_filename=ppo_fn,
        ppo_observation_dim=obs_exp,
        ppo_state_feature_dim=k_feat,
        ppo_stack_depth=int(stack_n),
    )


@router.get("/api/predict/kronos/{ticker}", response_model=KronosPredictResponse)
def predict_kronos(ticker: str):
    t = ticker.strip().upper()
    try:
        if KronosPredictor is None:  # pragma: no cover
            raise RuntimeError(f"KronosPredictor import failed: {_KRONOS_IMPORT_ERROR}")
        # Short pipeline: **15m** input (~N trading days), **1h** forecast horizons over `_KRONOS_SHORT_FORECAST_DAYS` trading days.
        fetch_need = int(_KRONOS_SHORT_CONTEXT_TRADING_DAYS) * int(_KRONOS_SHORT_BPD_FETCH_CAP)
        ohlcv_short, chosen_symbol, fetch_meta = _fetch_kronos_context_ohlcv(
            t,
            target_interval="15m",
            expected_delta=pd.Timedelta(minutes=15),
            need=fetch_need,
        )
        if ohlcv_short.empty:
            raise ValueError("Empty OHLCV after tail(context).")
        steps_input = _bars_per_trading_day(ohlcv_short, fallback=26)
        want = int(_KRONOS_SHORT_CONTEXT_TRADING_DAYS) * int(steps_input)
        if len(ohlcv_short) > want:
            ohlcv_short = ohlcv_short.tail(want)
        elif len(ohlcv_short) < want:
            fetch_meta["context_days_degraded"] = True
            fetch_meta["requested_context_days_bars"] = int(want)
            fetch_meta["selected_context_days_bars"] = int(len(ohlcv_short))
        # Forecast horizon uses the same 15m session cadence as the input context.
        steps_forecast = int(steps_input)

        ctx_len = int(len(ohlcv_short))
        # Historic window for UI: hard-fixed last ~5 sessions at **15m** resolution.
        hist_need = _KRONOS_HISTORY_DAYS * steps_input
        hist = ohlcv_short.tail(min(hist_need + 1, len(ohlcv_short)))
        hist_close = (hist["adj_close"] if "adj_close" in hist.columns else hist["close"]).astype(float)
        history = [{"ts": pd.Timestamp(ts).to_pydatetime().isoformat(), "close": float(v)} for ts, v in hist_close.items()]

        predictor = KronosPredictor(
            context_length=ctx_len,
            horizon_days=_KRONOS_SHORT_FORECAST_DAYS,
            steps_per_day=steps_forecast,
        )
        last_ts = pd.to_datetime(ohlcv_short.index[-1])
        expected_pred_len = int(_KRONOS_SHORT_FORECAST_DAYS) * int(steps_forecast)
        forecast_timestamps_dt = _generate_session_future_timestamps(
            t,
            pd.Timestamp(last_ts),
            periods=expected_pred_len,
            step=pd.Timedelta(minutes=15),
        )
        res = predictor.predict(
            ohlcv_short,
            ticker=t,
            forecast_timestamps=forecast_timestamps_dt,
        )
        try:
            cadence_min = int(pd.Series(pd.DatetimeIndex(ohlcv_short.index)).diff().dropna().median().total_seconds() / 60)
        except Exception:
            cadence_min = None
        res.get("metrics", {}).update(
            {
                "data_source": "yahoo_chart",
                "chosen_symbol": chosen_symbol or t,
                "input_rows": int(len(ohlcv_short)),
                "input_last_ts": pd.Timestamp(ohlcv_short.index[-1]).to_pydatetime().isoformat(),
                "input_cadence_minutes": cadence_min,
                "input_steps_per_day": int(steps_input),
                "forecast_steps_per_day": int(steps_forecast),
                "forecast_horizon_minutes_per_step": 15,
                "forecast_calendar": _market_calendar_name_for_ticker(t),
                "forecast_calendar_mode": "pandas_market_calendars" if mcal is not None else "weekday_fallback",
                "input_source_interval": fetch_meta.get("source_interval"),
                "input_range_param": fetch_meta.get("range_param"),
                "input_resample_rule": fetch_meta.get("resample_rule"),
                "fetch_attempts": fetch_meta.get("attempts", []),
                "chart_history_days": _KRONOS_HISTORY_DAYS,
                "chart_forecast_days": _KRONOS_SHORT_FORECAST_DAYS,
                "kr_resolved_market": fetch_meta.get("kr_resolved_market"),
                "kr_resolution_source": fetch_meta.get("kr_resolution_source"),
                "context_degraded": bool(fetch_meta.get("context_degraded", False)),
                "requested_context_bars": fetch_meta.get("requested_context_bars"),
                "selected_context_bars": fetch_meta.get("selected_context_bars"),
                "context_trading_days_target": int(_KRONOS_SHORT_CONTEXT_TRADING_DAYS),
                "context_days_degraded": bool(fetch_meta.get("context_days_degraded", False)),
                "context_days_requested_bars": fetch_meta.get("requested_context_days_bars"),
                "context_days_selected_bars": fetch_meta.get("selected_context_days_bars"),
            }
        )
        _log_kronos_fetch(
            "short",
            t,
            chosen_symbol or t,
            ohlcv_short,
            fetch_meta,
            int(steps_input),
            _KRONOS_SHORT_FORECAST_DAYS,
        )
        
        asof = pd.Timestamp(ohlcv_short.index[-1]).to_pydatetime().isoformat()
        # Forecast timestamps align exactly with the session-aware timestamps fed to Kronos.
        forecast_timestamps = [
            pd.Timestamp(ts).to_pydatetime().isoformat()
            for ts in forecast_timestamps_dt[: int(res["prediction_length"])]
        ]
        
        return KronosPredictResponse(
            ticker=t,
            asof_date=asof,
            prediction_length=res["prediction_length"],
            fan_chart=res["fan_chart"],
            metrics=res["metrics"],
            history=history,
            forecast_timestamps=forecast_timestamps,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Kronos Inference failed: {exc}") from exc


@router.get("/api/predict/kronos_5m_1d/{ticker}", response_model=KronosPredictResponse)
def predict_kronos_5m_1d(ticker: str):
    """
    Ultra-short Kronos:
      - input: native 5m candles, last 22 trading days
      - forecast: next 1 trading day at the same 5m session cadence
      - chart: previous 3 trading days connected to the forecast from T
    """
    t = ticker.strip().upper()
    try:
        if KronosPredictor is None:  # pragma: no cover
            raise RuntimeError(f"KronosPredictor import failed: {_KRONOS_IMPORT_ERROR}")
        fetch_need = int(_KRONOS_5M_CONTEXT_TRADING_DAYS) * int(_KRONOS_5M_BPD_FETCH_CAP)
        ohlcv_5m, chosen_symbol, fetch_meta = _fetch_kronos_context_ohlcv(
            t,
            target_interval="5m",
            expected_delta=pd.Timedelta(minutes=5),
            need=fetch_need,
        )
        if ohlcv_5m.empty:
            raise ValueError("Empty OHLCV after tail(context).")

        steps_input = _bars_per_trading_day(ohlcv_5m, fallback=78)
        want = int(_KRONOS_5M_CONTEXT_TRADING_DAYS) * int(steps_input)
        if len(ohlcv_5m) > want:
            ohlcv_5m = ohlcv_5m.tail(want)
        elif len(ohlcv_5m) < want:
            fetch_meta["context_days_degraded"] = True
            fetch_meta["requested_context_days_bars"] = int(want)
            fetch_meta["selected_context_days_bars"] = int(len(ohlcv_5m))

        steps_forecast = int(steps_input)
        ctx_len = int(len(ohlcv_5m))
        hist_need = int(_KRONOS_5M_HISTORY_DAYS) * int(steps_input)
        hist = ohlcv_5m.tail(min(hist_need + 1, len(ohlcv_5m)))
        hist_close = (hist["adj_close"] if "adj_close" in hist.columns else hist["close"]).astype(float)
        history = [{"ts": pd.Timestamp(ts).to_pydatetime().isoformat(), "close": float(v)} for ts, v in hist_close.items()]

        predictor = KronosPredictor(
            context_length=ctx_len,
            horizon_days=_KRONOS_5M_FORECAST_DAYS,
            steps_per_day=steps_forecast,
        )
        last_ts = pd.to_datetime(ohlcv_5m.index[-1])
        expected_pred_len = int(_KRONOS_5M_FORECAST_DAYS) * int(steps_forecast)
        forecast_timestamps_dt = _generate_session_future_timestamps(
            t,
            pd.Timestamp(last_ts),
            periods=expected_pred_len,
            step=pd.Timedelta(minutes=5),
        )
        res = predictor.predict(
            ohlcv_5m,
            ticker=t,
            forecast_timestamps=forecast_timestamps_dt,
        )
        try:
            cadence_min = int(pd.Series(pd.DatetimeIndex(ohlcv_5m.index)).diff().dropna().median().total_seconds() / 60)
        except Exception:
            cadence_min = None
        res.get("metrics", {}).update(
            {
                "data_source": "yahoo_chart",
                "chosen_symbol": chosen_symbol or t,
                "input_rows": int(len(ohlcv_5m)),
                "input_last_ts": pd.Timestamp(ohlcv_5m.index[-1]).to_pydatetime().isoformat(),
                "input_cadence_minutes": cadence_min,
                "input_steps_per_day": int(steps_input),
                "forecast_steps_per_day": int(steps_forecast),
                "forecast_horizon_minutes_per_step": 5,
                "forecast_calendar": _market_calendar_name_for_ticker(t),
                "forecast_calendar_mode": "pandas_market_calendars" if mcal is not None else "weekday_fallback",
                "input_source_interval": fetch_meta.get("source_interval"),
                "input_range_param": fetch_meta.get("range_param"),
                "input_resample_rule": fetch_meta.get("resample_rule"),
                "fetch_attempts": fetch_meta.get("attempts", []),
                "chart_history_days": int(_KRONOS_5M_HISTORY_DAYS),
                "chart_forecast_days": int(_KRONOS_5M_FORECAST_DAYS),
                "kr_resolved_market": fetch_meta.get("kr_resolved_market"),
                "kr_resolution_source": fetch_meta.get("kr_resolution_source"),
                "context_degraded": bool(fetch_meta.get("context_degraded", False)),
                "requested_context_bars": fetch_meta.get("requested_context_bars"),
                "selected_context_bars": fetch_meta.get("selected_context_bars"),
                "context_trading_days_target": int(_KRONOS_5M_CONTEXT_TRADING_DAYS),
                "context_days_degraded": bool(fetch_meta.get("context_days_degraded", False)),
                "context_days_requested_bars": fetch_meta.get("requested_context_days_bars"),
                "context_days_selected_bars": fetch_meta.get("selected_context_days_bars"),
            }
        )
        _log_kronos_fetch(
            "5m_1d",
            t,
            chosen_symbol or t,
            ohlcv_5m,
            fetch_meta,
            int(steps_input),
            _KRONOS_5M_FORECAST_DAYS,
        )

        asof = pd.Timestamp(ohlcv_5m.index[-1]).to_pydatetime().isoformat()
        forecast_timestamps = [
            pd.Timestamp(ts).to_pydatetime().isoformat()
            for ts in forecast_timestamps_dt[: int(res["prediction_length"])]
        ]

        return KronosPredictResponse(
            ticker=t,
            asof_date=asof,
            prediction_length=res["prediction_length"],
            fan_chart=res["fan_chart"],
            metrics=res["metrics"],
            history=history,
            forecast_timestamps=forecast_timestamps,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Kronos(5m,1d) Inference failed: {exc}") from exc


@router.get("/api/predict/kronos_2h_10d/{ticker}", response_model=KronosPredictResponse)
def predict_kronos_2h_10d(ticker: str):
    """
    Longer horizon Kronos:
      - input: daily candles (1d)
      - context: last 63 daily bars
      - forecast: 20 trading days ahead at daily resolution (AR steps = 20)
      - model: Kronos-base (override via KRONOS_LONG_MODEL_ID)
      - samples: base * multiplier (default 2.5x, override via KRONOS_LONG_SAMPLE_MULT)
    """
    t = ticker.strip().upper()
    try:
        if KronosPredictor is None:  # pragma: no cover
            raise RuntimeError(f"KronosPredictor import failed: {_KRONOS_IMPORT_ERROR}")
        need = int(_KRONOS_LONG_DAILY_CONTEXT_BARS)
        ohlcv_1d, chosen_symbol, fetch_meta = _fetch_kronos_daily_context_ohlcv(t, need=need)
        if ohlcv_1d.empty:
            raise ValueError("Empty OHLCV after tail(context).")

        steps_per_day = 1
        # Historic window for UI: hard-fixed T-5D .. T using actual trading bars/day.
        hist_need = int(_KRONOS_LONG_HISTORY_DAYS_UI) * steps_per_day
        hist = ohlcv_1d.tail(hist_need + 1)  # include T
        hist_close = (hist["adj_close"] if "adj_close" in hist.columns else hist["close"]).astype(float)
        history = [{"ts": pd.Timestamp(ts).to_pydatetime().isoformat(), "close": float(v)} for ts, v in hist_close.items()]

        # Forecast length is hard-fixed by trading days, not 24h calendar hours.
        base_samples = int(os.getenv("KRONOS_SAMPLE_COUNT", "30"))
        long_samples = max(1, min(200, int(round(base_samples * float(_KRONOS_LONG_SAMPLE_MULT)))))
        predictor = KronosPredictor(
            context_length=need,
            horizon_days=_KRONOS_LONG_FORECAST_DAYS,
            steps_per_day=steps_per_day,
            sample_count=long_samples,
            model_id=_KRONOS_LONG_MODEL_ID,
            temperature=0.6,
        )
        res = predictor.predict(ohlcv_1d, ticker=t)
        try:
            cadence_min = int(pd.Series(pd.DatetimeIndex(ohlcv_1d.index)).diff().dropna().median().total_seconds() / 60)
        except Exception:
            cadence_min = None
        res.get("metrics", {}).update(
            {
                "data_source": "yahoo_chart",
                "chosen_symbol": chosen_symbol or t,
                "input_rows": int(len(ohlcv_1d)),
                "input_last_ts": pd.Timestamp(ohlcv_1d.index[-1]).to_pydatetime().isoformat(),
                "input_cadence_minutes": cadence_min,
                "input_source_interval": fetch_meta.get("source_interval"),
                "input_range_param": fetch_meta.get("range_param"),
                "input_resample_rule": fetch_meta.get("resample_rule"),
                "fetch_attempts": fetch_meta.get("attempts", []),
                "input_steps_per_day": steps_per_day,
                "chart_history_days": int(_KRONOS_LONG_HISTORY_DAYS_UI),
                "chart_forecast_days": _KRONOS_LONG_FORECAST_DAYS,
                "kr_resolved_market": fetch_meta.get("kr_resolved_market"),
                "kr_resolution_source": fetch_meta.get("kr_resolution_source"),
                "context_trading_days_target": int(_KRONOS_LONG_DAILY_CONTEXT_BARS),
                "context_days_degraded": bool(fetch_meta.get("context_days_degraded", False)),
                "context_days_requested_bars": fetch_meta.get("requested_context_days_bars"),
                "context_days_selected_bars": fetch_meta.get("selected_context_days_bars"),
            }
        )
        _log_kronos_fetch("long", t, chosen_symbol or t, ohlcv_1d, fetch_meta, steps_per_day, _KRONOS_LONG_FORECAST_DAYS)

        asof = pd.Timestamp(ohlcv_1d.index[-1]).to_pydatetime().isoformat()
        last_ts = pd.to_datetime(ohlcv_1d.index[-1])
        step = pd.Timedelta(days=1)
        forecast_timestamps = [
            (last_ts + step * (i + 1)).to_pydatetime().isoformat()
            for i in range(int(res["prediction_length"]))
        ]

        return KronosPredictResponse(
            ticker=t,
            asof_date=asof,
            prediction_length=res["prediction_length"],
            fan_chart=res["fan_chart"],
            metrics=res["metrics"],
            history=history,
            forecast_timestamps=forecast_timestamps,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Kronos(2h,10d) Inference failed: {exc}") from exc


@router.get("/api/debug/kronos/compare/{ticker}", response_model=list[KronosCandleCompareSummary])
def debug_compare_kronos_inputs(ticker: str, n_tail: int = 200):
    """
    Compare 'true' Yahoo Chart candles vs what Kronos would consume (tail window).
    This is meant to diagnose timestamp/value drift, especially on KR/KQ symbols.
    """
    t = ticker.strip().upper()
    n = max(50, min(int(n_tail), 2000))

    def _compare_for(interval: str, range_param: str, expected_delta: pd.Timedelta, context_need: int) -> KronosCandleCompareSummary:
        chosen_symbol = t
        true_df = None
        for sym in _market_symbol_candidates(t):
            df = fetch_ohlcv_yahoo_chart_with_fallback(sym, interval=interval, range_params=[range_param])
            if not _validate_intraday_cadence(df, expected_delta):
                continue
            true_df = df
            chosen_symbol = sym
            break
        if true_df is None or true_df.empty:
            raise HTTPException(status_code=404, detail=f"No yahoo_chart candles for {t} interval={interval}")

        # This is the exact slice Kronos uses as input.
        input_df = true_df.sort_index().tail(context_need)

        true_close = true_df["close"].astype(float)
        input_close = input_df["close"].astype(float)

        # Align by exact timestamps (UTC-aware); compute diffs on overlapping points.
        aligned = pd.DataFrame({"true": true_close, "input": input_close}).dropna()
        # Note: since input is a tail of true, overlap is essentially input rows; keep generic.
        tail = aligned.tail(n)
        diffs = (tail["true"] - tail["input"]).abs()
        sample = []
        for ts, row in tail.tail(10).iterrows():
            sample.append(
                {
                    "ts": pd.Timestamp(ts).to_pydatetime().isoformat(),
                    "true": float(row["true"]),
                    "input": float(row["input"]),
                    "abs_diff": float(abs(row["true"] - row["input"])),
                }
            )

        return KronosCandleCompareSummary(
            ticker=t,
            interval=interval,
            range_param=range_param,
            chosen_symbol=chosen_symbol,
            n_tail=n,
            true_rows=int(len(true_df)),
            kronos_input_rows=int(len(input_df)),
            overlap_rows=int(len(tail)),
            mean_abs_diff=float(diffs.mean()) if len(diffs) else 0.0,
            max_abs_diff=float(diffs.max()) if len(diffs) else 0.0,
            true_last_ts=pd.Timestamp(true_df.index[-1]).to_pydatetime().isoformat() if len(true_df) else None,
            input_last_ts=pd.Timestamp(input_df.index[-1]).to_pydatetime().isoformat() if len(input_df) else None,
            sample_mismatches=sample,
        )

    try:
        out: list[KronosCandleCompareSummary] = []
        out.append(_compare_for("30m", "2y", pd.Timedelta(minutes=30), context_need=_KRONOS_CONTEXT_BARS))
        out.append(_compare_for("60m", "2y", pd.Timedelta(hours=1), context_need=_KRONOS_CONTEXT_BARS))
        return out
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"compare failed: {exc}") from exc

# Standalone server mode support.
app.include_router(router)
