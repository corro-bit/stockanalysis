"""Train LightGBM stack, CQR calibration — run from prediction/: python -m src.train [--market us|kr]"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _bootstrap_prediction_market_from_argv() -> None:
    argv = sys.argv[1:]
    for i in range(len(argv) - 1):
        if argv[i] == "--market":
            os.environ["PREDICTION_MARKET"] = str(argv[i + 1]).strip().lower()
            return


_bootstrap_prediction_market_from_argv()

import numpy as np
import pandas as pd
from sklearn.metrics import log_loss, mean_absolute_error, mean_squared_error, roc_auc_score

import paths  # noqa: F401

from calibration import fit_isotonic, save_iso

from conformal import adjusted_intervals, compute_qhat_calib, nonconformity_scores, restore_y_scale, save_qhat

from cross_sectional import apply_cs, compute_cs_stats

from cv import make_walk_forward_folds

from dataset import (
    cs_eligible_dates,
    macro_warmup_eligible_dates,
    save_winsor_bounds,
    split_all_dates,
    training_numeric_cols,
    valid_sample_mask,
    winsor_apply,
    winsor_fit,
)

from features import FEATURE_COLUMNS_ORDER, build_raw_panel
from features_stock import STOCK_NUMERIC_FEATURES

from models import CATEGORICAL_FEATURES, build_binary, build_quantile, build_regressor_mean, make_dataset, train_one

from paths import artifacts_dir


def slice_panel(panel_w: pd.DataFrame, dates: np.ndarray) -> pd.DataFrame:
    return panel_w.loc[panel_w["date"].isin(dates)].reset_index(drop=True)


def fold_xyz(sub: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    X = sub[FEATURE_COLUMNS_ORDER].copy()
    for name in FEATURE_COLUMNS_ORDER:
        if name in CATEGORICAL_FEATURES:
            X[name] = X[name].astype("int32")
        else:
            X[name] = X[name].astype("float64")
    z = sub["z"].astype(np.float64).values
    up = sub["up"].astype(np.int32).values
    return X, z, up


def median_round(iters: list[int]) -> int:
    return max(1, int(np.median(iters)))


def cs_input(panel_v: pd.DataFrame) -> pd.DataFrame:
    return panel_v[["date", "ticker"] + STOCK_NUMERIC_FEATURES]


def run_training() -> dict:
    art = artifacts_dir()
    art.mkdir(parents=True, exist_ok=True)
    print("Building raw panel…", flush=True)
    panel_raw, _, panel_summary = build_raw_panel(progress=True)

    elig = macro_warmup_eligible_dates(panel_raw) & cs_eligible_dates(panel_raw)
    panel_v = panel_raw.loc[valid_sample_mask(panel_raw, eligible_dates=elig)].reset_index(drop=True)
    if panel_v.empty:
        raise RuntimeError("no valid rows — check data/")

    all_dates = np.sort(panel_v["date"].unique())
    train_d, cal_d, test_d = split_all_dates(all_dates)

    cs_stats = compute_cs_stats(cs_input(panel_v))
    cs_stats.to_parquet(art / "cs_stats.parquet")
    panel_cs = apply_cs(panel_v.copy(), cs_stats)

    tr_mask = panel_cs["date"].isin(train_d)
    bounds = winsor_fit(panel_cs.loc[tr_mask], training_numeric_cols())
    save_winsor_bounds(art / "winsor_bounds.json", bounds)
    panel_w = winsor_apply(panel_cs, bounds, training_numeric_cols())

    folds = make_walk_forward_folds(train_d)
    best_mean: list[int] = []
    best_q10: list[int] = []
    best_q90: list[int] = []
    best_bin: list[int] = []

    print("Walk-forward CV…", flush=True)
    for fi, fold in enumerate(folds):
        sub_tr = slice_panel(panel_w, fold.train_dates)
        sub_va = slice_panel(panel_w, fold.val_dates)
        if sub_tr.empty or sub_va.empty:
            raise RuntimeError(f"fold {fi} empty")
        X_tr, z_tr, up_tr = fold_xyz(sub_tr)
        X_va, z_va, up_va = fold_xyz(sub_va)

        pos = int((up_tr == 1).sum())
        neg = int((up_tr == 0).sum())
        spw = float(neg / max(pos, 1))

        fnames = list(FEATURE_COLUMNS_ORDER)

        _, bi = train_one(
            build_regressor_mean(),
            make_dataset(X_tr, z_tr, feature_name=fnames),
            make_dataset(X_va, z_va, feature_name=fnames),
        )
        best_mean.append(bi)
        _, bi = train_one(
            build_quantile(0.10),
            make_dataset(X_tr, z_tr, feature_name=fnames),
            make_dataset(X_va, z_va, feature_name=fnames),
        )
        best_q10.append(bi)
        _, bi = train_one(
            build_quantile(0.90),
            make_dataset(X_tr, z_tr, feature_name=fnames),
            make_dataset(X_va, z_va, feature_name=fnames),
        )
        best_q90.append(bi)
        _, bi = train_one(
            build_binary(spw),
            make_dataset(X_tr, up_tr, feature_name=fnames),
            make_dataset(X_va, up_va, feature_name=fnames),
        )
        best_bin.append(bi)

    Rm, R10, R90, Rb = median_round(best_mean), median_round(best_q10), median_round(best_q90), median_round(best_bin)
    print(f"median rounds: mean={Rm} q10={R10} q90={R90} bin={Rb}", flush=True)

    sub_full = slice_panel(panel_w, train_d)
    X_full, z_full, up_full = fold_xyz(sub_full)
    pos = int((up_full == 1).sum())
    neg = int((up_full == 0).sum())
    spw_full = float(neg / max(pos, 1))
    fnames = list(FEATURE_COLUMNS_ORDER)

    b_mean, _ = train_one(build_regressor_mean(), make_dataset(X_full, z_full, feature_name=fnames), None, num_boost_round=Rm)
    b_mean.save_model(str(art / "lgbm_mean.txt"))
    b_q10, _ = train_one(build_quantile(0.10), make_dataset(X_full, z_full, feature_name=fnames), None, num_boost_round=R10)
    b_q10.save_model(str(art / "lgbm_q10.txt"))
    b_q90, _ = train_one(build_quantile(0.90), make_dataset(X_full, z_full, feature_name=fnames), None, num_boost_round=R90)
    b_q90.save_model(str(art / "lgbm_q90.txt"))
    b_bin, _ = train_one(build_binary(spw_full), make_dataset(X_full, up_full, feature_name=fnames), None, num_boost_round=Rb)
    b_bin.save_model(str(art / "lgbm_bin.txt"))

    sub_cal = slice_panel(panel_w, cal_d)
    X_cal, z_cal, up_cal = fold_xyz(sub_cal)
    sig_cal = sub_cal["sigma60"].astype(np.float64).values

    z_mean_hat_cal = b_mean.predict(X_cal, num_iteration=Rm)
    q10_hat_cal = b_q10.predict(X_cal, num_iteration=R10)
    q90_hat_cal = b_q90.predict(X_cal, num_iteration=R90)
    raw_bin_cal = b_bin.predict(X_cal, num_iteration=Rb)

    s = nonconformity_scores(q10_hat_cal, q90_hat_cal, z_cal)
    qhat = compute_qhat_calib(s, 0.80)
    save_qhat(
        art / "conformal_qhat.json",
        qhat,
        meta={"rounds": {"mean": Rm, "q10": R10, "q90": R90, "bin": Rb}},
    )

    iso_model = fit_isotonic(raw_bin_cal, up_cal)
    save_iso(art / "isotonic.pkl", iso_model)

    sub_te = slice_panel(panel_w, test_d)
    X_te, z_te, up_te = fold_xyz(sub_te)
    y_te = sub_te["y"].astype(np.float64).values
    sig_te = sub_te["sigma60"].astype(np.float64).values

    pred_z = b_mean.predict(X_te, num_iteration=Rm)
    q10_te = b_q10.predict(X_te, num_iteration=R10)
    q90_te = b_q90.predict(X_te, num_iteration=R90)
    lz, uz = adjusted_intervals(q10_te, q90_te, qhat)
    y_mean_pred, y_low, y_high = restore_y_scale(lz, uz, pred_z, sig_te)

    raw_bin_te = b_bin.predict(X_te, num_iteration=Rb)
    p_up_te = np.clip(iso_model.predict(raw_bin_te), 1e-9, 1 - 1e-9)

    ic = float(np.corrcoef(pred_z, z_te)[0, 1]) if len(pred_z) > 1 else float("nan")
    mse = float(mean_squared_error(z_te, pred_z))
    mae = float(mean_absolute_error(z_te, pred_z))
    covered = (y_te >= y_low) & (y_te <= y_high)
    cov = float(np.mean(covered))
    width_mean = float(np.mean(y_high - y_low))
    ll = float(log_loss(up_te, p_up_te))
    try:
        auc = float(roc_auc_score(up_te, p_up_te)) if len(np.unique(up_te)) > 1 else float("nan")
    except ValueError:
        auc = float("nan")

    lz_c, uz_c = adjusted_intervals(q10_hat_cal, q90_hat_cal, qhat)
    _, yL_c, yU_c = restore_y_scale(lz_c, uz_c, z_mean_hat_cal, sig_cal)
    W_ref = float(np.median(yU_c - yL_c))

    report = {
        "panel_build": panel_summary.to_report_dict(),
        "test_regression_z": {"mse": mse, "mae": mae, "ic_pearson": ic},
        "test_classification_calibrated": {"logloss": ll, "auc": auc},
        "test_interval_y": {"empirical_coverage_80": cov, "mean_width_y": width_mean},
        "calibration_W_ref_y": W_ref,
        "qhat": qhat,
        "rounds_final": {"mean": Rm, "q10": R10, "q90": R90, "bin": Rb},
        "cv_best_iterations": {"mean": best_mean, "q10": best_q10, "q90": best_q90, "bin": best_bin},
    }
    (art / "report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2), flush=True)
    return report


def main() -> None:
    run_training()


if __name__ == "__main__":
    main()
