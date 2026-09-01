"""Balanced US/KR universe selection: equal sector quotas + mcap (and KR amount) bands."""

from __future__ import annotations

import math
from collections import deque
from typing import Any

import pandas as pd

from ml.dynamic_universe import (
    IWB_HOLDINGS_URL,
    KR_STOCK_MASTER_URL,
    SECTOR_ORDER,
    _classify_kr_sector,
    _fetch_kr_market_cap_frame,
    _fetch_sp500_table,
    _filter_kosdaq_quality,
    _normalize_us_sector,
    _normalize_us_ticker,
    _read_ishares_csv,
    load_kr_cap_frame_pykrx,
)


def allocate_sector_quotas(n_total: int, sector_order: list[str] | None = None) -> dict[str, int]:
    order = sector_order or list(SECTOR_ORDER)
    nsec = len(order)
    if nsec == 0:
        return {}
    base = n_total // nsec
    rem = n_total % nsec
    return {s: base + (1 if i < rem else 0) for i, s in enumerate(order)}


def sector_candidate_caps(candidates: pd.DataFrame, order: list[str]) -> dict[str, int]:
    """Counts rows per canonical sector (one row per ticker in our pools)."""
    return {s: int((candidates["sector"].astype(str) == s).sum()) for s in order}


def redistribute_quotas_to_caps(
    quotas: dict[str, int],
    caps: dict[str, int],
    order: list[str],
) -> tuple[dict[str, int], list[str]]:
    """Clamp quotas to per-sector caps; spread freed seats round-robin among sectors under cap."""
    warns: list[str] = []
    q = dict(quotas)
    guard = 0
    while guard < 3000:
        guard += 1
        freed = 0
        for s in order:
            c = caps.get(s, 0)
            if q[s] > c:
                freed += q[s] - c
                q[s] = c
        if freed == 0:
            break
        dq = deque([s for s in order if q[s] < caps.get(s, 0)])
        safety = freed * len(order) + 10
        while freed > 0 and dq and safety > 0:
            safety -= 1
            s = dq.popleft()
            if q[s] < caps.get(s, 0):
                q[s] += 1
                freed -= 1
                if q[s] < caps.get(s, 0):
                    dq.append(s)
        if freed > 0:
            warns.append(
                f"{freed} seats could not be placed after cap-clamping (effective sum caps={sum(caps.values())})"
            )
            break
    return q, warns


def _band_targets_exact(quota: int, weights: tuple[float, float, float, float]) -> list[int]:
    """Largest-remainder apportionment; sum == quota."""
    w = list(weights)
    s = sum(w)
    if s <= 0 or quota <= 0:
        return [0, 0, 0, 0]
    raw = [quota * x / s for x in w]
    fl = [math.floor(x) for x in raw]
    r = quota - sum(fl)
    order_idx = sorted(range(4), key=lambda i: raw[i] - fl[i], reverse=True)
    out = list(fl)
    for k in range(r):
        out[order_idx[k % 4]] += 1
    return out


def gather_us_candidates(max_per_sector: int = 200) -> pd.DataFrame:
    """IWB equity rows + S&P500 names; per-sector cap; `mcap_score` = ETF weight (USD)."""
    df = _read_ishares_csv(IWB_HOLDINGS_URL)
    needed = {"Ticker", "Sector", "Market Value"}
    if not needed.issubset(set(df.columns)):
        raise RuntimeError(f"IWB holdings missing columns: {sorted(needed - set(df.columns))}")
    work = df.copy()
    ac = work.get("Asset Class", pd.Series(["Equity"] * len(work)))
    work = work[ac.astype(str).str.lower().eq("equity")].copy()
    work["mcap_score"] = pd.to_numeric(
        work["Market Value"].astype(str).str.replace(",", "", regex=False),
        errors="coerce",
    )
    work["sector"] = work["Sector"].map(_normalize_us_sector)
    work["ticker"] = work["Ticker"].map(_normalize_us_ticker)
    work = work.dropna(subset=["sector", "ticker", "mcap_score"])
    work = work.sort_values("mcap_score", ascending=False)

    parts: list[pd.DataFrame] = []
    for sector in SECTOR_ORDER:
        sub = work.loc[work["sector"] == sector, ["ticker", "sector", "mcap_score"]].head(max_per_sector)
        parts.append(sub)

    out = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["ticker", "sector", "mcap_score"])

    try:
        sp = _fetch_sp500_table()
        sp_work = sp.copy()
        sp_work["sector"] = sp_work["Sector"].map(_normalize_us_sector)
        sp_work["ticker"] = sp_work["Ticker"].map(_normalize_us_ticker)
        sp_work = sp_work.dropna(subset=["sector", "ticker"])
        extras: list[dict[str, Any]] = []
        for sector in SECTOR_ORDER:
            sec_mv = work.loc[work["sector"] == sector, "mcap_score"]
            floor_w = float(sec_mv.min()) * 0.25 if len(sec_mv) > 0 else 1.0
            existing = set(out.loc[out["sector"] == sector, "ticker"].astype(str))
            for _, r in sp_work.loc[sp_work["sector"] == sector].iterrows():
                t = str(r["ticker"])
                if t in existing:
                    continue
                existing.add(t)
                extras.append({"ticker": t, "sector": sector, "mcap_score": max(floor_w, 1.0)})
        if extras:
            out = pd.concat([out, pd.DataFrame(extras)], ignore_index=True)
    except Exception:
        pass

    out = out.sort_values("mcap_score", ascending=False).drop_duplicates(subset=["ticker"], keep="first")
    out["avg_amount"] = None
    return out.reset_index(drop=True)


