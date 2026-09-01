"""Build ticker × date panel: raw stock features + macro (merge-as-of)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

import paths

from config import HORIZON_DAYS, LOOKBACK_DAYS

from data_provider import load_macro_raw, load_ohlcv_ticker, load_universe
from features_macro import MACRO_FEATURE_NAMES, build_macro_features, merge_macro_asof
from features_stock import STOCK_NUMERIC_FEATURES, compute_stock_features


def _brief_exc(exc: BaseException, max_len: int = 480) -> str:
    name = type(exc).__name__
    msg = str(exc).strip() or "(no message)"
    s = f"{name}: {msg}"
    return s if len(s) <= max_len else s[: max_len - 3] + "..."


@dataclass
class PanelBuildSummary:
    """Per-ticker OHLCV/feature failures are collected; training continues with the rest."""

    market: str
    universe_rows: int
    loaded_tickers: int
    failures: list[tuple[str, str]]

    def to_report_dict(self) -> dict[str, Any]:
        return {
            "market": self.market,
            "universe_rows": self.universe_rows,
            "loaded_tickers": self.loaded_tickers,
            "failure_count": len(self.failures),
            "failures": [{"ticker": t, "error": e[:512]} for t, e in self.failures],
        }


def _print_panel_build_summary(summary: PanelBuildSummary) -> None:
    n = summary.universe_rows
    ok = summary.loaded_tickers
    fail_n = len(summary.failures)
    print(
        f"\n── Panel build summary ── market={summary.market} │ included {ok}/{n} tickers │ excluded {fail_n}",
        flush=True,
    )
    if not summary.failures:
        return
    show = summary.failures[:40]
    for tkr, err in show:
        ell = err if len(err) <= 220 else err[:217] + "..."
        print(f"  ✗ {tkr}: {ell}", flush=True)
    if fail_n > len(show):
        tail = fail_n - len(show)
        print(f"  … and {tail} more (full list in report.json → panel_build.failures)", flush=True)


def universe_cat_mappings(universe: pd.DataFrame) -> tuple[dict[str, int], dict[str, int], list[str], list[str]]:
    """Ticker alphabetical → 0..N-1; sector alphabetical → 0..K-1."""
    u = universe.copy()
    u["ticker"] = u["ticker"].str.strip().str.upper()
    tick_sorted = sorted(u["ticker"].unique())
    sec_sorted = sorted({str(s) for s in u["sector"]})
    ticker_id_map = {t: i for i, t in enumerate(tick_sorted)}
    sector_id_map = {s: i for i, s in enumerate(sec_sorted)}
    return ticker_id_map, sector_id_map, tick_sorted, sec_sorted


def build_raw_panel(
    progress: bool = False, market: str | None = None
) -> tuple[pd.DataFrame, pd.DataFrame, PanelBuildSummary]:
    """
    panel: raw stock numeric + macro + ids + labels helpers (close_adj, r1, y, sigma60, z, up)
    macro_feat: enriched macro calendar
    summary: tickers that failed (any exception) are skipped; see printed summary and report.json
    """
    mkt = paths.market_id(market)
    universe = load_universe(mkt)
    ticker_id_map, sector_id_map, _, _ = universe_cat_mappings(universe)
    macro_raw = load_macro_raw(mkt)
    macro_feat = build_macro_features(macro_raw)

    parts: list[pd.DataFrame] = []
    failures: list[tuple[str, str]] = []
    nu = len(universe)
    for i, row in universe.iterrows():
        tkr = str(row["ticker"]).strip().upper()
        sec = str(row["sector"])
        try:
            ohlc = load_ohlcv_ticker(tkr, mkt)
            ohlc = ohlc.sort_values("date").reset_index(drop=True)
            sub = ohlc[["open_adj", "high_adj", "low_adj", "close_adj", "volume"]].copy()
            feats = compute_stock_features(sub)

            blk = feats.copy()
            blk["date"] = ohlc["date"].values
            blk["ticker"] = tkr
            blk["sector"] = sec
            blk["ticker_id"] = ticker_id_map[tkr]
            blk["sector_id"] = sector_id_map[sec]
            blk["close_adj"] = ohlc["close_adj"].astype(float).values
            blk = blk.sort_values("date").reset_index(drop=True)

            blk = merge_macro_asof(blk, macro_feat)
            parts.append(blk)
        except Exception as e:
            failures.append((tkr, _brief_exc(e)))
            continue

        if progress and (i + 1) % 50 == 0:
            print(f"  panel rows {i + 1}/{nu} ({len(parts)} tickers OK, {len(failures)} excluded)", flush=True)

    summary = PanelBuildSummary(
        market=mkt,
        universe_rows=nu,
        loaded_tickers=len(parts),
        failures=failures,
    )
    _print_panel_build_summary(summary)

    if not parts:
        raise RuntimeError(
            "no tickers loaded into panel — check OHLCV files vs universe.csv; "
            f"first errors: {failures[:3]}"
        )

    panel = pd.concat(parts, ignore_index=True)
    panel = panel.loc[panel["date"] >= macro_feat["date"].min()].reset_index(drop=True)
    panel.sort_values(["ticker", "date"], inplace=True)

    g_close = panel.groupby("ticker")["close_adj"]
    panel["y"] = np.log(g_close.shift(-HORIZON_DAYS) / panel["close_adj"]).replace([np.inf, -np.inf], np.nan)
    panel["sigma60"] = panel.groupby("ticker")["r1"].transform(
        lambda s: s.pow(2).rolling(LOOKBACK_DAYS, min_periods=LOOKBACK_DAYS).sum().pow(0.5)
    )
    panel["z"] = panel["y"] / panel["sigma60"].replace(0, np.nan)
    panel.loc[panel["sigma60"] == 0, "z"] = np.nan
    panel["up"] = (panel["y"] > 0).astype(np.int8)

    numeric_cols = STOCK_NUMERIC_FEATURES + MACRO_FEATURE_NAMES
    panel[numeric_cols] = panel[numeric_cols].replace([np.inf, -np.inf], np.nan)

    panel.reset_index(drop=True, inplace=True)
    return panel, macro_feat, summary


FEATURE_COLUMNS_ORDER = STOCK_NUMERIC_FEATURES + MACRO_FEATURE_NAMES + ["ticker_id", "sector_id"]
