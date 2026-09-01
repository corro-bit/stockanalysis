"""Pydantic response models."""

from __future__ import annotations

from pydantic import BaseModel, Field


class PredInterval(BaseModel):
    lower: float
    upper: float


class MacroRegimeDiag(BaseModel):
    vix_high: bool
    dxy_strong: bool
    curve_inverted: bool
    extreme_fear: bool
    extreme_greed: bool


class Diagnostics(BaseModel):
    ood_score: float
    used_cs_stats_date: str | None = None
    missing_data_warning: str | None = None
    macro_regime: MacroRegimeDiag


class PredictResponse(BaseModel):
    ticker: str
    as_of_date: str
    horizon_days: int = Field(5, description="5 trading days")
    pred_return_5d: float = Field(description="Mean forecast: 5d cumulative log-return y")
    pred_interval_80: PredInterval
    p_up: float
    confidence: float = Field(ge=0, le=1)
    diagnostics: Diagnostics
