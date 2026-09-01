#!/usr/bin/env python3
"""Verify universe.csv tickers normalize and OHLCV files exist (prep for training).

Run from repo root: python prediction/scripts/check_universe_ohlcv.py
Or: cd prediction && python scripts/check_universe_ohlcv.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

_PRED = Path(__file__).resolve().parents[1]
if str(_PRED) not in sys.path:
    sys.path.insert(0, str(_PRED))
if str(_PRED / "src") not in sys.path:
    sys.path.insert(0, str(_PRED / "src"))

from data_provider import load_universe, normalize_ticker_file_key, ohlcv_dir
from paths import macro_csv


def scan(market: str) -> tuple[list[str], list[tuple[str, str]]]:
    os.environ["PREDICTION_MARKET"] = market
    # reload-ish: paths uses env at call time via market_id()
    u = load_universe(market)
    od = ohlcv_dir(market)
    missing: list[str] = []
    bad_norm: list[tuple[str, str]] = []
    for _, r in u.iterrows():
        t = str(r["ticker"]).strip()
        try:
            k = normalize_ticker_file_key(t, market)
        except Exception as e:
            bad_norm.append((t, f"{type(e).__name__}: {e}"))
            continue
        if not (od / f"{k}.csv").is_file():
            missing.append(k)
    return missing, bad_norm


def main() -> int:
    any_bad = False
    for m in ("us", "kr"):
        os.environ["PREDICTION_MARKET"] = m
        miss, bn = scan(m)
        u = load_universe(m)
        mc = macro_csv(m)
        macro_ok = mc.is_file()
        print(f"[{m}] universe rows={len(u)} columns={list(u.columns)} unique_tickers={u['ticker'].nunique()}")
        print(f"      macro_csv={mc} exists={macro_ok}")
        print(f"      ohlcv_dir={ohlcv_dir(m)} missing_files={len(miss)} ticker_normalize_errors={len(bn)}")
        if bn:
            any_bad = True
            print("      normalize_errors (first 10):", bn[:10])
        if miss:
            any_bad = True
            preview = ", ".join(miss[:20])
            more = f" (+{len(miss) - 20} more)" if len(miss) > 20 else ""
            print(f"      missing OHLCV (first 20): {preview}{more}")
        else:
            print("      OK: every universe ticker has a matching .csv basename")
        print()

    smoke = "--smoke-panel" in sys.argv
    if smoke:
        from features import build_raw_panel

        for m in ("us", "kr"):
            os.environ["PREDICTION_MARKET"] = m
            if not macro_csv(m).is_file():
                print(f"[{m}] skip smoke-panel: missing macro file", flush=True)
                any_bad = True
                continue
            print(f"[{m}] build_raw_panel (may take a minute)...", flush=True)
            panel_raw, macro_feat, summary = build_raw_panel(progress=False, market=m)
            rows = len(panel_raw)
            tks = summary.loaded_tickers
            print(f"      panel rows={rows} loaded_tickers={tks}/{summary.universe_rows} macro_days={len(macro_feat)}")
            if summary.failures:
                print(f"      failures ({len(summary.failures)}), first 5:", summary.failures[:5])

    return 1 if any_bad else 0


if __name__ == "__main__":
    sys.exit(main())
