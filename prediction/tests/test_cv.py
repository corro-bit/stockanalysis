import sys
from pathlib import Path

import pandas as pd
_PRED = Path(__file__).resolve().parent.parent
_SRC = _PRED / "src"
for _p in (_PRED, _SRC):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from config import VAL_DAYS  # noqa: E402
from cv import make_walk_forward_folds  # noqa: E402


def test_walk_forward_disjoint_train_val_and_length():
    rng = pd.bdate_range("2010-01-04", periods=1400, freq="C")
    td = rng.values.astype("datetime64[ns]")
    folds = make_walk_forward_folds(td)
    assert len(folds) == 5
    for fd in folds:
        assert len(fd.val_dates) == VAL_DAYS
        assert len(fd.train_dates) > 0
        assert set(fd.train_dates).isdisjoint(set(fd.val_dates))
        assert pd.Timestamp(fd.train_dates.max()) < pd.Timestamp(fd.val_dates.min())


def test_merge_asof_backward_uses_prior_macro_day():
    from features_macro import build_macro_features, merge_macro_asof

    macro = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-06-03", "2024-06-05"]),
            "vix_close": [12.0, 14.0],
            "dxy_close": [100.0, 101.0],
            "us10y_yield": [4.0, 4.1],
            "us2y_yield": [4.5, 4.4],
            "effr": [5.33, 5.33],
            "fear_greed": [45.0, 50.0],
        }
    )
    enriched = build_macro_features(macro)
    left = pd.DataFrame({"date": pd.to_datetime(["2024-06-04"]), "tmp": [1]})
    m = merge_macro_asof(left, enriched)
    assert float(m.iloc[0]["diag_vix_close"]) == 12.0
