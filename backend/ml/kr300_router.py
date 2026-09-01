"""Expose GET /api/predict/kr300 using KR artifacts under prediction/artifacts/kr."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query

_REPO_ROOT = Path(__file__).resolve().parents[2]
_PRED_ROOT = _REPO_ROOT / "prediction"

for _p in (_PRED_ROOT, _PRED_ROOT / "src"):
    sp = str(_p)
    if sp not in sys.path:
        sys.path.insert(0, sp)

router = APIRouter(tags=["kr300-predict"])

_predict_ticker = None


def _get_predict():
    global _predict_ticker
    if _predict_ticker is None:
        from predict import predict_ticker as pt  # type: ignore[import-untyped]

        _predict_ticker = pt
    return _predict_ticker


@router.get("/kr300")
def api_kr300_predict(
    ticker: str = Query(..., min_length=1),
    as_of_date: str | None = Query(None, description="YYYY-MM-DD optional"),
):
    try:
        resp = _get_predict()(ticker, as_of_date, market="kr")
        return resp.model_dump()
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    except FileNotFoundError as e:
        raise HTTPException(503, str(e)) from e
