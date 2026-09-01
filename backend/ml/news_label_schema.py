from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

SentimentLabel = Literal[
    "very_very_negative",
    "very_negative",
    "negative",
    "neutral",
    "positive",
    "very_positive",
    "very_very_positive",
]

LevelLabel = Literal[
    "very_very_low",
    "very_low",
    "low",
    "medium",
    "high",
    "very_high",
    "very_very_high",
]


SENTIMENT_LABELS: list[str] = [
    "very_very_negative",
    "very_negative",
    "negative",
    "neutral",
    "positive",
    "very_positive",
    "very_very_positive",
]

LEVEL_LABELS: list[str] = [
    "very_very_low",
    "very_low",
    "low",
    "medium",
    "high",
    "very_high",
    "very_very_high",
]


SENTIMENT_TO_FLOAT: dict[str, float] = {
    "very_very_negative": -1.0,
    "very_negative": -2.0 / 3.0,
    "negative": -1.0 / 3.0,
    "neutral": 0.0,
    "positive": 1.0 / 3.0,
    "very_positive": 2.0 / 3.0,
    "very_very_positive": 1.0,
}

LEVEL_TO_FLOAT_01: dict[str, float] = {
    "very_very_low": 0.0,
    "very_low": 1.0 / 6.0,
    "low": 2.0 / 6.0,
    "medium": 3.0 / 6.0,
    "high": 4.0 / 6.0,
    "very_high": 5.0 / 6.0,
    "very_very_high": 1.0,
}


def clamp_label(v: str, allowed: list[str], default: str) -> str:
    t = (v or "").strip()
    return t if t in allowed else default


def encode_sentiment(label: str) -> float:
    return float(SENTIMENT_TO_FLOAT.get(label, 0.0))


def encode_level_01(label: str) -> float:
    return float(LEVEL_TO_FLOAT_01.get(label, 0.0))


@dataclass(frozen=True)
class ArticleLabelV2:
    sentiment_label: str
    impact_label: str
    urgency_label: str
    category: str

    def normalized(self) -> "ArticleLabelV2":
        return ArticleLabelV2(
            sentiment_label=clamp_label(self.sentiment_label, SENTIMENT_LABELS, "neutral"),
            impact_label=clamp_label(self.impact_label, LEVEL_LABELS, "medium"),
            urgency_label=clamp_label(self.urgency_label, LEVEL_LABELS, "medium"),
            category=(self.category or "").strip() or "Unknown",
        )

