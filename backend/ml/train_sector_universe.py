from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

try:
    from . import resolve_ml_data_db_path
    from .data_pipeline import run_pipeline
    from .train_agent import train_ppo
except ImportError:  # pragma: no cover
    from data_pipeline import run_pipeline
    from train_agent import train_ppo

    _ML_DIR = Path(__file__).resolve().parent

    def resolve_ml_data_db_path(db_path: str | Path | None) -> Path:  # type: ignore[misc]
        if db_path is None:
            return (_ML_DIR / "data_lake_v2.db").resolve()
        s = str(db_path).strip()
        if not s:
            return (_ML_DIR / "data_lake_v2.db").resolve()
        p = Path(s)
        if p.is_absolute():
            return p.resolve()
        posix = p.as_posix()
        if posix.startswith("ml/"):
            return (_ML_DIR / posix[len("ml/") :]).resolve()
        return (_ML_DIR / p).resolve()


US_SECTOR_TICKERS: dict[str, list[str]] = {
    "technology": ["AAPL", "MSFT", "NVDA", "AVGO", "ORCL", "AMD", "CRM", "ADBE", "INTC", "CSCO", "QCOM", "TXN", "IBM"],
    "healthcare": ["LLY", "UNH", "JNJ", "ABBV", "MRK", "PFE", "TMO", "DHR", "ABT", "AMGN", "ISRG", "SYK", "GILD"],
    "financials": ["JPM", "BAC", "WFC", "GS", "MS", "V", "MA", "AXP", "C", "SCHW", "BLK", "SPGI", "PGR"],
    "consumer_discretionary": ["AMZN", "TSLA", "HD", "NKE", "MCD", "SBUX", "BKNG", "LOW", "TJX", "F", "GM", "MAR", "CMG"],
    "consumer_staples": ["PG", "KO", "PEP", "COST", "WMT", "PM", "MO", "TGT", "EL", "CL", "KMB", "HSY", "K"],
    "energy": ["XOM", "CVX", "COP", "SLB", "EOG", "MPC", "PSX", "VLO", "OXY", "HAL", "BKR", "WMB"],
    "industrials": ["GE", "CAT", "UNP", "HON", "LMT", "RTX", "BA", "UPS", "FDX", "DE", "MMM", "ETN", "EMR"],
    "materials": ["LIN", "SHW", "FCX", "NUE", "APD", "ECL", "DOW", "NEM", "VMC", "STLD", "CTVA", "ALB"],
    "real_estate": ["PLD", "AMT", "EQIX", "CCI", "SPG", "PSA", "O", "WELL", "DLR", "AVB", "WY", "CBRE"],
    "communication": ["META", "GOOGL", "NFLX", "DIS", "TMUS", "CMCSA", "VZ", "T", "CHTR", "EA", "TTWO", "WBD"],
    "utilities": ["NEE", "SO", "DUK", "CEG", "SRE", "D", "AEP", "EXC", "XEL", "ED", "PEG", "AWK"],
}

KR_SECTOR_TICKERS: dict[str, list[str]] = {
    "technology": ["005930.KS", "000660.KS", "006400.KS", "011070.KS", "042700.KS", "022100.KS", "018260.KS", "253450.KQ", "030190.KQ"],
    "healthcare": ["207940.KS", "068270.KS", "000100.KS", "028300.KQ", "302440.KS", "322280.KS", "008930.KS", "069620.KS", "006280.KS"],
    "financials": ["105560.KS", "055550.KS", "086790.KS", "138040.KS", "032830.KS", "316140.KS", "000810.KS", "024110.KS", "016360.KS", "006800.KS"],
    "consumer_discretionary": ["005380.KS", "000270.KS", "012330.KS", "008770.KS", "035250.KS", "021240.KS", "081660.KS", "004170.KS", "018880.KS", "204320.KS"],
    "consumer_staples": ["097950.KS", "033780.KS", "051900.KS", "271560.KS", "282330.KS", "090430.KS", "000080.KS", "004370.KS", "005300.KS", "007310.KS"],
    "energy": ["096770.KS", "010950.KS", "078930.KS", "267250.KS", "017940.KS", "009830.KS", "112610.KS", "014530.KS", "000440.KS", "322000.KS"],
    "industrials": ["329180.KS", "012450.KS", "028260.KS", "034020.KS", "011200.KS", "047040.KS", "000720.KS", "042660.KS", "064350.KS", "047810.KS"],
    "materials": ["005490.KS", "051910.KS", "010130.KS", "011780.KS", "086520.KQ", "004020.KS", "010060.KS", "006120.KS", "001430.KS", "247540.KQ"],
    "real_estate": ["365550.KS", "395400.KS", "330590.KS", "352770.KS", "293940.KS", "348950.KS", "357250.KS", "350520.KS", "334890.KS"],
    "communication": ["035420.KS", "035720.KS", "017670.KS", "030200.KS", "032640.KS", "259960.KS", "036570.KS", "066570.KS", "051500.KS", "035900.KQ"],
    "utilities": ["015760.KS", "036460.KS", "004690.KS", "017390.KS", "117580.KS", "051600.KS", "052690.KS", "071320.KS"],
}

