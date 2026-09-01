# XGB–PPO data contract (single-stock)

This document fixes the **interfaces** between SQLite `state_daily_v2`, unified XGB artifacts, PPO training (`StockTradingEnv`), and HTTP inference so refactors stay consistent.

## Targets and labels

| Field | Meaning |
|-------|---------|
| **XGB training target** | Binary `target_5d_up`: 1 iff 5-trading-day **open→open** forward return \(>\) `probability_threshold` (default **0.005** = 0.5%). |
| **Row sampling for XGB** | Same as before: build targets on **daily** rows, then keep **5-day rebalance** rows (`is_rebalance_5d == 1` or `iloc[::5]`). |

## Unified XGB artifacts

| Artifact | Role |
|----------|------|
| `xgb_reg_UNIFIED_{US55,KR55}.json` | **Binary classifier** (`binary:logistic`); booster output is **margin** (logit); probability \(=\) `sigmoid(mean_fold_margin)`. |
| `*_fold{i}.json` | Per-fold classifiers for OOF and ensemble inference. |
| `xgb_oof_UNIFIED_*.csv` | OOF columns include `xgb_prob_5d` \(\in [0,1]\), `xgb_mu_5d` (logit margin, compatibility), optional `xgb_sigma_5d` omitted or NaN for classification. |
| `xgb_reg_UNIFIED_*.meta.json` | Must include `model_type: "binary_classification"`, `target_kind`, `probability_threshold`, `feature_names`. Quantile model lists may be **empty**. |

## SQLite / observation scaling

| Storage | `xgb_prob_5d` in DB |
|---------|---------------------|
| Stored value | **Probability in \([0,1]\)** (not logit). |

| PPO observation (`STATE_COLUMNS`) | Transform |
|-----------------------------------|-----------|
| `xgb_prob_5d` | **`2 * p - 1`** clipped to \([-1,1]\) so the policy sees a symmetric signal; **0 ↔ 0.5 probability**. |

## Gating (staged)

| Mode | Behavior (`p` = prob in \([0,1]\), `x` = `2p-1` in obs) |
|------|-----------------------------------------------------------|
| **soft** (default) | If \(p < 0.5\), scale action by **`2p`** (full weight only when \(p \ge 0.5\)). |
| **hard** | If \(x < 0\) (\(p < 0.5\)), **force** target weight **0**. |

Override with env: `PPO_XGB_GATE_MODE=soft` or `hard`.

## PPO environment

| Item | Contract |
|------|----------|
| **Step** | One **trading day** (ordered by `date`). |
| **Reward** | Based on **previous day’s position** \(\times\) **daily return**, minus **turnover cost** on \(\Delta\) weight, minus **quadratic** risk penalty on weight. |
| **Position** | Carried in `self.position` and reflected in observation `portfolio_position` (scaled/clipped like other features). |

## Inference API

- **Primary** probability for the UI: `xgb_probability` = classifier \(\Pr(y{=}1)\) (same as DB/OOF semantics).
- **`xgb_return_10d`**: legacy field name; for the unified **5d binary** model it is set to the **same probability** (clients that still read this field get a \([0,1]\) score, not a return).
