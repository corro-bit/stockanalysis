"""
PPO observation layout: frame stack + flatten for MlpPolicy alignment (train + inference).
"""
from __future__ import annotations

import os
from typing import TYPE_CHECKING

import gymnasium as gym
import numpy as np
import pandas as pd
from gymnasium.wrappers import FlattenObservation, FrameStackObservation

try:
    from .env_stock_trading import STATE_COLUMNS
except ImportError:  # pragma: no cover
    from env_stock_trading import STATE_COLUMNS  # type: ignore

if TYPE_CHECKING:
    pass


def resolve_ppo_frame_stack() -> int:
    """Stack depth N (default 1). Set PPO_FRAME_STACK to override train/inference."""
    raw = (os.environ.get("PPO_FRAME_STACK") or "").strip()
    if not raw:
        return 1
    try:
        n = int(raw, 10)
    except ValueError:
        return 1
    return max(1, min(n, 64))


def state_feature_dim() -> int:
    return int(len(STATE_COLUMNS))


def flat_stacked_obs_dim(stack_size: int) -> int:
    return int(stack_size) * state_feature_dim()


def infer_stack_size_from_obs_dim(expected_flat: int, k: int | None = None) -> int | None:
    """
    Map policy observation size to frame count. Single-frame legacy: expected == k -> 1.
    Returns None if expected is not a multiple of k.
    """
    kk = k if k is not None else state_feature_dim()
    if kk <= 0:
        return None
    if int(expected_flat) == int(kk):
        return 1
    if int(expected_flat) % int(kk) != 0:
        return None
    n = int(expected_flat) // int(kk)
    return n if n >= 1 else None


def wrap_ppo_frame_stack(base_env: gym.Env, stack_size: int) -> gym.Env:
    """Stack last `stack_size` observations, then flatten to 1D for MlpPolicy."""
    ss = max(1, int(stack_size))
    env = FrameStackObservation(base_env, stack_size=ss)
    return FlattenObservation(env)


def build_flat_stacked_observation(aligned: pd.DataFrame, stack_size: int) -> np.ndarray:
    """
    Build the same 1D vector as FlattenObservation(FrameStackObservation(Env)) at the last step:
    rows are time-ordered oldest -> newest, shape (stack_size, K) then C-order flatten.
    Short history: left-pad by repeating the first available row (matches warm-up style).
    """
    ss = max(1, int(stack_size))
    k = state_feature_dim()
    if aligned is None or len(aligned) == 0:
        return np.zeros((ss * k,), dtype=np.float32)
    tail = aligned.iloc[-ss:].copy()
    mat = tail[STATE_COLUMNS].to_numpy(dtype=np.float32)
    mat = np.nan_to_num(mat, nan=0.0, posinf=1.0, neginf=-1.0)
    mat = np.clip(mat, -1.0, 1.0)
    n = mat.shape[0]
    if n < ss:
        pad = ss - n
        first = mat[0:1, :]
        if n == 0:
            first = np.zeros((1, k), dtype=np.float32)
        pad_block = np.repeat(first, pad, axis=0)
        mat = np.vstack([pad_block, mat])
    flat = mat.reshape(-1)
    return np.clip(flat.astype(np.float32), -1.0, 1.0)
