#!/usr/bin/env python3
"""CLI for US/KR hybrid sector training: data phase (SQLite pipeline) vs model train phase (XGB+PPO).

Examples (repo root):

  python scripts/sector_hybrid.py data --profile expanded
  python scripts/sector_hybrid.py train --profile expanded
  python scripts/sector_hybrid.py all --profile expanded

`train` assumes `state_daily_v2` in the SQLite DB already covers US55/KR55 tickers
(typically after `data` or `all` with the same profile, start/end, db_path).

Env: FRED_API_KEY, FMP_API_KEY as used by backend/ml/data_pipeline.py.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _bootstrap_path() -> None:
    backend = REPO_ROOT / "backend"
    s = str(backend)
    if s not in sys.path:
        sys.path.insert(0, s)


def _sector_params(ns: argparse.Namespace):
    _bootstrap_path()
    from ml.sector_train_phases import SectorTrainPhaseParams

    return SectorTrainPhaseParams(
        profile=ns.profile,
        start=ns.start,
        end=ns.end,
        db_path=ns.db_path,
        timesteps=ns.timesteps,
        eval_ratio=ns.eval_ratio,
        seed=ns.seed,
        max_tickers=ns.max_tickers,
        use_mock_fundamentals=ns.use_mock_fundamentals,
    )


def _shared_args(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--profile",
        type=str,
        default="markets",
        help="markets=data/markets us+kr universe.csv (~600). expanded=larger dynamic universe.",
    )
    p.add_argument("--start", type=str, default="2014-01-01")
    p.add_argument("--end", type=str, required=False, default=None)
    p.add_argument("--db-path", type=str, default="ml/data_lake_v2.db")
    p.add_argument("--timesteps", type=int, default=1_200_000)
    p.add_argument("--eval-ratio", type=float, default=0.2)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--max-tickers", type=int, default=0)
    p.add_argument("--use-mock-fundamentals", action="store_true")


def cmd_data(ns: argparse.Namespace) -> int:
    from datetime import date

    if ns.end is None:
        ns.end = date.today().isoformat()
    params = _sector_params(ns)
    from ml.sector_train_phases import run_sector_data_phase

    print(f"[sector_hybrid:data] profile={params.profile} db_path={params.db_path}", flush=True)
    r = run_sector_data_phase(params)
    print(
        f"[sector_hybrid:data] ok_pipeline={r.ok_pipeline}/{r.total} fail_pipeline={r.fail_pipeline} "
        f"db={r.resolved_db}",
        flush=True,
    )
    ok = r.ok_pipeline > 0
    return 0 if ok else 1


def cmd_train(ns: argparse.Namespace) -> int:
    from datetime import date

    if ns.end is None:
        ns.end = date.today().isoformat()
    params = _sector_params(ns)
    from ml import resolve_ml_data_db_path
    from ml.sector_train_phases import TRAIN_UNIFIED_STEPS, run_sector_model_train_phase
    from ml.train_sector_universe import resolve_universe

    tickers = resolve_universe(params.profile)
    if params.max_tickers and params.max_tickers > 0:
        tickers = tickers[: params.max_tickers]
    data_total = len(tickers)
    if data_total == 0:
        print("[sector_hybrid:train] error: resolve_universe returned 0 tickers", file=sys.stderr)
        return 1
    db = resolve_ml_data_db_path(params.db_path)
    print(
        f"[sector_hybrid:train] profile={params.profile} tickers={data_total} db={db} "
        "(expects state_daily_v2 rows for US55/KR55)",
        flush=True,
    )
    r = run_sector_model_train_phase(
        params,
        resolved_db=db,
        data_phase_total_tickers=data_total,
    )
    print(
        f"[sector_hybrid:train] ok_train={r.ok_train}/{TRAIN_UNIFIED_STEPS} fail_train={r.fail_train}",
        flush=True,
    )
    return 0 if r.fail_train == 0 else 1


def cmd_all(ns: argparse.Namespace) -> int:
    c1 = cmd_data(ns)
    if c1 != 0:
        return c1
    return cmd_train(ns)


def main() -> int:
    parser = argparse.ArgumentParser(description="Hybrid sector ML: data vs train phases")
    sub = parser.add_subparsers(dest="command", required=True)

    p_data = sub.add_parser("data", help="Run per-ticker run_pipeline only (SQLite)")
    _shared_args(p_data)
    p_data.set_defaults(func=cmd_data)

    p_train = sub.add_parser("train", help="Unified XGB + backfill + PPO only (DB must exist)")
    _shared_args(p_train)
    p_train.set_defaults(func=cmd_train)

    p_all = sub.add_parser("all", help="data then train")
    _shared_args(p_all)
    p_all.set_defaults(func=cmd_all)

    ns = parser.parse_args()
    return int(ns.func(ns))


if __name__ == "__main__":
    sys.exit(main())
