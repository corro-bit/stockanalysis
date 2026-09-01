from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import gymnasium as gym
import numpy as np
import pandas as pd
from gymnasium import spaces

try:
    from . import DEFAULT_DB_PATH, resolve_ml_data_db_path
except ImportError:  # pragma: no cover
    from __init__ import DEFAULT_DB_PATH, resolve_ml_data_db_path


def _default_gate_mode() -> str:
    m = (os.environ.get("PPO_XGB_GATE_MODE") or "none").strip().lower()
    return m if m in ("none", "soft", "hard") else "none"


# Market + alpha features only (no live portfolio injection in stacked frames).
BASE_STATE_COLUMNS = [
    # Tech (13)
    "tech_rsi",
    "tech_macd_hist",
    "tech_bollinger_pctb",
    "tech_atr_ratio",
    "tech_sma_gap_5_20",
    "tech_sma_gap_20_60",
    "tech_sma_gap_60_120",
    "tech_momentum_5",
    "tech_momentum_20",
    "tech_volume_z",
    "tech_vol_ratio_5_20",
    "tech_buy_pressure_5",
    "tech_cmf_10",
    # Fund (5)
    "fund_pe_z",
    "fund_pb_z",
    "fund_roe_z",
    "fund_debt_to_equity_z",
    "fund_altman_z_z",
    # Macro (4)
    "macro_vix_scaled",
    "macro_t10y2y_z",
    "macro_dxy_ret_scaled",
    "macro_fed_rate_scaled",
    # Meta-features (2): absolute-return regime
    "abs_momentum_20",
    "abs_vol_20",
    # Predictor (1): XGBoost probability scaled to [-1, 1]
    "xgb_prob_5d",
]

# Full row layout for SQLite / inference alignment (includes portfolio placeholders).
STATE_COLUMNS = BASE_STATE_COLUMNS + [
    "portfolio_position",
    "portfolio_balance_ratio",
]

# Legacy PPO observation (24-dim) compatibility:
# - older policies were trained before abs_* meta-features existed
# - and used only `portfolio_position` (no balance ratio)
LEGACY_STATE_COLUMNS_V1 = [
    c
    for c in STATE_COLUMNS
    if c not in ("abs_momentum_20", "abs_vol_20", "portfolio_balance_ratio")
]


@dataclass
class RewardConfig:
    trade_cost: float = 0.0015
    base_slippage: float = 0.0005
    vix_slippage_mult: float = 0.0020
    atr_slippage_mult: float = 0.0010
    high_vix_threshold: float = 0.55
    high_vix_penalty_mult: float = 0.0012
    holding_penalty_daily: float = 0.0001
    horizon_days: int = 5
    risk_aversion_coef: float = 0.005
    volatility_penalty_coef: float = 0.01
    gate_mode: str = field(default_factory=_default_gate_mode)