SECTOR_ORDER = list(US_SECTOR_TICKERS.keys())

_ML_DIR = Path(__file__).resolve().parent


def repo_root_from_ml() -> Path:
    """backend/ml -> repo root."""
    return _ML_DIR.parent.parent


def markets_universe_csv_paths(repo: Path | None = None) -> tuple[Path, Path]:
    r = repo or repo_root_from_ml()
    return r / "data" / "markets" / "us" / "universe.csv", r / "data" / "markets" / "kr" / "universe.csv"


def _kr_symbol6_to_yf_suffix_map(asof: str | None = None) -> dict[str, str]:
    """Map 6-digit KR code -> '.KS' or '.KQ' from latest cap snapshot (network)."""
    try:
        from .dynamic_universe import _fetch_kr_market_cap_frame, load_kr_cap_frame_pykrx
    except ImportError:  # pragma: no cover
        from dynamic_universe import _fetch_kr_market_cap_frame, load_kr_cap_frame_pykrx  # type: ignore

    try:
        cap = _fetch_kr_market_cap_frame(asof=asof)
    except Exception:
        cap = load_kr_cap_frame_pykrx(asof)
    if cap is None or len(cap) == 0:
        return {}
    out: dict[str, str] = {}
    for _, r in cap.iterrows():
        sym = str(r["Symbol"]).strip().zfill(6)
        mkt = str(r.get("Market", "")).strip().upper()
        out[sym] = ".KQ" if mkt == "KOSDAQ" else ".KS"
    return out


def load_markets_universe_split(*, asof: str | None = None) -> tuple[list[str], list[str]]:
    """
    Read `data/markets/{us,kr}/universe.csv` (same source as balanced export).
    US: column ticker for yfinance. KR: 6-digit codes -> add .KS/.KQ from cap market.
    """
    import pandas as pd

    us_p, kr_p = markets_universe_csv_paths()
    if not us_p.is_file() or not kr_p.is_file():
        raise FileNotFoundError(
            f"markets profile needs both {us_p} and {kr_p}. "
            f"Generate with: python scripts/export_market_universe.py --market both"
        )
    us_df = pd.read_csv(us_p, dtype={"ticker": str})
    kr_df = pd.read_csv(kr_p, dtype={"ticker": str})
    if "ticker" not in us_df.columns or "ticker" not in kr_df.columns:
        raise ValueError("universe.csv must have a 'ticker' column")
    us_list = [str(x).strip().upper() for x in us_df["ticker"].tolist() if str(x).strip()]
    kr_codes = [str(x).strip().zfill(6) for x in kr_df["ticker"].tolist() if str(x).strip()]
    sfx = _kr_symbol6_to_yf_suffix_map(asof=asof)
    kr_yf: list[str] = []
    for c in kr_codes:
        suf = sfx.get(c, ".KS")
        kr_yf.append(f"{c}{suf}")

    def _dedupe(xs: list[str]) -> list[str]:
        seen: set[str] = set()
        o: list[str] = []
        for t in xs:
            if t in seen:
                continue
            seen.add(t)
            o.append(t)
        return o

    return _dedupe(us_list), _dedupe(kr_yf)


