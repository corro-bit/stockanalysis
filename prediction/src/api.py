"""Standalone FastAPI app — from prediction/: uvicorn src.api:app --reload."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query

from predict import load_models_and_stats, predict_ticker

from schemas import PredictResponse

app = FastAPI(title="US300 LightGBM Predict", version="1.0")


@app.on_event("startup")
def _startup() -> None:
    try:
        load_models_and_stats("us")
    except FileNotFoundError as e:
        print(f"[prediction-api us] artifacts missing — run `python -m src.train` first: {e}")


@app.get("/predict", response_model=PredictResponse)
def predict(
    ticker: str = Query(..., min_length=1),
    as_of_date: str | None = Query(None, description="YYYY-MM-DD; default last trade date"),
) -> PredictResponse:
    try:
        return predict_ticker(ticker, as_of_date, market="us")
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    except FileNotFoundError as e:
        raise HTTPException(503, str(e)) from e


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
