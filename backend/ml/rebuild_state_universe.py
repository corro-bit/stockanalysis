from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date
from typing import Literal

from .data_pipeline import run_pipeline
from .unified_universe import build_sector_kr55_universe, build_sector_us55_universe


@dataclass
class RebuildResult:
    tickers_total: int
    tickers_ok: int
    tickers_failed: int


def rebuild_universe(
    *,
    region: Literal["us", "kr"],
    start: str,
    end: str,
    state_table: str,
    db_path: str | None,
    use_mock_fundamentals: bool,
    train_xgb: bool,
) -> RebuildResult:
    tickers = build_sector_us55_universe() if region == "us" else build_sector_kr55_universe()
    ok = 0
    failed = 0
    for t in tickers:
        try:
            run_pipeline(
                ticker=t,
                start=start,
                end=end,
                db_path=db_path,
                fred_api_key=None,
                fmp_api_key=None,
                force_mock_fundamentals=bool(use_mock_fundamentals),
                state_table=state_table,
                train_xgb=bool(train_xgb),
            )
            ok += 1
        except Exception as exc:
            failed += 1
            print(f"[rebuild_state_universe] FAIL ticker={t}: {exc}")
    return RebuildResult(tickers_total=len(tickers), tickers_ok=ok, tickers_failed=failed)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Rebuild state_daily_v2 rows for a full regional universe.")
    p.add_argument("--region", required=True, choices=["us", "kr"])
    p.add_argument("--start", default="2016-01-01")
    p.add_argument("--end", default=date.today().isoformat())
    p.add_argument("--state-table", default="state_daily_v2", choices=["state_daily", "state_daily_v2"])
    p.add_argument("--db-path", default=None)
    p.add_argument("--use-mock-fundamentals", action="store_true")
    p.add_argument("--train-xgb", action="store_true", help="Also train per-ticker local XGB (slow)")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    res = rebuild_universe(
        region=str(args.region),
        start=str(args.start),
        end=str(args.end),
        state_table=str(args.state_table),
        db_path=args.db_path,
        use_mock_fundamentals=bool(args.use_mock_fundamentals),
        train_xgb=bool(args.train_xgb),
    )
    print(
        f"[rebuild_state_universe] region={args.region} total={res.tickers_total} ok={res.tickers_ok} failed={res.tickers_failed}"
    )


if __name__ == "__main__":
    main()

