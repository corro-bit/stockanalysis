#!/usr/bin/env python3
"""Build data/markets/{us,kr}/universe.csv from dynamic_universe (legacy) or balanced bands."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _prediction_config_n() -> tuple[int, int]:
    sys.path.insert(0, str(REPO_ROOT / "prediction"))
    from config import N_KR_UNIVERSE, N_US_UNIVERSE  # noqa: E402

    return N_US_UNIVERSE, N_KR_UNIVERSE


def _legacy_rows(market: str, du, *, n_target: int) -> list[tuple[str, str]]:
    sys.path.insert(0, str(REPO_ROOT / "backend"))
    from ml.dynamic_universe import SECTOR_ORDER, _normalize_us_ticker

    sm = du.us_by_sector if market == "us" else du.kr_by_sector
    rows: list[tuple[str, str]] = []
    seen: set[str] = set()
    for sector in SECTOR_ORDER:
        for raw in sm.get(sector, []) or []:
            t = str(raw).strip().upper()
            if market == "kr":
                t = re.sub(r"\.(KS|KQ)$", "", t)
                if not re.fullmatch(r"[0-9]{1,6}", t):
                    continue
                t = t.zfill(6)
            else:
                t = _normalize_us_ticker(t)
            if not t or t in seen:
                continue
            seen.add(t)
            rows.append((t, sector))
    return rows[:n_target]


def _normalize_cli_asof(raw: str | None) -> str | None:
    """YAML-style `...` → None (latest); malformed → stderr + exit 2."""
    if raw is None:
        return None
    s = str(raw).strip()
    if not s or s in ("...", "…", "."):
        return None
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        print(
            "error: --asof must be YYYY-MM-DD (예: --asof 2026-05-04). 줄임표(...)는 빼거나 생략하세요.",
            file=sys.stderr,
        )
        sys.exit(2)
    return s


def _ensure_len(rows: list[tuple[str, str]], n_target: int, market: str) -> None:
    if len(rows) < n_target:
        print(
            f"error: only {len(rows)} tickers available for market={market} "
            f"(need {n_target}). Increase --max-per-sector (--balanced) or --top-n (--legacy).",
            file=sys.stderr,
        )
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export fixed-N universe CSV for US/KR/Both.")
    parser.add_argument("--market", choices=("us", "kr", "both"), required=True)
    parser.add_argument(
        "--strategy",
        choices=("legacy", "balanced"),
        default=None,
        help="legacy=sector-ordered flatten from build_dynamic_universe; balanced=sector quotas + mcap bands. "
        "Default: balanced if --market both, else legacy.",
    )
    parser.add_argument("--top-n", type=int, default=15, help="(legacy) Per-sector cap passed to dynamic_universe")
    parser.add_argument(
        "--max-per-sector",
        type=int,
        default=200,
        help="(balanced) Candidate rows per sector from IWB/KR pools before selection",
    )
    parser.add_argument("--n", type=int, default=None, help="Exact row count (default: config N_*_UNIVERSE)")
    parser.add_argument("--n-us", type=int, default=None, help="When --market both, override US row count")
    parser.add_argument("--n-kr", type=int, default=None, help="When --market both, override KR row count")
    parser.add_argument(
        "--asof",
        type=str,
        default=None,
        help="Optional KR 스냅샷 영업일 YYYY-MM-DD (README 예시 줄임표 ... 금지; 생략 시 최근)",
    )
    args = parser.parse_args()
    args.asof = _normalize_cli_asof(args.asof)

    strat = args.strategy
    if strat is None:
        strat = "balanced" if args.market == "both" else "legacy"

    N_US, N_KR = _prediction_config_n()
    n_us = args.n_us if args.n_us is not None else (args.n if args.n is not None else N_US)
    n_kr = args.n_kr if args.n_kr is not None else (args.n if args.n is not None else N_KR)

    sys.path.insert(0, str(REPO_ROOT / "backend"))
    import pandas as pd  # noqa: E402

    if strat == "legacy":
        from ml.dynamic_universe import SECTOR_ORDER, _normalize_us_ticker, build_dynamic_universe

        du = build_dynamic_universe(top_n=args.top_n, asof=args.asof)
        if args.market == "both":
            for mk, nt in ("us", n_us), ("kr", n_kr):
                rows = _legacy_rows(mk, du, n_target=nt)
                _ensure_len(rows, nt, mk)
                out_dir = REPO_ROOT / "data" / "markets" / mk
                out_dir.mkdir(parents=True, exist_ok=True)
                csv_path = out_dir / "universe.csv"
                pd.DataFrame(rows, columns=["ticker", "sector"]).to_csv(csv_path, index=False)
                actual = pd.Series([s for _, s in rows]).value_counts().reindex(SECTOR_ORDER, fill_value=0)
                print(f"wrote {len(rows)} rows to {csv_path} [legacy] per-sector: {actual.to_dict()}")
            return

        n_target = n_us if args.market == "us" else n_kr
        rows = _legacy_rows(args.market, du, n_target=n_target)
        _ensure_len(rows, n_target, args.market)
        out_dir = REPO_ROOT / "data" / "markets" / args.market
        out_dir.mkdir(parents=True, exist_ok=True)
        csv_path = out_dir / "universe.csv"
        pd.DataFrame(rows, columns=["ticker", "sector"]).to_csv(csv_path, index=False)
        actual = pd.Series([s for _, s in rows]).value_counts().reindex(SECTOR_ORDER, fill_value=0)
        print(f"wrote {len(rows)} rows to {csv_path} [legacy] per-sector: {actual.to_dict()}")
        return

    # balanced
    from ml.dynamic_universe import SECTOR_ORDER
    from ml.universe_balanced import balanced_kr_univ_rows, balanced_us_univ_rows

    def run_balanced(market: str, n_target: int) -> None:
        if market == "us":
            rows, counts, warns = balanced_us_univ_rows(n_target, max_per_sector=args.max_per_sector)
        else:
            rows, counts, warns = balanced_kr_univ_rows(n_target, max_per_sector=args.max_per_sector, asof=args.asof)
        _ensure_len(rows, n_target, market)
        out_dir = REPO_ROOT / "data" / "markets" / market
        out_dir.mkdir(parents=True, exist_ok=True)
        csv_path = out_dir / "universe.csv"
        pd.DataFrame(rows, columns=["ticker", "sector"]).to_csv(csv_path, index=False)
        ordered = [counts.get(s, 0) for s in SECTOR_ORDER]
        print(f"wrote {len(rows)} rows to {csv_path} [balanced] per-sector counts: {dict(zip(SECTOR_ORDER, ordered))}")
        for w in warns:
            print(f"  warning: {w}", file=sys.stderr)

    if args.market == "both":
        run_balanced("us", n_us)
        run_balanced("kr", n_kr)
    elif args.market == "us":
        run_balanced("us", n_us)
    else:
        run_balanced("kr", n_kr)


if __name__ == "__main__":
    main()
