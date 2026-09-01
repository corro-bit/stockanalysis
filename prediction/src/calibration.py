"""Probability calibration (isotonic)."""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
from sklearn.isotonic import IsotonicRegression


def fit_isotonic(p_raw: np.ndarray, y_binary: np.ndarray) -> IsotonicRegression:
    iso = IsotonicRegression(out_of_bounds="clip")
    iso.fit(p_raw.astype(float), y_binary.astype(float))
    return iso


def transform(iso: IsotonicRegression, p_raw: np.ndarray) -> np.ndarray:
    return np.clip(iso.predict(p_raw.astype(float)), 0.0, 1.0)


def save_iso(path: Path, iso: IsotonicRegression) -> None:
    joblib.dump(iso, path)


def load_iso(path: Path) -> IsotonicRegression:
    obj = joblib.load(path)
    assert isinstance(obj, IsotonicRegression)
    return obj
