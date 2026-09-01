from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import gymnasium as gym
import numpy as np
import pandas as pd
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import EvalCallback
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv

try:
    from . import resolve_ml_data_db_path
    from .env_stock_trading import StockTradingEnv, load_state_daily_from_sqlite
    from .ppo_obs import resolve_ppo_frame_stack, wrap_ppo_frame_stack
    from .unified_universe import US55_MODEL_FILENAME, build_sector_us55_universe
except ImportError:  # pragma: no cover
    from ml import resolve_ml_data_db_path
    from env_stock_trading import StockTradingEnv, load_state_daily_from_sqlite
    from ppo_obs import resolve_ppo_frame_stack, wrap_ppo_frame_stack  # type: ignore
    from unified_universe import US55_MODEL_FILENAME, build_sector_us55_universe

# Optional: match PPO env XGB gate (none | soft | hard)
os.environ.setdefault("PPO_XGB_GATE_MODE", "none")


@dataclass
class TrainResult:
    ticker: str
    train_rows: int
    eval_rows: int
    model_path: str
    total_timesteps: int


def _safe_ticker_for_filename(ticker: str) -> str:
    t = ticker.strip().upper()
    return "".join([c if c.isalnum() else "_" for c in t]) or "TICKER"


def split_train_eval(
    df: pd.DataFrame,
    eval_ratio: float = 0.2,
    embargo_steps: int = 1,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    n = len(df)
    emb = max(0, int(embargo_steps))
    n_eval = max(60, int(n * eval_ratio))
    n_eval = min(n_eval, n - 60 - emb)
    if n_eval < 60:
        raise ValueError(f"Not enough rows for split with embargo_steps={emb}; need >= {60 + 60 + emb}, got {n}")
    split_idx = n - n_eval
    train_end = split_idx - emb
    if train_end < 60:
        raise ValueError(f"Train rows too short after embargo_steps={emb}; got {train_end}")
    train_df = df.iloc[:train_end].reset_index(drop=True)
    eval_df = df.iloc[split_idx:].reset_index(drop=True)
    return train_df, eval_df


def make_env(df: pd.DataFrame, *, is_eval: bool = False, stack_size: int | None = None):
    ss = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()
    base = StockTradingEnv(df=df, is_eval=is_eval)
    return Monitor(wrap_ppo_frame_stack(base, ss))


class UnifiedTickerSampleEnv(gym.Env[Any, np.ndarray]):
    """
    Each reset samples one ticker from the universe and builds StockTradingEnv
    using only STATE_COLUMNS (no ticker-id leakage).
    """

    metadata = {"render_modes": []}

    def __init__(
        self,
        ticker_universe: list[str],
        db_path: str | Path,
        state_table: str,
        phase: str,
        eval_ratio: float = 0.2,
        embargo_steps: int = 1,
        seed: int = 0,
        stack_size: int | None = None,
    ) -> None:
        super().__init__()
        self.universe = [t.strip().upper() for t in ticker_universe]
        self.db_path = db_path
        self.state_table = state_table
        self.phase = phase
        self._stack_size = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()
        self._rng = np.random.default_rng(seed)
        self.eval_ratio = float(eval_ratio)
        self.embargo_steps = int(embargo_steps)
        self.train_dfs: dict[str, pd.DataFrame] = {}
        self.eval_dfs: dict[str, pd.DataFrame] = {}
        for t in self.universe:
            try:
                df = load_state_daily_from_sqlite(ticker=t, db_path=db_path, state_table=state_table)
                train_df, eval_df = split_train_eval(
                    df,
                    eval_ratio=self.eval_ratio,
                    embargo_steps=self.embargo_steps,
                )
                if len(train_df) < 80 or len(eval_df) < 60:
                    print(f"[unified] skip {t}: insufficient rows after split")
                    continue
                self.train_dfs[t] = train_df
                self.eval_dfs[t] = eval_df
            except Exception as exc:
                print(f"[unified] skip {t}: {exc}")
        if not self.train_dfs:
            raise ValueError("Unified PPO: no tickers produced valid train/eval splits.")
        t0 = next(iter(self.train_dfs))
        probe = wrap_ppo_frame_stack(StockTradingEnv(self.train_dfs[t0], is_eval=True), self._stack_size)
        self.observation_space = probe.observation_space
        self.action_space = probe.action_space
        probe.close()
        self._env: gym.Env | None = None

    def _pool(self) -> dict[str, pd.DataFrame]:
        return self.train_dfs if self.phase == "train" else self.eval_dfs

    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        super().reset(seed=seed)
        pool = self._pool()
        valid = [t for t in self.universe if t in pool]
        if not valid:
            raise RuntimeError("UnifiedTickerSampleEnv: empty ticker pool")
        # Some tickers may degrade to too-few usable rows after preprocessing.
        # Resample a different ticker instead of crashing the whole training run.
        last_exc: Exception | None = None
        obs = None
        info: dict[str, Any] = {}
        t = ""
        for _ in range(min(50, len(valid))):
            t = str(self._rng.choice(valid))
            try:
                if self._env is not None:
                    self._env.close()
                base = StockTradingEnv(pool[t], is_eval=(self.phase != "train"))
                self._env = wrap_ppo_frame_stack(base, self._stack_size)
                obs, info = self._env.reset(seed=seed, options=options)
                last_exc = None
                break
            except Exception as exc:
                last_exc = exc
                continue
        if last_exc is not None or obs is None:
            raise RuntimeError(f"UnifiedTickerSampleEnv: failed to reset after resampling; last_err={last_exc}") from last_exc
        info = dict(info)
        info["ticker"] = t
        return obs, info

    def step(self, action: np.ndarray):
        assert self._env is not None
        return self._env.step(action)

    def close(self) -> None:
        if self._env is not None:
            self._env.close()
            self._env = None


def train_ppo(
    ticker: str,
    db_path: str | Path | None,
    state_table: str = "state_daily",
    total_timesteps: int = 200_000,
    eval_ratio: float = 0.2,
    model_out_path: str | Path | None = None,
    seed: int = 42,
    embargo_steps: int = 1,
    stack_size: int | None = None,
) -> TrainResult:
    table = (state_table or "state_daily").strip()
    print(f"[train_agent] stage=PPO_EXECUTOR ticker={ticker.upper()} state_table={table} timesteps={int(total_timesteps)} seed={int(seed)}")
    if table == "state_daily_v2":
        artifacts_dir = Path(__file__).resolve().parent / "artifacts"
        safe = _safe_ticker_for_filename(ticker)
        xgb_path = artifacts_dir / f"xgb_model_{safe}.json"
        if xgb_path.exists():
            print(f"[train_agent] xgb_artifact=found path={xgb_path}")
        else:
            print(f"[train_agent] xgb_artifact=missing expected={xgb_path.name} (PPO will still train; predictor may fallback at inference)")

    df = load_state_daily_from_sqlite(ticker=ticker, db_path=db_path, state_table=state_table)
    train_df, eval_df = split_train_eval(df, eval_ratio=eval_ratio, embargo_steps=embargo_steps)

    ss = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()
    train_env = DummyVecEnv([lambda ss=ss: make_env(train_df, is_eval=False, stack_size=ss)])
    eval_env = DummyVecEnv([lambda ss=ss: make_env(eval_df, is_eval=True, stack_size=ss)])

    artifacts_dir = Path(__file__).resolve().parent / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    if model_out_path:
        model_path = Path(model_out_path)
    else:
        model_path = artifacts_dir / f"best_model_{ticker.upper()}.zip"

    log_dir = artifacts_dir / f"logs_{ticker.upper()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    log_dir.mkdir(parents=True, exist_ok=True)

    model = PPO(
        "MlpPolicy",
        train_env,
        verbose=1,
        seed=seed,
        learning_rate=3e-4,
        n_steps=2048,
        batch_size=128,
        n_epochs=10,
        gamma=0.0,
        gae_lambda=1.0,
        clip_range=0.2,
        ent_coef=0.005,
        vf_coef=0.5,
        policy_kwargs={
            "net_arch": [256, 128, 64],
        },
        tensorboard_log=str(log_dir),
    )

    eval_callback = EvalCallback(
        eval_env,
        best_model_save_path=str(model_path.parent),
        log_path=str(log_dir),
        eval_freq=5000,
        deterministic=True,
        render=False,
        n_eval_episodes=3,
    )

    model.learn(total_timesteps=total_timesteps, callback=eval_callback, progress_bar=False)

    fallback_latest = model_path.parent / f"latest_model_{ticker.upper()}.zip"
    model.save(str(fallback_latest))
    if not model_path.exists():
        # EvalCallback best-model filename is fixed ("best_model.zip"), so rename if needed.
        cb_best = model_path.parent / "best_model.zip"
        if cb_best.exists():
            cb_best.replace(model_path)
        else:
            fallback_latest.replace(model_path)

    train_env.close()
    eval_env.close()

    return TrainResult(
        ticker=ticker.upper(),
        train_rows=len(train_df),
        eval_rows=len(eval_df),
        model_path=str(model_path),
        total_timesteps=total_timesteps,
    )


def train_ppo_unified(
    db_path: str | Path | None,
    state_table: str = "state_daily_v2",
    total_timesteps: int | None = None,
    eval_ratio: float = 0.2,
    embargo_steps: int = 1,
    model_out_path: str | Path | None = None,
    seed: int = 42,
    ticker_universe: list[str] | None = None,
    log_tag: str = "UNIFIED",
    train_result_label: str = "UNIFIED_REGIONAL",
    stack_size: int | None = None,
) -> TrainResult:
    """
    Single PPO policy over a ticker universe (e.g. US55 or KR55): random ticker per episode,
    observation includes ticker index in [-1,1] (same as inference).
    """
    ts = total_timesteps if total_timesteps is not None else int(os.getenv("PPO_UNIFIED_TIMESTEPS", "2000000"))
    uni = list(ticker_universe) if ticker_universe is not None else build_sector_us55_universe()
    tag = (log_tag or "UNIFIED").strip() or "UNIFIED"
    print(
        f"[train_agent] stage=PPO_UNIFIED tag={tag} universe={len(uni)} tickers state_table={state_table} "
        f"timesteps={int(ts)} seed={int(seed)}"
    )
    resolved = resolve_ml_data_db_path(db_path)
    ss_unified = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()

    train_env = DummyVecEnv(
        [
            lambda s=seed, ss=ss_unified: Monitor(
                UnifiedTickerSampleEnv(
                    uni,
                    resolved,
                    state_table,
                    "train",
                    eval_ratio=eval_ratio,
                    embargo_steps=embargo_steps,
                    seed=s,
                    stack_size=ss,
                )
            )
        ]
    )
    eval_env = DummyVecEnv(
        [
            lambda s=seed + 1, ss=ss_unified: Monitor(
                UnifiedTickerSampleEnv(
                    uni,
                    resolved,
                    state_table,
                    "eval",
                    eval_ratio=eval_ratio,
                    embargo_steps=embargo_steps,
                    seed=s,
                    stack_size=ss,
                )
            )
        ]
    )

    artifacts_dir = Path(__file__).resolve().parent / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    if model_out_path:
        model_path = Path(model_out_path)
    else:
        model_path = artifacts_dir / US55_MODEL_FILENAME

    log_dir = artifacts_dir / f"logs_{tag}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    log_dir.mkdir(parents=True, exist_ok=True)

    model = PPO(
        "MlpPolicy",
        train_env,
        verbose=1,
        seed=seed,
        learning_rate=3e-4,
        n_steps=2048,
        batch_size=128,
        n_epochs=10,
        gamma=0.0,
        gae_lambda=1.0,
        clip_range=0.2,
        ent_coef=0.005,
        vf_coef=0.5,
        policy_kwargs={
            "net_arch": [256, 128, 64],
        },
        tensorboard_log=str(log_dir),
    )

    eval_callback = EvalCallback(
        eval_env,
        best_model_save_path=str(model_path.parent),
        log_path=str(log_dir),
        eval_freq=10000,
        deterministic=True,
        render=False,
        n_eval_episodes=3,
    )

    model.learn(total_timesteps=int(ts), callback=eval_callback, progress_bar=False)

    fallback_latest = model_path.parent / f"latest_model_{tag.upper()}.zip"
    model.save(str(fallback_latest))
    if not model_path.exists():
        cb_best = model_path.parent / "best_model.zip"
        if cb_best.exists():
            cb_best.replace(model_path)
        else:
            fallback_latest.replace(model_path)

    train_env.close()
    eval_env.close()

    return TrainResult(
        ticker=train_result_label,
        train_rows=0,
        eval_rows=0,
        model_path=str(model_path),
        total_timesteps=int(ts),
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train PPO agent on state_daily dataset.")
    parser.add_argument("--ticker", required=True, help="Ticker symbol already prepared in state_daily")
    parser.add_argument("--db-path", default=None, help="Path to SQLite DB (default backend/ml/data_lake.db)")
    parser.add_argument(
        "--state-table",
        default="state_daily",
        choices=["state_daily", "state_daily_v2"],
        help="Input table for aligned state rows",
    )
    parser.add_argument("--timesteps", type=int, default=int(os.getenv("PPO_TIMESTEPS", "200000")))
    parser.add_argument("--eval-ratio", type=float, default=0.2)
    parser.add_argument("--embargo-steps", type=int, default=1)
    parser.add_argument("--model-out", default=None, help="Optional explicit model output path (.zip)")
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = train_ppo(
        ticker=args.ticker.strip().upper(),
        db_path=args.db_path,
        state_table=args.state_table,
        total_timesteps=args.timesteps,
        eval_ratio=args.eval_ratio,
        embargo_steps=args.embargo_steps,
        model_out_path=args.model_out,
        seed=args.seed,
    )
    print(
        f"[train_agent] ticker={result.ticker} train_rows={result.train_rows} "
        f"eval_rows={result.eval_rows} timesteps={result.total_timesteps} model={result.model_path}"
    )


if __name__ == "__main__":
    main()