def gather_kr_candidates(max_per_sector: int = 200, asof: str | None = None) -> pd.DataFrame:
    """Per (market, sector) mcap-sorted head; KOSDAQ quality filter; optional `avg_amount` for dormant band."""
    master = pd.read_csv(KR_STOCK_MASTER_URL, dtype={"Symbol": str, "Industy_code": str})
    master = master[master["Listing"].astype(str).str.lower().eq("true")].copy()
    master["Symbol"] = master["Symbol"].astype(str).str.zfill(6)
    master["__sector"] = master.apply(_classify_kr_sector, axis=1)

    try:
        cap_all = _fetch_kr_market_cap_frame(asof=asof)
    except Exception:
        cap_all = load_kr_cap_frame_pykrx(asof)

    records: list[dict[str, Any]] = []
    for market in ("KOSPI", "KOSDAQ"):
        cap = cap_all[cap_all["Market"].astype(str).str.upper().eq(market)].copy()
        cap = cap.merge(master[["Symbol", "__sector"]], on="Symbol", how="inner")
        if market == "KOSDAQ":
            cap = _filter_kosdaq_quality(cap)
        cap = cap.dropna(subset=["__sector", "__mcap"]).sort_values("__mcap", ascending=False)
        for sector in SECTOR_ORDER:
            sub = cap.loc[cap["__sector"] == sector].head(max_per_sector)
            for _, r in sub.iterrows():
                amt = r.get("__avg_amount_20d")
                records.append(
                    {
                        "ticker": str(r["Symbol"]).zfill(6),
                        "sector": sector,
                        "mcap_score": float(r["__mcap"]),
                        "avg_amount": float(amt) if pd.notna(amt) else None,
                    }
                )

    if not records:
        return pd.DataFrame(columns=["ticker", "sector", "mcap_score", "avg_amount"])

    out = pd.DataFrame(records)
    out = out.sort_values("mcap_score", ascending=False).drop_duplicates(subset=["ticker"], keep="first")
    return out.reset_index(drop=True)


def _band_bounds(n: int) -> tuple[int, int, int]:
    """Indices on mcap-desc rows: [0,a), [a,b), [b,c), [c,n) = large/mid/small/dormant(mcap)."""
    if n <= 0:
        return 0, 0, 0
    a = max(1, math.ceil(n * 0.25))
    b = max(a, math.ceil(n * 0.70))
    c = max(b, math.ceil(n * 0.95))
    c = min(c, n)
    b = min(b, c)
    a = min(a, b)
    return a, b, c


