import numpy as np
import pandas as pd
import torch
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import os
import threading
import time
import traceback

try:
    # Official implementation vendored from shiyu-coder/Kronos
    from .kronos_official import Kronos, KronosTokenizer, KronosPredictor as KronosCorePredictor
    REAL_MODEL_LOADED = True
except ImportError:
    REAL_MODEL_LOADED = False


_CORE_LOCK = threading.Lock()
_CORE_CACHE: dict[tuple[str, str, str, int], KronosCorePredictor] = {}
_CORE_ERR_CACHE: dict[tuple[str, str, str, int], Exception] = {}

# Cache the last few inference results to keep UI responsive.
# Keyed by (ticker, asof_ts, pred_len, sample_count, context_length, model_id, tokenizer_id, top_p, temperature, device).
# IMPORTANT: include ticker to avoid cross-ticker cache collisions.
_PRED_CACHE: dict[Tuple[str, str, int, int, int, str, str, float, float, str], Tuple[float, Dict[str, Any]]] = {}
_PRED_CACHE_TTL_SEC = float(os.getenv("KRONOS_PRED_CACHE_TTL_SEC", "300"))

def _infer_market_tz(ticker: str) -> str:
    """
    Kronos official TemporalEmbedding is sensitive to intraday seasonality (hour/minute).
    We must feed timestamps in the exchange's local timezone, not UTC.
    """
    t = (ticker or "").strip().upper()
    # KR: Yahoo uses .KS/.KQ; UI may also pass bare 6-digit codes.
    if t.endswith(".KS") or t.endswith(".KQ") or (t.isdigit() and len(t) <= 6):
        return "Asia/Seoul"
    # Default to US equities timezone for everything else.
    return "America/New_York"


