"""LightGBM constructors — fixed hyperparameters."""

from __future__ import annotations

from typing import Any

import lightgbm as lgb

from config import RANDOM_SEED

COMMON_LGBM_PARAMS: dict[str, Any] = {
    "boosting_type": "gbdt",
    "learning_rate": 0.03,
    "num_leaves": 31,
    "max_depth": 6,
    "min_data_in_leaf": 200,
    "feature_fraction": 0.60,
    "bagging_fraction": 0.60,
    "bagging_freq": 1,
    "lambda_l2": 10.0,
    "lambda_l1": 0.0,
    "min_gain_to_split": 0.0,
    "max_bin": 255,
    "verbosity": -1,
    "seed": RANDOM_SEED,
    "deterministic": True,
}

N_ESTIMATORS = 4000
EARLY_STOPPING_ROUNDS = 200

CATEGORICAL_FEATURES = ["ticker_id", "sector_id"]


def _merge(params: dict[str, Any]) -> dict[str, Any]:
    return {**COMMON_LGBM_PARAMS, **params}


def build_regressor_mean() -> dict[str, Any]:
    return _merge({"objective": "regression", "metric": "l2"})


def build_quantile(alpha: float) -> dict[str, Any]:
    return _merge({"objective": "quantile", "alpha": alpha, "metric": "quantile"})


def build_binary(scale_pos_weight: float) -> dict[str, Any]:
    return _merge({"objective": "binary", "metric": "binary_logloss", "scale_pos_weight": scale_pos_weight})


def train_one(
    params: dict[str, Any],
    train_set: lgb.Dataset,
    val_set: lgb.Dataset | None,
    *,
    categorical_feature: list[str] = CATEGORICAL_FEATURES,
    num_boost_round: int = N_ESTIMATORS,
) -> tuple[lgb.Booster, int]:
    if val_set is not None:
        valid_sets = [train_set, val_set]
        callbacks = [lgb.early_stopping(EARLY_STOPPING_ROUNDS)]
    else:
        valid_sets = [train_set]
        callbacks = []

    booster = lgb.train(
        params,
        train_set,
        num_boost_round=num_boost_round,
        valid_sets=valid_sets,
        categorical_feature=categorical_feature,
        **({"callbacks": callbacks} if callbacks else {}),
    )
    bi = getattr(booster, "best_iteration", None)
    if bi is None or bi <= 0:
        bi = booster.current_iteration()
    return booster, int(bi)


def make_dataset(
    X: Any,
    y: Any,
    *,
    feature_name: list[str],
    categorical_feature: list[str] = CATEGORICAL_FEATURES,
) -> lgb.Dataset:
    return lgb.Dataset(
        X,
        label=y,
        feature_name=feature_name,
        categorical_feature=categorical_feature,
        free_raw_data=False,
    )