def select_balanced_rows(
    candidates: pd.DataFrame,
    n_total: int,
    *,
    sector_order: list[str] | None = None,
    band_weights: tuple[float, float, float, float] = (0.25, 0.45, 0.25, 0.05),
    use_amount_dormant: bool = False,
) -> tuple[list[tuple[str, str]], dict[str, int], list[str]]:
    """
    Returns (ticker, sector) rows up to n_total, per-sector counts, warnings.

    Sector counts stay near-even only if each sector's candidate pool is large enough. Quotas are
    clamped to observed pool sizes; freed seats round-robin to other sectors. **Never** appended by
    a global cross-sector mcap sort (that distorted KR counts before).
    """
    order = sector_order or list(SECTOR_ORDER)
    warnings: list[str] = []
    selected: set[str] = set()
    rows: list[tuple[str, str]] = []

    if candidates.empty:
        return [], {s: 0 for s in order}, ["no candidates"]

    unique_tickers = int(candidates["ticker"].astype(str).nunique())
    n_eff = min(n_total, unique_tickers)
    if n_eff < n_total:
        warnings.append(
            f"unique tickers in pool ({unique_tickers}) < requested {n_total}; selecting {n_eff} names"
        )

    caps = sector_candidate_caps(candidates, order)
    quotas = allocate_sector_quotas(n_eff, order)
    quotas, cap_warns = redistribute_quotas_to_caps(quotas, caps, order)
    warnings.extend(cap_warns)

    need_avg = use_amount_dormant and "avg_amount" in candidates.columns

    for sector in order:
        q = quotas.get(sector, 0)
        if q <= 0:
            continue
        sec_df = candidates.loc[candidates["sector"] == sector].copy()
        if sec_df.empty:
            warnings.append(f"sector {sector}: no candidates")
            continue
        sec_df = sec_df.sort_values("mcap_score", ascending=False).reset_index(drop=True)
        n = len(sec_df)
        a, b, c = _band_bounds(n)

        pool_large = sec_df.iloc[:a]["ticker"].astype(str).tolist()
        pool_mid = sec_df.iloc[a:b]["ticker"].astype(str).tolist()
        pool_small = sec_df.iloc[b:c]["ticker"].astype(str).tolist()
        pool_dorm_mcap = sec_df.iloc[c:n]["ticker"].astype(str).tolist()

        pool_dorm_amt: list[str] = []
        if need_avg:
            amt_df = sec_df.dropna(subset=["avg_amount"]).sort_values("avg_amount", ascending=True)
            if len(amt_df) >= 1:
                nd = max(1, min(len(amt_df), max(1, math.ceil(q * band_weights[3] / sum(band_weights)))))
                pool_dorm_amt = amt_df.head(nd)["ticker"].astype(str).tolist()

        # Dormant: prefer low-amount names, then mcap tail; keep order unique
        pool_dorm: list[str] = []
        seen_b: set[str] = set()
        for t in pool_dorm_amt + pool_dorm_mcap:
            if t not in seen_b:
                pool_dorm.append(t)
                seen_b.add(t)

        pools: list[list[str]] = [pool_large, pool_mid, pool_small, pool_dorm]
        targets = _band_targets_exact(q, band_weights)
        if not pool_dorm and targets[3] > 0:
            targets[1] += targets[3]
            targets[3] = 0

        ptrs = [0, 0, 0, 0]
        picks: list[str] = []
        picks_set: set[str] = set()
        max_iter = q * 12
        it = 0
        while len(picks) < q and it < max_iter:
            it += 1
            progressed = False
            for bi in range(4):
                if len(picks) >= q:
                    break
                if targets[bi] <= 0:
                    continue
                while ptrs[bi] < len(pools[bi]):
                    t = pools[bi][ptrs[bi]]
                    ptrs[bi] += 1
                    if t in selected or t in picks_set:
                        continue
                    picks.append(t)
                    picks_set.add(t)
                    targets[bi] -= 1
                    progressed = True
                    break
            if not progressed:
                break

        # fill sector quota from any remaining rows
        if len(picks) < q:
            for i in range(n):
                if len(picks) >= q:
                    break
                t = str(sec_df.iloc[i]["ticker"])
                if t in selected or t in picks_set:
                    continue
                picks.append(t)
                picks_set.add(t)

        for t in picks[:q]:
            if t in selected:
                continue
            selected.add(t)
            rows.append((t, sector))

        filled = sum(1 for tt, ss in rows if ss == sector)
        if filled < q:
            warnings.append(f"sector {sector}: filled {filled}/{q}")

    counts = {s: sum(1 for t, ss in rows if ss == s) for s in order}
    return rows, counts, warnings


def balanced_us_univ_rows(n: int, max_per_sector: int = 200) -> tuple[list[tuple[str, str]], dict[str, int], list[str]]:
    cand = gather_us_candidates(max_per_sector=max_per_sector)
    return select_balanced_rows(cand, n_total=n, use_amount_dormant=False)


def balanced_kr_univ_rows(
    n: int, *, max_per_sector: int = 200, asof: str | None = None
) -> tuple[list[tuple[str, str]], dict[str, int], list[str]]:
    cand = gather_kr_candidates(max_per_sector=max_per_sector, asof=asof)
    return select_balanced_rows(cand, n_total=n, use_amount_dormant=True)
