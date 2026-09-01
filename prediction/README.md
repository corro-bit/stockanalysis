# US / KR LightGBM prediction pipeline

End-to-end training and inference for **fixed N‑ticker universes** (default **300 × 300**) with OHLCV (CSV only), merged **macro regimes**, **four LightGBM** models (mean on `z`, quantiles 10/90 on `z`, binary `up`), **CQR‑adjusted** 80 % intervals, and **Isotonic**‑calibrated `p_up`.

Market is selected by **`PREDICTION_MARKET=us|kr`** or **`python -m src.train --market kr`**.

## Layout

### United States (`PREDICTION_MARKET=us`)

| Path | Role |
|------|------|
| `../data/markets/us/universe.csv` | `ticker, sector` (**N_US_UNIVERSE** rows) |
| `../data/markets/us/ohlcv/{TICKER}.csv` | Daily OHLCV (+ `adj_close`) |
| `../data/markets/us/macro/macro_daily.csv` | Macro series |

**Legacy fallback (unchanged setups):** if `data/markets/us/universe.csv` is absent but `../data/universe.csv` exists, training still reads **`../data/`** and **`../data/macro/macro_daily.csv`**. Saved models also resolve **`prediction/artifacts/lgbm_*.txt`** at the **`artifacts/`** root when **`artifacts/us/`** is empty (see `paths.artifacts_dir`).

### Korea (`PREDICTION_MARKET=kr`)

| Path | Role |
|------|------|
| `../data/markets/kr/universe.csv` | `ticker, sector` (**N_KR_UNIVERSE** rows); ticker = **6자리 코드** (`005930`), OHLCV 파일명 동일 |
| `../data/markets/kr/ohlcv/{CODE}.csv` | Daily OHLCV |
| `../data/markets/kr/macro/macro_daily_kr.csv` | **KR 전용** 일별 매크로 (미국 파일로 폴백 없음) |
| `./artifacts/kr/` | 학습 산출물 |

### Shared

- `./artifacts/{market}/` — `cs_stats.parquet`, `winsor_bounds.json`, `lgbm_*.txt`, `conformal_qhat.json`, `isotonic.pkl`, `report.json`

Train and API assume the working directory **`prediction/`** (`python -m src.*`).

## KR macro CSV — column SSOT (한국 표기 → 내부 역할)

`macro_daily_kr.csv` 헤더는 **한국 시장 변수**를 드러내는 표기만 사용합니다. 로드 시 아래 매핑으로 **US와 동일한 내부 컬럼**으로 바뀐 뒤 `features_macro.build_macro_features`가 그대로 적용됩니다 (수식·윈도·상수 규격 US와 동일).

| CSV 열 이름 | 내부 역할 | 단위・비고 |
|-------------|-----------|------------|
| `일자` 또는 `거래일` | `date` | 일별 타임스탬프 (**한 파일에서 둘 중 하나만**) |
| `국내변동성지수` | `vix_close` | 레벨 (>0); VIX 역할 동형 |
| `달러원종가` | `dxy_close` | 레벨 (>0); DXY 역할 동형 |
| `국고10년수익률_퍼센트` | `us10y_yield` | 연율 **퍼센트** (US 파일과 동일하게 코드에서 `/100` 해 **소수 레벨**으로 사용) |
| `국고3년수익률_퍼센트` | `us2y_yield` | 위와 동일 (내부 명은 레거시 `us2y`; **역할은 단기 금리**) |
| `한국은행기준금리_퍼센트` | `effr` | 퍼센트 표기→내부에서 `/100` |
| `투자심리지수_0_100` | `fear_greed` | 0–100 스케일 (CNN Fear&Greed 역할 동형) |

테스트 또는 임시로 **위 내부 영문 컬럼을 그대로** 둔 CSV도 허용됩니다(매핑 생략).

매핑 상수는 `prediction/src/data_provider.py`의 **`COLUMN_MAP_KR`** 과 이 표를 동기화합니다.

## Env

```bash
pip install -r requirements.txt
```

`PREDICTION_MARKET` — `us`(기본) 또는 `kr`.

Backend proxies:

- `GET /api/predict/us300?ticker=`
- `GET /api/predict/kr300?ticker=` (6자리)

## Train

```bash
# US (defaults)
python -m src.train

# KR
python -m src.train --market kr
# 또는
PREDICTION_MARKET=kr python -m src.train
```

## Offline universe export

네트워크가 가능할 때 레포 루트에서 스크립트로 `universe.csv` 를 만듭니다.

- **`--strategy legacy`** (단일 마켓 기본): [backend/ml/dynamic_universe.py](c:\Users\sjw52\Desktop\stock-analysis-app-llm\backend\ml\dynamic_universe.py) 의 섹터당 `top_n` 후보를 이어 붙인 뒤 앞에서 N개 자름.
- **`--strategy balanced`** (`--market both` 기본): [backend/ml/universe_balanced.py](c:\Users\sjw52\Desktop\stock-analysis-app-llm\backend\ml\universe_balanced.py) 에서 섹터별 행 수를 **몫 균등 배분**(300이면 섹터마다 최대 ±1 차이)하고, 섹터 내부는 **시총(미국은 IWB Market Weight)** 밴드와 KR의 **`avg_amount` 저유동 대리**(데이터 없으면 시총 하단 밴드)로 섞습니다. 각 섹터 **후보 풀 크기`(caps)`를 넘는 쿼터는 줄이고** 남는 자리는 다른 섹터로 **라운드로빈** 재배분합니다(시가총액 순 **전역 백필은 사용하지 않음** → KR에서 한 섹터만 비대해지던 현상 방지). **실제 재무 성장주·품질·테마 급등락은 아니고 시총·유동성 기반 근사입니다.**

단위 테스트(네트워크 없음):

```bash
set PYTHONPATH=backend
python -m pytest backend/ml/tests/test_universe_balanced.py -q
```

### 예시 명령

```bash
# repo root — US와 KR 한 번에 (balanced 기본)
python scripts/export_market_universe.py --market both --asof 2026-05-04

python scripts/export_market_universe.py --market both --strategy balanced --max-per-sector 220

python scripts/export_market_universe.py --market us --strategy legacy --top-n 20
python scripts/export_market_universe.py --market kr --strategy legacy --top-n 20 --asof 2026-05-01
```

## Inference API (standalone)

```bash
cd prediction
uvicorn src.api:app --host 127.0.0.1 --port 8766
```

`GET /predict` 는 **US** 학습물만 미리 로드합니다.

## References (short)

Purged cross‑learning and embargo are standard for financial panels (Lopez de Prado 2018). Panel‑level ML: Gu, Kelly & Xiu (2020). CQR: Romano, Patterson & Candès (2019). Illiquidity: Amihud (2002). Range volatility: Parkinson (1980); policy uncertainty: Bloom (2009). Sentiment proxies: Baker & Wurgler (2006).