def regional_training_tickers(profile: str) -> tuple[list[str], list[str]]:
    """Regional pools passed to unified XGB + PPO; must match tickers populated in SQLite."""
    p = profile.strip().lower()
    if p == "markets":
        return load_markets_universe_split(asof=os.getenv("SECTOR_UNIVERSE_ASOF") or None)
    from .unified_universe import build_sector_kr55_universe, build_sector_us55_universe

    return build_sector_us55_universe(), build_sector_kr55_universe()


@dataclass
class RunRow:
    ticker: str
    stage: str
    ok: bool
    message: str


def _flatten_unique(src: dict[str, list[str]]) -> list[str]:
    seen = set()
    out: list[str] = []
    for sector in SECTOR_ORDER:
        for t in src[sector]:
            if t not in seen:
                seen.add(t)
                out.append(t)
    return out


def resolve_universe(profile: str) -> list[str]:
    profile = profile.lower()
    top_n = int(os.getenv("SECTOR_UNIVERSE_TOP_N", "15"))
    asof = os.getenv("SECTOR_UNIVERSE_ASOF") or None
    if profile == "markets":
        us_l, kr_l = load_markets_universe_split(asof=asof)
        return us_l + kr_l
    if profile in ("expanded", "sector-expanded", "large"):
        try:
            from .dynamic_universe import build_dynamic_universe
        except ImportError:  # pragma: no cover
            from dynamic_universe import build_dynamic_universe

        uni = build_dynamic_universe(top_n=top_n, asof=asof)
        return uni.us_tickers + uni.kr_tickers
    if profile in ("expanded-us", "us-expanded", "large-us"):
        try:
            from .dynamic_universe import build_dynamic_us_sector_tickers, flatten_sector_tickers
        except ImportError:  # pragma: no cover
            from dynamic_universe import build_dynamic_us_sector_tickers, flatten_sector_tickers

        return flatten_sector_tickers(build_dynamic_us_sector_tickers(top_n=top_n))
    if profile in ("expanded-kr", "kr-expanded", "large-kr"):
        try:
            from .dynamic_universe import build_dynamic_kr_sector_tickers, flatten_sector_tickers
        except ImportError:  # pragma: no cover
            from dynamic_universe import build_dynamic_kr_sector_tickers, flatten_sector_tickers

        return flatten_sector_tickers(build_dynamic_kr_sector_tickers(top_n=top_n, asof=asof))
    if profile == "sector11-us":
        return [US_SECTOR_TICKERS[s][0] for s in SECTOR_ORDER]
    if profile == "sector11-kr":
        return [KR_SECTOR_TICKERS[s][0] for s in SECTOR_ORDER]
    if profile == "sector11-all":
        return [US_SECTOR_TICKERS[s][0] for s in SECTOR_ORDER] + [KR_SECTOR_TICKERS[s][0] for s in SECTOR_ORDER]
    if profile == "sector110":
        out: list[str] = []
        for s in SECTOR_ORDER:
            out.extend(US_SECTOR_TICKERS[s][:5])
            out.extend(KR_SECTOR_TICKERS[s][:5])
        return out
    if profile == "us-all":
        return _flatten_unique(US_SECTOR_TICKERS)
    if profile == "kr-all":
        return _flatten_unique(KR_SECTOR_TICKERS)
    if profile == "all":
        return _flatten_unique(US_SECTOR_TICKERS) + _flatten_unique(KR_SECTOR_TICKERS)
    raise ValueError(f"Unsupported profile: {profile}")


