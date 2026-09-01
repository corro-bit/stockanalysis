"""KR macro CSV header renaming → internal roles."""

import sys
from pathlib import Path

import pandas as pd

_PRED = Path(__file__).resolve().parent.parent
_SRC = _PRED / "src"
for _p in (_PRED, _SRC):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


def test_kr_macro_columns_renamed_to_internal():
    from data_provider import _rename_kr_macro_columns

    tmp = Path(__file__).resolve().parent / "_kr_macro_sample.csv"
    rows = {
        "일자": ["2024-06-03"],
        "국내변동성지수": [15.0],
        "달러원종가": [1350.0],
        "국고10년수익률_퍼센트": [3.5],
        "국고3년수익률_퍼센트": [3.6],
        "한국은행기준금리_퍼센트": [3.5],
        "투자심리지수_0_100": [42.0],
    }
    pd.DataFrame(rows).to_csv(tmp, index=False)

    df = pd.read_csv(tmp)
    out = _rename_kr_macro_columns(df)
    assert "vix_close" in out.columns and float(out.iloc[0]["vix_close"]) == 15.0
    assert "date" in out.columns

    tmp.unlink(missing_ok=True)
