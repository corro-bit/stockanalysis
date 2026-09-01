"""
US55 / KR55 regional universes: 11 sectors × 5 representative tickers each.

Stable order → PPO observation `ticker_idx_scaled` ∈ [-1, 1] per regional model.
Inference picks US55 vs KR55 zip from sector membership of the searched symbol.
"""

from __future__ import annotations

import os
from typing import Literal

# Lazy sector maps avoid import cycles: train_sector_universe → train_agent → unified_universe.
_us55_cached: tuple[str, ...] | None = None
_kr55_cached: tuple[str, ...] | None = None
_dynamic_maps_cached: tuple[int, str | None, dict[str, list[str]], dict[str, list[str]], list[str]] | None = None


def _sector_maps():
    from .train_sector_universe import KR_SECTOR_TICKERS, SECTOR_ORDER, US_SECTOR_TICKERS

    return KR_SECTOR_TICKERS, US_SECTOR_TICKERS, SECTOR_ORDER


def _dynamic_sector_maps(top_n: int = 15) -> tuple[dict[str, list[str]], dict[str, list[str]], list[str]]:
    global _dynamic_maps_cached
    asof = os.getenv("SECTOR_UNIVERSE_ASOF") or None
    if _dynamic_maps_cached is not None and _dynamic_maps_cached[:2] == (top_n, asof):
        _, _, kr, us, sectors = _dynamic_maps_cached
        return kr, us, sectors
    from .dynamic_universe import SECTOR_ORDER, build_dynamic_kr_sector_tickers, build_dynamic_us_sector_tickers

    us = build_dynamic_us_sector_tickers(top_n=top_n)
    kr = build_dynamic_kr_sector_tickers(top_n=top_n, asof=asof)
    _dynamic_maps_cached = (top_n, asof, kr, us, list(SECTOR_ORDER))
    return kr, us, list(SECTOR_ORDER)


def build_sector_us55_universe() -> list[str]:
    try:
        _, US_SECTOR_TICKERS, SECTOR_ORDER = _dynamic_sector_maps(top_n=15)
    except Exception:
        _, US_SECTOR_TICKERS, SECTOR_ORDER = _sector_maps()
    out: list[str] = []
    for sec in SECTOR_ORDER:
        out.extend(US_SECTOR_TICKERS[sec])
    return out


def build_sector_kr55_universe() -> list[str]:
    try:
        KR_SECTOR_TICKERS, _, SECTOR_ORDER = _dynamic_sector_maps(top_n=15)
    except Exception:
        KR_SECTOR_TICKERS, _, SECTOR_ORDER = _sector_maps()
    out: list[str] = []
    for sec in SECTOR_ORDER:
        out.extend(KR_SECTOR_TICKERS[sec])
    return out


def build_sector110_universe() -> list[str]:
    """Expanded data pipeline universe (dynamic if available, static 110 fallback)."""
    try:
        KR_SECTOR_TICKERS, US_SECTOR_TICKERS, SECTOR_ORDER = _dynamic_sector_maps(top_n=15)
    except Exception:
        KR_SECTOR_TICKERS, US_SECTOR_TICKERS, SECTOR_ORDER = _sector_maps()
    out: list[str] = []
    for sec in SECTOR_ORDER:
        out.extend(US_SECTOR_TICKERS[sec])
        out.extend(KR_SECTOR_TICKERS[sec])
    return out


def sector_us55_tuple() -> tuple[str, ...]:
    global _us55_cached
    if _us55_cached is None:
        _us55_cached = tuple(build_sector_us55_universe())
    return _us55_cached


def sector_kr55_tuple() -> tuple[str, ...]:
    global _kr55_cached
    if _kr55_cached is None:
        _kr55_cached = tuple(build_sector_kr55_universe())
    return _kr55_cached


US55_MODEL_FILENAME = "best_model_UNIFIED_US55.zip"
KR55_MODEL_FILENAME = "best_model_UNIFIED_KR55.zip"
US300_MODEL_FILENAME = "best_model_UNIFIED_US300.zip"
KR300_MODEL_FILENAME = "best_model_UNIFIED_KR300.zip"


def _profile_key(profile: str | None) -> str:
    return (profile or os.getenv("SECTOR_MODEL_PROFILE") or "markets").strip().lower()