def load_state_daily_from_sqlite(
    ticker: str,
    db_path: str | Path | None = None,
    state_table: str = "state_daily",
    min_rows: int = 260,
) -> pd.DataFrame:
    import sqlite3

    path = resolve_ml_data_db_path(db_path) if db_path is not None else resolve_ml_data_db_path(None)
    if not path.exists():
        raise FileNotFoundError(f"SQLite DB not found: {path}")

    conn = sqlite3.connect(path)
    try:
        table = (state_table or "state_daily").strip()
        if table not in ("state_daily", "state_daily_v2"):
            raise ValueError(f"Unsupported state_table={table!r}")
        q = """
        SELECT *
        FROM {table}
        WHERE ticker = ?
        ORDER BY date ASC
        """
        df = pd.read_sql_query(q.format(table=table), conn, params=(ticker.upper(),))
    finally:
        conn.close()

    if df.empty:
        raise ValueError(f"No state_daily rows for ticker={ticker}")
    if len(df) < min_rows:
        raise ValueError(f"Need at least {min_rows} rows; got {len(df)}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "close"]).sort_values("date").reset_index(drop=True)
    return df


DEFAULT_WINDOW_SIZE = 5


def _prep_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Daily steps: PiT daily returns + optional 5d forward label for diagnostics."""
    out = df.copy().reset_index(drop=True)
    if "xgb_prob_5d" in BASE_STATE_COLUMNS and "xgb_prob_5d" not in out.columns:
        if "xgb_prob_10d" in out.columns:
            out["xgb_prob_5d"] = pd.to_numeric(out["xgb_prob_10d"], errors="coerce").fillna(0.5)
        else:
            out["xgb_prob_5d"] = 0.5

    need = set(BASE_STATE_COLUMNS + ["open", "close", "date"])
    missing = [c for c in need if c not in out.columns]
    if missing:
        raise ValueError(f"state_daily missing columns: {missing}")

    out["open"] = pd.to_numeric(out["open"], errors="coerce").ffill()
    out["close"] = pd.to_numeric(out["close"], errors="coerce").ffill()
    out["daily_return"] = out["close"].pct_change()
    fwd_ret = (out["open"].shift(-5) / out["open"]) - 1.0
    out["forward_ret_5d"] = pd.to_numeric(fwd_ret, errors="coerce")

    out = out.dropna(subset=["daily_return"]).copy()
    out = out.sort_values("date").reset_index(drop=True)

    for c in BASE_STATE_COLUMNS:
        out[c] = pd.to_numeric(out[c], errors="coerce").fillna(0.0)
    if "xgb_prob_5d" in out.columns:
        out["xgb_prob_5d"] = (out["xgb_prob_5d"].clip(0.0, 1.0) * 2.0) - 1.0

    if "portfolio_position" not in out.columns:
        out["portfolio_position"] = 0.0
    if "portfolio_balance_ratio" not in out.columns:
        out["portfolio_balance_ratio"] = 0.0
    out["portfolio_position"] = pd.to_numeric(out["portfolio_position"], errors="coerce").fillna(0.0)
    out["portfolio_balance_ratio"] = pd.to_numeric(out["portfolio_balance_ratio"], errors="coerce").fillna(0.0)
    out[STATE_COLUMNS] = out[STATE_COLUMNS].replace([np.inf, -np.inf], 0.0).fillna(0.0).clip(-1.0, 1.0)
    return out


class StockTradingEnv(gym.Env[np.ndarray, np.ndarray]):
    """
    Long-only environment with continuous target weights.

    Action space:
      Box([0.0], [1.0]) = target long weight / exposure for the **next** day.

    Episode:
      Chronological daily steps with carried position; reward uses prior-day exposure
      against today's close-to-close return, turnover costs on weight changes, and
      quadratic risk penalties. XGB gating (soft default, hard optional via env).
    """

    metadata = {"render_modes": ["human"], "render_fps": 5}

    def __init__(
        self,
        df: pd.DataFrame,
        reward_config: RewardConfig | None = None,
        initial_cash: float = 1.0,
        is_eval: bool = False,
        render_mode: str | None = None,
    ) -> None:
        super().__init__()
        self.reward_cfg = reward_config or RewardConfig()
        self.initial_cash = float(initial_cash)
        self.is_eval = bool(is_eval)
        self.render_mode = render_mode

        self.df = _prep_dataframe(df)

        min_len = 15
        if len(self.df) < min_len:
            raise ValueError(f"Need at least {min_len} rows for screening episode.")

        self._start_step = 0
        self._max_step_index = len(self.df) - 1
        if self._max_step_index < self._start_step:
            raise ValueError("Not enough rows for episode.")

        self.observation_space = spaces.Box(
            low=-1.0,
            high=1.0,
            shape=(len(STATE_COLUMNS),),
            dtype=np.float32,
        )
        self.action_space = spaces.Box(low=0.0, high=1.0, shape=(1,), dtype=np.float32)

        self.current_step = 0
        self.position = 0.0
        self.cash = self.initial_cash
        self.equity = self.initial_cash
        self.last_action = 0.0
        self.total_reward = 0.0
        self.trades = 0

    def _apply_xgb_gate(self, raw: float, xgb_scaled: float) -> float:
        """Staged gating: `xgb_scaled` is in [-1,1] (0 == 50% prob)."""
        p = float(np.clip((xgb_scaled + 1.0) / 2.0, 0.0, 1.0))
        mode = (self.reward_cfg.gate_mode or "none").strip().lower()
        if mode not in ("none", "soft", "hard"):
            mode = "none"
        if mode == "none":
            return float(raw)
        if mode == "hard" and p < 0.5:
            return 0.0
        if mode == "soft" and p < 0.5:
            return float(raw * (2.0 * p))
        return float(raw)

    def _get_obs(self) -> np.ndarray:
        row = self.df.iloc[self.current_step]
        vec = row[STATE_COLUMNS].to_numpy(dtype=np.float32)
        vec = np.nan_to_num(vec, nan=0.0, posinf=1.0, neginf=-1.0)
        vec = np.clip(vec, -1.0, 1.0)
        try:
            i_pos = STATE_COLUMNS.index("portfolio_position")
            i_bal = STATE_COLUMNS.index("portfolio_balance_ratio")
            vec[i_pos] = np.float32(np.clip(2.0 * self.position - 1.0, -1.0, 1.0))
            eq_r = float(self.equity / max(self.initial_cash, 1e-12))
            vec[i_bal] = np.float32(np.clip(eq_r - 1.0, -1.0, 1.0))
        except Exception:
            pass
        return np.clip(vec.astype(np.float32), -1.0, 1.0)

    def _calc_reward(
        self,
        *,
        prev_position: float,
        target_weight: float,
        daily_return: float,
        row: pd.Series,
    ) -> tuple[float, float, float, float, float, float]:
        """Returns (reward, trade_cost, slippage, quadratic_penalty, high_vix_penalty, gross_pnl)."""
        delta_w = abs(float(target_weight) - float(prev_position))
        trade_cost = self.reward_cfg.trade_cost * delta_w

        vix_scaled = float(row.get("macro_vix_scaled", 0.0))
        vix01 = np.clip((vix_scaled + 1.0) / 2.0, 0.0, 1.0)
        atr_scaled = float(row.get("tech_atr_ratio", 0.0))
        atr01 = np.clip((atr_scaled + 1.0) / 2.0, 0.0, 1.0)
        slippage = delta_w * (
            self.reward_cfg.base_slippage
            + self.reward_cfg.vix_slippage_mult * vix01
            + self.reward_cfg.atr_slippage_mult * atr01
        )

        gross_pnl = float(prev_position) * float(daily_return)
        risk_quad = self.reward_cfg.risk_aversion_coef * (float(target_weight) ** 2)
        vol_pen = self.reward_cfg.volatility_penalty_coef * vix01 * (float(target_weight) ** 2)
        holding_penalty = self.reward_cfg.holding_penalty_daily * float(target_weight)

        high_vix_loss_penalty = 0.0
        if vix01 >= self.reward_cfg.high_vix_threshold and target_weight > 0 and gross_pnl < 0:
            high_vix_loss_penalty = self.reward_cfg.high_vix_penalty_mult * abs(gross_pnl) * (1 + 2 * vix01)

        net_ret = gross_pnl - trade_cost - slippage - holding_penalty - risk_quad - vol_pen
        net_ret = float(np.clip(net_ret, -0.999999, None))
        log_reward = float(np.log1p(net_ret))
        reward = log_reward - high_vix_loss_penalty
        quad_total = risk_quad + vol_pen
        return (
            float(reward),
            float(trade_cost),
            float(slippage),
            float(quad_total),
            float(high_vix_loss_penalty),
            float(gross_pnl),
        )

    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        super().reset(seed=seed)
        self.current_step = self._start_step
        self.position = 0.0
        self.cash = self.initial_cash
        self.equity = self.initial_cash
        self.last_action = 0.0
        self.total_reward = 0.0
        self.trades = 0
        obs = self._get_obs()
        info = {
            "equity": self.equity,
            "position": 0.0,
            "date": str(self.df.iloc[self.current_step]["date"]),
            "holding_days": 0,
        }
        return obs, info

    def step(self, action: np.ndarray):
        arr = np.asarray(action, dtype=np.float32).reshape(-1)
        if arr.size == 0:
            raise ValueError(f"Invalid action: {action!r}")
        raw_confidence = float(np.clip(arr[0], 0.0, 1.0))

        row = self.df.iloc[self.current_step]
        xgb_scaled = float(pd.to_numeric(row.get("xgb_prob_5d"), errors="coerce"))
        confidence = self._apply_xgb_gate(raw_confidence, xgb_scaled)

        daily_ret = float(pd.to_numeric(row.get("daily_return"), errors="coerce"))
        prev_pos = self.position

        reward, trade_cost_term, slippage, quad_pen, high_vix_penalty, gross_pnl = self._calc_reward(
            prev_position=prev_pos,
            target_weight=confidence,
            daily_return=daily_ret,
            row=row,
        )
        self.total_reward += reward

        net_flow = gross_pnl - trade_cost_term - slippage - quad_pen
        self.equity = self.equity * (1.0 + net_flow)
        self.cash = self.equity
        if abs(confidence - prev_pos) > 1e-8:
            self.trades += 1
        self.position = confidence
        self.last_action = confidence

        self.current_step += 1
        terminated = self.current_step > self._max_step_index
        truncated = False

        if terminated:
            self.current_step = self._max_step_index
        obs = self._get_obs()
        step_date = (
            str(self.df.iloc[self.current_step]["date"])
            if self.current_step < len(self.df)
            else str(self.df.iloc[-1]["date"])
        )
        info = {
            "equity": float(self.equity),
            "position": float(confidence),
            "date": step_date,
            "step_return": float(daily_ret),
            "reward": float(reward),
            "total_reward": float(self.total_reward),
            "trades": int(self.trades),
            "action": float(confidence),
            "raw_action": float(raw_confidence),
            "gross_pnl": float(gross_pnl),
            "turnover": float(abs(confidence - prev_pos)),
            "delta_weight": float(abs(confidence - prev_pos)),
            "slippage": float(slippage),
            "trade_cost": float(trade_cost_term),
            "quadratic_risk_penalty": float(quad_pen),
            "high_vix_penalty": float(high_vix_penalty),
            "holding_days": 1 if confidence > 1e-8 else 0,
        }
        return obs, float(reward), terminated, truncated, info

    def render(self):
        row = self.df.iloc[min(self.current_step, len(self.df) - 1)]
        print(
            f"step={self.current_step} date={row['date']} close={row['close']:.2f} "
            f"position={self.position:.2f} equity={self.equity:.4f} total_reward={self.total_reward:.4f}"
        )