def _canonical_model_key(ticker: str) -> str:
    t = ticker.strip().upper()
    base = t.replace(".KS", "").replace(".KQ", "")
    if base.isdigit():
        return base.zfill(6)
    return t


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Auto-train DRL models for tickers used in the 11-sector universe."
    )
    p.add_argument(
        "--profile",
        default="sector11-us",
        choices=[
            "sector11-us",
            "sector11-kr",
            "sector11-all",
            "sector110",
            "us-all",
            "kr-all",
            "all",
            "expanded",
            "expanded-us",
            "expanded-kr",
        ],
        help="Ticker universe preset (sector110 = 110 tickers for pipeline; use API for US55+KR55 dual PPO)",
    )
    p.add_argument("--start", default="2014-01-01")
    p.add_argument("--end", default=date.today().isoformat())
    p.add_argument("--db-path", default=None, help="SQLite db path")
    p.add_argument("--timesteps", type=int, default=int(os.getenv("PPO_TIMESTEPS", "120000")))
    p.add_argument("--eval-ratio", type=float, default=0.2)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--max-tickers", type=int, default=0, help="0 means all")
    p.add_argument(
        "--universe-asof",
        default=os.getenv("SECTOR_UNIVERSE_ASOF"),
        help="YYYYMMDD/ISO date used for KR dynamic universe selection; helps avoid current-date universe leakage.",
    )
    p.add_argument("--use-mock-fundamentals", action="store_true")
    p.add_argument("--only-pipeline", action="store_true")
    p.add_argument("--only-train", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    if args.universe_asof:
        os.environ["SECTOR_UNIVERSE_ASOF"] = str(args.universe_asof)
    resolved_db = resolve_ml_data_db_path(args.db_path)
    tickers = resolve_universe(args.profile)
    if args.max_tickers and args.max_tickers > 0:
        tickers = tickers[: args.max_tickers]

    print(
        f"[auto-train] profile={args.profile} tickers={len(tickers)} start={args.start} end={args.end} "
        f"universe_asof={args.universe_asof or 'latest'} db={resolved_db}"
    )
    for i, t in enumerate(tickers, start=1):
        print(f"  {i:03d}. {t}")
    if args.dry_run:
        return

    rows: list[RunRow] = []
    for i, ticker in enumerate(tickers, start=1):
        print(f"\n[{i}/{len(tickers)}] {ticker} 시작")
        try:
            if not args.only_train:
                res = run_pipeline(
                    ticker=ticker,
                    start=args.start,
                    end=args.end,
                    db_path=resolved_db,
                    fred_api_key=os.getenv("FRED_API_KEY"),
                    fmp_api_key=os.getenv("FMP_API_KEY"),
                    force_mock_fundamentals=args.use_mock_fundamentals,
                    state_table="state_daily_v2",
                )
                rows.append(
                    RunRow(
                        ticker=ticker,
                        stage="pipeline",
                        ok=True,
                        message=f"state={res.rows_state} price={res.rows_price} fund={res.rows_fund} macro={res.rows_macro}",
                    )
                )
                print(f"  - pipeline OK: {rows[-1].message}")

            if not args.only_pipeline:
                model_out = Path(__file__).resolve().parent / "artifacts" / f"best_model_{_canonical_model_key(ticker)}.zip"
                tr = train_ppo(
                    ticker=ticker,
                    db_path=resolved_db,
                    state_table="state_daily_v2",
                    total_timesteps=args.timesteps,
                    eval_ratio=args.eval_ratio,
                    model_out_path=model_out,
                    seed=args.seed,
                )
                rows.append(
                    RunRow(
                        ticker=ticker,
                        stage="train",
                        ok=True,
                        message=f"train_rows={tr.train_rows} eval_rows={tr.eval_rows} model={tr.model_path}",
                    )
                )
                print(f"  - train OK: {rows[-1].message}")

        except Exception as exc:
            stage = "train" if args.only_train else "pipeline/train"
            rows.append(RunRow(ticker=ticker, stage=stage, ok=False, message=str(exc)))
            print(f"  - 실패: {exc}")
            continue

    ok_count = sum(1 for r in rows if r.ok and r.stage == "train")
    fail_count = sum(1 for r in rows if not r.ok)
    print("\n[auto-train] 완료")
    print(f"  train_success={ok_count} failures={fail_count}")
    if fail_count:
        print("  실패 목록:")
        for r in rows:
            if not r.ok:
                print(f"   - {r.ticker}: {r.message}")


if __name__ == "__main__":
    main()
