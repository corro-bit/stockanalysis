from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent / "stocklens_internal.db"

SEED_LEXICON: list[dict[str, Any]] = [
    # Analyst / KO / positive
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "비중 확대", "weight": 1.2, "notes": "강한 매수 시사"},
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "목표가 상향", "weight": 1.35, "notes": "명시적 상향"},
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "실적 추정 상향", "weight": 1.15, "notes": "이익추정 개선"},
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "업황 개선", "weight": 0.85, "notes": "업황 회복"},
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "가파른 회복", "weight": 0.95, "notes": "실적 턴어라운드"},
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "저평가 매력", "weight": 1.0, "notes": "밸류에이션 매력"},
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "구조적 성장", "weight": 1.25, "notes": "장기 성장성"},
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "이익 레버리지", "weight": 0.95, "notes": "영업 레버리지"},
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "재평가 가능", "weight": 0.9, "notes": "멀티플 확장"},
    {"domain": "analyst", "language": "ko", "category": "positive", "phrase": "수급 개선", "weight": 0.75, "notes": "flow 개선"},
    # Analyst / KO / negative
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "보수적 접근", "weight": 1.0, "notes": "완곡한 부정"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "밸류에이션 부담", "weight": 1.15, "notes": "고평가 우려"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "업황 회복 확인 필요", "weight": 0.95, "notes": "관망 시그널"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "실적 가시성 제한", "weight": 1.0, "notes": "불확실성"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "추정치 하향", "weight": 1.15, "notes": "EPS cut"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "목표가 하향", "weight": 1.35, "notes": "명시적 하향"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "비중 축소", "weight": 1.25, "notes": "강한 부정"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "단기 모멘텀 부재", "weight": 0.85, "notes": "중립/부정"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "수요 둔화", "weight": 1.0, "notes": "업황 약화"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "불확실성 상존", "weight": 0.95, "notes": "리스크 잔존"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "디레이팅", "weight": 1.05, "notes": "멀티플 축소"},
    {"domain": "analyst", "language": "ko", "category": "negative", "phrase": "하방 리스크", "weight": 1.1, "notes": "downside risk"},
    # Analyst / EN / positive
    {"domain": "analyst", "language": "en", "category": "positive", "phrase": "overweight", "weight": 1.0, "notes": "buy-side positive"},
    {"domain": "analyst", "language": "en", "category": "positive", "phrase": "outperform", "weight": 1.05, "notes": "benchmark outperformance"},
    {"domain": "analyst", "language": "en", "category": "positive", "phrase": "price target raised", "weight": 1.35, "notes": "target raise"},
    {"domain": "analyst", "language": "en", "category": "positive", "phrase": "estimate revision upward", "weight": 1.1, "notes": "estimate upgrade"},
    {"domain": "analyst", "language": "en", "category": "positive", "phrase": "structural growth", "weight": 1.2, "notes": "long duration growth"},
    {"domain": "analyst", "language": "en", "category": "positive", "phrase": "multiple rerating", "weight": 0.95, "notes": "valuation expansion"},
    {"domain": "analyst", "language": "en", "category": "positive", "phrase": "earnings upside", "weight": 1.0, "notes": "positive earnings surprise"},
    {"domain": "analyst", "language": "en", "category": "positive", "phrase": "demand recovery", "weight": 0.9, "notes": "cycle rebound"},
    {"domain": "analyst", "language": "en", "category": "positive", "phrase": "margin expansion", "weight": 0.9, "notes": "profitability improving"},
    # Analyst / EN / negative
    {"domain": "analyst", "language": "en", "category": "negative", "phrase": "underweight", "weight": 1.0, "notes": "negative stance"},
    {"domain": "analyst", "language": "en", "category": "negative", "phrase": "price target cut", "weight": 1.35, "notes": "target lowered"},
    {"domain": "analyst", "language": "en", "category": "negative", "phrase": "soft demand", "weight": 0.95, "notes": "demand weakness"},
    {"domain": "analyst", "language": "en", "category": "negative", "phrase": "headwind", "weight": 0.85, "notes": "macro/sector pressure"},
    {"domain": "analyst", "language": "en", "category": "negative", "phrase": "valuation concern", "weight": 1.05, "notes": "expensive valuation"},
    {"domain": "analyst", "language": "en", "category": "negative", "phrase": "estimate cut", "weight": 1.05, "notes": "earnings downgrade"},
    {"domain": "analyst", "language": "en", "category": "negative", "phrase": "limited visibility", "weight": 0.9, "notes": "uncertainty"},
    {"domain": "analyst", "language": "en", "category": "negative", "phrase": "de-rating risk", "weight": 1.0, "notes": "multiple compression"},
    {"domain": "analyst", "language": "en", "category": "negative", "phrase": "near-term pressure", "weight": 0.85, "notes": "short-term risk"},
    # News / KO
    {"domain": "news", "language": "ko", "category": "positive", "phrase": "수주 확대", "weight": 1.2, "notes": "orders up"},
    {"domain": "news", "language": "ko", "category": "positive", "phrase": "규제 완화", "weight": 1.0, "notes": "policy support"},
    {"domain": "news", "language": "ko", "category": "positive", "phrase": "가이던스 상향", "weight": 1.2, "notes": "guidance raise"},
    {"domain": "news", "language": "ko", "category": "positive", "phrase": "턴어라운드", "weight": 1.0, "notes": "turnaround"},
    {"domain": "news", "language": "ko", "category": "negative", "phrase": "리콜", "weight": 1.05, "notes": "recall risk"},
    {"domain": "news", "language": "ko", "category": "negative", "phrase": "가이던스 하향", "weight": 1.2, "notes": "guidance cut"},
    {"domain": "news", "language": "ko", "category": "negative", "phrase": "수요 위축", "weight": 1.0, "notes": "demand slowdown"},
    {"domain": "news", "language": "ko", "category": "negative", "phrase": "충당금", "weight": 0.8, "notes": "provisioning drag"},
    # News / EN
    {"domain": "news", "language": "en", "category": "positive", "phrase": "regulatory easing", "weight": 1.0, "notes": "policy tailwind"},
    {"domain": "news", "language": "en", "category": "positive", "phrase": "guidance raised", "weight": 1.2, "notes": "guidance up"},
    {"domain": "news", "language": "en", "category": "positive", "phrase": "order backlog", "weight": 1.0, "notes": "demand visibility"},
    {"domain": "news", "language": "en", "category": "positive", "phrase": "turnaround", "weight": 0.95, "notes": "earnings recovery"},
    {"domain": "news", "language": "en", "category": "negative", "phrase": "guidance lowered", "weight": 1.2, "notes": "guidance down"},
    {"domain": "news", "language": "en", "category": "negative", "phrase": "recall", "weight": 1.0, "notes": "product issue"},
    {"domain": "news", "language": "en", "category": "negative", "phrase": "inventory correction", "weight": 1.0, "notes": "cycle weakness"},
    {"domain": "news", "language": "en", "category": "negative", "phrase": "provision", "weight": 0.75, "notes": "one-off drag"},
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_internal_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS lexicon_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain TEXT NOT NULL,
                language TEXT NOT NULL,
                category TEXT NOT NULL,
                phrase TEXT NOT NULL,
                weight REAL NOT NULL,
                notes TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(domain, language, category, phrase)
            )
            """
        )
        existing = conn.execute("SELECT COUNT(*) AS cnt FROM lexicon_entries").fetchone()
        if existing and int(existing["cnt"]) > 0:
            return
        conn.executemany(
            """
            INSERT OR IGNORE INTO lexicon_entries (domain, language, category, phrase, weight, notes)
            VALUES (:domain, :language, :category, :phrase, :weight, :notes)
            """,
            SEED_LEXICON,
        )
        conn.commit()


def fetch_lexicon_entries(domain: str | None = None) -> list[dict[str, Any]]:
    init_internal_db()
    query = "SELECT domain, language, category, phrase, weight, notes FROM lexicon_entries"
    params: list[Any] = []
    if domain:
        query += " WHERE domain = ?"
        params.append(domain)
    query += " ORDER BY domain, language, category, weight DESC, phrase ASC"
    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]
