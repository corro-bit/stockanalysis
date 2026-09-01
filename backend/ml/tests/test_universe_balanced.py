"""Offline tests for sector quotas and balanced selection (no network)."""

from __future__ import annotations

import pandas as pd
import pytest

from ml.dynamic_universe import SECTOR_ORDER
from ml.universe_balanced import (
    allocate_sector_quotas,
    redistribute_quotas_to_caps,
    sector_candidate_caps,
    select_balanced_rows,
    _band_targets_exact,
)


def test_allocate_sector_quotas_sums_to_n():
    for n in (0, 1, 10, 11, 27, 300, 305):
        q = allocate_sector_quotas(n, SECTOR_ORDER)
        assert sum(q.values()) == n
        if n > 0 and q:
            assert min(q.values()) >= n // len(SECTOR_ORDER)
            assert max(q.values()) <= (n // len(SECTOR_ORDER)) + 1


def test_band_targets_exact_matches_quota():
    for quota in range(50):
        t = _band_targets_exact(quota, (0.25, 0.45, 0.25, 0.05))
        assert sum(t) == quota
        assert len(t) == 4


@pytest.mark.parametrize("use_amt", [False, True])
def test_select_balanced_rows_quotas_unique(use_amt):
    sectors = ["technology", "financials"]
    quotas = allocate_sector_quotas(22, sectors)
    assert sum(quotas.values()) == 22
    rows: list[dict] = []
    for si, sector in enumerate(sectors):
        for i in range(40):
            row = {"ticker": f"{sector[0]}_{si}_{i}", "sector": sector, "mcap_score": 10000.0 - i - si * 0.01}
            if use_amt:
                row["avg_amount"] = float(i * 1000 + si)
            rows.append(row)
    cand = pd.DataFrame(rows)
    out, counts, warns = select_balanced_rows(
        cand, 22, sector_order=sectors, use_amount_dormant=use_amt
    )
    assert len(out) == 22
    tickers = [t for t, _ in out]
    assert len(tickers) == len(set(tickers))
    assert counts.get("technology", 0) + counts.get("financials", 0) == 22


def test_select_balanced_truncates_to_feasible_size_not_global_overflow():
    """Pool smaller than requested n ⇒ n_eff=min; sector split stays proportional (no mcap-global dump)."""
    sectors = SECTOR_ORDER[:3]
    n_requested = 12
    rows = []
    for sector in sectors:
        for i in range(3):
            rows.append({"ticker": f"{sector}_{i}", "sector": sector, "mcap_score": 100 - i})
    cand = pd.DataFrame(rows)
    out, counts, warns = select_balanced_rows(cand, n_requested, sector_order=sectors)
    assert len(out) == 9 == cand["ticker"].nunique()
    assert sum(counts.values()) == 9
    assert all(counts[s] == 3 for s in sectors)
    assert any("unique tickers in pool" in w for w in warns)


def test_redistribute_quotas_softens_tight_sectors():
    order = ["A", "B", "C"]
    caps = {"A": 40, "B": 40, "C": 1}
    q = allocate_sector_quotas(30, order)
    assert sum(q.values()) == 30
    out, warns = redistribute_quotas_to_caps(q, caps, order)
    assert sum(out.values()) == 30
    assert out["C"] == 1
    assert max(out["A"], out["B"]) <= 40
    assert warns == []


def test_select_balanced_duplicate_ticker_cross_sector_removed():
    """Same ticker id in two sector rows can only appear once globally in output."""
    cand = pd.DataFrame(
        [
            {"ticker": "SHARED", "sector": "technology", "mcap_score": 999},
            {"ticker": "SHARED", "sector": "financials", "mcap_score": 998},
            {"ticker": "AAA", "sector": "technology", "mcap_score": 997},
            {"ticker": "BBB", "sector": "financials", "mcap_score": 996},
        ]
    )
    sectors = ["technology", "financials"]
    out, _, _ = select_balanced_rows(cand, 4, sector_order=sectors)
    assert sum(1 for t, _ in out if t == "SHARED") <= 1
