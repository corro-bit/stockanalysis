from __future__ import annotations

import threading
import time
import uuid
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

try:
    from .train_sector_universe import (
        KR_SECTOR_TICKERS,
        SECTOR_ORDER,
        US_SECTOR_TICKERS,
        resolve_universe,
    )
    from .sector_train_phases import (
        TRAIN_UNIFIED_STEPS,
        SectorTrainPhaseParams,
        run_sector_data_phase,
        run_sector_model_train_phase,
    )
    from . import resolve_ml_data_db_path
    from .unified_universe import (
        ppo_model_filename_for_profile,
        ppo_tag_for_profile,
    )
    from .xgb_unified import (
        xgb_filenames_for_tag,
    )
except Exception as exc:  # pragma: no cover
    raise RuntimeError(f"Failed to import ml training modules: {exc}") from exc


router = APIRouter(tags=["hybrid-sector-training"])


class StartSectorTrainRequest(BaseModel):
    profile: str = Field(
        default="markets",
        description="markets: data/markets/{us,kr}/universe.csv (300+300와 export 스크립트 정합). expanded: 동적 확장 유니버스(티커 수 더 큼).",
    )
    start: str = Field(default="2014-01-01")
    end: str = Field(default_factory=lambda: date.today().isoformat())
    db_path: str | None = Field(
        default="ml/data_lake_v2.db",
        description="SQLite path; relative paths are resolved under backend/ml/ (not cwd).",
    )
    timesteps: int = Field(
        default=1_200_000,
        ge=10_000,
        description="PPO timesteps per regional model (US55 and KR55 each use this value).",
    )
    eval_ratio: float = Field(default=0.2, gt=0.0, lt=0.9)
    seed: int = Field(default=42)
    max_tickers: int = Field(default=0, ge=0)
    use_mock_fundamentals: bool = Field(default=False)
    phases: Literal["all", "data_only", "train_only"] = Field(
        default="all",
        description="all: DB 적재 후 통합 학습. data_only: 티커별 pipeline만. train_only: DB·US55/KR55 행이 있다는 가정 하에 학습만.",
    )


class StartSectorTrainResponse(BaseModel):
    job_id: str


@dataclass
class JobState:
    job_id: str
    created_at: float
    running: bool
    done: bool
    ok: bool
    current_index: int
    total: int
    current_ticker: str
    stage: str
    message: str
    errors: list[str]
    ok_pipeline: int
    ok_train: int
    fail_pipeline: int
    fail_train: int
    # Post-pipeline unified train (XGB×2 + backfill×2 + PPO×2): 0..6 after each sub-step completes.
    unified_steps_completed: int = 0
    train_unified_steps_total: int = 6
    progress_pct: float = 0.0
    progress_profile: str = "all"


_JOBS: dict[str, JobState] = {}
_LOCK = threading.Lock()


def _canonical_model_key(ticker: str) -> str:
    t = ticker.strip().upper()
    base = t.replace(".KS", "").replace(".KQ", "")
    if base.isdigit():
        return base.zfill(6)
    return t


def _safe_ticker_for_filename(ticker: str) -> str:
    t = ticker.strip().upper()
    return "".join(c if c.isalnum() else "_" for c in t) or "TICKER"


def _hybrid_artifacts_for_ticker(ticker: str) -> tuple[Path, Path]:
    art = Path(__file__).resolve().parent / "artifacts"
    ppo = art / f"best_model_{_canonical_model_key(ticker)}.zip"
    xgb = art / f"xgb_model_{_safe_ticker_for_filename(ticker)}.json"
    return ppo, xgb


_PIPELINE_PROGRESS_WEIGHT = 65.0
_TRAIN_PROGRESS_WEIGHT = 35.0


def _compute_progress_pct(js: JobState) -> float:
    """Default all: pipeline ~65%; six unified train steps ~35%. Specialized profiles use a single 0–100 band."""
    prof = (getattr(js, "progress_profile", None) or "all").strip().lower()
    if getattr(js, "done", False):
        st_done = (js.stage or "").strip().lower()
        if st_done == "done":
            return 100.0
        if st_done == "error":
            return 0.0
    tot = max(int(js.total), 1)
    st = (js.stage or "").strip().lower()
    if st == "init":
        return 0.0
    if prof == "data_only" and st == "pipeline":
        return min(99.9, (float(js.current_index) / float(tot)) * 100.0)
    if prof == "train_only" and st == "train":
        c = max(0, min(int(js.unified_steps_completed), TRAIN_UNIFIED_STEPS))
        return min(99.9, (float(c) / float(TRAIN_UNIFIED_STEPS)) * 100.0)
    if st == "pipeline":
        return min(_PIPELINE_PROGRESS_WEIGHT, (float(js.current_index) / float(tot)) * _PIPELINE_PROGRESS_WEIGHT)
    if st == "train":
        c = max(0, min(int(js.unified_steps_completed), TRAIN_UNIFIED_STEPS))
        return min(
            99.9,
            _PIPELINE_PROGRESS_WEIGHT + (float(c) / float(TRAIN_UNIFIED_STEPS)) * _TRAIN_PROGRESS_WEIGHT,
        )
    return float(js.progress_pct or 0.0)