def _ensure_tz_aware(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    di = pd.DatetimeIndex(pd.to_datetime(idx))
    if di.tz is None:
        # Our fetch pipeline typically returns UTC-aware timestamps (Yahoo chart).
        # If a caller passes naive timestamps, assume UTC to avoid local-machine ambiguity.
        di = di.tz_localize("UTC")
    return di


def _timestamps_for_kronos_embeddings(
    x_idx: pd.DatetimeIndex, y_idx: list[pd.Timestamp] | pd.DatetimeIndex, *, ticker: str
) -> tuple[pd.Series, pd.Series]:
    tz = _infer_market_tz(ticker)
    x_utc = _ensure_tz_aware(x_idx)
    x_local = x_utc.tz_convert(tz)

    y_di = pd.DatetimeIndex(pd.to_datetime(y_idx))
    if y_di.tz is None:
        y_di = y_di.tz_localize(x_utc.tz or "UTC")
    y_local = y_di.tz_convert(tz)

    # Pandas Series with datetime64[ns, tz] so `.dt` works in official predictor.
    return pd.Series(x_local), pd.Series(y_local)


def _default_device() -> str:
    forced = os.getenv("KRONOS_DEVICE", "").strip()
    if forced:
        return forced
    if torch.cuda.is_available():
        return "cuda:0"
    return "cpu"


def _get_core_predictor(
    *,
    model_id: str | None = None,
    tokenizer_id: str | None = None,
    device: str | None = None,
    max_context: int | None = None,
) -> Optional[KronosCorePredictor]:
    """
    Load Kronos tokenizer+model once per (model, tokenizer, device, max_context).
    This is critical; loading from HF can take minutes on first run.
    """
    if not REAL_MODEL_LOADED:
        return None

    tok_id = (tokenizer_id or os.getenv("KRONOS_TOKENIZER_ID", "NeoQuasar/Kronos-Tokenizer-2k")).strip()
    mod_id = (model_id or os.getenv("KRONOS_MODEL_ID", "NeoQuasar/Kronos-mini")).strip()
    dev = (device or _default_device()).strip()

    # Context-window safety: some Kronos pairs have an effective context < 2048 (e.g. 2036).
    # Choose a conservative default based on the configured tokenizer/model.
    if max_context is None:
        use_2k = ("2k" in tok_id.lower()) or ("2k" in mod_id.lower()) or ("kronos-mini" in mod_id.lower()) or ("kronos-base" in mod_id.lower())
        default_ctx = 2036 if use_2k else 512
        requested_ctx = int(os.getenv("KRONOS_MAX_CONTEXT", str(default_ctx)))
        ctx = min(int(default_ctx), int(requested_ctx)) if requested_ctx > 0 else int(default_ctx)
    else:
        ctx = int(max_context)

    key = (mod_id, tok_id, dev, int(ctx))
    hit = _CORE_CACHE.get(key)
    if hit is not None:
        return hit
    with _CORE_LOCK:
        hit2 = _CORE_CACHE.get(key)
        if hit2 is not None:
            return hit2
        if key in _CORE_ERR_CACHE:
            return None
        try:
            tokenizer = KronosTokenizer.from_pretrained(tok_id)
            model = Kronos.from_pretrained(mod_id)
            core = KronosCorePredictor(model, tokenizer, device=dev, max_context=int(ctx))
            _CORE_CACHE[key] = core
            return core
        except Exception as e:  # pragma: no cover
            _CORE_ERR_CACHE[key] = e
            return None


def _prewarm_core() -> None:  # pragma: no cover
    """
    Best-effort prewarm so first user request isn't dominated by HF download/init.
    Controlled by KRONOS_PREWARM (default: on).
    """
    if os.getenv("KRONOS_PREWARM", "1").strip() in ("0", "false", "False", "no", "NO"):
        return
    try:
        _get_core_predictor()
    except Exception:
        # Ignore; runtime path will surface real error if needed.
        return


if REAL_MODEL_LOADED:
    threading.Thread(target=_prewarm_core, daemon=True).start()


def _distribution_metrics_from_paths(
    close_paths: np.ndarray,
    *,
    p10: np.ndarray,
    p50: np.ndarray,
    p90: np.ndarray,
    last_price: float,
) -> dict[str, float | None]:
    anchor = float(last_price)
    if not np.isfinite(anchor) or anchor == 0:
        return {
            "fan_uncertainty": None,
            "upside_sample_ratio": None,
            "median_expected_return": None,
            "prediction_band_p10_return": None,
            "prediction_band_p90_return": None,
        }

    final_paths = np.asarray(close_paths, dtype=float)[:, -1]
    final_paths = final_paths[np.isfinite(final_paths)]
    upside_ratio = float(np.mean(final_paths > anchor)) if final_paths.size else None
    return {
        "fan_uncertainty": float((float(p90[-1]) - float(p10[-1])) / anchor),
        "upside_sample_ratio": upside_ratio,
        "median_expected_return": float((float(p50[-1]) - anchor) / anchor),
        "prediction_band_p10_return": float((float(p10[-1]) - anchor) / anchor),
        "prediction_band_p90_return": float((float(p90[-1]) - anchor) / anchor),
    }


class KronosPredictorWrapper:
    def __init__(
        self,
        context_length: int = 42 * 48,
        *,
        horizon_days: int = 5,
        steps_per_day: int = 48,
        sample_count: int | None = None,
        model_id: str | None = None,
        tokenizer_id: str | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
    ):
        self.context_length = context_length
        # Default: shorter horizon for speed/UX.
        self.horizon_days = horizon_days
        self.steps_per_day = steps_per_day
        self.prediction_length = int(horizon_days) * int(steps_per_day)
        self.model_id_override = model_id
        self.tokenizer_id_override = tokenizer_id
        self.predictor = _get_core_predictor(model_id=model_id, tokenizer_id=tokenizer_id)

        # User can override without code changes.
        # Default is conservative because real Kronos inference is expensive on CPU.
        if sample_count is None:
            self.sample_count = int(os.getenv("KRONOS_SAMPLE_COUNT", "30"))
        else:
            self.sample_count = int(sample_count)
        if self.sample_count < 1:
            self.sample_count = 1
        if self.sample_count > 200:
            self.sample_count = 200
        # Default sampling params tuned for forecasting stability:
        # if env vars are not set, use a slightly more deterministic setup.
        self.top_p = float(top_p) if top_p is not None else float(os.getenv("KRONOS_TOP_P", "0.87"))
        self.temperature = float(temperature) if temperature is not None else float(os.getenv("KRONOS_T", "0.8"))

    def predict(
        self,
        ohlcv: pd.DataFrame,
        *,
        ticker: str = "",
        forecast_step: pd.Timedelta | None = None,
        forecast_timestamps: list[pd.Timestamp] | pd.DatetimeIndex | None = None,
    ) -> Dict[str, Any]:
        # Implementation of the predict method
        # Ensure ohlcv has lowercase columns for the predictor
        df = ohlcv.copy()
        df.columns = [c.lower() for c in df.columns]
        df = df.sort_index()
        
        # We need 'close' and 'open' etc.
        # inference_api.py passes a df with 'adj_close' usually, let's map it
        if 'adj_close' in df.columns and 'close' not in df.columns:
            df['close'] = df['adj_close']
        if "volume" not in df.columns:
            df["volume"] = 0.0

        # Enforce context window (mini default max_context 2048)
        if self.context_length and len(df) > int(self.context_length):
            df = df.tail(int(self.context_length))
        
        target_len = self.prediction_length
        kronos_err: str | None = None
        
        if self.predictor:
            try:
                # Prepare timestamps for the predictor (match input cadence)
                idx = _ensure_tz_aware(pd.DatetimeIndex(pd.to_datetime(df.index)))
                last_dt = idx[-1]
                if forecast_timestamps is not None:
                    future_dates = list(pd.DatetimeIndex(pd.to_datetime(forecast_timestamps)))
                    if len(future_dates) != int(target_len):
                        raise ValueError(
                            f"forecast_timestamps length mismatch: got {len(future_dates)}, expected {target_len}"
                        )
                elif forecast_step is not None:
                    future_dates = [last_dt + forecast_step * (i + 1) for i in range(target_len)]
                else:
                    inferred = pd.infer_freq(idx)
                    if inferred:
                        step = pd.tseries.frequencies.to_offset(inferred)
                    else:
                        deltas = pd.Series(idx).diff().dropna()
                        step = deltas.median() if not deltas.empty else pd.Timedelta(hours=6)
                    if step is None:
                        step = pd.Timedelta(hours=6)
                    future_dates = [last_dt + (step * (i + 1)) for i in range(target_len)]
                # Feed **local exchange time** into TemporalEmbedding, not UTC.
                x_timestamp, y_timestamp = _timestamps_for_kronos_embeddings(idx, future_dates, ticker=ticker)

                model_id = (self.model_id_override or os.getenv("KRONOS_MODEL_ID", "NeoQuasar/Kronos-mini")).strip()
                tokenizer_id = (self.tokenizer_id_override or os.getenv("KRONOS_TOKENIZER_ID", "NeoQuasar/Kronos-Tokenizer-2k")).strip()
                device = str(getattr(self.predictor, "device", _default_device()))
                if forecast_timestamps is not None:
                    fc_step_repr = f"explicit:{future_dates[0]}:{future_dates[-1]}:{len(future_dates)}"
                else:
                    fc_step_repr = repr(forecast_step) if forecast_step is not None else "infer_step"
                cache_key = (
                    (ticker or "").strip().upper(),
                    str(df.index[-1]),
                    int(target_len),
                    int(self.sample_count),
                    int(self.context_length),
                    model_id,
                    tokenizer_id,
                    float(self.top_p),
                    float(self.temperature),
                    device,
                    fc_step_repr,
                )
                now = time.time()
                hit = _PRED_CACHE.get(cache_key)
                if hit and now - hit[0] < _PRED_CACHE_TTL_SEC:
                    return hit[1]
                
                # Official KronosPredictor can generate multiple paths if we keep samples.
                # return shape: (sample_count, pred_len, feat) for a single series.
                samples = self.predictor.predict(
                    df=df[["open", "high", "low", "close", "volume"]].copy(),
                    x_timestamp=x_timestamp,
                    y_timestamp=y_timestamp,
                    pred_len=target_len,
                    T=self.temperature,
                    top_p=self.top_p,
                    sample_count=self.sample_count,
                    verbose=False,
                    return_samples=True,
                )

                # close is index 3 in [open, high, low, close, volume, amount]
                close_paths = samples[:, :, 3]
                p10 = np.percentile(close_paths, 10, axis=0)
                p25 = np.percentile(close_paths, 25, axis=0)
                p50 = np.percentile(close_paths, 50, axis=0)
                p75 = np.percentile(close_paths, 75, axis=0)
                p90 = np.percentile(close_paths, 90, axis=0)
                adj_close = df["adj_close"] if "adj_close" in df.columns else df["close"]
                last_price = float(adj_close.iloc[-1])
                distribution_metrics = _distribution_metrics_from_paths(
                    close_paths,
                    p10=p10,
                    p50=p50,
                    p90=p90,
                    last_price=last_price,
                )
                
                out = {
                    "prediction_length": target_len,
                    "fan_chart": {
                        "p10": p10.tolist(),
                        "p25": p25.tolist(),
                        "p50": p50.tolist(),
                        "p75": p75.tolist(),
                        "p90": p90.tolist()
                    },
                    "metrics": {
                        "is_mock": False,
                        "error_message": None,
                        **distribution_metrics,
                        "effective_sample_count": int(self.sample_count),
                        "device": str(getattr(self.predictor, "device", "unknown")),
                        "model_id": model_id,
                        "tokenizer_id": tokenizer_id,
                    }
                }
                _PRED_CACHE[cache_key] = (now, out)
                return out
            except Exception as e:
                print(f"[Kronos] Inference error, fallback to mock: {e}")
                # Keep a full traceback in logs to diagnose upstream model/tokenizer edge cases.
                print("[Kronos] Traceback:\n" + traceback.format_exc())
                try:
                    kronos_err = str(e)
                except Exception:
                    kronos_err = "Unknown Kronos inference error"

        # --- Mock / Simulation Fallback ---
        adj_close = df['adj_close'] if 'adj_close' in df.columns else df['close']
        last_price = adj_close.iloc[-1]
        volatility = adj_close.pct_change().std() if len(adj_close) > 2 else 0.02
        if np.isnan(volatility) or volatility == 0: volatility = 0.02
        
        np.random.seed(42)
        paths = np.zeros((int(self.sample_count), target_len))
        paths[:, 0] = last_price
        for i in range(1, target_len):
            shock = np.random.normal(0, volatility, paths.shape[0])
            paths[:, i] = paths[:, i-1] * (1 + shock)
            
        p10 = np.percentile(paths, 10, axis=0)
        p25 = np.percentile(paths, 25, axis=0)
        p50 = np.percentile(paths, 50, axis=0)
        p75 = np.percentile(paths, 75, axis=0)
        p90 = np.percentile(paths, 90, axis=0)
        distribution_metrics = _distribution_metrics_from_paths(
            paths,
            p10=p10,
            p50=p50,
            p90=p90,
            last_price=float(last_price),
        )
        
        return {
            "prediction_length": target_len,
            "fan_chart": {
                "p10": p10.tolist(),
                "p25": p25.tolist(),
                "p50": p50.tolist(),
                "p75": p75.tolist(),
                "p90": p90.tolist()
            },
            "metrics": {
                "is_mock": True,
                "error_message": kronos_err,
                **distribution_metrics,
            }
        }

# For backward compatibility with inference_api.py
KronosPredictor = KronosPredictorWrapper
