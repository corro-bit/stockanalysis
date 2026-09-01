from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable

import pandas as pd

from . import resolve_ml_data_db_path


@contextmanager
def sqlite_conn(db_path: str | Path | None = None):
    path = resolve_ml_data_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=120)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=120000;")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS price_daily (
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            adj_close REAL,
            volume REAL,
            source TEXT,
            PRIMARY KEY (ticker, date)
        );

        CREATE TABLE IF NOT EXISTS fundamentals_daily (
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,
            pe REAL,
            pb REAL,
            roe REAL,
            debt_to_equity REAL,
            altman_z REAL,
            source TEXT,
            PRIMARY KEY (ticker, date)
        );

        CREATE TABLE IF NOT EXISTS macro_daily (
            date TEXT NOT NULL PRIMARY KEY,
            vix REAL,
            t10y2y REAL,
            dxy_ret REAL,
            fed_rate REAL,
            source TEXT
        );

        CREATE TABLE IF NOT EXISTS news_raw (
            id TEXT NOT NULL PRIMARY KEY,
            ticker TEXT NOT NULL,
            published_at TEXT NOT NULL,
            headline TEXT,
            summary TEXT,
            source TEXT,
            url TEXT
        );

        -- -------------------------------------------------------------------
        -- V2 tables (string labels as source-of-truth + numeric mirrors)
        -- -------------------------------------------------------------------

        CREATE TABLE IF NOT EXISTS news_raw_v2 (
            id TEXT NOT NULL PRIMARY KEY,
            ticker TEXT NOT NULL,
            published_at TEXT NOT NULL,
            headline TEXT,
            summary TEXT,
            source TEXT,
            url TEXT
        );

        CREATE TABLE IF NOT EXISTS news_features_article_v2 (
            id TEXT NOT NULL PRIMARY KEY,
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,
            sentiment_label TEXT NOT NULL,
            impact_label TEXT NOT NULL,
            urgency_label TEXT NOT NULL,
            category TEXT NOT NULL,

            sentiment_score REAL NOT NULL,
            impact_magnitude REAL NOT NULL,
            urgency REAL NOT NULL,

            model TEXT,
            batch_size INTEGER,
            extraction_version TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS news_features_daily_v2 (
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,

            sentiment_label TEXT NOT NULL,
            impact_label TEXT NOT NULL,
            urgency_label TEXT NOT NULL,
            category TEXT NOT NULL,

            sentiment_score REAL NOT NULL,
            impact_magnitude REAL NOT NULL,
            urgency REAL NOT NULL,

            article_count INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (ticker, date)
        );

        CREATE TABLE IF NOT EXISTS news_features_daily (
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,
            sentiment_score REAL NOT NULL,
            impact_magnitude REAL NOT NULL,
            urgency REAL NOT NULL,
            category TEXT NOT NULL,
            article_count INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (ticker, date)
        );

        CREATE TABLE IF NOT EXISTS news_features_article (
            id TEXT NOT NULL PRIMARY KEY,
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,
            sentiment_score REAL NOT NULL,
            impact_magnitude REAL NOT NULL,
            urgency REAL NOT NULL,
            category TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS state_daily (
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            adj_close REAL,
            volume REAL,

            tech_rsi REAL,
            tech_macd_hist REAL,
            tech_bollinger_pctb REAL,
            tech_atr_ratio REAL,
            tech_sma_gap_5_20 REAL,
            tech_sma_gap_20_60 REAL,
            tech_sma_gap_60_120 REAL,
            tech_momentum_5 REAL,
            tech_momentum_20 REAL,
            tech_volume_z REAL,

            fund_pe_z REAL,
            fund_pb_z REAL,
            fund_roe_z REAL,
            fund_debt_to_equity_z REAL,
            fund_altman_z_z REAL,

            macro_vix_scaled REAL,
            macro_t10y2y_z REAL,
            macro_dxy_ret_scaled REAL,
            macro_fed_rate_scaled REAL,

            news_sentiment_score REAL,
            news_impact_magnitude REAL,
            news_urgency REAL,
            news_sentiment_ma3 REAL,

            portfolio_position REAL,
            portfolio_balance_ratio REAL,

            no_lookahead_pass INTEGER NOT NULL DEFAULT 1,
            missing_required_count INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (ticker, date)
        );

        CREATE TABLE IF NOT EXISTS state_daily_v2 (
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            adj_close REAL,
            volume REAL,

            tech_rsi REAL,
            tech_macd_hist REAL,
            tech_bollinger_pctb REAL,
            tech_atr_ratio REAL,
            tech_sma_gap_5_20 REAL,
            tech_sma_gap_20_60 REAL,
            tech_sma_gap_60_120 REAL,
            tech_momentum_5 REAL,
            tech_momentum_20 REAL,
            tech_volume_z REAL,
            tech_vol_ratio_5_20 REAL,
            tech_buy_pressure_5 REAL,
            tech_cmf_10 REAL,

            fund_pe_z REAL,
            fund_pb_z REAL,
            fund_roe_z REAL,
            fund_debt_to_equity_z REAL,
            fund_altman_z_z REAL,

            macro_vix_scaled REAL,
            macro_t10y2y_z REAL,
            macro_dxy_ret_scaled REAL,
            macro_fed_rate_scaled REAL,

            abs_momentum_20 REAL,
            abs_vol_20 REAL,

            news_sentiment_label TEXT,
            news_impact_label TEXT,
            news_urgency_label TEXT,
            news_category TEXT,

            news_sentiment_score REAL,
            news_impact_magnitude REAL,
            news_urgency REAL,
            news_sentiment_ma3 REAL,

            portfolio_position REAL,
            portfolio_balance_ratio REAL,
            is_rebalance_5d INTEGER,
            xgb_prob_5d REAL,
            xgb_mu_5d REAL,
            xgb_sigma_5d REAL,

            no_lookahead_pass INTEGER NOT NULL DEFAULT 1,
            missing_required_count INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (ticker, date)
        );
        """
    )


def upsert_dataframe(
    conn: sqlite3.Connection,
    df: pd.DataFrame,
    table: str,
    key_columns: Iterable[str],
) -> int:
    if df.empty:
        return 0

    key_columns = list(key_columns)
    cols = list(df.columns)
    update_cols = [c for c in cols if c not in key_columns]

    placeholders = ", ".join(["?"] * len(cols))
    col_sql = ", ".join(cols)
    conflict_sql = ", ".join(key_columns)
    updates = ", ".join([f"{c}=excluded.{c}" for c in update_cols]) or "date=date"

    sql = (
        f"INSERT INTO {table} ({col_sql}) VALUES ({placeholders}) "
        f"ON CONFLICT({conflict_sql}) DO UPDATE SET {updates}"
    )

    rows = []
    for rec in df.itertuples(index=False, name=None):
        cooked = []
        for v in rec:
            if pd.isna(v):
                cooked.append(None)
            else:
                cooked.append(v)
        rows.append(tuple(cooked))

    conn.executemany(sql, rows)
    return len(rows)