def _set_job(job_id: str, **patch: Any) -> None:
    with _LOCK:
        js = _JOBS.get(job_id)
        if not js:
            return
        for k, v in patch.items():
            setattr(js, k, v)
        js.progress_pct = _compute_progress_pct(js)


def _append_job_error(job_id: str, msg: str) -> None:
    with _LOCK:
        js = _JOBS.get(job_id)
        if js is not None:
            js.errors.append(msg)


def _phase_params(job: StartSectorTrainRequest) -> SectorTrainPhaseParams:
    return SectorTrainPhaseParams(
        profile=job.profile,
        start=job.start,
        end=job.end,
        db_path=job.db_path,
        timesteps=job.timesteps,
        eval_ratio=job.eval_ratio,
        seed=job.seed,
        max_tickers=job.max_tickers,
        use_mock_fundamentals=job.use_mock_fundamentals,
    )


def _run_job(job: StartSectorTrainRequest, job_id: str) -> None:
    phase_mode = (job.phases or "all").strip().lower()
    params = _phase_params(job)

    tickers = resolve_universe(job.profile)
    if job.max_tickers and job.max_tickers > 0:
        tickers = tickers[: job.max_tickers]
    total = len(tickers)
    resolved_db = resolve_ml_data_db_path(job.db_path)

    if total == 0:
        _set_job(
            job_id,
            progress_profile=phase_mode,
            total=0,
            message="No tickers resolved.",
            running=False,
            done=True,
            ok=False,
            stage="error",
        )
        _append_job_error(job_id, "resolve_universe returned 0 tickers")
        return

    _set_job(
        job_id,
        progress_profile=phase_mode,
        total=total,
        message=f"phases={phase_mode} profile={job.profile} tickers={total} db={resolved_db}",
    )

    ok_pipeline = ok_train = fail_pipeline = fail_train = 0
    failures: list[str] = []
    data_total = total
    data_resolved_db = resolved_db

    progress = lambda d: _set_job(job_id, **d)
    error_sink = lambda m: _append_job_error(job_id, m)

    if phase_mode in ("all", "data_only"):
        dr = run_sector_data_phase(params, progress=progress, error_sink=error_sink)
        ok_pipeline = dr.ok_pipeline
        fail_pipeline = dr.fail_pipeline
        failures.extend(dr.failures)
        data_total = dr.total
        data_resolved_db = dr.resolved_db
        _set_job(
            job_id,
            ok_pipeline=ok_pipeline,
            fail_pipeline=fail_pipeline,
            ok_train=0,
            fail_train=0,
            total=dr.total,
        )
        if dr.total == 0:
            msg = dr.failures[0] if dr.failures else "No tickers resolved for data phase."
            _set_job(
                job_id,
                running=False,
                done=True,
                ok=False,
                stage="error",
                message=msg,
                ok_train=0,
                fail_train=0,
                unified_steps_completed=0,
            )
            return

    if phase_mode == "data_only":
        ok = ok_pipeline > 0
        summary = (
            f"data_only complete. pipeline_ok={ok_pipeline}/{data_total} pipeline_fail={fail_pipeline}"
        )
        if failures:
            summary += f" last_failure={failures[-1][:180]}"
        _set_job(
            job_id,
            running=False,
            done=True,
            ok=ok,
            stage="done",
            message=summary,
            ok_pipeline=ok_pipeline,
            ok_train=0,
            fail_pipeline=fail_pipeline,
            fail_train=0,
            unified_steps_completed=0,
        )
        return

    if phase_mode == "train_only":
        _set_job(job_id, stage="train", ok_pipeline=ok_pipeline, fail_pipeline=fail_pipeline)

    tr = run_sector_model_train_phase(
        params,
        resolved_db=data_resolved_db,
        progress=progress,
        error_sink=error_sink,
        data_phase_total_tickers=data_total,
    )
    ok_train = tr.ok_train
    fail_train = tr.fail_train
    failures.extend(tr.failures)

    ok = fail_train == 0
    summary = (
        f"{'train_only' if phase_mode == 'train_only' else 'completed'}. "
        f"pipeline_ok={ok_pipeline}/{max(data_total, 1)} train_steps_ok={ok_train}/{TRAIN_UNIFIED_STEPS} "
        f"pipeline_fail={fail_pipeline} train_fail={fail_train}"
    )
    if failures:
        summary += f" last_failure={failures[-1][:180]}"
    _set_job(
        job_id,
        running=False,
        done=True,
        ok=ok,
        stage="done",
        message=summary,
        ok_pipeline=ok_pipeline,
        ok_train=ok_train,
        fail_pipeline=fail_pipeline,
        fail_train=fail_train,
    )