def ppo_tag_for_profile(profile: str | None, region: Literal["us", "kr"]) -> str:
    """
    Unified PPO artifact tag for the requested training/inference profile.
    - markets: US300/KR300
    - else: US55/KR55 (legacy default)
    """
    p = _profile_key(profile)
    if p == "markets":
        return "US300" if region == "us" else "KR300"
    return "US55" if region == "us" else "KR55"


def ppo_model_filename_for_profile(profile: str | None, region: Literal["us", "kr"]) -> str:
    tag = ppo_tag_for_profile(profile, region)
    return f"best_model_UNIFIED_{tag}.zip"


def _norm_key(sym: str) -> str:
    t = sym.strip().upper()
    base = t.replace(".KS", "").replace(".KQ", "")
    if base.isdigit():
        return base.zfill(6)
    return t


def _tickers_match(a: str, b: str) -> bool:
    if a.strip().upper() == b.strip().upper():
        return True
    return _norm_key(a) == _norm_key(b)


def scale_idx(i: int, n: int) -> float:
    """Map 0..n-1 → [-1, 1]."""
    if n <= 1:
        return 0.0
    return (2.0 * float(i) / float(n - 1)) - 1.0


def infer_ppo_market_region(ticker: str) -> Literal["us", "kr"]:
    """
    Decide which regional PPO (US55 vs KR55) applies.
    KR lists are checked first (numeric / .KS symbols), then US.
    """
    t_raw = ticker.strip().upper()
    KR_SECTOR_TICKERS, US_SECTOR_TICKERS, SECTOR_ORDER = _sector_maps()
    for sec in SECTOR_ORDER:
        for sym in KR_SECTOR_TICKERS[sec]:
            if _tickers_match(t_raw, sym):
                return "kr"
    for sec in SECTOR_ORDER:
        for sym in US_SECTOR_TICKERS[sec]:
            if _tickers_match(t_raw, sym):
                return "us"
    # Fallback: allow PPO for arbitrary tickers by inferring region from the symbol format.
    # - Numeric KR codes (optionally with .KS/.KQ) -> KR model
    # - Otherwise -> US model
    base = t_raw.replace(".KS", "").replace(".KQ", "")
    if base.isdigit():
        return "kr"
    return "us"


def resolve_us55_index(ticker: str) -> tuple[int, str]:
    t_raw = ticker.strip().upper()
    universe = sector_us55_tuple()
    for i, u in enumerate(universe):
        if _tickers_match(t_raw, u):
            return i, "exact55_us"

    _, US_SECTOR_TICKERS, SECTOR_ORDER = _sector_maps()
    for si, sec in enumerate(SECTOR_ORDER):
        base = si * 5
        us_full = US_SECTOR_TICKERS[sec]
        for j, sym in enumerate(us_full):
            if _tickers_match(t_raw, sym):
                return base + min(j, 4), "sector_us_extended"
    # Unknown US ticker: map to a stable default (middle of universe) so inference doesn't crash.
    mid = max(0, (len(universe) - 1) // 2)
    return mid, "unknown_us_default_mid"


def resolve_kr55_index(ticker: str) -> tuple[int, str]:
    t_raw = ticker.strip().upper()
    universe = sector_kr55_tuple()
    for i, u in enumerate(universe):
        if _tickers_match(t_raw, u):
            return i, "exact55_kr"

    KR_SECTOR_TICKERS, _, SECTOR_ORDER = _sector_maps()
    for si, sec in enumerate(SECTOR_ORDER):
        base = si * 5
        kr_full = KR_SECTOR_TICKERS[sec]
        for j, sym in enumerate(kr_full):
            if _tickers_match(t_raw, sym):
                return base + min(j, 4), "sector_kr_extended"
    # Unknown KR ticker: same strategy as US.
    mid = max(0, (len(universe) - 1) // 2)
    return mid, "unknown_kr_default_mid"


def ticker_idx_scaled_us55(ticker: str) -> float:
    i, _src = resolve_us55_index(ticker)
    return scale_idx(i, len(sector_us55_tuple()))


def ticker_idx_scaled_kr55(ticker: str) -> float:
    i, _src = resolve_kr55_index(ticker)
    return scale_idx(i, len(sector_kr55_tuple()))
