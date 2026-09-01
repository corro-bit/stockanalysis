"""Walk-forward CV fold indices (train_dates_full only)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from config import GAP_DAYS, N_FOLDS, VAL_DAYS


@dataclass(frozen=True)
class Fold:
    train_dates: np.ndarray
    val_dates: np.ndarray


def make_walk_forward_folds(train_dates_full: np.ndarray) -> list[Fold]:
    """train_dates_full ascending unique trading dates inside training region."""
    td = np.asarray(train_dates_full)
    L = len(td)
    folds: list[Fold] = []

    for k in range(N_FOLDS):
        val_end_idx = L - 1 - k * VAL_DAYS
        val_start_idx = L - VAL_DAYS - k * VAL_DAYS
        if val_start_idx < 0 or val_end_idx < 0:
            raise ValueError("VAL_DAYS too large for train_dates_full length")
        train_end_idx = val_start_idx - GAP_DAYS - 1
        if train_end_idx < 0:
            raise ValueError(f"fold {k}: train would be empty — increase history or reduce VAL_DAYS/GAP_DAYS")
        train_part = td[: train_end_idx + 1]
        val_part = td[val_start_idx : val_end_idx + 1]
        if len(val_part) != VAL_DAYS:
            raise ValueError(f"fold {k}: expected VAL_DAYS={VAL_DAYS}, got {len(val_part)}")
        if len(train_part) == 0:
            raise ValueError(f"fold {k}: empty train")
        folds.append(Fold(train_dates=train_part, val_dates=val_part))
    return folds