@router.post("/api/train/sector-universe/start", response_model=StartSectorTrainResponse)
def start_sector_universe_train(body: StartSectorTrainRequest):
    prof = body.profile.strip().lower()
    if prof not in {"markets", "sector110", "expanded", "expanded-us", "expanded-kr"}:
        raise HTTPException(
            status_code=400,
            detail="Supported profiles: markets, sector110, expanded, expanded-us, expanded-kr.",
        )
    job_id = uuid.uuid4().hex
    state = JobState(
        job_id=job_id,
        created_at=time.time(),
        running=True,
        done=False,
        ok=False,
        current_index=0,
        total=0,
        current_ticker="",
        stage="init",
        message="starting",
        errors=[],
        ok_pipeline=0,
        ok_train=0,
        fail_pipeline=0,
        fail_train=0,
    )
    with _LOCK:
        _JOBS[job_id] = state

    th = threading.Thread(target=_run_job, args=(body, job_id), daemon=True)
    th.start()
    return StartSectorTrainResponse(job_id=job_id)


class SectorTrainStatusResponse(BaseModel):
    job_id: str
    running: bool
    done: bool
    ok: bool
    current_index: int
    total: int
    current_ticker: str
    stage: str
    message: str
    errors: list[str]
    ok_pipeline: int
    ok_train: int
    fail_pipeline: int
    fail_train: int
    unified_steps_completed: int = 0
    train_unified_steps_total: int = TRAIN_UNIFIED_STEPS
    progress_pct: float = 0.0
    progress_profile: str = "all"


class HybridLegModel(BaseModel):
    ticker: str
    ppo: bool
    xgb: bool


class HybridSectorRowModel(BaseModel):
    sector_id: str
    us: HybridLegModel
    kr: HybridLegModel


class HybridInventoryResponse(BaseModel):
    """Profile-aware unified XGB + unified PPO artifacts (legacy fields kept for UI compatibility)."""

    profile: str
    artifact_dir: str
    us55_ppo_present: bool
    kr55_ppo_present: bool
    us55_ppo_filename: str
    kr55_ppo_filename: str
    us55_xgb_present: bool = False
    kr55_xgb_present: bool = False
    us55_xgb_filename: str = ""
    kr55_xgb_filename: str = ""
    sectors: list[HybridSectorRowModel]


@router.get("/api/train/sector-hybrid-inventory", response_model=HybridInventoryResponse)
def get_sector_hybrid_inventory(profile: str = "markets"):
    """Report unified XGB + unified PPO artifact presence (sectors kept for legacy UI)."""
    profile = (profile or "markets").strip().lower()
    artifact_root = Path(__file__).resolve().parent / "artifacts"
    us_tag = ppo_tag_for_profile(profile, "us")
    kr_tag = ppo_tag_for_profile(profile, "kr")
    us_ppo_fn = ppo_model_filename_for_profile(profile, "us")
    kr_ppo_fn = ppo_model_filename_for_profile(profile, "kr")
    us_xgb_fn, us_xgb_meta_fn, _us_oof, _us_q10, _us_q25, _us_q75, _us_q90 = xgb_filenames_for_tag(us_tag)
    kr_xgb_fn, kr_xgb_meta_fn, _kr_oof, _kr_q10, _kr_q25, _kr_q75, _kr_q90 = xgb_filenames_for_tag(kr_tag)

    us_ok = (artifact_root / us_ppo_fn).is_file()
    kr_ok = (artifact_root / kr_ppo_fn).is_file()
    us_xgb_ok = (artifact_root / us_xgb_fn).is_file() and (artifact_root / us_xgb_meta_fn).is_file()
    kr_xgb_ok = (artifact_root / kr_xgb_fn).is_file() and (artifact_root / kr_xgb_meta_fn).is_file()
    rows: list[HybridSectorRowModel] = []
    for sid in SECTOR_ORDER:
        us_t = US_SECTOR_TICKERS[sid][0]
        kr_t = KR_SECTOR_TICKERS[sid][0]
        _, us_xgb = _hybrid_artifacts_for_ticker(us_t)
        _, kr_xgb = _hybrid_artifacts_for_ticker(kr_t)
        rows.append(
            HybridSectorRowModel(
                sector_id=sid,
                # Legacy: per-sector XGB files are deprecated; reflect unified presence.
                us=HybridLegModel(ticker=us_t, ppo=us_ok, xgb=us_xgb_ok),
                kr=HybridLegModel(ticker=kr_t, ppo=kr_ok, xgb=kr_xgb_ok),
            )
        )
    return HybridInventoryResponse(
        profile=profile,
        artifact_dir=str(artifact_root.resolve()),
        us55_ppo_present=us_ok,
        kr55_ppo_present=kr_ok,
        us55_ppo_filename=us_ppo_fn,
        kr55_ppo_filename=kr_ppo_fn,
        us55_xgb_present=us_xgb_ok,
        kr55_xgb_present=kr_xgb_ok,
        us55_xgb_filename=us_xgb_fn,
        kr55_xgb_filename=kr_xgb_fn,
        sectors=rows,
    )


@router.get("/api/train/sector-universe/status/{job_id}", response_model=SectorTrainStatusResponse)
def get_sector_universe_train_status(job_id: str):
    with _LOCK:
        js = _JOBS.get(job_id)
        if js is None:
            raise HTTPException(status_code=404, detail="job not found")
        raw = asdict(js)
        raw.pop("created_at", None)
        return SectorTrainStatusResponse(**raw)

