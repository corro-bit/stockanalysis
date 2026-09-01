"""
US/KR 하이브리드 섹터 학습을 **데이터 적재**(티커별 `run_pipeline`)와 **모델 학습**(통합 XGB + backfill + PPO) 단계로 분리.

- UI/API 전체 플로우: `run_sector_data_phase` → `run_sector_model_train_phase`.
- 터미널: 각 함수를 단독 호출 가능 (학습 단계는 DB에 `state_daily_v2`가 이미 채워졌다는 가정).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from . import resolve_ml_data_db_path
from .data_pipeline import run_pipeline
from .train_agent import train_ppo_unified
from .train_sector_universe import regional_training_tickers, resolve_universe
from .unified_universe import ppo_model_filename_for_profile, ppo_tag_for_profile
from .xgb_unified import backfill_unified_xgb_probabilities, train_unified_xgb_from_state_table, xgb_filenames_for_tag

TRAIN_UNIFIED_STEPS = 6


def _cleanup_legacy_ppo_zips(artifact_root: Path) -> list[str]:
    removed: list[str] = []
    if not artifact_root.is_dir():
        return removed
    for p in sorted(artifact_root.glob("best_model_*.zip")):
        try:
            p.unlink()
            removed.append(p.name)
        except OSError:
            pass
    return removed


def _cleanup_misc_artifacts(artifact_root: Path) -> list[str]:
    removed: list[str] = []
    if not artifact_root.is_dir():
        return removed
    keep_latest = {"latest_model_US55.zip", "latest_model_KR55.zip", "latest_model_US300.zip", "latest_model_KR300.zip"}
    for p in sorted(artifact_root.glob("latest_model_*.zip")):
        if p.name in keep_latest:
            continue
        try:
            p.unlink()
            removed.append(p.name)
        except OSError:
            pass
    import shutil

    for d in sorted(artifact_root.glob("logs_*")):
        try:
            if d.is_dir():
                shutil.rmtree(d, ignore_errors=True)
                removed.append(d.name + "/")
        except Exception:
            pass
    return removed


def _cleanup_legacy_xgb_json(artifact_root: Path) -> list[str]:
    removed: list[str] = []
    if not artifact_root.is_dir():
        return removed
    keep: set[str] = set()
    for tag in ("US55", "KR55", "US300", "KR300"):
        model, meta, _oof, q10, q25, q75, q90 = xgb_filenames_for_tag(tag)
        keep.update({model, meta, q10, q25, q75, q90})
    for p in sorted(artifact_root.glob("xgb_model_*.json")):
        if p.name in keep:
            continue
        try:
            p.unlink()
            removed.append(p.name)
        except OSError:
            pass
    return removed


def ml_artifacts_dir() -> Path:
    return Path(__file__).resolve().parent / "artifacts"


@dataclass
class SectorTrainPhaseParams:
    """Shared fields for data and train phases (mirrors API request body)."""

    profile: str
    start: str
    end: str
    db_path: str | None
    timesteps: int
    eval_ratio: float
    seed: int
    max_tickers: int
    use_mock_fundamentals: bool


@dataclass
class DataPhaseResult:
    resolved_db: Path
    tickers: list[str]
    total: int
    ok_pipeline: int
    fail_pipeline: int
    failures: list[str]


@dataclass
class TrainPhaseResult:
    ok_train: int
    fail_train: int
    failures: list[str]


ProgressPatch = Callable[[dict[str, Any]], None]
ErrorSink = Callable[[str], None]


def run_sector_data_phase(
    params: SectorTrainPhaseParams,
    *,
    progress: ProgressPatch | None = None,
    error_sink: ErrorSink | None = None,
) -> DataPhaseResult:
    """
    For each ticker in `resolve_universe(profile)`, run `run_pipeline` into SQLite (`state_daily_v2`).
    Per-ticker failures are recorded; the loop does not abort the whole phase.
    """
    resolved_db = resolve_ml_data_db_path(params.db_path)
    try:
        tickers = resolve_universe(params.profile)
    except Exception as exc:
        msg = f"resolve_universe | {type(exc).__name__}: {exc}"
        if error_sink:
            error_sink(msg)
        if progress:
            progress({"stage": "error", "message": msg, "total": 0, "current_index": 0})
        return DataPhaseResult(
            resolved_db=resolved_db,
            tickers=[],
            total=0,
            ok_pipeline=0,
            fail_pipeline=0,
            failures=[msg],
        )
    if params.max_tickers and params.max_tickers > 0:
        tickers = tickers[: params.max_tickers]
    total = len(tickers)
    ok_pipeline = fail_pipeline = 0
    failures: list[str] = []

    for i, t in enumerate(tickers, start=1):
        if progress:
            progress(
                {
                    "current_index": i,
                    "total": total,
                    "current_ticker": t,
                    "stage": "pipeline",
                    "message": f"[{i}/{total}] state_daily_v2 build (no per-ticker XGB)",
                }
            )
        try:
            run_pipeline(
                ticker=t,
                start=params.start,
                end=params.end,
                db_path=resolved_db,
                fred_api_key=os.getenv("FRED_API_KEY"),
                fmp_api_key=os.getenv("FMP_API_KEY"),
                force_mock_fundamentals=params.use_mock_fundamentals,
                state_table="state_daily_v2",
                train_xgb=False,
            )
            ok_pipeline += 1
        except Exception as exc:
            fail_pipeline += 1
            msg = f"{t} | pipeline | {type(exc).__name__}: {exc}"
            failures.append(msg)
            if error_sink:
                error_sink(msg)
            if progress:
                progress(
                    {
                        "ok_pipeline": ok_pipeline,
                        "ok_train": 0,
                        "fail_pipeline": fail_pipeline,
                        "fail_train": 0,
                    }
                )
            continue

        if progress:
            progress(
                {
                    "ok_pipeline": ok_pipeline,
                    "ok_train": 0,
                    "fail_pipeline": fail_pipeline,
                    "fail_train": 0,
                }
            )

    return DataPhaseResult(
        resolved_db=resolved_db,
        tickers=list(tickers),
        total=total,
        ok_pipeline=ok_pipeline,
        fail_pipeline=fail_pipeline,
        failures=failures,
    )


def run_sector_model_train_phase(
    params: SectorTrainPhaseParams,
    *,
    resolved_db: Path | None = None,
    artifacts_dir: Path | None = None,
    progress: ProgressPatch | None = None,
    error_sink: ErrorSink | None = None,
    data_phase_total_tickers: int | None = None,
) -> TrainPhaseResult:
    """
    Assumes DB already populated for US55/KR55 ticker sets (typically after `run_sector_data_phase`).

    Cleans legacy artifacts, trains unified XGB (US + KR), backfills probabilities, trains regional PPO.
    """
    db = resolved_db if resolved_db is not None else resolve_ml_data_db_path(params.db_path)
    art = artifacts_dir if artifacts_dir is not None else ml_artifacts_dir()
    art.mkdir(parents=True, exist_ok=True)

    removed = _cleanup_legacy_ppo_zips(art)
    if removed:
        print(f"[sector_train] removed legacy PPO zips ({len(removed)}): {removed[:8]}{'…' if len(removed) > 8 else ''}")
    removed_misc = _cleanup_misc_artifacts(art)
    if removed_misc:
        print(
            f"[sector_train] removed misc artifacts ({len(removed_misc)}): {removed_misc[:8]}{'…' if len(removed_misc) > 8 else ''}"
        )
    removed_xgb = _cleanup_legacy_xgb_json(art)
    if removed_xgb:
        print(f"[sector_train] removed legacy XGB json ({len(removed_xgb)}): {removed_xgb[:8]}{'…' if len(removed_xgb) > 8 else ''}")

    try:
        us_train, kr_train = regional_training_tickers(params.profile)
    except Exception as exc:
        msg = f"regional_training_tickers | {type(exc).__name__}: {exc}"
        if error_sink:
            error_sink(msg)
        return TrainPhaseResult(ok_train=0, fail_train=1, failures=[msg])
    total = max(1, int(data_phase_total_tickers or 1))
    us_tag = ppo_tag_for_profile(params.profile, "us")
    kr_tag = ppo_tag_for_profile(params.profile, "kr")
    us_path = art / ppo_model_filename_for_profile(params.profile, "us")
    kr_path = art / ppo_model_filename_for_profile(params.profile, "kr")

    ok_train = fail_train = 0
    failures: list[str] = []
    unified_done = 0

    def bump_progress(ticker_label: str, msg: str) -> None:
        if progress:
            progress(
                {
                    "current_index": total,
                    "total": total,
                    "current_ticker": ticker_label,
                    "stage": "train",
                    "message": msg,
                    "unified_steps_completed": unified_done,
                }
            )

    bump_progress(f"UNIFIED_{us_tag}_XGB", f"XGB US ({len(us_train)} tickers pooled from state_daily_v2)")
    try:
        res = train_unified_xgb_from_state_table(
            db_path=db,
            tickers=us_train,
            region="us",
            state_table="state_daily_v2",
            artifacts_dir=art,
            tag=us_tag,
        )
        print(f"[sector_train] unified_xgb_us rows={res.rows_labeled} feats={res.feature_count} out={res.model_path}")
        ok_train += 1
    except Exception as exc:
        fail_train += 1
        msg = f"UNIFIED_{us_tag}_XGB | train | {type(exc).__name__}: {exc}"
        failures.append(msg)
        if error_sink:
            error_sink(msg)
    unified_done += 1
    if progress:
        progress(
            {
                "ok_train": ok_train,
                "fail_train": fail_train,
                "unified_steps_completed": unified_done,
            }
        )

    bump_progress(f"UNIFIED_{us_tag}_XGB_BACKFILL", f"Backfill {us_tag} XGB alpha probabilities into state_daily_v2 before PPO")
    try:
        bf = backfill_unified_xgb_probabilities(
            db_path=db,
            tickers=us_train,
            region="us",
            state_table="state_daily_v2",
            artifacts_dir=art,
            mode="train_oof",
            tag=us_tag,
        )
        print(
            f"[sector_train] xgb_backfill_us rows={bf.rows_updated} tickers={bf.tickers_updated}/{bf.tickers_seen} "
            f"target={bf.target_kind}"
        )
        ok_train += 1
    except Exception as exc:
        fail_train += 1
        msg = f"UNIFIED_{us_tag}_XGB_BACKFILL | train | {type(exc).__name__}: {exc}"
        failures.append(msg)
        if error_sink:
            error_sink(msg)
    unified_done += 1
    if progress:
        progress(
            {
                "ok_train": ok_train,
                "fail_train": fail_train,
                "unified_steps_completed": unified_done,
            }
        )

    bump_progress(f"UNIFIED_{kr_tag}_XGB", f"XGB KR ({len(kr_train)} tickers pooled from state_daily_v2)")
    try:
        res = train_unified_xgb_from_state_table(
            db_path=db,
            tickers=kr_train,
            region="kr",
            state_table="state_daily_v2",
            artifacts_dir=art,
            tag=kr_tag,
        )
        print(f"[sector_train] unified_xgb_kr rows={res.rows_labeled} feats={res.feature_count} out={res.model_path}")
        ok_train += 1
    except Exception as exc:
        fail_train += 1
        msg = f"UNIFIED_{kr_tag}_XGB | train | {type(exc).__name__}: {exc}"
        failures.append(msg)
        if error_sink:
            error_sink(msg)
    unified_done += 1
    if progress:
        progress(
            {
                "ok_train": ok_train,
                "fail_train": fail_train,
                "unified_steps_completed": unified_done,
            }
        )

    bump_progress(f"UNIFIED_{kr_tag}_XGB_BACKFILL", f"Backfill {kr_tag} XGB alpha probabilities into state_daily_v2 before PPO")
    try:
        bf = backfill_unified_xgb_probabilities(
            db_path=db,
            tickers=kr_train,
            region="kr",
            state_table="state_daily_v2",
            artifacts_dir=art,
            mode="train_oof",
            tag=kr_tag,
        )
        print(
            f"[sector_train] xgb_backfill_kr rows={bf.rows_updated} tickers={bf.tickers_updated}/{bf.tickers_seen} "
            f"target={bf.target_kind}"
        )
        ok_train += 1
    except Exception as exc:
        fail_train += 1
        msg = f"UNIFIED_{kr_tag}_XGB_BACKFILL | train | {type(exc).__name__}: {exc}"
        failures.append(msg)
        if error_sink:
            error_sink(msg)
    unified_done += 1
    if progress:
        progress(
            {
                "ok_train": ok_train,
                "fail_train": fail_train,
                "unified_steps_completed": unified_done,
            }
        )

    bump_progress(f"UNIFIED_{us_tag}", f"PPO US ({len(us_train)} tickers, random episode + ticker_idx obs)")
    try:
        train_ppo_unified(
            db_path=db,
            state_table="state_daily_v2",
            total_timesteps=params.timesteps,
            eval_ratio=params.eval_ratio,
            seed=params.seed,
            ticker_universe=us_train,
            model_out_path=us_path,
            log_tag=us_tag,
            train_result_label=f"UNIFIED_{us_tag}",
        )
        ok_train += 1
    except Exception as exc:
        fail_train += 1
        msg = f"UNIFIED_{us_tag} | train | {type(exc).__name__}: {exc}"
        failures.append(msg)
        if error_sink:
            error_sink(msg)
    unified_done += 1
    if progress:
        progress(
            {
                "ok_train": ok_train,
                "fail_train": fail_train,
                "unified_steps_completed": unified_done,
            }
        )

    bump_progress(f"UNIFIED_{kr_tag}", f"PPO KR ({len(kr_train)} tickers, random episode + ticker_idx obs)")
    try:
        train_ppo_unified(
            db_path=db,
            state_table="state_daily_v2",
            total_timesteps=params.timesteps,
            eval_ratio=params.eval_ratio,
            seed=params.seed + 97,
            ticker_universe=kr_train,
            model_out_path=kr_path,
            log_tag=kr_tag,
            train_result_label=f"UNIFIED_{kr_tag}",
        )
        ok_train += 1
    except Exception as exc:
        fail_train += 1
        msg = f"UNIFIED_{kr_tag} | train | {type(exc).__name__}: {exc}"
        failures.append(msg)
        if error_sink:
            error_sink(msg)
    unified_done += 1
    if progress:
        progress(
            {
                "ok_train": ok_train,
                "fail_train": fail_train,
                "unified_steps_completed": unified_done,
            }
        )

    return TrainPhaseResult(ok_train=ok_train, fail_train=fail_train, failures=failures)
