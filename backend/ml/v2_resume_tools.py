from __future__ import annotations

import argparse
import json
import sqlite3


def _coverage_sql() -> str:
    # Must match the rows the extractor can reasonably process.
    # We count only rows with non-empty headline; published_at is required by schema.
    return (
        "SELECT\n"
        "  COUNT(1) AS total_rows,\n"
        "  SUM(CASE WHEN a.id IS NOT NULL THEN 1 ELSE 0 END) AS processed_rows\n"
        "FROM news_raw_v2 r\n"
        "LEFT JOIN news_features_article_v2 a ON a.id = r.id\n"
        "WHERE r.ticker = ?\n"
        "  AND r.headline IS NOT NULL\n"
        "  AND length(trim(r.headline)) > 0\n"
        "  AND date(r.published_at) >= date(?)\n"
        "  AND date(r.published_at) <= date(?)\n"
    )


def cmd_coverage(db_path: str, ticker: str, start: str, end: str) -> int:
    conn = sqlite3.connect(db_path)
    try:
        total_rows, processed_rows = conn.execute(_coverage_sql(), (ticker, start, end)).fetchone()
        total_rows = int(total_rows or 0)
        processed_rows = int(processed_rows or 0)
        out = {
            "ticker": str(ticker),
            "total_rows": total_rows,
            "processed_rows": processed_rows,
            "remaining_rows": max(0, total_rows - processed_rows),
        }
        print(json.dumps(out))
        return 0
    finally:
        conn.close()


def cmd_first_incomplete(db_path: str, tickers_json: str, start: str, end: str) -> int:
    tickers = json.loads(tickers_json or "[]")
    if not isinstance(tickers, list):
        raise ValueError("tickers_json must be a JSON array")
    conn = sqlite3.connect(db_path)
    try:
        sql = _coverage_sql()
        for t in tickers:
            ticker = str(t)
            total_rows, processed_rows = conn.execute(sql, (ticker, start, end)).fetchone()
            total_rows = int(total_rows or 0)
            processed_rows = int(processed_rows or 0)
            if total_rows > processed_rows:
                print(
                    json.dumps(
                        {
                            "ticker": ticker,
                            "total_rows": total_rows,
                            "processed_rows": processed_rows,
                            "remaining_rows": total_rows - processed_rows,
                        }
                    )
                )
                return 0
        return 0
    finally:
        conn.close()


def cmd_reset_derived(db_path: str, ticker: str, start: str, end: str) -> int:
    conn = sqlite3.connect(db_path)
    try:
        targets: dict[str, tuple[str, tuple[str, str, str]]] = {
            "news_features_article_v2": ("ticker = ? AND date >= ? AND date <= ?", (ticker, start, end)),
            "news_features_daily_v2": ("ticker = ? AND date >= ? AND date <= ?", (ticker, start, end)),
            "state_daily_v2": ("ticker = ? AND date >= ? AND date <= ?", (ticker, start, end)),
        }
        deleted: dict[str, int] = {}
        for table, (where_sql, params) in targets.items():
            count = conn.execute(f"SELECT COUNT(1) FROM {table} WHERE {where_sql}", params).fetchone()[0]
            conn.execute(f"DELETE FROM {table} WHERE {where_sql}", params)
            deleted[table] = int(count or 0)
        conn.commit()
        print(json.dumps(deleted))
        return 0
    finally:
        conn.close()


def main() -> int:
    p = argparse.ArgumentParser(description="V2 resume helpers (coverage/first-incomplete/reset).")
    sub = p.add_subparsers(dest="cmd", required=True)

    pc = sub.add_parser("coverage", help="Print JSON coverage for one ticker.")
    pc.add_argument("--db-path", required=True)
    pc.add_argument("--ticker", required=True)
    pc.add_argument("--start", required=True)
    pc.add_argument("--end", required=True)

    pf = sub.add_parser("first-incomplete", help="Print JSON for first incomplete ticker (or empty).")
    pf.add_argument("--db-path", required=True)
    pf.add_argument("--tickers-json", required=True)
    pf.add_argument("--start", required=True)
    pf.add_argument("--end", required=True)

    pr = sub.add_parser("reset-derived", help="Delete derived v2 rows for ticker/date range; prints JSON counts.")
    pr.add_argument("--db-path", required=True)
    pr.add_argument("--ticker", required=True)
    pr.add_argument("--start", required=True)
    pr.add_argument("--end", required=True)

    args = p.parse_args()
    if args.cmd == "coverage":
        return cmd_coverage(args.db_path, str(args.ticker).upper(), args.start, args.end)
    if args.cmd == "first-incomplete":
        return cmd_first_incomplete(args.db_path, args.tickers_json, args.start, args.end)
    if args.cmd == "reset-derived":
        return cmd_reset_derived(args.db_path, str(args.ticker).upper(), args.start, args.end)
    raise AssertionError("unreachable")


if __name__ == "__main__":
    raise SystemExit(main())

