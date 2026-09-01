"""Single source of truth for pipeline constants."""

LOOKBACK_DAYS = 60
HORIZON_DAYS = 5
EMBARGO_DAYS = 5
GAP_DAYS = 10  # HORIZON_DAYS + EMBARGO_DAYS
ATR_PERIOD = 14
RSI_PERIOD = 14
STOCH_PERIOD = 14
STOCH_D_PERIOD = 3
BB_PERIOD = 20
BB_K = 2.0
EMA_FAST = 12
EMA_SLOW = 26
MACD_SIGNAL = 9
RV_WINDOWS = [10, 20, 60]
SMA_WINDOWS = [5, 20, 60]
VOL_Z_WINDOW = 20
ILLIQ_WINDOW = 20
MIN_CROSS_SECTION = 200
MIN_TRAIN_DAYS = 504
CALIBRATION_DAYS = 252
TEST_DAYS = 252
N_FOLDS = 5
VAL_DAYS = 252
RANDOM_SEED = 42

MACRO_RET_1 = 1
MACRO_RET_5 = 5
MACRO_RET_20 = 20
MACRO_Z_WINDOW = 252
REGIME_Z_TH = 1.0
FEAR_EXTREME = 25
GREED_EXTREME = 75

N_US_UNIVERSE = 300
N_KR_UNIVERSE = 300
N_UNIVERSE = N_US_UNIVERSE


def n_universe(market: str | None = None) -> int:
    """Return fixed universe row count for `us` or `kr` (default from PREDICTION_MARKET env)."""
    import os

    m = str(market or os.environ.get("PREDICTION_MARKET", "us")).strip().lower()
    if m == "kr":
        return N_KR_UNIVERSE
    return N_US_UNIVERSE
