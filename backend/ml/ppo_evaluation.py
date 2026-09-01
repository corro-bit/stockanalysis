"""
PPO swing execution evaluation: AHP, action IC vs forward 10d return,
annualized turnover, Sharpe, Calmar, MDD — and comparison to XGB direction / long-only baseline.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from stable_baselines3 import PPO

try:
    from .env_stock_trading import StockTradingEnv, load_state_daily_from_sqlite
    from .ppo_obs import infer_stack_size_from_obs_dim, state_feature_dim, wrap_ppo_frame_stack
except ImportError:  # pragma: no cover
    from env_stock_trading import StockTradingEnv, load_state_daily_from_sqlite
    from ppo_obs import infer_stack_size_from_obs_dim, state_feature_dim, wrap_ppo_frame_stack  # type: ignore


def pearson_ic(x: np.ndarray, y: np.ndarray) -> float:
    a = np.asarray(x, dtype=np.float64).ravel()
    b = np.asarray(y, dtype=np.float64).ravel()
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 3:
        return float("nan")
    a = a[m] - a[m].mean()
    b = b[m] - b[m].mean()
    d = np.sqrt((a * a).sum()) * np.sqrt((b * b).sum())
    if d < 1e-15:
        return float("nan")
    return float((a * b).sum() / d)


def compute_average_holding_period(positions: np.ndarray, eps: float = 1e-6) -> float:
    """
    Average length (in steps) of non-flat segments; a new segment starts on sign change
    or from flat to non-flat.
    """
    p = np.asarray(positions, dtype=np.float64)
    if len(p) == 0:
        return float("nan")
    segments: list[int] = []
    i = 0
    n = len(p)
    while i < n:
        if abs(p[i]) <= eps:
            i += 1
            continue
        sign = np.sign(p[i])
        start = i
        i += 1
        while i < n and abs(p[i]) > eps and np.sign(p[i]) == sign:
            i += 1
        segments.append(i - start)
    if not segments:
        return float("nan")
    return float(np.mean(segments))


def annualized_turnover_pct(sum_abs_delta: float, n_steps: int) -> float:
    if n_steps <= 0:
        return float("nan")
    return float(sum_abs_delta / n_steps * 252.0 * 100.0)


def max_drawdown_from_equity(equity: np.ndarray) -> float:
    """Returns most negative drawdown as a fraction (e.g. -0.2 for -20%)."""
    e = np.asarray(equity, dtype=np.float64)
    if len(e) < 2:
        return 0.0
    peak = np.maximum.accumulate(e)
    dd = (e - peak) / np.maximum(peak, 1e-12)
    return float(dd.min())


def max_drawdown_recovery_days(equity: np.ndarray) -> float | None:
    """
    Trading days from the max drawdown trough until equity recovers the prior peak.

    Returns 0.0 when there is no drawdown, None when the max drawdown has not
    recovered by the end of the series.
    """
    e = np.asarray(equity, dtype=np.float64)
    e = e[np.isfinite(e)]
    if len(e) < 2:
        return 0.0

    peak = np.maximum.accumulate(e)
    dd = (e - peak) / np.maximum(peak, 1e-12)
    trough_i = int(np.argmin(dd))
    if dd[trough_i] >= -1e-12:
        return 0.0

    prior_peak = float(peak[trough_i])
    for i in range(trough_i + 1, len(e)):
        if e[i] >= prior_peak:
            return float(i - trough_i)
    return None


def sharpe_ratio(daily_returns: np.ndarray, trading_days_per_year: int = 252) -> float:
    r = np.asarray(daily_returns, dtype=np.float64)
    r = r[np.isfinite(r)]
    if len(r) < 2:
        return float("nan")
    s = float(r.std())
    if s < 1e-15:
        return float("nan")
    return float((r.mean() / s) * np.sqrt(trading_days_per_year))


def _action_confidence_softmax(model: PPO, obs: np.ndarray, action_index: int) -> float:
    """
    For discrete PPO policies, return softmax prob of `action_index` under the policy.
    Returns NaN if unavailable.
    """
    try:
        obs_tensor, _ = model.policy.obs_to_tensor(np.asarray(obs, dtype=np.float32).reshape(1, -1))
        dist = model.policy.get_distribution(obs_tensor)
        probs = dist.distribution.probs.detach().cpu().numpy().reshape(-1)
        if probs.size <= int(action_index):
            return float("nan")
        return float(probs[int(action_index)])
    except Exception:
        return float("nan")


def _annualized_return(total_return: float, n_days: int) -> float:
    if n_days <= 0:
        return float("nan")
    years = n_days / 252.0
    if years <= 0:
        return float("nan")
    return float((1.0 + total_return) ** (1.0 / years) - 1.0)


def calmar_from_return_and_mdd(total_return: float, mdd_frac: float, n_days: int) -> float:
    """Calmar = annualized return / |MDD|; mdd_frac negative (e.g. -0.25)."""
    ann = _annualized_return(total_return, n_days)
    if mdd_frac >= -1e-12 or not np.isfinite(ann):
        return float("nan")
    return float(ann / abs(mdd_frac))


def long_only_xgb_equity_curve(df: pd.DataFrame) -> tuple[np.ndarray, float]:
    """
    Long-only: full weight when xgb_prob_5d (or legacy xgb_prob_10d) predicts up.
    Uses state column on [-1,1]; long when > 0.
    """
    work = df.copy().reset_index(drop=True)
    prob_col = "xgb_prob_5d" if "xgb_prob_5d" in work.columns else "xgb_prob_10d"
    if prob_col not in work.columns:
        return np.array([]), 0.0
    c = pd.to_numeric(work[prob_col], errors="coerce").fillna(0.0)
    if float(c.min()) >= -0.01 and float(c.max()) <= 1.01:
        c = (c.clip(0.0, 1.0) * 2.0) - 1.0
    pos = (c > 0.0).astype(float)
    close = pd.to_numeric(work["close"], errors="coerce").ffill().to_numpy()
    if len(close) < 2:
        return np.array([]), 0.0
    eq = np.ones(len(close), dtype=np.float64)
    for t in range(len(close) - 1):
        ret = (close[t + 1] - close[t]) / max(close[t], 1e-12)
        eq[t + 1] = eq[t] * (1.0 + ret * pos[t])
    tr = float(eq[-1] / eq[0] - 1.0)
    return eq, tr


@dataclass
class PPOEvalConfig:
    trading_days_per_year: int = 252
    eps_position: float = 1e-6
    ic_forward_days: int = 5


def evaluate_ppo_rollout(
    model: PPO,
    df: pd.DataFrame,
    *,
    deterministic: bool = True,
    config: PPOEvalConfig | None = None,
) -> dict[str, Any]:
    """
    Run one full episode on `df` and compute screening metrics.
    """
    cfg = config or PPOEvalConfig()
    k = state_feature_dim()
    stacks = infer_stack_size_from_obs_dim(int(model.observation_space.shape[0]), k)
    if stacks is None:
        raise ValueError(
            f"PPO obs dim {model.observation_space.shape[0]} incompatible with feature_dim {k}"
        )
    base = StockTradingEnv(df, is_eval=True)
    env = wrap_ppo_frame_stack(base, stacks) if stacks > 1 else base
    obs, info0 = env.reset()
    equities: list[float] = [float(info0.get("equity", env.initial_cash))]
    confidences: list[float] = []
    fwd_returns: list[float] = []

    terminated = truncated = False
    while not (terminated or truncated):
        action, _ = model.predict(obs, deterministic=deterministic)
        try:
            arr = np.asarray(action, dtype=np.float32).reshape(-1)
            confidence = float(np.clip(arr[0], 0.0, 1.0)) if arr.size else 0.0
        except Exception:
            confidence = 0.0
        obs, _r, terminated, truncated, info = env.step(action)
        confidences.append(confidence)
        fwd_returns.append(float(info.get("step_return", 0.0)))
        equities.append(float(info["equity"]))

    eq = np.asarray(equities, dtype=np.float64)
    total_return = float(eq[-1] / max(eq[0], 1e-12) - 1.0)
    n_steps = len(confidences)
    n_days = len(eq)

    mdd = max_drawdown_from_equity(eq)
    mdd_pct = float(mdd * 100.0)
    # Per-step series: daily returns aligned with each env step (see StockTradingEnv).
    sharpe = sharpe_ratio(np.asarray(fwd_returns, dtype=np.float64), cfg.trading_days_per_year)
    calmar = calmar_from_return_and_mdd(total_return, mdd, max(1, n_steps))

    conf_arr = np.asarray(confidences, dtype=np.float64)
    fwd_arr = np.asarray(fwd_returns, dtype=np.float64)
    finite = np.isfinite(conf_arr) & np.isfinite(fwd_arr)
    conf_valid = conf_arr[finite]
    fwd_valid = fwd_arr[finite]
    ic_ppo = pearson_ic(conf_valid, fwd_valid) if len(conf_valid) else float("nan")

    work = env.df.copy()
    xgb_sig = np.asarray(
        pd.to_numeric(
            work.get("xgb_prob_5d", work.get("xgb_prob_10d")),
            errors="coerce",
        ),
        dtype=np.float64,
    )
    if len(xgb_sig) >= len(fwd_arr):
        xgb_sig = xgb_sig[: len(fwd_arr)]
    finite_xgb = np.isfinite(xgb_sig) & np.isfinite(fwd_arr)
    ic_xgb_corr = pearson_ic(xgb_sig[finite_xgb], fwd_arr[finite_xgb]) if finite_xgb.any() else float("nan")

    # Top-decile confidence forward return
    top_decile_return = float("nan")
    top_decile_hit_rate = float("nan")
    if len(conf_valid) >= 20:
        q = float(np.quantile(conf_valid, 0.9))
        top_mask = conf_valid >= q
        if top_mask.any():
            top_slice = fwd_valid[top_mask]
            top_decile_return = float(np.mean(top_slice))
            top_decile_hit_rate = float(np.mean(top_slice > 0.0) * 100.0)

    # Confidence quintile hit-rate profile
    quintile_hit_rates: list[dict[str, Any]] = []
    if len(conf_valid) >= 25:
        order = np.argsort(conf_valid)
        conf_sorted = conf_valid[order]
        fwd_sorted = fwd_valid[order]
        n = len(conf_sorted)
        for qi in range(5):
            a = int(qi * n / 5)
            b = int((qi + 1) * n / 5) if qi < 4 else n
            if b <= a:
                continue
            c = conf_sorted[a:b]
            r = fwd_sorted[a:b]
            quintile_hit_rates.append(
                {
                    "quintile": int(qi + 1),
                    "n": int(len(c)),
                    "confidence_mean": float(np.mean(c)),
                    "forward_10d_mean": float(np.mean(r)),
                    "hit_rate_fwd10d_pos": float(np.mean(r > 0.0) * 100.0),
                }
            )

    # Confidence calibration (deciles)
    confidence_calibration: list[dict[str, Any]] = []
    if len(conf_valid) >= 30:
        bins = np.linspace(0.0, 1.0, 11)
        for i in range(10):
            lo = bins[i]
            hi = bins[i + 1]
            if i == 9:
                m = (conf_valid >= lo) & (conf_valid <= hi)
            else:
                m = (conf_valid >= lo) & (conf_valid < hi)
            if not m.any():
                continue
            confidence_calibration.append(
                {
                    "bin": f"{lo:.1f}-{hi:.1f}",
                    "n": int(m.sum()),
                    "confidence_mean": float(np.mean(conf_valid[m])),
                    "hit_rate_fwd10d_pos": float(np.mean(fwd_valid[m] > 0.0) * 100.0),
                    "forward_10d_mean": float(np.mean(fwd_valid[m])),
                }
            )

    xb_eq, xb_tr = long_only_xgb_equity_curve(work)
    xb_mdd = max_drawdown_from_equity(xb_eq) if len(xb_eq) else 0.0
    ppo_mdd_recovery_days = max_drawdown_recovery_days(eq)
    xgb_mdd_recovery_days = max_drawdown_recovery_days(xb_eq) if len(xb_eq) else None
    mdd_recovery_advantage_days: float | None = None
    if ppo_mdd_recovery_days is not None and xgb_mdd_recovery_days is not None:
        mdd_recovery_advantage_days = float(xgb_mdd_recovery_days - ppo_mdd_recovery_days)
    mdd_defense_pct: float | None = None
    if xb_mdd < -1e-9 and mdd < -1e-9:
        mdd_defense_pct = float((abs(xb_mdd) - abs(mdd)) / abs(xb_mdd) * 100.0)

    verdict: dict[str, Any] = {
        "ic_positive": bool(np.isfinite(ic_ppo) and ic_ppo > 0.0),
        "top_decile_mean_return_positive": bool(np.isfinite(top_decile_return) and top_decile_return > 0.0),
        "top_decile_hit_rate_50plus": bool(np.isfinite(top_decile_hit_rate) and top_decile_hit_rate >= 50.0),
        "mdd_defense_30pct": bool(mdd_defense_pct is not None and mdd_defense_pct >= 30.0),
        "mdd_recovers_faster_than_xgb": bool(
            mdd_recovery_advantage_days is not None and mdd_recovery_advantage_days > 0.0
        ),
    }

    return {
        "n_steps": n_steps,
        "n_days": n_days,
        "total_return": total_return,
        "max_drawdown": mdd,
        "max_drawdown_pct": mdd_pct,
        "sharpe": sharpe,
        "calmar": calmar,
        "ic_ppo_confidence_vs_fwd10d": ic_ppo,
        "ic_xgb_prob_vs_fwd10d": ic_xgb_corr,
        "top_decile_forward_10d_mean": top_decile_return,
        "top_decile_hit_rate_fwd10d_pos": top_decile_hit_rate,
        "quintile_hit_rates": quintile_hit_rates,
        "xgb_long_only_total_return": xb_tr,
        "xgb_long_only_max_drawdown": xb_mdd,
        "mdd_defense_vs_xgb_long_only_pct": mdd_defense_pct,
        "ppo_mdd_recovery_days": ppo_mdd_recovery_days,
        "xgb_long_only_mdd_recovery_days": xgb_mdd_recovery_days,
        "mdd_recovery_advantage_days": mdd_recovery_advantage_days,
        "confidence_calibration": confidence_calibration,
        "verdict": verdict,
    }


def evaluate_ppo_from_artifact(
    *,
    ticker: str,
    model_path: str | Path,
    db_path: str | Path | None = None,
    state_table: str = "state_daily",
    eval_ratio: float = 0.2,
    embargo_steps: int = 1,
    deterministic: bool = True,
) -> dict[str, Any]:
    """Load SQLite data, split eval tail, load PPO zip, run `evaluate_ppo_rollout`."""
    try:
        from .train_agent import split_train_eval
    except ImportError:  # pragma: no cover
        from train_agent import split_train_eval

    model_path = Path(model_path)
    if not model_path.is_file():
        raise FileNotFoundError(f"PPO model not found: {model_path}")

    df = load_state_daily_from_sqlite(ticker=ticker, db_path=db_path, state_table=state_table)
    _tr, eval_df = split_train_eval(df, eval_ratio=eval_ratio, embargo_steps=embargo_steps)
    model = PPO.load(str(model_path))
    out = evaluate_ppo_rollout(model, eval_df, deterministic=deterministic)
    out["ticker"] = ticker.upper()
    out["eval_rows"] = len(eval_df)
    out["model_path"] = str(model_path)
    return out
