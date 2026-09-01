"""Conformalized quantile regression adjustment (CQR)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def nonconformity_scores(q10_hat: np.ndarray, q90_hat: np.ndarray, z_actual: np.ndarray) -> np.ndarray:
    return np.maximum(q10_hat - z_actual, z_actual - q90_hat)


def compute_qhat_calib(s: np.ndarray, quantile: float = 0.80) -> float:
    return float(np.quantile(s, quantile, method="linear"))


def adjusted_intervals(q10_hat: np.ndarray, q90_hat: np.ndarray, qhat: float) -> tuple[np.ndarray, np.ndarray]:
    lz = q10_hat - qhat
    uz = q90_hat + qhat
    return lz, uz


def restore_y_scale(lz: np.ndarray, uz: np.ndarray, z_mean_hat: np.ndarray, sigma60: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    y_mean = z_mean_hat * sigma60
    y_low = lz * sigma60
    y_high = uz * sigma60
    return y_mean, y_low, y_high


def save_qhat(path: Path, qhat: float, meta: dict | None = None) -> None:
    d = {"qhat": qhat, **(meta or {})}
    path.write_text(json.dumps(d, indent=2))


def load_conformal_state(path: Path) -> tuple[float, dict]:
    d = json.loads(path.read_text())
    return float(d["qhat"]), dict(d.get("rounds", {}))
