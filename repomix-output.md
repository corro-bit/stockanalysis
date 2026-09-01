This file is a merged representation of a subset of the codebase, containing files not matching ignore patterns, combined into a single document by Repomix.
The content has been processed where content has been formatted for parsing in markdown style, content has been compressed (code blocks are separated by ⋮---- delimiter).

# File Summary

## Purpose
This file contains a packed representation of a subset of the repository's contents that is considered the most important context.
It is designed to be easily consumable by AI systems for analysis, code review,
or other automated processes.

## File Format
The content is organized as follows:
1. This summary section
2. Repository information
3. Directory structure
4. Repository files (if enabled)
5. Multiple file entries, each consisting of:
  a. A header with the file path (## File: path/to/file)
  b. The full contents of the file in a code block

## Usage Guidelines
- This file should be treated as read-only. Any changes should be made to the
  original repository files, not this packed version.
- When processing this file, use the file path to distinguish
  between different files in the repository.
- Be aware that this file may contain sensitive information. Handle it with
  the same level of security as you would the original repository.

## Notes
- Some files may have been excluded based on .gitignore rules and Repomix's configuration
- Binary files are not included in this packed representation. Please refer to the Repository Structure section for a complete list of file paths, including binary files
- Files matching these patterns are excluded: node_modules/**, dist/**, build/**, .vite/**, .next/**, coverage/**, __pycache__/**, **/__pycache__/**, *.pyc, .venv/**, venv/**, **/.pytest_cache/**, **/.mypy_cache/**, **/.ruff_cache/**, .env, backend/.env, **/*.cache, **/*.zip.cache, backend/corp_map_cache.json, backend/corpCode.xml.zip.cache, **/*.db, **/*.sqlite, **/*.sqlite3, **/*.csv, **/*.parquet, **/*.feather, backend/ml/artifacts/**, **/backend/ml/artifacts/**, **/artifacts/**, **/logs_*/**, **/latest_model_*.zip, **/best_model_*.zip, **/*.zip, **/*.tar, **/*.gz, **/*.7z, **/*.bin, **/*.onnx, **/*.pt, **/*.pth, repomix-output.*, **/repomix-output.*, .cursor/**, **/.cursor/**, .vscode/**, **/.vscode/**, start_run*.txt, tsc_output.txt, backend/ml/rl_harness/test_results.txt
- Files matching patterns in .gitignore are excluded
- Files matching default ignore patterns are excluded
- Content has been formatted for parsing in markdown style
- Content has been compressed - code blocks are separated by ⋮---- delimiter
- Files are sorted by Git change count (files with more changes are at the bottom)

# Directory Structure
```
.agents/workflows/chart-analysis-kronos.md
.env.example
.gitignore
backend/analyst_lexicon_db.py
backend/dotenv_bootstrap.py
backend/kr_fundamentals.py
backend/kr_sector.py
backend/launch_parallel_us_kr_training_v2.ps1
backend/launch_parallel_us_kr_training.ps1
backend/main.py
backend/ml/__init__.py
backend/ml/backtest_xgbppo/__init__.py
backend/ml/backtest_xgbppo/random_backtest.py
backend/ml/backtest_xgbppo/run_random_backtest.bat
backend/ml/backtest_xgbppo/USKR_tickerlist.txt
backend/ml/data_pipeline.py
backend/ml/dynamic_universe.py
backend/ml/env_stock_trading.py
backend/ml/inference_api.py
backend/ml/kr300_router.py
backend/ml/kronos_official/__init__.py
backend/ml/kronos_official/kronos.py
backend/ml/kronos_official/module.py
backend/ml/kronos_predictor.py
backend/ml/news_label_schema.py
backend/ml/ppo_evaluation.py
backend/ml/ppo_obs.py
backend/ml/rebuild_state_universe.py
backend/ml/sector_train_api.py
backend/ml/sector_train_phases.py
backend/ml/SECTOR_TRAIN.md
backend/ml/storage.py
backend/ml/tests/__init__.py
backend/ml/tests/test_pit_alpha_refactor.py
backend/ml/tests/test_universe_balanced.py
backend/ml/tests/test_xgbppo_random_backtest.py
backend/ml/train_agent.py
backend/ml/train_sector_universe.py
backend/ml/unified_universe.py
backend/ml/universe_balanced.py
backend/ml/us300_router.py
backend/ml/v2_resume_tools.py
backend/ml/XGB_PPO_DATA_CONTRACT.md
backend/ml/xgb_unified.py
backend/naver_finance_enrich.py
backend/naver_mobile_api.py
backend/news
backend/requirements.txt
backend/train_kr_sector_multimodal.ps1
backend/train_sector_drl.ps1
backend/train_us_kr_from_csv_v2.ps1
backend/train_us_kr_from_csv.ps1
backend/web_fundamentals_fallback.py
index.html
package.json
prediction/config.py
prediction/README.md
prediction/requirements.txt
prediction/scripts/check_universe_ohlcv.py
prediction/src/__init__.py
prediction/src/api.py
prediction/src/calibration.py
prediction/src/conformal.py
prediction/src/cross_sectional.py
prediction/src/cv.py
prediction/src/data_provider.py
prediction/src/dataset.py
prediction/src/features_macro.py
prediction/src/features_stock.py
prediction/src/features.py
prediction/src/models.py
prediction/src/paths.py
prediction/src/predict.py
prediction/src/schemas.py
prediction/src/train.py
prediction/tests/test_cv.py
prediction/tests/test_kr_macro_map.py
README.md
repo_xgbppo.bat
repo.bat
repomix-xgbppo-data-loading.md
scripts/export_market_universe.py
scripts/sector_hybrid.py
src/App.tsx
src/components/ErrorBoundary.tsx
src/components/HelpTooltip.tsx
src/components/SectorModelStatusPanel.tsx
src/components/TechnicalTab.tsx
src/core/krMarket.ts
src/core/modelStore.ts
src/core/pretrainPipeline.ts
src/core/regimeEngine.ts
src/core/rl/deepQAgent.ts
src/core/rl/featureEncoder.ts
src/core/rl/replayBuffer.ts
src/core/sectorRegistry.ts
src/core/technicalEngine.ts
src/data/api.ts
src/data/yahooFinance.ts
src/index.css
src/main.tsx
src/scripts/quickBacktest.ts
src/services/api.ts
src/services/krMarket.ts
src/services/pretrainPipeline.ts
src/services/technicalEngine.ts
src/services/yahooFinance.ts
src/types.ts
src/utils/cn.ts
src/utils/ppoStateVectorLayout.ts
src/vite-env.d.ts
src/workers/sectorTrainingWorker.ts
start.bat
tsconfig.json
vite.config.ts
```

# Files

## File: .agents/workflows/chart-analysis-kronos.md
````markdown
---
description: # 🤖 Kronos (Financial Time Series Foundation Model) AI Coding Guidelines  이 문서는 금융 K-line(캔들스틱) 데이터 분석을 위한 파운데이션 모델인 **Kronos (shiyu-coder/Kronos, arXiv:2508.02739)** 의 사용 가이드라인입니다. 당신(AI)은 이 가이드라인을 바탕으로 사용자의 금융 시계열 분석, 가격 예측, 변동성 예측 코드를 작성해야 합니다.
---

## 1. 🧠 모델 이해 (Theoretical Background from Paper)
- **목적**: 금융 시장의 K-line 데이터를 자연어처럼 처리하는 디코더 전용(Decoder-only) 시계열 파운데이션 모델(TSFM).
- **핵심 기술 (BSQ Tokenizer)**: 연속적인 다변량 K-line 데이터(OHLCVA)를 **BSQ(Binary Spherical Quantization)** 를 통해 계층적 이산 토큰(Coarse & Fine subtokens)으로 변환합니다. 이를 통해 금융 데이터 특유의 노이즈(Heavy-tail)를 억제합니다.
- **사전 학습 데이터**: 45개 글로벌 거래소, 7개 시간 단위(Timeframes)에서 수집된 120억 개 이상의 K-line 레코드로 자기회귀(Autoregressive) 학습을 완료했습니다.
- **주요 성능**: 제로샷(Zero-shot) 환경에서 가격 예측(RankIC 93% 향상), 변동성 예측(MAE 9% 감소), 합성 데이터 생성에서 SOTA(State-of-the-Art)를 달성했습니다.

## 2. ⚠️ 핵심 제약 사항 및 개발 규칙 (Strict Rules)
1. **Max Context Length**: `Kronos-small` 및 `Kronos-base` 모델의 최대 시퀀스 길이는 **512**입니다. 과거 데이터(Lookback window) 입력 시 512를 초과하지 않도록 데이터를 슬라이싱해야 합니다.
2. **Input DataFrame Format**: 입력 Pandas DataFrame은 반드시 소문자로 된 `['open', 'high', 'low', 'close']` 컬럼을 포함해야 합니다. (`volume`, `amount`는 선택 사항)
3. **Device Management**: GPU가 가용한 환경에서는 반드시 `device="cuda"`를 설정하여 추론 속도를 최적화하세요.
4. **Sampling Parameters**: Kronos는 생성형 모델이므로 `T`(Temperature), `top_p`, `sample_count`(몬테카를로 샘플링 횟수)를 조절하여 확률적 예측(Probabilistic Forecasting)을 수행합니다.

## 3. 💻 핵심 코드 스니펫 (Implementation Guide)

### 3.1. 모델 및 토크나이저 로드
Hugging Face Hub에서 사전 학습된 가중치를 불러옵니다.
```python
from model import Kronos, KronosTokenizer
from predictor import KronosPredictor

# Tokenizer 및 Model 로드 (크기: mini, small, base 중 선택)
tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
model = Kronos.from_pretrained("NeoQuasar/Kronos-small")

device = "cuda" # or "cpu"
predictor = KronosPredictor(model, tokenizer, device=device)
```

### 3.2. 단일 시계열 예측 (Single Prediction)
```python
import pandas as pd

# 1. 데이터 준비 (길이 512 이하 권장)
# df: ['open', 'high', 'low', 'close', 'volume'] 컬럼 포함
x_timestamp = df['timestamp'] # 과거 데이터의 타임스탬프 (Pandas Series)
y_timestamp = pd.Series(["2026-04-14 00:00:00", "2026-04-14 01:00:00"]) # 예측할 미래 타임스탬프

# 2. 예측 수행
forecast_df = predictor.predict(
    df=df,
    x_timestamp=x_timestamp,
    y_timestamp=y_timestamp,
    T=1.0,           # Temperature (다양성)
    top_p=0.9,       # Top-p 샘플링
    sample_count=30  # 확률적 예측을 위한 샘플링 횟수 (평균/분산 도출용)
)
print(forecast_df)
```

### 3.3. 다중 자산/배치 예측 (Batch Prediction)
여러 주식 종목이나 코인을 동시에 예측할 때는 `predict_batch`를 사용하여 병렬 처리 효율을 극대화합니다.
```python
# df_list, x_ts_list, y_ts_list는 각각 여러 자산의 데이터를 담은 리스트
forecast_dfs = predictor.predict_batch(
    df_list=[df1, df2, df3],
    x_timestamp_list=[x_ts1, x_ts2, x_ts3],
    y_timestamp_list=[y_ts1, y_ts2, y_ts3],
    T=1.0,
    top_p=0.9,
    sample_count=30
)
```

### 3.4. 파인튜닝 (Fine-Tuning Workflow)
특정 시장 데이터에 맞게 모델을 미세 조정할 경우, 다음 4단계 파이프라인을 따르도록 코드를 구성하세요:
1. **Configuration**: 경로 및 하이퍼파라미터 설정
2. **Data Preparation**: `Qlib`을 활용한 데이터 전처리 및 분할 (Train/Valid/Test)
3. **Model Finetuning**: Tokenizer 파인튜닝 -> Predictor(Transformer) 파인튜닝 순서로 진행
4. **Backtesting**: 파인튜닝된 모델의 예측값을 바탕으로 Qlib 백테스트 수행

## 4. 🎯 AI Action Items
- 사용자가 "비트코인 가격 예측 코드 짜줘" 또는 "Kronos로 내 주식 데이터 분석해줘"라고 요청하면, 위 가이드라인을 바탕으로 `KronosPredictor`를 활용한 완성된 Python 스크립트를 작성하세요.
- 데이터 전처리 시 컬럼명 소문자 변환(`open`, `high` 등)과 컨텍스트 길이 제한(512)을 자동으로 처리하는 방어적 코드를 포함하세요.
- 예측 결과(`forecast_df`)를 `matplotlib`이나 `plotly`를 사용하여 시각화(과거 데이터와 예측된 미래 경로의 평균 및 신뢰구간 표시)하는 코드를 기본적으로 함께 제공하세요.
```
---
````

## File: .env.example
````
# Technical-only build (Kronos + XGB/PPO)
# Copy this file to `.env` when you need local runtime overrides.

# Optional backend override for CLI backtest scripts.
# BACKEND_BASE_URL=http://127.0.0.1:8765

# Optional KRX data portal login (data.krx.co.kr). pykrx reads these from the environment.
# Do not commit real credentials. Prefer repo-root `.env` or `backend/.env` (loaded at startup).
# KRX_ID=your_krx_login_id
# KRX_PW=your_krx_password
````

## File: .gitignore
````
node_modules
dist
.env
backend/.env
backend/corp_map_cache.json
backend/corpCode.xml.zip.cache
__pycache__
*.pyc
.venv
venv
*.csv
*.db
*.zip
*.cache
````

## File: backend/analyst_lexicon_db.py
````python
DB_PATH = Path(__file__).resolve().parent / "stocklens_internal.db"
⋮----
SEED_LEXICON: list[dict[str, Any]] = [
⋮----
# Analyst / KO / positive
⋮----
# Analyst / KO / negative
⋮----
# Analyst / EN / positive
⋮----
# Analyst / EN / negative
⋮----
# News / KO
⋮----
# News / EN
⋮----
def get_conn() -> sqlite3.Connection
⋮----
conn = sqlite3.connect(DB_PATH)
⋮----
def init_internal_db() -> None
⋮----
existing = conn.execute("SELECT COUNT(*) AS cnt FROM lexicon_entries").fetchone()
⋮----
def fetch_lexicon_entries(domain: str | None = None) -> list[dict[str, Any]]
⋮----
query = "SELECT domain, language, category, phrase, weight, notes FROM lexicon_entries"
params: list[Any] = []
⋮----
rows = conn.execute(query, params).fetchall()
````

## File: backend/dotenv_bootstrap.py
````python
"""Load backend/.env and repo-root/.env before code that reads os.environ (e.g. pykrx KRX_ID)."""
⋮----
def load_repo_dotenv() -> None
⋮----
backend_dir = Path(__file__).resolve().parent
repo_dir = backend_dir.parent
⋮----
root_env = repo_dir / ".env"
````

## File: backend/kr_fundamentals.py
````python
"""
한국 종목 재무·밸류 메트릭: DART(다층 폴백) + Yahoo quoteSummary + pykrx + Jina Reader(Google/Naver) 폴백.
"""
⋮----
_CACHETOOLS = True
⋮----
_TTLCache = None  # type: ignore[assignment,misc]
_CACHETOOLS = False
⋮----
_YAHOO_PLACEHOLDER_RATIO_KEYS = frozenset(
⋮----
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
DART_BASE = "https://opendart.fss.or.kr/api"
⋮----
_PYKRX = True
⋮----
krx_stock = None
_PYKRX = False
⋮----
PYKRX_AVAILABLE = _PYKRX
⋮----
# ── 인메모리 TTL 캐시 (종목코드 → KrFundamentalsResult, 유효기간 12시간) ──
# cachetools가 없으면 간단한 타임스탬프 딕셔너리로 대체
_KR_METRICS_TTL = 43_200  # 12 hours in seconds
⋮----
_kr_metrics_cache: "_TTLCache[tuple[str, str], Any] | dict[tuple[str, str], Any]" = (
⋮----
_kr_metrics_cache = {}  # type: ignore[assignment]
_kr_metrics_cache_ts: dict[tuple[str, str], float] = {}
⋮----
def _cache_get(key: tuple[str, str]) -> Any
⋮----
ts = _kr_metrics_cache_ts.get(key, 0.0)
⋮----
def _cache_set(key: tuple[str, str], value: Any) -> None
⋮----
def _dart_key() -> str
⋮----
def dart_api_get(path: str, params: dict[str, Any]) -> dict[str, Any]
⋮----
key = _dart_key()
⋮----
q = {"crtfc_key": key, **params}
r = requests.get(f"{DART_BASE}/{path}", params=q, timeout=45)
⋮----
def parse_dart_amount(s: str | None) -> float | None
⋮----
t = str(s).strip().replace(",", "").replace(" ", "")
⋮----
def _norm_nm(s: str) -> str
⋮----
@dataclass
class StmtParsed
⋮----
revenue: float | None = None
net_income: float | None = None
operating_income: float | None = None
gross_profit: float | None = None
total_assets: float | None = None
total_equity: float | None = None
total_liabilities: float | None = None
current_assets: float | None = None
current_liabilities: float | None = None
cash: float | None = None
depreciation: float | None = None
interest_bearing_debt: float | None = None
⋮----
# account_id 부분일치 (IFRS / DART 확장)
_ID_ORDER: list[tuple[str, list[str]]] = [
⋮----
_NM_ORDER: list[tuple[str, list[str]]] = [
⋮----
def _pick_by_id(rows: list[dict[str, Any]], field: str, hints: list[str]) -> float | None
⋮----
aid_norm = [(r, _norm_nm(r.get("account_id") or "")) for r in rows]
⋮----
h = hint.lower()
⋮----
v = parse_dart_amount(r.get("thstrm_amount"))
⋮----
def _pick_by_nm(rows: list[dict[str, Any]], field: str, hints: list[str]) -> float | None
⋮----
an = _norm_nm(r.get("account_nm") or "")
⋮----
def parse_statement_rows(rows: list[dict[str, Any]]) -> StmtParsed
⋮----
"""단일 연도 재무제표 행에서 주요 계정 추출 (ID 우선, 계정명 보조)."""
out = StmtParsed()
# BS / IS 혼재 시 같은 이름 중복 가능 — sj_div 우선 정렬
def sort_key(r: dict[str, Any]) -> tuple[int, str]
⋮----
sj = r.get("sj_div") or ""
pr = 0 if sj in ("IS", "CIS") else 1 if sj == "BS" else 2
⋮----
rows_sorted = sorted(rows, key=sort_key)
⋮----
debt_parts: list[float] = []
nm_by_field = dict(_NM_ORDER)
⋮----
v = _pick_by_id(rows_sorted, field, hints)
⋮----
v = _pick_by_nm(rows_sorted, field, nm_by_field.get(field, []))
⋮----
# 이자부담 차입금류 합산 (여러 행)
⋮----
aid = _norm_nm(r.get("account_id") or "")
⋮----
def fetch_annual_statement(corp_code: str, year: int) -> tuple[list[dict[str, Any]] | None, str | None]
⋮----
js = dart_api_get(
⋮----
lst = js.get("list") or []
⋮----
"""단일 연도 재무제표를 비동기로 조회 (CFS → OFS 폴백)."""
timeout = aiohttp.ClientTimeout(total=45)
⋮----
params = {
⋮----
js: dict[str, Any] = await resp.json(content_type=None)
⋮----
async def _dart_multi_year_series_async(corp_code: str, back: int = 6) -> dict[int, StmtParsed]
⋮----
"""다년도 재무제표를 asyncio.gather로 병렬 조회."""
⋮----
cy = datetime.now().year
years = list(range(cy - 1, cy - 1 - back, -1))
connector = aiohttp.TCPConnector(limit=10)
⋮----
tasks = [_fetch_annual_stmt_async(session, corp_code, y, key) for y in years]
results = await asyncio.gather(*tasks, return_exceptions=True)
out: dict[int, StmtParsed] = {}
⋮----
rows, _fs = res  # type: ignore[misc]
⋮----
def dart_multi_year_series(corp_code: str, back: int = 6) -> dict[int, StmtParsed]
⋮----
"""동기 래퍼: 이벤트 루프 유무와 무관하게 비동기 병렬 조회를 실행."""
coro = _dart_multi_year_series_async(corp_code, back)
⋮----
# 이미 실행 중인 루프 내부 → 스레드풀에서 별도 asyncio.run() 실행
⋮----
def _cagr_pct(start_v: float, end_v: float, years: float) -> float | None
⋮----
def ratios_from_stmt(p: StmtParsed) -> dict[str, float | None]
⋮----
m: dict[str, float | None] = {
⋮----
@dataclass
class YahooQuoteSummaryResult
⋮----
metrics: dict[str, float | None]
market_cap: float | None = None       # 원 단위 (KRW) — 그대로
shares_outstanding: float | None = None
⋮----
def yahoo_quote_summary_metrics(symbol: str) -> YahooQuoteSummaryResult
⋮----
"""Yahoo quoteSummary — 밸류·수익성·시총·발행주식 통합 추출."""
out: dict[str, float | None] = {
result = YahooQuoteSummaryResult(metrics=out)
url = f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{symbol}"
⋮----
r = requests.get(
⋮----
js = r.json()
res = js.get("quoteSummary", {}).get("result") or []
⋮----
q = res[0]
sd = q.get("summaryDetail") or {}
dks = q.get("defaultKeyStatistics") or {}
fd = q.get("financialData") or {}
price = q.get("price") or {}
⋮----
def raw(meta: dict, key: str) -> float | None
⋮----
x = meta.get(key)
⋮----
v = float(x)
⋮----
pe = raw(sd, "trailingPE") or raw(dks, "trailingPE")
pb = raw(sd, "priceToBook") or raw(dks, "priceToBook")
ps = raw(dks, "priceToSalesTrailing12Months")
div = raw(sd, "dividendYield")
⋮----
div = div * 100.0
beta = raw(dks, "beta")
⋮----
# 수익성 지표 (financialData)
roe = raw(fd, "returnOnEquity")
⋮----
roa = raw(fd, "returnOnAssets")
⋮----
npm = raw(fd, "profitMargins")
⋮----
opm = raw(fd, "operatingMargins")
⋮----
gpm = raw(fd, "grossMargins") or raw(fd, "grossProfitMargins")
⋮----
# 시총·발행주식
mc = raw(price, "marketCap") or raw(sd, "marketCap")
⋮----
so = raw(dks, "sharesOutstanding") or raw(price, "sharesOutstanding")
⋮----
def _recent_business_days(n: int = 5) -> list[str]
⋮----
"""주말을 미리 필터링하여 최근 n개 영업일 후보 날짜 목록을 반환.

    토요일(5)·일요일(6)은 즉시 건너뛰고 최대 n개의 평일(Mon-Fri)만 수집한다.
    공휴일 여부는 API 응답으로 검증하므로 여기서는 수학적 전처리만 수행한다.
    """
candidates: list[str] = []
d = datetime.now().date()
⋮----
if d.weekday() < 5:  # 0=Mon … 4=Fri
⋮----
def pykrx_fundamentals(code: str) -> dict[str, float | None]
⋮----
def fin(x: Any) -> float | None
⋮----
# 주말을 미리 제거한 영업일 후보(최대 5개)만 순서대로 조회 → API 최소 호출
⋮----
# pykrx 내부에서 스키마/컬럼 이슈를 stdout으로 찍는 경우가 있어(환경/버전별),
# 예측 API 로그를 오염시키지 않도록 출력은 억제한다.
⋮----
df = krx_stock.get_market_fundamental_by_date(ref, ref, code)
⋮----
row = df.iloc[-1]
⋮----
def _merge_float(dst: dict[str, Any], key: str, val: float | None) -> None
⋮----
ebitda = None
⋮----
ebitda = p.operating_income + p.depreciation
⋮----
ebitda = p.operating_income
⋮----
cash = p.cash or 0.0
debt = float(p.interest_bearing_debt) if p.interest_bearing_debt is not None else 0.0
ev = float(market_cap_krw) + float(debt) - float(cash)
⋮----
@dataclass
class KrFundamentalsResult
⋮----
metric: dict[str, Any]
market_cap_millions: float | None = None   # 백만 KRW
⋮----
"""
    Finnhub metric 키에 맞춘 한국용 metric dict + 시총·주식수.

    결과는 TTL 12시간짜리 인메모리 캐시에 보관된다.
    캐시 히트 시 외부 API 호출 없이 즉시 반환한다.
    """
_cache_key = (code, corp_code)
_cached = _cache_get(_cache_key)
⋮----
return _cached  # type: ignore[return-value]
⋮----
metric: dict[str, Any] = {
⋮----
result = KrFundamentalsResult(metric=metric)
⋮----
# 0) 네이버 모바일 JSON(폴링·integration) — HTML 차단과 무관하게 시총·PER 등
nm = naver_mobile
⋮----
nm = fetch_naver_mobile_enrichment(code)
⋮----
nm = None
⋮----
market_cap_krw = nm.market_cap_krw
⋮----
# 1) Yahoo quoteSummary — 밸류·수익성·시총·주식수 한번에
yqs = yahoo_quote_summary_metrics(ysym)
⋮----
# 시총·주식수: 네이버 모바일이 이미 채웠으면 Yahoo로 덮어쓰지 않음
⋮----
market_cap_krw = yqs.market_cap
⋮----
# 2) pykrx — Yahoo 비어 있을 때 PER/PBR/배당
pk = pykrx_fundamentals(code)
⋮----
# 3) DART — 다년도 + 최신 연도 비율
latest_p: StmtParsed | None = None
⋮----
series = dart_multi_year_series(corp_code, back=7)
years_sorted = sorted(series.keys())
⋮----
latest_y = years_sorted[-1]
latest_p = series[latest_y]
rmap = ratios_from_stmt(latest_p)
⋮----
cur = metric.get(k)
⋮----
# 매출 CAGR (가능한 최장 구간, 최대 5년)
rev_pts = [(y, series[y].revenue) for y in years_sorted if series[y].revenue and series[y].revenue > 0]
⋮----
y_ideal = y_end - 5
before = [(y, v) for y, v in rev_pts if y <= y_ideal]
⋮----
span = float(y_end - y0)
⋮----
cg = _cagr_pct(v0, v_end, span)
⋮----
ni_pts = [
⋮----
before = [(y, v) for y, v in ni_pts if y <= y_ideal]
⋮----
cg = _cagr_pct(abs(v0), abs(v_end), span)
⋮----
# P/S = 시총 / 매출
⋮----
ps = float(market_cap_krw) / float(latest_p.revenue)
⋮----
# EV/EBITDA (DART + 시총)
ev_e = _compute_ev_ebitda_dart(latest_p, market_cap_krw)
⋮----
# 4) EV/EBITDA Yahoo만 있을 때
⋮----
# 5) US/KR 공통 Jina 웹 폴백 (시총·P/E·P/B·EV/EBITDA 등)
need_scrape = (
⋮----
def _sanitize_absurd_kr_metrics(metric: dict[str, Any]) -> None
⋮----
"""DART/야후 단위 불일치 등으로 비현실적인 비율이 나오면 표시용으로 제거."""
roe = metric.get("roeRfy")
⋮----
roa = metric.get("roaRfy")
⋮----
de = metric.get("totalDebt/totalEquityAnnual")
⋮----
dv = float(de)
````

## File: backend/kr_sector.py
````python
"""
네이버 모바일 integration `industryCode` → 거시 뉴스 감성에 쓰는 거친 섹터 키.
미매핑 코드는 종목명·기업개요 키워드로 보조 추론 후 `general`.
"""
⋮----
# 샘플링 기반 매핑(네이버 업종 코드). 미포함 코드는 휴리스틱 → general
NAVER_INDUSTRY_TO_SECTOR: dict[int, str] = {
⋮----
278: "semiconductor",  # 삼성전자, SK하이닉스 등 반도체
301: "financial_banking",  # 시중은행
330: "financial_insurance",  # 손·생보 등
300: "technology",  # IT/플랫폼
333: "telecom",  # 통신
283: "battery",  # 2차전지 등
261: "bio_pharma",  # 바이오·제약
270: "auto",  # 완성차
276: "electronics",  # 지주·전자 복합(예: LG 계열)
291: "shipbuilding",  # 조선·해양
299: "machinery",  # 기계·중공업
313: "energy",  # 정유·에너지
273: "auto",  # 자동차 부품 등
272: "chemical",  # 화학
307: "electronics",  # 가전·전자(예: LG전자)
282: "electronics",  # 전자부품
322: "consumer_staples",  # 식음료 등
⋮----
_NAME_HINTS: list[tuple[str, str]] = [
⋮----
def infer_kr_sector_key(industry_code: int | None, stock_name: str, description: str) -> str
⋮----
mapped = NAVER_INDUSTRY_TO_SECTOR.get(int(industry_code))
⋮----
blob = f"{stock_name or ''} {description or ''}"
⋮----
def sector_from_mobile(mobile: Any) -> tuple[str, int | None]
⋮----
"""NaverMobileEnrichment 또는 유사 객체에서 (sector_key, industry_code)."""
code = getattr(mobile, "industry_code", None)
⋮----
ic = int(code)
⋮----
ic = None
⋮----
name = str(getattr(mobile, "stock_name", None) or "")
desc = str(getattr(mobile, "description", None) or "")
````

## File: backend/launch_parallel_us_kr_training_v2.ps1
````powershell
param(
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$Seed = 42,
  [switch]$SkipLlm,
  [switch]$SkipPipeline,
  [switch]$SkipTrain,
  [switch]$ResumeInterruptedLlm,
  [switch]$KeepPartialResumeTicker,
  # Subset of: us1 us2 us3 us4 kr1 kr2. Example: us1/us2 LLM done → -LaunchShards us3,us4,kr1,kr2
  [ValidateSet("us1", "us2", "us3", "us4", "kr1", "kr2")]
  [string[]]$LaunchShards = @("us1", "us2", "us3", "us4", "kr1", "kr2")
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}

$scriptPath = Join-Path $PSScriptRoot "train_us_kr_from_csv_v2.ps1"

function Start-ShardWindow([string]$shard, [string]$dbPath, [string]$title) {
  $argList = New-Object 'System.Collections.Generic.List[string]'
  @(
    "& `"$scriptPath`"",
    "-Shard $shard",
    "-Start `"$Start`"",
    "-End `"$End`"",
    "-DbPath `"$dbPath`"",
    "-Timesteps $Timesteps",
    "-EvalRatio $EvalRatio",
    "-Seed $Seed",
    "-ContinueOnError"
  ) | ForEach-Object { $argList.Add($_) | Out-Null }

  if ($SkipLlm) { $argList.Add("-SkipLlm") | Out-Null }
  if ($SkipPipeline) { $argList.Add("-SkipPipeline") | Out-Null }
  if ($SkipTrain) { $argList.Add("-SkipTrain") | Out-Null }
  if ($ResumeInterruptedLlm) { $argList.Add("-ResumeInterruptedLlm") | Out-Null }
  if ($KeepPartialResumeTicker) { $argList.Add("-KeepPartialResumeTicker") | Out-Null }

  # Use single quotes so titles like KR-ALL-V2 aren't parsed as commands.
  $cmd = "`$Host.UI.RawUI.WindowTitle = '$title'; " + ($argList -join " ")
  Start-Process powershell -WorkingDirectory $PSScriptRoot -ArgumentList "-NoExit", "-NoProfile", "-Command", $cmd | Out-Null
}

$shardWindows = [ordered]@{
  us1 = @{ Db = "ml\data_lake_v2_us1.db"; Title = "US-1-V2" }
  us2 = @{ Db = "ml\data_lake_v2_us2.db"; Title = "US-2-V2" }
  us3 = @{ Db = "ml\data_lake_v2_us3.db"; Title = "US-3-V2" }
  us4 = @{ Db = "ml\data_lake_v2_us4.db"; Title = "US-4-V2" }
  kr1 = @{ Db = "ml\data_lake_v2_kr1.db"; Title = "KR-1-V2" }
  kr2 = @{ Db = "ml\data_lake_v2_kr2.db"; Title = "KR-2-V2" }
}

Write-Host "[launcher-v2] launching $($LaunchShards.Count) window(s): $($LaunchShards -join ', ')"

$first = $true
foreach ($key in $LaunchShards) {
  if (-not $shardWindows.Contains($key)) { throw "Unknown shard key: $key" }
  if (-not $first) { Start-Sleep -Milliseconds 250 }
  $first = $false
  $meta = $shardWindows[$key]
  Start-ShardWindow $key $meta.Db $meta.Title
}

Write-Host "[launcher-v2] windows launched."
````

## File: backend/launch_parallel_us_kr_training.ps1
````powershell
param(
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$Seed = 42,
  [switch]$SkipLlm,
  [switch]$SkipPipeline,
  [switch]$SkipTrain,
  [switch]$ResumeInterruptedLlm,
  [switch]$KeepPartialResumeTicker
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}

$scriptPath = Join-Path $PSScriptRoot "train_us_kr_from_csv.ps1"

function Start-ShardWindow([string]$shard, [string]$dbPath, [string]$title) {
  # Use ';' between statements. A bare space + '&' after assignment is a parse error in -Command.
  $argList = New-Object 'System.Collections.Generic.List[string]'
  @(
    "& `"$scriptPath`"",
    "-Shard $shard",
    "-Start `"$Start`"",
    "-End `"$End`"",
    "-DbPath `"$dbPath`"",
    "-Timesteps $Timesteps",
    "-EvalRatio $EvalRatio",
    "-Seed $Seed",
    "-ContinueOnError"
  ) | ForEach-Object { $argList.Add($_) | Out-Null }

  if ($SkipLlm) { $argList.Add("-SkipLlm") | Out-Null }
  if ($SkipPipeline) { $argList.Add("-SkipPipeline") | Out-Null }
  if ($SkipTrain) { $argList.Add("-SkipTrain") | Out-Null }
  if ($ResumeInterruptedLlm) { $argList.Add("-ResumeInterruptedLlm") | Out-Null }
  if ($KeepPartialResumeTicker) { $argList.Add("-KeepPartialResumeTicker") | Out-Null }

  $cmd = "`$Host.UI.RawUI.WindowTitle = `"$title`"; " + ($argList -join " ")

  Start-Process powershell -ArgumentList "-NoExit", "-NoProfile", "-Command", $cmd | Out-Null
}

Write-Host "[launcher] starting 3 parallel windows:"
Write-Host "  1) us-half1"
Write-Host "  2) us-half2"
Write-Host "  3) kr-all"

Start-ShardWindow "us-half1" "ml\data_lake_us_half1.db" "US-H1"
Start-Sleep -Milliseconds 250
Start-ShardWindow "us-half2" "ml\data_lake_us_half2.db" "US-H2"
Start-Sleep -Milliseconds 250
Start-ShardWindow "kr-all" "ml\data_lake_kr_all.db" "KR-ALL"

Write-Host "[launcher] windows launched."
````

## File: backend/main.py
````python
"""
한국 상장주: Yahoo 시세·캔들, 네이버 모바일 JSON(폴링·integration) 1차,
PC증권(Jina·Scrapling) 보강, Open DART, kr_fundamentals.
"""
⋮----
_backend_dir = os.path.dirname(__file__)
⋮----
_root_env = os.path.normpath(os.path.join(_backend_dir, "..", ".env"))
⋮----
drl_inference_router = None
⋮----
hybrid_sector_train_router = None
⋮----
us300_predict_router = None
⋮----
kr300_predict_router = None
⋮----
DART_API_KEY = os.environ.get("DART_API_KEY", "").strip()
DART_BASE = "https://opendart.fss.or.kr/api"
⋮----
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
⋮----
app = FastAPI(title="StockLens KR API")
⋮----
_corp_map: dict[str, str] | None = None
_corp_bg_started = False
_corp_lock = threading.Lock()
_yahoo_search_cache: dict[str, tuple[float, list[dict[str, str]]]] = {}
_yahoo_candle_cache: dict[str, tuple[float, dict[str, Any]]] = {}
⋮----
def normalize_kr_ticker(raw: str) -> str
⋮----
s = raw.strip().upper()
s = re.sub(r"\.(KS|KQ)$", "", s)
⋮----
def yahoo_resolve_suffix(code: str) -> str
⋮----
"""005930 -> 005930.KS 또는 .KQ (Yahoo Finance). 반환 심볼 검증."""
⋮----
sym = f"{code}{suf}"
js = yahoo_chart_json(sym, range_param="5d")
⋮----
res = js.get("chart", {}).get("result")
⋮----
returned_sym = (res[0].get("meta") or {}).get("symbol", "").upper()
⋮----
def yahoo_chart_json(symbol: str, range_param: str = "2y") -> dict[str, Any] | None
⋮----
url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
⋮----
r = requests.get(
⋮----
def yahoo_chart_json_custom(symbol: str, interval: str = "1d", range_param: str = "2y") -> dict[str, Any] | None
⋮----
def yahoo_candle_from_backend_cache(symbol: str, interval: str, range_param: str) -> dict[str, Any] | None
⋮----
key = f"{symbol}|{interval}|{range_param}"
now = time.time()
hit = _yahoo_candle_cache.get(key)
⋮----
candidate_ranges = [range_param]
⋮----
js = yahoo_chart_json_custom(symbol, interval=interval, range_param=r)
⋮----
candles = parse_yahoo_candles(js)
⋮----
def parse_yahoo_candles(js: dict[str, Any]) -> dict[str, Any] | None
⋮----
r0 = res[0]
ts = r0.get("timestamp") or []
quote = (r0.get("indicators") or {}).get("quote", [{}])[0]
⋮----
t_out: list[int] = []
⋮----
vol = quote.get("volume", [0] * len(ts))[i]
⋮----
def _chart_meta_previous_close(meta: dict[str, Any]) -> float | None
⋮----
v = meta.get(key)
⋮----
"""
    스크랩/Jina 오염으로 전일가가 일봉·차트 메타와 크게 어긋나면 야후 일봉(또는 메타)으로 되돌림.
    """
anchors: list[float] = []
⋮----
d = c - pc
⋮----
ref = anchors[0]
⋮----
pc = ref
⋮----
worst = max(abs(pc - a) / max(a, 1e-9) for a in anchors)
⋮----
dp = (d / pc * 100.0) if pc else 0.0
⋮----
def _corp_cache_path() -> Path
⋮----
def _corp_zip_cache_path() -> Path
⋮----
def _parse_corp_zip(raw_zip: bytes) -> dict[str, str]
⋮----
z = zipfile.ZipFile(io.BytesIO(raw_zip))
inner = z.namelist()[0]
xml_bytes = z.read(inner)
m: dict[str, str] = {}
⋮----
sc = (elem.findtext("stock_code") or "").strip()
cc = (elem.findtext("corp_code") or "").strip()
⋮----
def _download_corp_map_job() -> None
⋮----
"""DART corpCode.xml 다운로드(느림) — 백그라운드 전용."""
⋮----
jpath = _corp_cache_path()
zpath = _corp_zip_cache_path()
⋮----
m = _parse_corp_zip(r.content)
_corp_map = m
⋮----
_corp_map = {}
⋮----
def load_corp_map() -> dict[str, str]
⋮----
"""DART 고유번호 매핑. 로컬 캐시가 없으면 백그라운드 다운로드만 시작하고 즉시 {} 반환."""
⋮----
age_sec = datetime.now().timestamp() - jpath.stat().st_mtime
⋮----
_corp_map = json.loads(jpath.read_text(encoding="utf-8"))
⋮----
m = _parse_corp_zip(zpath.read_bytes())
⋮----
_corp_bg_started = True
⋮----
def dart_get(path: str, params: dict[str, Any]) -> dict[str, Any]
⋮----
q = {"crtfc_key": DART_API_KEY, **params}
r = requests.get(f"{DART_BASE}/{path}", params=q, timeout=45)
⋮----
def fetch_dart_disclosures(corp_code: str, ticker: str) -> list[dict[str, Any]]
⋮----
end = datetime.now().strftime("%Y%m%d")
beg = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
js = dart_get(
⋮----
out: list[dict[str, Any]] = []
⋮----
dt_s = (row.get("rcept_dt") or "").strip()
⋮----
dt_obj = datetime.strptime(dt_s, "%Y%m%d")
ts = int(dt_obj.timestamp())
⋮----
ts = int(datetime.now().timestamp())
title = (row.get("report_nm") or "공시").strip()
⋮----
def _parse_rss_datetime_to_unix(s: str | None) -> int
⋮----
dt = parsedate_to_datetime(s)
⋮----
def _strip_rss_html(raw: str | None, max_len: int = 320) -> str
⋮----
t = html_lib.unescape(str(raw))
t = re.sub(r"<[^>]+>", " ", t)
t = re.sub(r"\s+", " ", t).strip()
⋮----
_MARKET_NEWS_CACHE: tuple[float, list[dict[str, Any]]] | None = None
_MARKET_NEWS_LOCK = threading.Lock()
_MARKET_NEWS_TTL_SEC = float(os.environ.get("KR_MARKET_NEWS_CACHE_TTL", "300"))
⋮----
headers = {
⋮----
r = requests.get(url, params=params, headers=headers, timeout=timeout)
⋮----
root = ET.fromstring(xml_bytes)
⋮----
title = (item.findtext("title") or "").strip()
link = (item.findtext("link") or item.findtext("guid") or "").strip()
⋮----
pub = item.findtext("pubDate")
desc_raw = (item.findtext("description") or "").strip()
source = ""
src_node = item.find("source")
⋮----
source = (src_node.text or "").strip()
desc = _strip_rss_html(desc_raw) or summary_fallback
⋮----
def _fetch_kr_market_news_uncached(limit: int = 40) -> list[dict[str, Any]]
⋮----
"""
    한국 거시/정책/국제 이슈를 marketNews로 공급.
    Google 헤드라인 → 검색 보강 → 국내 언론 RSS 폴백으로 가용성을 높인다.
    """
⋮----
seen_h: set[str] = set()
now_ts = int(datetime.now().timestamp())
⋮----
# 1) Google News 한국 헤드라인 (단일 피드, 검색 대비 안정적)
head_xml = _http_get_rss_bytes(
⋮----
# 2) 키워드 검색 RSS (헤드라인만으로 부족할 때)
queries = [
⋮----
xml_b = _http_get_rss_bytes(
⋮----
# 3) 국내 언론 RSS (Google 지연/차단 시 폴백)
secondary_feeds: list[tuple[str, str]] = [
⋮----
xml_b = _http_get_rss_bytes(feed_url, timeout=14.0, retries=2)
⋮----
def fetch_kr_market_news(limit: int = 40) -> list[dict[str, Any]]
⋮----
"""TTL 캐시로 동시 요청·외부 API 과호출을 완화한다."""
⋮----
fresh = _fetch_kr_market_news_uncached(limit=max(limit, 40))
⋮----
_MARKET_NEWS_CACHE = (now, fresh)
⋮----
@app.get("/api/health")
def health()
⋮----
@app.get("/api/kr/search")
def kr_search(q: str = Query(..., min_length=1))
⋮----
"""한국 종목 검색: Yahoo Finance Search + (선택) 로컬 6자리 매칭."""
now = datetime.now().timestamp()
cache = _yahoo_search_cache.get(q)
⋮----
url = "https://query2.finance.yahoo.com/v1/finance/search"
⋮----
# Yahoo search may return 400 for some unicode queries; treat as "no results"
# instead of bubbling up a 500 to the frontend.
⋮----
js = r.json()
⋮----
quotes = js.get("quotes") or []
result: list[dict[str, str]] = []
⋮----
sym = (qu.get("symbol") or "").upper()
⋮----
code = sym.split(".")[0].zfill(6)
name = qu.get("shortname") or qu.get("longname") or code
⋮----
# 숫자만 입력 시 Yahoo 결과가 비면 6자리 코드 직접 시도
⋮----
code = q.strip().zfill(6)
⋮----
# 종목명은 chart meta에서
sym = f"{code}.KS"
js2 = yahoo_chart_json(sym, "1d")
meta = (js2 or {}).get("chart", {}).get("result", [{}])[0].get("meta", {})
name = meta.get("longName") or meta.get("shortName") or code
⋮----
@app.get("/api/kr/stock/{ticker}")
def kr_stock(ticker: str)
⋮----
code = normalize_kr_ticker(ticker)
ysym = yahoo_resolve_suffix(code)
⋮----
js = yahoo_chart_json(ysym, "2y")
⋮----
r0 = js["chart"]["result"][0]
meta = r0.get("meta") or {}
⋮----
# 심볼 검증: Yahoo가 다른 종목 데이터를 반환하면 차단
returned_sym = (meta.get("symbol") or "").upper()
⋮----
yahoo_daily_prev_close = (
chart_meta_pc = _chart_meta_previous_close(meta)
⋮----
# 가격: 1차는 일봉; 전일가 최종 검증은 네이버/스크랩 반영 후 reconcile
c = float(candles["c"][-1])
pc = float(candles["c"][-2]) if len(candles["c"]) > 1 else c
⋮----
dp = (d / pc * 100) if pc else 0.0
last_i = len(candles["t"]) - 1
o = float(candles["o"][last_i])
h = float(candles["h"][last_i])
l = float(candles["l"][last_i])
ts = int(candles["t"][last_i])
⋮----
# 시총: chart meta에서는 KR 주식 거의 항상 null → quoteSummary에서 가져옴
mcap_krw: float | None = None
mcap_millions_krw: float | None = None
shares: float | None = None
⋮----
exch = meta.get("exchangeName") or ("KOSPI" if ysym.endswith(".KS") else "KOSDAQ")
exu = str(exch).strip().upper()
⋮----
exch = "KOSPI" if ysym.endswith(".KS") else "KOSDAQ"
⋮----
hi = max(candles["h"][-252:]) if len(candles["h"]) >= 5 else max(candles["h"])
lo = min(candles["l"][-252:]) if len(candles["l"]) >= 5 else min(candles["l"])
⋮----
corp_map = load_corp_map()
corp_code = corp_map.get(code, "")
disclosures = fetch_dart_disclosures(corp_code, code) if corp_code else []
⋮----
mobile = fetch_naver_mobile_enrichment(code)
⋮----
mcap_krw = mobile.market_cap_krw
⋮----
naver = enrich_from_naver_finance(code)
nf = naver.fields
⋮----
mnv = float(nf["market_cap_millions_krw"])
⋮----
mcap_krw = mnv * 1_000_000.0
⋮----
fund_result = build_kr_fundamental_metrics(
metric = fund_result.metric
mcap_millions_krw = fund_result.market_cap_millions or 0
shares_out = fund_result.shares_outstanding
⋮----
mcap_millions_krw = float(mobile.market_cap_krw) / 1_000_000.0
⋮----
c = float(mobile.close)
⋮----
pc = float(mobile.previous_close)
⋮----
pc = float(nf["previous_close"])
⋮----
o = float(mobile.open_p)
⋮----
o = float(nf["open_p"])
⋮----
h = float(mobile.high_p)
⋮----
h = float(nf["high_p"])
⋮----
l = float(mobile.low_p)
⋮----
l = float(nf["low_p"])
⋮----
name = str(mobile.stock_name).strip()
⋮----
name = str(nf["name"]).strip()
⋮----
exch = "KOSDAQ"
⋮----
exch = "KOSPI"
el = nf.get("exchange_label")
⋮----
mcap_millions_krw = float(mobile.market_cap_millions)
⋮----
mcap_millions_krw = mnv
⋮----
shares_out = float(mobile.shares_outstanding)
⋮----
so = float(nf["shares_outstanding"])
⋮----
shares_out = so
⋮----
desc_s = (mobile.description or "").strip()
⋮----
desc_s = str(nf["company_overview"]).strip()
⋮----
kr_ic = mobile.industry_code
kr_sector = infer_kr_sector_key(kr_ic, str(name), desc_s)
⋮----
profile = {
⋮----
quote = {
⋮----
financials = {
⋮----
merged_news: list[dict[str, Any]] = []
⋮----
h = (n.get("headline") or "").strip()
⋮----
merged_news = merged_news[:60]
market_news = fetch_kr_market_news(limit=40)
⋮----
sym = symbol.strip().upper()
⋮----
candles = yahoo_candle_from_backend_cache(sym, interval, range_param)
````

## File: backend/ml/__init__.py
````python
"""Shared paths and defaults for backend ML pipeline."""
⋮----
ML_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = ML_DIR / "data_lake.db"
⋮----
def resolve_ml_data_db_path(db_path: str | Path | None) -> Path
⋮----
"""
    Resolve SQLite paths under backend/ml regardless of process cwd.
    - None / empty -> backend/ml/data_lake_v2.db
    - Absolute -> unchanged
    - Relative starting with ml/ -> strip that prefix and join under ML_DIR
    - Other relative names -> ML_DIR / name
    """
⋮----
s = str(db_path).strip()
⋮----
p = Path(s)
⋮----
posix = p.as_posix()
⋮----
__all__ = ["ML_DIR", "DEFAULT_DB_PATH", "resolve_ml_data_db_path"]
````

## File: backend/ml/backtest_xgbppo/__init__.py
````python
"""Utilities for random XGB-PPO backtesting."""
````

## File: backend/ml/backtest_xgbppo/random_backtest.py
````python
except Exception:  # pragma: no cover
xgb = None  # type: ignore[assignment]
⋮----
except ImportError:  # pragma: no cover
⋮----
DEFAULT_TICKER_FILE = Path(__file__).resolve().parent / "USKR_tickerlist.txt"
DEFAULT_RESULTS_DIR = Path(__file__).resolve().parent / "results"
⋮----
IMPORTANT_CSV_COLUMNS = [
⋮----
def _ml_load_state_daily_from_sqlite(*, ticker: str, db_path: Path, state_table: str, min_rows: int) -> pd.DataFrame
⋮----
def _ml_run_pipeline(*, ticker: str, start: str, end: str, db_path: Path, state_table: str) -> None
⋮----
def _ml_load_xgb_for_ticker(ticker: str)
⋮----
def _ml_load_model_for_ticker(ticker: str)
⋮----
def _ml_evaluate_ppo_rollout(model: Any, df: pd.DataFrame) -> dict[str, Any]
⋮----
def _ml_prepare_env_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]
⋮----
env = StockTradingEnv(df, is_eval=True)
⋮----
@dataclass
class SampleResult
⋮----
sample_index: int
ticker_requested: str
ticker_used: str | None
region: str | None
status: str
reason: str | None
date_start: str | None
date_end: str | None
n_rows_window: int | None
metrics: dict[str, Any] | None
⋮----
def parse_ticker_file(path: str | Path) -> list[str]
⋮----
p = Path(path)
text = p.read_text(encoding="utf-8")
tokens = text.split()
out: list[str] = []
seen: set[str] = set()
⋮----
t = token.strip().upper()
⋮----
def kr_db_candidates(ticker: str) -> list[str]
⋮----
t = ticker.strip().upper()
base = t.replace(".KS", "").replace(".KQ", "")
⋮----
base = base.zfill(6)
⋮----
def date_filter(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame
⋮----
out = df.copy()
⋮----
out = out.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
s = pd.to_datetime(start, errors="coerce")
e = pd.to_datetime(end, errors="coerce")
⋮----
out = out[(out["date"] >= s) & (out["date"] <= e)].reset_index(drop=True)
⋮----
def choose_window(df: pd.DataFrame, window_days: int, rng: np.random.Generator) -> pd.DataFrame
⋮----
n = len(df)
⋮----
max_start = n - window_days
start_idx = int(rng.integers(0, max_start + 1))
⋮----
def _xgb_features_for_prediction(df: pd.DataFrame, feature_order: list[str]) -> pd.DataFrame
⋮----
aligned = df.copy()
⋮----
x_df = aligned.reindex(columns=feature_order).apply(pd.to_numeric, errors="coerce").fillna(0.0).astype(float)
⋮----
def score_xgb_probabilities(df: pd.DataFrame, ticker: str, threshold: float = 0.02) -> pd.DataFrame
⋮----
x_df = _xgb_features_for_prediction(df, feature_order)
dmat = xgb.DMatrix(x_df.to_numpy(), feature_names=feature_order)
mu = np.asarray(reg.predict(dmat), dtype=float)
probs: np.ndarray
⋮----
p10 = np.asarray(q10.predict(dmat), dtype=float)
p90 = np.asarray(q90.predict(dmat), dtype=float)
sigma = (p90 - p10) / P10_P90_WIDTH_Z
probs = np.zeros_like(mu, dtype=float)
ok = np.isfinite(sigma) & (sigma > 1e-9)
z = np.zeros_like(mu, dtype=float)
⋮----
probs = 1.0 / (1.0 + np.exp(-(mu - float(threshold)) * 18.0))
probs = np.clip(probs, 0.0, 1.0)
⋮----
# Backward-compat aliases used by existing reporting/test code paths.
⋮----
def max_drawdown_from_equity(equity: np.ndarray) -> float
⋮----
e = np.asarray(equity, dtype=np.float64)
⋮----
peak = np.maximum.accumulate(e)
dd = (e - peak) / np.maximum(peak, 1e-12)
⋮----
def sharpe_ratio(daily_returns: np.ndarray, trading_days_per_year: int = 252) -> float
⋮----
r = np.asarray(daily_returns, dtype=np.float64)
r = r[np.isfinite(r)]
⋮----
std = float(r.std())
⋮----
def pearson_corr(x: np.ndarray, y: np.ndarray) -> float
⋮----
a = np.asarray(x, dtype=np.float64).ravel()
b = np.asarray(y, dtype=np.float64).ravel()
m = np.isfinite(a) & np.isfinite(b)
⋮----
a = a[m] - a[m].mean()
b = b[m] - b[m].mean()
denom = np.sqrt((a * a).sum()) * np.sqrt((b * b).sum())
⋮----
def _confidence_predictive_metrics(confidences: np.ndarray, forward_10d_returns: np.ndarray) -> dict[str, Any]
⋮----
conf = np.asarray(confidences, dtype=np.float64)
fwd = np.asarray(forward_10d_returns, dtype=np.float64)
finite = np.isfinite(conf) & np.isfinite(fwd)
conf = conf[finite]
fwd = fwd[finite]
⋮----
metrics: dict[str, Any] = {
⋮----
high = conf >= 0.8
⋮----
high_fwd = fwd[high]
⋮----
decile_means: list[float] = []
⋮----
lo = i / 10.0
hi = (i + 1) / 10.0
⋮----
mask = (conf >= lo) & (conf <= hi)
⋮----
mask = (conf >= lo) & (conf < hi)
label = i + 1
⋮----
bucket = fwd[mask]
mean_ret = float(np.mean(bucket))
hit_rate = float(np.mean(bucket > 0.0) * 100.0)
⋮----
mean_ret = float("nan")
hit_rate = float("nan")
⋮----
valid_means = np.asarray([v for v in decile_means if np.isfinite(v)], dtype=np.float64)
⋮----
diffs = np.diff(valid_means)
⋮----
def evaluate_realistic_daily_execution(model: Any, df: pd.DataFrame) -> dict[str, Any]
⋮----
"""
    Simulate a daily long-only target-weight strategy from PPO confidence.

    This is intentionally separate from StockTradingEnv.step(), whose reward is a
    10-day screening objective. Here, equity uses only next-day realized returns
    and charges costs on target-weight changes.
    """
⋮----
close = pd.to_numeric(work["close"], errors="coerce").ffill().to_numpy(dtype=np.float64)
equities: list[float] = [1.0]
net_returns: list[float] = []
confidences: list[float] = []
forward_10d_returns: list[float] = []
turnovers: list[float] = []
last_weight = 0.0
⋮----
trade_cost_rate = 0.0015
base_slippage = 0.0005
vix_slippage_mult = 0.0020
atr_slippage_mult = 0.0010
⋮----
row = work.iloc[t]
state = row[state_columns].to_numpy(dtype=np.float32)
state = np.nan_to_num(state, nan=0.0, posinf=1.0, neginf=-1.0)
state = np.clip(state, -1.0, 1.0)
⋮----
arr = np.asarray(action, dtype=np.float32).reshape(-1)
target_weight = float(np.clip(arr[0], 0.0, 1.0)) if arr.size else 0.0
⋮----
delta_weight = abs(target_weight - last_weight)
vix_scaled = float(row.get("macro_vix_scaled", 0.0))
vix01 = float(np.clip((vix_scaled + 1.0) / 2.0, 0.0, 1.0))
atr_scaled = float(row.get("tech_atr_ratio", 0.0))
atr01 = float(np.clip((atr_scaled + 1.0) / 2.0, 0.0, 1.0))
trade_cost = trade_cost_rate * delta_weight
slippage = delta_weight * (base_slippage + vix_slippage_mult * vix01 + atr_slippage_mult * atr01)
⋮----
daily_ret = (close[t + 1] - close[t]) / max(close[t], 1e-12)
net_ret = float(target_weight * daily_ret - trade_cost - slippage)
net_ret = float(np.clip(net_ret, -0.999999, None))
⋮----
fwd_ret = row.get("forward_ret_5d", row.get("forward_ret_10d"))
⋮----
last_weight = target_weight
⋮----
eq = np.asarray(equities, dtype=np.float64)
net_arr = np.asarray(net_returns, dtype=np.float64)
conf_arr = np.asarray(confidences, dtype=np.float64)
turnover_arr = np.asarray(turnovers, dtype=np.float64)
mdd = max_drawdown_from_equity(eq)
metrics = {
⋮----
"""
    Evaluate the user's explicit buy/sell rule:
    buy when PPO confidence >= 0.95 and XGB P(10d return >= +2%) >= 50%.
    sell when PPO confidence <= 0.10 and XGB expected 10d return < 1%.
    """
⋮----
source = df.copy().reset_index(drop=True).iloc[: len(work)].reset_index(drop=True)
⋮----
prob_source = source["xgb_prob_5d"] if "xgb_prob_5d" in source.columns else source["xgb_prob_10d"]
mu_source = source["xgb_mu_5d"] if "xgb_mu_5d" in source.columns else source["xgb_return_10d"]
xgb_prob = pd.to_numeric(prob_source, errors="coerce").to_numpy(dtype=np.float64)
xgb_ret = pd.to_numeric(mu_source, errors="coerce").to_numpy(dtype=np.float64)
⋮----
positions: list[float] = []
⋮----
buy_forward_returns: list[float] = []
sell_forward_returns: list[float] = []
⋮----
buy_count = 0
sell_count = 0
⋮----
confidence = float(np.clip(arr[0], 0.0, 1.0)) if arr.size else 0.0
fwd10 = float(pd.to_numeric(row.get("forward_ret_5d", row.get("forward_ret_10d")), errors="coerce"))
⋮----
buy_signal = bool(confidence >= buy_confidence_min and xgb_prob[t] >= buy_xgb_prob_min)
sell_signal = bool(confidence <= sell_confidence_max and xgb_ret[t] < sell_xgb_return_max)
target_weight = last_weight
⋮----
target_weight = 1.0
⋮----
target_weight = 0.0
⋮----
pos_arr = np.asarray(positions, dtype=np.float64)
⋮----
buy_arr = np.asarray(buy_forward_returns, dtype=np.float64)
sell_arr = np.asarray(sell_forward_returns, dtype=np.float64)
⋮----
fwd_arr = np.asarray(forward_10d_returns, dtype=np.float64)
⋮----
candidates = kr_db_candidates(ticker_requested)
last_error: Exception | None = None
⋮----
df = _ml_load_state_daily_from_sqlite(ticker=cand, db_path=db_path, state_table=state_table, min_rows=min_rows)
⋮----
last_error = exc
⋮----
def _build_aggregate(results: list[SampleResult]) -> dict[str, Any]
⋮----
success = [r for r in results if r.status == "ok" and r.metrics]
skipped = [r for r in results if r.status == "skipped"]
failed = [r for r in results if r.status == "failed"]
out: dict[str, Any] = {
⋮----
frame = pd.DataFrame([r.metrics for r in success if r.metrics])
⋮----
region_counts: dict[str, int] = {}
⋮----
region = (r.region or "unknown").lower()
⋮----
def _print_sample_result(r: SampleResult) -> None
⋮----
idx = r.sample_index
⋮----
icp = float(r.metrics.get("predictive_ic_ppo_confidence_vs_fwd10d", float("nan")))
buy_hit = float(r.metrics.get("rule_buy_hit_rate_fwd10d_ge_2pct", float("nan")))
sell_hit = float(r.metrics.get("rule_sell_hit_rate_fwd10d_lt_1pct", float("nan")))
rule_tr = float(r.metrics.get("rule_strategy_total_return", float("nan")))
rule_mdd = float(r.metrics.get("rule_strategy_max_drawdown_pct", float("nan")))
buy_n = int(r.metrics.get("rule_buy_signal_n", 0) or 0)
sell_n = int(r.metrics.get("rule_sell_signal_n", 0) or 0)
⋮----
def _resolve_output_path(raw: str | None, *, ext: str) -> Path | None
⋮----
now = pd.Timestamp.utcnow().strftime("%Y%m%d_%H%M%S")
⋮----
def _save_outputs(results: list[SampleResult], aggregate: dict[str, Any], json_path: Path | None, csv_path: Path | None) -> None
⋮----
payload = {
⋮----
rows: list[dict[str, Any]] = []
⋮----
base = asdict(r)
metrics = base.pop("metrics") or {}
⋮----
df = pd.DataFrame(rows)
ordered_cols = [c for c in IMPORTANT_CSV_COLUMNS if c in df.columns]
remaining_cols = [c for c in df.columns if c not in ordered_cols]
df = df[ordered_cols + remaining_cols]
⋮----
def run_random_backtest(args: argparse.Namespace) -> tuple[list[SampleResult], dict[str, Any]]
⋮----
rng = np.random.default_rng(args.seed)
tickers = parse_ticker_file(args.ticker_file)
db_path = resolve_ml_data_db_path(args.db_path)
min_rows = max(int(args.min_rows), int(args.window_days) + 10)
⋮----
results: list[SampleResult] = []
⋮----
requested = str(rng.choice(tickers))
⋮----
df = date_filter(raw_df, args.start, args.end)
⋮----
window_df = choose_window(df, int(args.window_days), rng)
scored_df = score_xgb_probabilities(window_df, used_symbol, threshold=float(args.prob_threshold))
model = _ml_load_model_for_ticker(used_symbol)
metrics = _ml_evaluate_ppo_rollout(model, scored_df)
⋮----
r = SampleResult(
⋮----
status = "skipped" if any(
⋮----
aggregate = _build_aggregate(results)
⋮----
def build_parser() -> argparse.ArgumentParser
⋮----
parser = argparse.ArgumentParser(description="Randomized reliability backtest for unified XGB + PPO.")
⋮----
def main() -> None
⋮----
args = build_parser().parse_args()
⋮----
json_path = _resolve_output_path(args.output_json, ext="json")
csv_path = _resolve_output_path(args.output_csv, ext="csv")
````

## File: backend/ml/backtest_xgbppo/run_random_backtest.bat
````batch
@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..\..\..") do set "REPO_ROOT=%%~fI"

pushd "%REPO_ROOT%" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Failed to move to repo root: "%REPO_ROOT%"
    exit /b 1
)

set "PYTHON_CMD="
where py >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_CMD=py -3"
) else (
    where python >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=python"
)

if "%PYTHON_CMD%"=="" (
    echo [ERROR] Python executable not found. Install Python or add it to PATH.
    popd
    exit /b 1
)

echo.
echo ============================================
echo   XGB-PPO Random Backtesting CLI Launcher
echo ============================================
echo.

if not defined SAMPLES call :ReadPositiveInt "SAMPLES" "How many random combinations? [default: 50]" "50"
if not defined WINDOW_DAYS call :ReadPositiveInt "WINDOW_DAYS" "Window length (trading days) [default: 252]" "252"
if not defined SEED call :ReadInt "SEED" "Random seed [default: 42]" "42"

set "STATE_TABLE=state_daily_v2"

if not defined AUTO_PIPELINE set /p AUTO_PIPELINE=Enable auto pipeline fallback for missing tickers? (Y/N) [default: Y]: 
if "%AUTO_PIPELINE%"=="" set "AUTO_PIPELINE=Y"

if not defined SAVE_OUTPUT set /p SAVE_OUTPUT=Save outputs to JSON/CSV? (Y/N) [default: Y]: 
if "%SAVE_OUTPUT%"=="" set "SAVE_OUTPUT=Y"

set "ARGS=--samples %SAMPLES% --window-days %WINDOW_DAYS% --seed %SEED% --state-table %STATE_TABLE%"
if /I "%AUTO_PIPELINE%"=="N" set "ARGS=%ARGS% --no-auto-pipeline"
if /I "%SAVE_OUTPUT%"=="Y" set "ARGS=%ARGS% --output-json --output-csv"

echo.
echo [RUN] %PYTHON_CMD% -m backend.ml.backtest_xgbppo.random_backtest %ARGS%
echo.
%PYTHON_CMD% -m backend.ml.backtest_xgbppo.random_backtest %ARGS%
set "EXIT_CODE=%ERRORLEVEL%"

echo.
if "%EXIT_CODE%"=="0" (
    echo [DONE] Backtest completed successfully.
) else (
    echo [FAIL] Backtest failed with exit code %EXIT_CODE%.
)

popd
echo.
echo Press any key to close this window...
pause >nul
exit /b %EXIT_CODE%

:ReadPositiveInt
set "VAR_NAME=%~1"
set "PROMPT=%~2"
set "DEFAULT_VAL=%~3"
:ReadPositiveIntLoop
set "INPUT="
set /p INPUT=%PROMPT% 
if "%INPUT%"=="" set "INPUT=%DEFAULT_VAL%"
for /f "delims=0123456789" %%A in ("%INPUT%") do (
    echo [WARN] Please enter digits only.
    goto :ReadPositiveIntLoop
)
if "%INPUT%"=="0" (
    echo [WARN] Value must be greater than 0.
    goto :ReadPositiveIntLoop
)
set "%VAR_NAME%=%INPUT%"
goto :eof

:ReadInt
set "VAR_NAME=%~1"
set "PROMPT=%~2"
set "DEFAULT_VAL=%~3"
:ReadIntLoop
set "INPUT="
set /p INPUT=%PROMPT% 
if "%INPUT%"=="" set "INPUT=%DEFAULT_VAL%"
if "%INPUT:~0,1%"=="-" (
    set "NUM_BODY=%INPUT:~1%"
) else (
    set "NUM_BODY=%INPUT%"
)
for /f "delims=0123456789" %%A in ("%NUM_BODY%") do (
    echo [WARN] Please enter an integer.
    goto :ReadIntLoop
)
if "%NUM_BODY%"=="" (
    echo [WARN] Please enter an integer.
    goto :ReadIntLoop
)
set "%VAR_NAME%=%INPUT%"
goto :eof
````

## File: backend/ml/backtest_xgbppo/USKR_tickerlist.txt
````
005930 000660 373220 207940 005380 005490 000270 035420 006400 051910 068270 035720 105560 055550 003550 012330 032830 000810 086790 011200 015760 033780 009150 010130 017670 010950 028260 000100 034730 018260 090430 003670 005940 004020 009540 011780 034220 011070 000720 000150 024110 036570 004170 008770 002380 006800 005935 001040 071050 086280 010120 001450 010140 326030 012450 000080 009830 005385 000990 021240 004990 011170 007070 000210 001740 003470 005830 000670 016360 001800 000060 004370 005250 000120 003410 006360 000240 009240 001520 003520 011210 000070 001230 001060 000215 005070 000880 002790 003000 000640 001430 000050 000040 000020 000140 000180 000220 000230 000300 000320 000370 000390 000400 000430 000440 000480 000490 000500 000520 000540 000590 000650 000680 000700 000760 000830 000850 000860 000890 000910 000950 000970 001020 001070 001080 001120 001130 001140 001200 001210 001250 001260 001270 001290 001340 001360 001380 001390 001420 001440 001470 001500 001510 001530 001550 001560 001570 001620 001630 001680 001720 001750 001770 001780 001790 001820 001880 001940 001950 001970 002020 002030 002070 002100 002140 002150 002170 002200 002210 002220 002240 002250 002270 002300 002310 002320 002350 002360 002390

247540 086520 091990 066970 293490 253450 035900 112040 058470 272210 028300 036930 041510 039030 067160 196170 035760 086900 214150 145020 064760 060150 237690 140860 038500 205470 084650 036630 104200 078600 034230 053030 048410 033640 005290 036830 039200 025900 064290 084110 065350 056190 036490 046890 054150 032500 023160 063170 035600 051370 042000 032190 052420 033230 043100 036710 053800 042700 049120 038540 032680 043610 052670 060250 035510 036200 045390 036120 041190 036670 032620 033200 042510 035080 052600 032300 033320 053060 043220 033290 036030 035810 036460 036170 038060 032860 033100 042370 035160 053210 043590 032540 043370 036090 042420 035460 036800 043910 033540 032790 035620 032980 036540 045520 033270 036180 035290 053580 032580 036640 043200 033110 032820 035480 036700 043360 033130 032640 035710 036500 043580 033160 032710 035780 036530 043600 033170 032750 035890 036580 043650 033190 032770 035900 036600 043700 033210 032800 035910 036620 043800 033240 032810 036000 036630 043900 033250 032850 036010 036690 044000 033300 032900 036070 036710 044100 033310 032910 036100 036720 044200 033340 032920 036110 036730 044300 033350 032940 036120 036740 044400 033360 032960 036130 036750 044500 033370 032970 036140 036760 044600 033380 032990 036150 036770 044700 033400 033000 036160 036780 044800 033410 033010 036170 036790 044900 033420 033020 036180 036800 045000 033430 033030 036190 036810 045100 033440 033040 036200 036820 045200 033450 033050 036210 036830 045300 033460 033060 036220 036840 045400 033470 033070 036230 036850 045500 033480 033080 036240 036860 045600 033490 033090 036250 036870 045700 033500 033100 036260 036880 045800 033510 033110 036270 036890 045900 033520 033120 036280 036900 046000 033530 033130 036290 036910 046100 033540 033140 036300 036920 046200 033550 033150 036310 036930 046300 033560 033160 036320 036940 046400 033570 033170 036330 036950 046500 033580 033180 036340 036960 046600 033590 033190 036350 036970 046700 033600 033200 036360 036980 046800 033610 033210 036370 036990 046900 033620 033220 036380 037000 047000 033630 033230 036390 037010 047100 033640 033240 036400 037020 047200 033650 033250 036410 037030 047300 033660 033260 036420 037040 047400 033670 033270 036430 037050 047500 033680 033280 036440 037060 047600 033690 033290 036450 037070 047700 033700 033300 036460 037080 047800 033710 033310 036470 037090 047900 033720 033320 036480 037100 048000 033730 033330 036490 037110 048100 033740 033340 036500 037120 048200 033750 033350 036510 037130 048300 033760 033360 036520 037140 048400 033770 033370 036530 037150 048500 033780 033380 036540 037160 048600 033790 033390 036550 037170 048700 033800 033400 036560 037180 048800

AAPL MSFT NVDA GOOGL GOOG AMZN META AVGO TSLA BRK.B LLY WMT JPM UNH XOM V MA PG JNJ HD COST ORCL ABBV CVX CRM NFLX AMD BAC PEP KO TMO LIN ADBE QCOM WFC DIS CSCO INTU AMAT MCD PFE IBM TXN AMGN GE VZ CAT MS CMCSA NOW PM ISRG GS HON BX UNP SYK LOW COP SPGI BKNG RTX TJX PLTR REGN LRCX NEE CB MU BLK SCHW ETN BSX PGR VRTX C PANW MMC ABT ANET ADP MDLZ FI LMT GILD CI DE SBUX ELV PLD MO BA AMT EQIX CDNS SNPS CMG MDT ITW WM KLAC PH SHW ZTS CTAS ICE APH TDG MAR EOG SLB MCO CSX ROP AON MCK NSC ADI GD BDX CARR HCA TROW MET ABNB ORLY NXPI WELL PEG DHR TT KMB D DUK SO SRE FDX TRV AFL HUM ADM AEP PSX MPC KMI PCAR O LHX HPQ NEM KHC GIS KR STZ KDP PAYX TEL AJG DLR EXC FCX OXY DXCM EBAY SYY MNST EA MCHP IQV HES VLO F LVS BKR RVTY PRU IDXX MSCI ALL AMP JCI DHI CTVA CMI ROK CHTR BK OTIS LEN KVUE GWW TTWO PPG AWK STT CDW CNC KEYS BBY DFS GPN FITB MTB EFX WBD GEV K STLD SYF HIG ULTA TER EXR STE IR DRI PHM EQR PODD TFX ZBH CF ESS VMC GDDY VRSK MLM TYL DG TRGP WST RF RJF HBAN FSLR LH COO HWM VRSN EXPD HOLX WRB L BRO FND LDOS FE ATO NVR INCY MKC CBOE CLX PKG DPZ CINF ETR KEY BG J TRMB CFG DOW JKHY PPL CNP NI DOC CE NTRS NRG ETSY PARA RL FOXA FOX MOS BWA AIZ BEN IVZ NWL GNRC TPR PNW LNC SEE AOS BAX MRO HST VTRS KMX CMA WHR HAS NCLH BBWI UHS DVA LUV HPE NWS NWSA NDAQ BLL ZION PVH WU GPS MHK DXC KSS Leg SLG BXP VNO SPG KIM GGP MAC REG FRT BRX NNN PEI DDR SKT SRC IVR MFA TWO MITT NYMT AGNC NLY DX EARN CHMI PMT RITM ALGN ALK ALLE AMCR AME AMSS APTV ARE AVB AVY AXP AYI AZO BIIB BIO BR BWA BXP CAG CAH CBRE CCI CE CF CFG CHD CHR CI CINF CL CLX CMA CME CMI CMS CNC CNP COF COO CPB CPRT CRL CSX CTRA CTSH CVS CZR DAL DD DGX DLTR DOV DTE DVN EA ECL ED EIX EMN EMR ENPH EPAM EQT ES EVRG EW EXPE FAST FFIV FIS FMC FTNT FTV GL GLW GPC GPN GRMN HAL HII HLT HRL HSIC HSY IBM IEX IFF ILMN INTC IP IPG IRM IT JBHT JNPR K KEY KEYS KIM LKQ LNT LUMN LW LYB LYV MAA MAS MGM MKTX MMM MOH MPWR NATI NKLA NLOK NLSN NOC NOV NTAP NUE ODFL OGN OKE OMC PAYC PBI PFG PNR POOL PTC PYPL QRVO RE RHI RMD ROL ROST RSG SBAC SJM SNA STX TAP TDY TER TFC TGT TSN TXT UA UAA UAL UBER UDR URI VFC WAB WAT WBA WEC WMB WRK WTW WY WYNN XEL XRAY XYL YUM ZBRA ZION ZTS
````

## File: backend/ml/data_pipeline.py
````python
except ImportError:  # pragma: no cover
⋮----
FRED_SERIES = {
DEFAULT_PROBABILITY_THRESHOLD_5D = 0.02
⋮----
# Yahoo Finance class-share symbols (source lists sometimes omit the hyphen).
_YF_TICKER_ALIASES: dict[str, str] = {
⋮----
def _resolve_yfinance_ticker(ticker: str) -> str
⋮----
k = str(ticker).strip().upper().replace("/", "-").replace(".", "-")
⋮----
def _norm_cdf(x: float) -> float
⋮----
z = float(x)
t = 1.0 / (1.0 + 0.2316419 * abs(z))
d = 0.3989423 * np.exp(-z * z / 2.0)
p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))))
cdf = 1.0 - p
⋮----
mu_arr = np.asarray(mu, dtype=float)
s = np.asarray(sigma, dtype=float)
⋮----
s = np.full_like(mu_arr, float(s), dtype=float)
⋮----
s = np.broadcast_to(s, mu_arr.shape)
out = np.zeros_like(mu_arr, dtype=float)
bad = ~np.isfinite(s) | (s <= 1e-9)
⋮----
ok = ~bad
⋮----
z = (float(threshold) - mu_arr[ok]) / s[ok]
⋮----
"""
    Purged time splits on trading-day axis.

    Validation is a contiguous date block; train rows within the purge/embargo
    bands around validation are excluded to avoid overlapping-label leakage.
    """
dt = pd.to_datetime(dates, errors="coerce").dt.normalize()
uniq = pd.DatetimeIndex(sorted(pd.unique(dt.dropna()))).normalize()
⋮----
blocks = np.array_split(uniq.to_numpy(), n_splits + 1)
val_blocks = [b for b in blocks[1:] if len(b) > 0]
⋮----
splits: list[tuple[np.ndarray, np.ndarray]] = []
pos = {pd.Timestamp(d): i for i, d in enumerate(uniq)}
⋮----
vstart = pd.Timestamp(vb[0]).normalize()
vend = pd.Timestamp(vb[-1]).normalize()
vstart_pos = pos.get(vstart, 0)
vend_pos = pos.get(vend, vstart_pos)
⋮----
train_left_end = max(0, vstart_pos - int(purge_trading_days))
train_right_start = min(len(uniq), vend_pos + 1 + int(embargo_trading_days))
⋮----
train_dates = set(uniq[:train_left_end]).union(set(uniq[train_right_start:]))
val_dates = set(pd.DatetimeIndex(vb).normalize())
⋮----
train_idx = np.where(dt.isin(train_dates).to_numpy())[0]
val_idx = np.where(dt.isin(val_dates).to_numpy())[0]
⋮----
@dataclass
class PipelineResult
⋮----
ticker: str
rows_state: int
rows_price: int
rows_fund: int
rows_macro: int
⋮----
def _to_date_index(df: pd.DataFrame) -> pd.DataFrame
⋮----
out = df.copy()
⋮----
def _zscore_clip(series: pd.Series, clip: float = 3.0) -> pd.Series
⋮----
s = pd.to_numeric(series, errors="coerce")
std = s.std(ddof=0)
⋮----
z = (s - s.mean()) / std
⋮----
"""
    Point-in-time z-score: for each row t, compute z-score using ONLY information
    strictly prior to t (rolling mean/std are shifted by 1).

    Output is scaled to [-1, 1] by clipping to +/-clip and dividing by clip.
    """
⋮----
roll = s.rolling(window=window, min_periods=min_periods)
mu = roll.mean().shift(1)
sigma = roll.std(ddof=0).shift(1)
sigma = sigma.replace(0, np.nan)
z = (s - mu) / sigma
z = z.replace([np.inf, -np.inf], np.nan).fillna(0.0)
⋮----
def _scale_clip(series: pd.Series, low: float, high: float) -> pd.Series
⋮----
ticker = _resolve_yfinance_ticker(ticker)
df = yf.download(
⋮----
needed = ["open", "high", "low", "close", "adj_close", "volume"]
miss = [c for c in needed if c not in df.columns]
⋮----
adj_ratio = pd.to_numeric(df["adj_close"], errors="coerce") / pd.to_numeric(df["close"], errors="coerce")
⋮----
out = df[needed].copy()
⋮----
out = out.sort_index()
out = out[~out.index.duplicated(keep="last")]
⋮----
def _fetch_fred_series(series_id: str, start: str, end: str, api_key: str) -> pd.Series
⋮----
url = "https://api.stlouisfed.org/fred/series/observations"
params = {
⋮----
# FRED can return transient 5xx/429. We retry a few times and then fall back to empty series.
last_err: str | None = None
⋮----
resp = requests.get(url, params=params, timeout=30)
⋮----
last_err = f"status={resp.status_code}"
# small exponential backoff
⋮----
obs = resp.json().get("observations", [])
rows = []
⋮----
v = item.get("value")
⋮----
idx = [x[0] for x in rows]
vals = [x[1] for x in rows]
⋮----
last_err = f"{type(exc).__name__}: {exc}"
⋮----
def fetch_macro_fred(start: str, end: str, fred_api_key: str | None) -> pd.DataFrame
⋮----
idx = pd.date_range(start=start, end=end, freq="D")
out = pd.DataFrame(index=idx)
⋮----
# Each series fetch is isolated; any single failure should not break the whole pipeline.
⋮----
vix = _fetch_fred_series(FRED_SERIES["vix"], start, end, fred_api_key)
⋮----
vix = pd.Series(dtype=float)
⋮----
t10y2y = _fetch_fred_series(FRED_SERIES["t10y2y"], start, end, fred_api_key)
⋮----
t10y2y = pd.Series(dtype=float)
⋮----
dxy = _fetch_fred_series(FRED_SERIES["dxy"], start, end, fred_api_key)
⋮----
dxy = pd.Series(dtype=float)
⋮----
fed = _fetch_fred_series(FRED_SERIES["fed_rate"], start, end, fred_api_key)
⋮----
fed = pd.Series(dtype=float)
⋮----
# pandas FutureWarning: pct_change default fill_method='pad' will change.
⋮----
def _mock_fundamentals(ohlcv: pd.DataFrame) -> pd.DataFrame
⋮----
price = ohlcv["adj_close"].ffill()
rolling = price.rolling(252, min_periods=20)
vol = price.pct_change().rolling(63, min_periods=20).std().fillna(0.02)
⋮----
pe = (18 + (price / rolling.mean().fillna(price)).clip(0.5, 1.8) * 4).clip(6, 42)
pb = (1.2 + vol * 20).clip(0.5, 8)
roe = (0.08 + (rolling.mean().pct_change().fillna(0) * 2)).clip(-0.2, 0.4)
debt_to_equity = (0.6 + vol * 12).clip(0.05, 3.0)
altman_z = (2.5 + (1 / (debt_to_equity + 0.5))).clip(0.2, 8.0)
⋮----
df = pd.DataFrame(
# Conservative PiT behavior: even for mock fundamentals, delay availability so that
# the pipeline does not implicitly assume instant post-quarter reporting.
lag_days = int(os.getenv("FUNDAMENTALS_FALLBACK_LAG_DAYS", "60") or "60")
df = df.copy()
⋮----
df = df.sort_index()
⋮----
def _first_business_day_after(ts: pd.Timestamp) -> pd.Timestamp
⋮----
t = pd.to_datetime(ts).tz_localize(None).normalize()
# If it's a weekend, roll forward to next business day; otherwise add 1 day then roll.
t = t + pd.Timedelta(days=1)
⋮----
def _pick_fmp_available_date(row: pd.Series, statement_date: pd.Timestamp, fallback_lag_days: int) -> pd.Timestamp
⋮----
"""
    Determine the first *tradable* day a fundamentals row is known.
    Prefer accepted/filing-style timestamps when present, otherwise apply a conservative lag.
    """
# FMP field names vary across endpoints and versions; check common candidates.
⋮----
v = row.get(key)
⋮----
dt = pd.to_datetime(v, errors="coerce")
⋮----
ratio_url = f"https://financialmodelingprep.com/api/v3/ratios/{ticker}"
key_metric_url = f"https://financialmodelingprep.com/api/v3/key-metrics/{ticker}"
params = {"limit": 160, "period": "quarter", "apikey": fmp_api_key}
⋮----
ratio_resp = requests.get(ratio_url, params=params, timeout=30)
⋮----
ratio_data = ratio_resp.json()
⋮----
metric_resp = requests.get(key_metric_url, params=params, timeout=30)
⋮----
metric_data = metric_resp.json()
⋮----
ratio_df = pd.DataFrame(ratio_data) if isinstance(ratio_data, list) else pd.DataFrame()
metric_df = pd.DataFrame(metric_data) if isinstance(metric_data, list) else pd.DataFrame()
⋮----
fallback_lag_days = int(os.getenv("FUNDAMENTALS_FALLBACK_LAG_DAYS", "60") or "60")
⋮----
ratio_df = ratio_df.dropna(subset=["date"]).set_index("date").sort_index()
metric_df = metric_df.dropna(subset=["date"]).set_index("date").sort_index()
⋮----
# Map each quarterly row to its *availability* date (PiT).
ratio_rows = ratio_df.reset_index().rename(columns={"date": "statement_date"})
⋮----
ratio_rows = ratio_rows.set_index("available_date").sort_index()
⋮----
out = pd.DataFrame(
⋮----
# Altman Z from key metrics, also mapped to availability date if possible.
⋮----
metric_rows = metric_df.reset_index().rename(columns={"date": "statement_date"})
⋮----
metric_rows = metric_rows.set_index("available_date").sort_index()
⋮----
out = out.loc[(out.index >= pd.to_datetime(start)) & (out.index <= pd.to_datetime(end))].sort_index()
⋮----
def compute_technical_features(ohlcv: pd.DataFrame) -> pd.DataFrame
⋮----
close = ohlcv["adj_close"].astype(float)
high = ohlcv["high"].astype(float)
low = ohlcv["low"].astype(float)
volume = ohlcv["volume"].astype(float)
⋮----
delta = close.diff()
gain = delta.clip(lower=0).rolling(14, min_periods=14).mean()
loss = (-delta.clip(upper=0)).rolling(14, min_periods=14).mean()
rs = gain / loss.replace(0, np.nan)
rsi = 100 - (100 / (1 + rs))
⋮----
ema12 = close.ewm(span=12, adjust=False).mean()
ema26 = close.ewm(span=26, adjust=False).mean()
macd = ema12 - ema26
macd_signal = macd.ewm(span=9, adjust=False).mean()
macd_hist = macd - macd_signal
⋮----
bb_mid = close.rolling(20, min_periods=20).mean()
bb_std = close.rolling(20, min_periods=20).std(ddof=0)
bb_upper = bb_mid + 2 * bb_std
bb_lower = bb_mid - 2 * bb_std
bollinger_pctb = (close - bb_lower) / (bb_upper - bb_lower).replace(0, np.nan)
⋮----
tr = pd.concat(
atr = tr.rolling(14, min_periods=14).mean()
atr_ratio = atr / close.replace(0, np.nan)
⋮----
sma5 = close.rolling(5, min_periods=5).mean()
sma20 = close.rolling(20, min_periods=20).mean()
sma60 = close.rolling(60, min_periods=60).mean()
sma120 = close.rolling(120, min_periods=120).mean()
⋮----
# PiT: shorter window for swing horizon volume surprise
vol_z = _rolling_zscore_clip(np.log1p(volume), window=60, min_periods=20, clip=3.0)
⋮----
vol_sma5 = volume.rolling(5, min_periods=5).mean()
vol_sma20 = volume.rolling(20, min_periods=20).mean()
vol_ratio = (vol_sma5 / vol_sma20.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan).fillna(1.0)
tech_vol_ratio_5_20 = np.tanh(np.log(vol_ratio.clip(lower=1e-8)) * 2.0).clip(-1.0, 1.0)
⋮----
price_change_sign = np.sign(close.diff().fillna(0.0))
signed_volume = price_change_sign * volume
bp = signed_volume.rolling(5, min_periods=5).sum() / volume.rolling(5, min_periods=5).sum().replace(0, np.nan)
tech_buy_pressure_5 = bp.replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-1.0, 1.0)
⋮----
hl = (high - low).replace(0, np.nan)
clv = (((close - low) - (high - close)) / hl).replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-1.0, 1.0)
cmf = (clv * volume).rolling(10, min_periods=10).sum() / volume.rolling(10, min_periods=10).sum().replace(0, np.nan)
tech_cmf_10 = cmf.replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-1.0, 1.0)
⋮----
feat = pd.DataFrame(
⋮----
def load_news_features_daily(conn, ticker: str, start: str, end: str) -> pd.DataFrame
⋮----
# Prefer v2 daily features if present in the selected DB.
table_rows = conn.execute(
names = {str(r[0]) for r in (table_rows or [])}
⋮----
q = """
⋮----
rows = pd.read_sql_query(q, conn, params=(ticker, start, end))
⋮----
rows = rows.set_index("date")
rows = rows.rename(
⋮----
base = ohlcv.copy()
⋮----
df = base.join(tech_df, how="left")
df = df.join(fund_df, how="left")
df = df.join(macro_df, how="left")
# News features are intentionally disabled from the RL/XGB pipeline.
# Do not join news_df and do not compute any news-derived columns.
⋮----
# Drop any incoming news columns if present.
df = df.drop(
⋮----
# PiT: rolling z-scores for fundamentals (avoid full-sample leakage)
⋮----
# ------------------------------------------------------------------
# ATR20 ratio (volatility proxy) — used for vol-adjusted targets.
# Note: keep both raw (unshifted) and shifted (model input) versions.
⋮----
high = pd.to_numeric(df["high"], errors="coerce")
low = pd.to_numeric(df["low"], errors="coerce")
close = pd.to_numeric(df["close"], errors="coerce")
prev_close = close.shift(1)
tr = pd.concat([(high - low), (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
atr20 = tr.rolling(20, min_periods=20).mean()
atr20_ratio_raw = (atr20 / close.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
⋮----
# Model input: shifted in predictive_cols block below.
⋮----
# Absolute-return meta-features (no benchmark dependency)
⋮----
# 1) Absolute momentum (20d), scaled to [-1, 1]
⋮----
mom20 = pd.to_numeric(df["adj_close"], errors="coerce").pct_change(20)
⋮----
# 2) Absolute volatility (20d std of daily returns), scaled to [-1, 1]
⋮----
r1 = pd.to_numeric(df["adj_close"], errors="coerce").pct_change(1)
vol20 = r1.rolling(20, min_periods=20).std(ddof=0)
vol20 = vol20.replace([np.inf, -np.inf], np.nan).fillna(vol20.median())
vmin = 0.005
vmax = 0.060
scaled = ((vol20.clip(vmin, vmax) - vmin) / max(1e-9, (vmax - vmin))) * 2.0 - 1.0
⋮----
predictive_cols = [
⋮----
# Portfolio state placeholders for offline supervised DRL dataset build.
⋮----
required_cols = predictive_cols + ["portfolio_position", "portfolio_balance_ratio"]
missing_count = df[required_cols].isna().sum(axis=1)
⋮----
df = df.dropna(subset=["open", "high", "low", "close", "adj_close", "volume"])
df = df[df["missing_required_count"] == 0].copy()
# Rebalance anchor: first valid row is anchor, then every 5 trading rows.
⋮----
def _to_sql_price(ticker: str, ohlcv: pd.DataFrame) -> pd.DataFrame
⋮----
df = ohlcv.copy()
⋮----
def _to_sql_fund(ticker: str, fund: pd.DataFrame, source: str) -> pd.DataFrame
⋮----
df = fund.copy()
⋮----
def _to_sql_macro(macro: pd.DataFrame, source: str) -> pd.DataFrame
⋮----
df = macro.copy()
⋮----
def _to_sql_state(ticker: str, aligned: pd.DataFrame, *, state_table: str) -> pd.DataFrame
⋮----
out = aligned.copy()
⋮----
cols = [
⋮----
def _ensure_sqlite_column(conn, table: str, column: str, decl: str) -> None
⋮----
rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
existing = {str(r[1]) for r in (rows or [])}
⋮----
# Non-fatal: pipeline should still run even if schema update fails.
⋮----
def _safe_ticker_for_filename(ticker: str) -> str
⋮----
df = aligned.copy()
open_px = pd.to_numeric(df["open"], errors="coerce")
fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
⋮----
# Vol-adjusted target (unitless): 5d return divided by ATR20 ratio at time t.
# IMPORTANT: use unshifted raw ATR20 ratio for target construction.
atr_raw = pd.to_numeric(df.get("atr20_ratio_raw"), errors="coerce")
atr_safe = atr_raw.clip(lower=1e-8)
voladj = pd.to_numeric(fwd_ret, errors="coerce") / atr_safe
⋮----
# Binary label for calibration/eval: meaningful move > 0.5×ATR over horizon.
⋮----
"""
    Strict OOF probabilities using purged time splits to prevent leakage.
    Also trains a final model on all labeled rows and saves it to JSON for inference.
    """
⋮----
import xgboost as xgb  # optional dependency
⋮----
mean_absolute_error = None  # type: ignore[assignment]
mean_squared_error = None  # type: ignore[assignment]
⋮----
df = aligned_with_target.copy()
⋮----
df = df[pd.to_numeric(df["is_rebalance_5d"], errors="coerce").fillna(0).astype(int) == 1].copy()
⋮----
df = df.iloc[::5].copy()
⋮----
labeled_mask = df["target_5d_ret"].notna()
⋮----
exclude = {
⋮----
# News disabled
⋮----
feature_cols = [
⋮----
labeled = df.loc[labeled_mask].copy()
y = pd.to_numeric(labeled["target_5d_ret"], errors="coerce").clip(-0.6, 0.6).to_numpy(dtype=float)
X = labeled[feature_cols].astype(float).to_numpy()
⋮----
target_scale = float(TARGET_SCALE_DEFAULT)
y_scaled = y * target_scale
⋮----
n_jobs = max(1, (os.cpu_count() or 2) - 1)
oof_pred = np.full(len(labeled), np.nan, dtype=float)
oof_p10 = np.full(len(labeled), np.nan, dtype=float)
oof_p90 = np.full(len(labeled), np.nan, dtype=float)
fold_metrics: list[tuple[float, float]] = []
⋮----
splits = _purged_kfold_time_splits(
⋮----
# Data is already sampled on 5-trading-day rebalance rows; one CV step
# is therefore one full holding horizon.
⋮----
rs = 42 + fold_i * 3
model = xgb.XGBRegressor(**_xgb_brf_params(n_jobs=n_jobs, random_state=rs))
⋮----
pred = model.predict(X[va_idx]) / target_scale
⋮----
m10 = xgb.XGBRegressor(**_xgb_quantile_params(n_jobs=n_jobs, random_state=rs + 1000, quantile_alpha=0.1))
⋮----
m90 = xgb.XGBRegressor(**_xgb_quantile_params(n_jobs=n_jobs, random_state=rs + 2000, quantile_alpha=0.9))
⋮----
mse = float(mean_squared_error(y[va_idx], pred))
mae = float(mean_absolute_error(y[va_idx], pred))
⋮----
final_model = xgb.XGBRegressor(**_xgb_brf_params(n_jobs=n_jobs, random_state=4242))
⋮----
finite_oof = np.isfinite(oof_pred)
residual = y[finite_oof] - oof_pred[finite_oof]
sigma = float(np.std(residual)) if residual.size else float("nan")
sigma_floor = max(1e-9, 0.01 * sigma) if np.isfinite(sigma) and sigma > 0 else 1e-9
sigma_row = _dynamic_sigma_from_p10_p90(
⋮----
mse_vals = [m[0] for m in fold_metrics]
mae_vals = [m[1] for m in fold_metrics]
⋮----
safe = _safe_ticker_for_filename(ticker)
model_path = artifacts_dir / f"xgb_model_{safe}.json"
⋮----
saved_path: str | None = str(model_path)
⋮----
full_X = df[feature_cols].astype(float).to_numpy()
full_mu = np.asarray(final_model.predict(full_X), dtype=float) / target_scale
mu = pd.Series(full_mu, index=df.index, name="xgb_mu_5d").astype(float)
probs = pd.Series(
⋮----
labeled_index = labeled.index
oof_probs = np.full(len(labeled), np.nan, dtype=float)
oof_ok = np.isfinite(oof_pred)
⋮----
mu = mu.fillna(0.0)
probs = probs.fillna(0.5).clip(0.0, 1.0)
⋮----
ohlcv = fetch_ohlcv_yf(ticker, start, end)
# Benchmark (for meta features): US -> SPY, KR -> KOSPI
⋮----
t_up = ticker.strip().upper()
is_kr = t_up.endswith(".KS") or t_up.endswith(".KQ") or t_up.replace(".KS", "").replace(".KQ", "").isdigit()
bench_sym = "^KS11" if is_kr else "SPY"
bench_ohlcv = fetch_ohlcv_yf(bench_sym, start, end)
⋮----
bench_ohlcv = None
⋮----
tech_df = compute_technical_features(ohlcv)
macro_df = fetch_macro_fred(start, end, fred_api_key=fred_api_key)
⋮----
macro_cols = ["vix", "t10y2y", "dxy_ret", "fed_rate"]
⋮----
fund_df = fetch_fundamentals_fmp_or_mock(
⋮----
news_df = load_news_features_daily(conn, ticker, start, end)
aligned = align_and_impute(
aligned = _build_xgb_target_5d(aligned, horizon_days=5, up_threshold=DEFAULT_PROBABILITY_THRESHOLD_5D)
⋮----
artifacts_dir = Path(__file__).resolve().parent / "artifacts"
⋮----
train_aligned = aligned[aligned["is_rebalance_5d"] == 1].copy()
⋮----
# Legacy alias for older consumers still reading xgb_prob_10d.
⋮----
xgb_model_path = None
⋮----
rows_price = upsert_dataframe(conn, _to_sql_price(ticker, ohlcv), "price_daily", ["ticker", "date"])
rows_fund = upsert_dataframe(
rows_macro = upsert_dataframe(conn, _to_sql_macro(macro_df, source=("fred" if fred_api_key else "none")), "macro_daily", ["date"])
table = state_table.strip() or "state_daily"
⋮----
aligned = aligned.drop(columns=["xgb_prob_10d"], errors="ignore")
aligned = aligned.drop(columns=["xgb_prob_5d"], errors="ignore")
⋮----
rows_state = upsert_dataframe(conn, _to_sql_state(ticker, aligned, state_table=table), table, ["ticker", "date"])
⋮----
def parse_args() -> argparse.Namespace
⋮----
parser = argparse.ArgumentParser(description="Build aligned multi-modal state dataset.")
⋮----
def main() -> None
⋮----
args = parse_args()
result = run_pipeline(
````

## File: backend/ml/dynamic_universe.py
````python
_ASOF_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
⋮----
def normalize_kr_asof_optional(asof: str | None) -> str | None
⋮----
"""If `asof` is YYYY-MM-DD return it; placeholders / garbage → None (use latest snapshot)."""
⋮----
s = str(asof).strip()
⋮----
SECTOR_ORDER = [
⋮----
SP500_BY_SECTOR_URL = "https://us500.com/sp500-companies-by-sector"
IWB_HOLDINGS_URL = (
KR_STOCK_MASTER_URL = "https://github.com/FinanceData/stock_master/raw/master/stock_master.csv.gz"
KR_MARCAP_URL_TEMPLATE = "https://raw.githubusercontent.com/FinanceData/marcap/master/data/marcap-{year}.parquet"
KOSDAQ_MIN_AVG_AMOUNT_20D = 3_000_000_000
KR_BAD_DEPT_KEYWORDS = ("관리", "투자주의", "환기", "정리매매", "SPAC", "스팩")
⋮----
US_SECTOR_ALIASES = {
⋮----
KR_KEYWORD_SECTORS: list[tuple[str, tuple[str, ...]]] = [
⋮----
@dataclass(frozen=True)
class DynamicUniverse
⋮----
us_by_sector: dict[str, list[str]]
kr_by_sector: dict[str, list[str]]
us_tickers: list[str]
kr_tickers: list[str]
asof: str | None = None
⋮----
def _dedupe_keep_order(items: list[str]) -> list[str]
⋮----
seen: set[str] = set()
out: list[str] = []
⋮----
t = str(item).strip().upper()
⋮----
def _normalize_us_ticker(symbol: str) -> str
⋮----
# Yahoo Finance uses hyphenated class-share symbols such as BRK-B/BF-B.
t = str(symbol).strip().upper().replace("/", "-").replace(".", "-")
# Tables sometimes emit BRKB / BRKA without hyphen.
⋮----
def _normalize_us_sector(sector: str) -> str | None
⋮----
key = str(sector).strip().lower()
⋮----
def _init_sector_map() -> dict[str, list[str]]
⋮----
def _top_by_sector(df: pd.DataFrame, *, sector_col: str, ticker_col: str, rank_col: str | None, top_n: int) -> dict[str, list[str]]
⋮----
out = _init_sector_map()
work = df.copy()
⋮----
work = work.dropna(subset=["__sector", "__ticker"])
⋮----
work = work.sort_values("__rank", ascending=True)
⋮----
def _fetch_sp500_table() -> pd.DataFrame
⋮----
html = requests.get(SP500_BY_SECTOR_URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"}).text
soup = BeautifulSoup(html, "html.parser")
rows: list[dict[str, str]] = []
⋮----
headers = [th.get_text(strip=True) for th in table.find_all("th")]
lower = [h.lower() for h in headers]
⋮----
idx = {h.lower(): i for i, h in enumerate(headers)}
⋮----
cells = [td.get_text(strip=True) for td in tr.find_all("td")]
⋮----
def _fetch_sp500_top_by_sector(top_n: int) -> dict[str, list[str]]
⋮----
def _read_ishares_csv(url: str) -> pd.DataFrame
⋮----
text = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"}).text
lines = text.splitlines()
header_idx = None
⋮----
header_idx = i
⋮----
data_lines = [lines[header_idx]]
⋮----
def _fetch_russell1000_top_by_sector(top_n: int, *, exclude_tickers: set[str] | None = None) -> dict[str, list[str]]
⋮----
df = _read_ishares_csv(IWB_HOLDINGS_URL)
needed = {"Ticker", "Sector", "Market Value"}
⋮----
work = work[work.get("Asset Class", "Equity").astype(str).str.lower().eq("equity")]
work = work.sort_values("Market Value", ascending=False)
⋮----
work = work[~work["__ticker"].isin(exclude_tickers)].copy()
⋮----
def build_dynamic_us_sector_tickers(top_n: int = 15) -> dict[str, list[str]]
⋮----
"""S&P 500 top N per sector plus Russell 1000 ex-S&P 500 top N per sector."""
sp500_table = _fetch_sp500_table()
sp500 = _top_by_sector(sp500_table, sector_col="Sector", ticker_col="Ticker", rank_col="Rank", top_n=top_n)
sp500_all = set(sp500_table["Ticker"].map(_normalize_us_ticker).dropna().tolist())
russell = _fetch_russell1000_top_by_sector(top_n, exclude_tickers=sp500_all)
⋮----
def _last_business_date_yyyymmdd(today: date | None = None) -> str
⋮----
d = today or date.today()
⋮----
def kr_yyyymmdd_for_pykrx(asof_iso: str | None) -> str
⋮----
iso = normalize_kr_asof_optional(asof_iso)
⋮----
def _pick_col_insensitive(df: pd.DataFrame, *candidates: str) -> str | None
⋮----
lower_map = {str(c).lower(): c for c in df.columns}
⋮----
def load_kr_cap_frame_pykrx(asof_iso: str | None = None) -> pd.DataFrame
⋮----
"""pykrx fallback; tolerates Korean or English column names from the API."""
⋮----
dt = kr_yyyymmdd_for_pykrx(asof_iso)
frames: list[pd.DataFrame] = []
⋮----
cap = stock.get_market_cap_by_ticker(dt, market=market)
⋮----
cap = cap.reset_index()
tcol = _pick_col_insensitive(cap, "티커", "ticker", "ISU_CD", "ISU_SRT_CD") or str(cap.columns[0])
mcap_c = _pick_col_insensitive(cap, "시가총액", "MKTCAP", "Marcap")
⋮----
digits = cap[tcol].astype(str).str.strip().str.replace(r"\D", "", regex=True)
sym = digits.where(digits.str.len() <= 6, digits.str[-6:])
sym = sym.str.zfill(6)
⋮----
def _fetch_kr_market_cap_frame(asof: str | None = None) -> pd.DataFrame
⋮----
asof_ok = normalize_kr_asof_optional(asof)
⋮----
target_year = int(asof_ok[:4])
⋮----
target_year = date.today().year
last_error: Exception | None = None
⋮----
url = KR_MARCAP_URL_TEMPLATE.format(year=year)
df = pd.read_parquet(url)
⋮----
cutoff = pd.to_datetime(asof_ok)
df = df[df["Date"] <= cutoff]
latest = df["Date"].max()
recent_dates = sorted(pd.unique(df.loc[df["Date"] <= latest, "Date"].dropna()))[-20:]
recent = df[df["Date"].isin(recent_dates)].copy()
avg_amount = (
out = df[df["Date"] == latest].copy()
⋮----
out = out.join(avg_amount, on="Code")
⋮----
last_error = exc
⋮----
def _classify_kr_sector(row: pd.Series) -> str | None
⋮----
text = " ".join(
⋮----
def _filter_kosdaq_quality(cap: pd.DataFrame) -> pd.DataFrame
⋮----
out = cap.copy()
dept = out.get("Dept", "").astype(str)
bad_dept = dept.apply(lambda x: any(keyword in x for keyword in KR_BAD_DEPT_KEYWORDS))
amount_ok = pd.to_numeric(out.get("__avg_amount_20d"), errors="coerce").fillna(0.0) >= KOSDAQ_MIN_AVG_AMOUNT_20D
⋮----
def build_dynamic_kr_sector_tickers(top_n: int = 15, asof: str | None = None) -> dict[str, list[str]]
⋮----
"""KOSPI top N per mapped sector plus KOSDAQ top N per mapped sector."""
master = pd.read_csv(KR_STOCK_MASTER_URL, dtype={"Symbol": str, "Industy_code": str})
master = master[master["Listing"].astype(str).str.lower().eq("true")].copy()
⋮----
cap_all: pd.DataFrame
⋮----
cap_all = _fetch_kr_market_cap_frame(asof=asof)
⋮----
cap_all = load_kr_cap_frame_pykrx(asof)
⋮----
cap = cap_all[cap_all["Market"].astype(str).str.upper().eq(market)].copy()
cap = cap.merge(master[["Symbol", "__sector"]], on="Symbol", how="left")
⋮----
cap = _filter_kosdaq_quality(cap)
cap = cap.dropna(subset=["__sector", "__mcap"]).sort_values("__mcap", ascending=False)
⋮----
picks = [f"{code}{suffix}" for code in cap.loc[cap["__sector"] == sector, "Symbol"].tolist()[:top_n]]
⋮----
def flatten_sector_tickers(sector_map: dict[str, list[str]]) -> list[str]
⋮----
def build_dynamic_universe(top_n: int = 15, asof: str | None = None) -> DynamicUniverse
⋮----
us = build_dynamic_us_sector_tickers(top_n=top_n)
kr = build_dynamic_kr_sector_tickers(top_n=top_n, asof=asof)
````

## File: backend/ml/env_stock_trading.py
````python
except ImportError:  # pragma: no cover
⋮----
def _default_gate_mode() -> str
⋮----
m = (os.environ.get("PPO_XGB_GATE_MODE") or "none").strip().lower()
⋮----
# Market + alpha features only (no live portfolio injection in stacked frames).
BASE_STATE_COLUMNS = [
⋮----
# Tech (13)
⋮----
# Fund (5)
⋮----
# Macro (4)
⋮----
# Meta-features (2): absolute-return regime
⋮----
# Predictor (1): XGBoost probability scaled to [-1, 1]
⋮----
# Full row layout for SQLite / inference alignment (includes portfolio placeholders).
STATE_COLUMNS = BASE_STATE_COLUMNS + [
⋮----
# Legacy PPO observation (24-dim) compatibility:
# - older policies were trained before abs_* meta-features existed
# - and used only `portfolio_position` (no balance ratio)
LEGACY_STATE_COLUMNS_V1 = [
⋮----
@dataclass
class RewardConfig
⋮----
trade_cost: float = 0.0015
base_slippage: float = 0.0005
vix_slippage_mult: float = 0.0020
atr_slippage_mult: float = 0.0010
high_vix_threshold: float = 0.55
high_vix_penalty_mult: float = 0.0012
holding_penalty_daily: float = 0.0001
horizon_days: int = 5
risk_aversion_coef: float = 0.005
volatility_penalty_coef: float = 0.01
gate_mode: str = field(default_factory=_default_gate_mode)
⋮----
path = resolve_ml_data_db_path(db_path) if db_path is not None else resolve_ml_data_db_path(None)
⋮----
conn = sqlite3.connect(path)
⋮----
table = (state_table or "state_daily").strip()
⋮----
q = """
df = pd.read_sql_query(q.format(table=table), conn, params=(ticker.upper(),))
⋮----
df = df.dropna(subset=["date", "close"]).sort_values("date").reset_index(drop=True)
⋮----
DEFAULT_WINDOW_SIZE = 5
⋮----
def _prep_dataframe(df: pd.DataFrame) -> pd.DataFrame
⋮----
"""Daily steps: PiT daily returns + optional 5d forward label for diagnostics."""
out = df.copy().reset_index(drop=True)
⋮----
need = set(BASE_STATE_COLUMNS + ["open", "close", "date"])
missing = [c for c in need if c not in out.columns]
⋮----
fwd_ret = (out["open"].shift(-5) / out["open"]) - 1.0
⋮----
out = out.dropna(subset=["daily_return"]).copy()
out = out.sort_values("date").reset_index(drop=True)
⋮----
class StockTradingEnv(gym.Env[np.ndarray, np.ndarray])
⋮----
"""
    Long-only environment with continuous target weights.

    Action space:
      Box([0.0], [1.0]) = target long weight / exposure for the **next** day.

    Episode:
      Chronological daily steps with carried position; reward uses prior-day exposure
      against today's close-to-close return, turnover costs on weight changes, and
      quadratic risk penalties. XGB gating (soft default, hard optional via env).
    """
⋮----
metadata = {"render_modes": ["human"], "render_fps": 5}
⋮----
min_len = 15
⋮----
def _apply_xgb_gate(self, raw: float, xgb_scaled: float) -> float
⋮----
"""Staged gating: `xgb_scaled` is in [-1,1] (0 == 50% prob)."""
p = float(np.clip((xgb_scaled + 1.0) / 2.0, 0.0, 1.0))
mode = (self.reward_cfg.gate_mode or "none").strip().lower()
⋮----
mode = "none"
⋮----
def _get_obs(self) -> np.ndarray
⋮----
row = self.df.iloc[self.current_step]
vec = row[STATE_COLUMNS].to_numpy(dtype=np.float32)
vec = np.nan_to_num(vec, nan=0.0, posinf=1.0, neginf=-1.0)
vec = np.clip(vec, -1.0, 1.0)
⋮----
i_pos = STATE_COLUMNS.index("portfolio_position")
i_bal = STATE_COLUMNS.index("portfolio_balance_ratio")
⋮----
eq_r = float(self.equity / max(self.initial_cash, 1e-12))
⋮----
"""Returns (reward, trade_cost, slippage, quadratic_penalty, high_vix_penalty, gross_pnl)."""
delta_w = abs(float(target_weight) - float(prev_position))
trade_cost = self.reward_cfg.trade_cost * delta_w
⋮----
vix_scaled = float(row.get("macro_vix_scaled", 0.0))
vix01 = np.clip((vix_scaled + 1.0) / 2.0, 0.0, 1.0)
atr_scaled = float(row.get("tech_atr_ratio", 0.0))
atr01 = np.clip((atr_scaled + 1.0) / 2.0, 0.0, 1.0)
slippage = delta_w * (
⋮----
gross_pnl = float(prev_position) * float(daily_return)
risk_quad = self.reward_cfg.risk_aversion_coef * (float(target_weight) ** 2)
vol_pen = self.reward_cfg.volatility_penalty_coef * vix01 * (float(target_weight) ** 2)
holding_penalty = self.reward_cfg.holding_penalty_daily * float(target_weight)
⋮----
high_vix_loss_penalty = 0.0
⋮----
high_vix_loss_penalty = self.reward_cfg.high_vix_penalty_mult * abs(gross_pnl) * (1 + 2 * vix01)
⋮----
net_ret = gross_pnl - trade_cost - slippage - holding_penalty - risk_quad - vol_pen
net_ret = float(np.clip(net_ret, -0.999999, None))
log_reward = float(np.log1p(net_ret))
reward = log_reward - high_vix_loss_penalty
quad_total = risk_quad + vol_pen
⋮----
def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None)
⋮----
obs = self._get_obs()
info = {
⋮----
def step(self, action: np.ndarray)
⋮----
arr = np.asarray(action, dtype=np.float32).reshape(-1)
⋮----
raw_confidence = float(np.clip(arr[0], 0.0, 1.0))
⋮----
xgb_scaled = float(pd.to_numeric(row.get("xgb_prob_5d"), errors="coerce"))
confidence = self._apply_xgb_gate(raw_confidence, xgb_scaled)
⋮----
daily_ret = float(pd.to_numeric(row.get("daily_return"), errors="coerce"))
prev_pos = self.position
⋮----
net_flow = gross_pnl - trade_cost_term - slippage - quad_pen
⋮----
terminated = self.current_step > self._max_step_index
truncated = False
⋮----
step_date = (
⋮----
def render(self)
⋮----
row = self.df.iloc[min(self.current_step, len(self.df) - 1)]
````

## File: backend/ml/inference_api.py
````python
from stable_baselines3 import PPO  # type: ignore
except Exception as exc:  # pragma: no cover
PPO = None  # type: ignore[assignment]
_PPO_IMPORT_ERROR = exc
⋮----
_PPO_IMPORT_ERROR = None
⋮----
from .kronos_predictor import KronosPredictor  # type: ignore
⋮----
KronosPredictor = None  # type: ignore[assignment]
_KRONOS_IMPORT_ERROR = exc
⋮----
_KRONOS_IMPORT_ERROR = None
⋮----
except ImportError as exc:  # pragma: no cover
# Only fall back to absolute imports when this module is executed outside the package.
# If a nested dependency import fails (e.g., missing yfinance), surface the real error.
⋮----
from kronos_predictor import KronosPredictor  # type: ignore
except Exception as exc2:  # pragma: no cover
⋮----
_KRONOS_IMPORT_ERROR = exc2
⋮----
from ppo_obs import build_flat_stacked_observation, infer_stack_size_from_obs_dim, state_feature_dim  # type: ignore
⋮----
fetch_naver_mobile_enrichment = None  # type: ignore[assignment,misc]
⋮----
mcal = None  # type: ignore[assignment]
⋮----
router = APIRouter(tags=["drl-inference"])
app = FastAPI(title="StockLens DRL Inference API")
⋮----
_MODEL_CACHE: dict[str, Any] = {}
_XGB_CACHE: dict[str, Any] = {}
_XGB_META_CACHE: dict[str, list[str]] = {}
_XGB_METAINFO_CACHE: dict[str, dict[str, Any]] = {}
# 6-digit KR code -> (yahoo_symbol, market, resolution_source)
_KR_YAHOO_RESOLVE_CACHE: dict[str, tuple[str, str, str]] = {}
⋮----
class FeatureImportanceItem(BaseModel)
⋮----
feature_name: str
weight: float
⋮----
class PredictResponse(BaseModel)
⋮----
ticker: str
latest_price: float | None = None
action_index: int
action: str
action_probabilities: dict[str, float]
confidence: float
# Back-compat: derived P(target >= threshold), with model metadata below.
xgb_probability: float
# Additive metadata (do not break existing clients)
xgb_probability_threshold: float = 0.02
xgb_probability_target_kind: str = "p(target>=threshold)"
xgb_horizon_days: int | None = None
xgb_target_kind: str | None = None
xgb_benchmark_symbol: str | None = None
# New: regression outputs for the model horizon.
xgb_return_10d: float
xgb_sigma: float | None = None
xgb_variance: float | None = None
xgb_return_p10: float | None = None
xgb_return_p25: float | None = None
xgb_return_p75: float | None = None
xgb_return_p90: float | None = None
xgb_feature_importance: list[FeatureImportanceItem]
state_vector: list[float]
asof_date: str
feature_cutoff_date: str
ppo_market: str = ""
ppo_model_filename: str = ""
# PPO observation layout (flattened frame stack N×K or legacy K); mirrors loaded policy.
ppo_observation_dim: int = 0
ppo_state_feature_dim: int = 0
ppo_stack_depth: int = 1
⋮----
class KronosPredictResponse(BaseModel)
⋮----
prediction_length: int
fan_chart: dict
metrics: dict
history: list[dict[str, Any]]
forecast_timestamps: list[str]
⋮----
class KronosCandleCompareSummary(BaseModel)
⋮----
interval: str
range_param: str
chosen_symbol: str
n_tail: int
true_rows: int
kronos_input_rows: int
overlap_rows: int
mean_abs_diff: float
max_abs_diff: float
true_last_ts: str | None = None
input_last_ts: str | None = None
sample_mismatches: list[dict[str, Any]]
⋮----
_YAHOO_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
⋮----
def _env_float(name: str, default: float, *, min_value: float | None = None) -> float
⋮----
raw = os.getenv(name, str(default)).strip()
⋮----
v = float(raw)
⋮----
v = float(default)
⋮----
v = max(float(min_value), v)
⋮----
def _env_int(name: str, default: int, *, min_value: int | None = None) -> int
⋮----
v = int(raw)
⋮----
v = int(default)
⋮----
v = max(int(min_value), v)
⋮----
_YAHOO_CHART_TIMEOUT_SEC = _env_float("YAHOO_CHART_TIMEOUT_SEC", 12.0, min_value=2.0)
_YAHOO_SEARCH_TIMEOUT_SEC = _env_float("YAHOO_SEARCH_TIMEOUT_SEC", 8.0, min_value=2.0)
# Short: 15m input context for N trading days; 15m-output forecast steps over M trading days.
_KRONOS_MIN_CONTEXT_BARS = _env_int("KRONOS_MIN_CONTEXT_BARS", 400, min_value=80)
_KRONOS_HISTORY_DAYS = 5
_KRONOS_SHORT_FORECAST_DAYS = 3
_KRONOS_LONG_FORECAST_DAYS = 20
_KRONOS_SHORT_CONTEXT_TRADING_DAYS = _env_int("KRONOS_SHORT_CONTEXT_TRADING_DAYS", 25, min_value=5)
# Ultra-short: raw 5m context for 22 trading days, forecast one full trading day.
_KRONOS_5M_HISTORY_DAYS = 3
_KRONOS_5M_FORECAST_DAYS = 1
_KRONOS_5M_CONTEXT_TRADING_DAYS = _env_int("KRONOS_5M_CONTEXT_TRADING_DAYS", 22, min_value=5)
_KRONOS_5M_BPD_FETCH_CAP = _env_int("KRONOS_5M_BPD_FETCH_CAP", 90, min_value=20)
# Fetch sizing upper bound (~bars/session for 15m × target days); real tail uses measured bps.
_KRONOS_SHORT_BPD_FETCH_CAP = _env_int("KRONOS_SHORT_BPD_FETCH_CAP", 36, min_value=8)
# Legacy debug/compare: old 30m context size (kept for /api/debug/kronos/compare intraday slice).
_KRONOS_CONTEXT_BARS = 42 * 48
# Long (swing) daily setup: 63 daily bars → 20 trading days forecast.
_KRONOS_LONG_HISTORY_DAYS_UI = 20
_KRONOS_LONG_DAILY_CONTEXT_BARS = 63
_KRONOS_LONG_MODEL_ID = os.getenv("KRONOS_LONG_MODEL_ID", "NeoQuasar/Kronos-base").strip()
_KRONOS_LONG_SAMPLE_MULT = _env_float("KRONOS_LONG_SAMPLE_MULT", 2.5, min_value=0.1)
⋮----
def _market_tz_for_ticker(ticker: str)
⋮----
"""
    Conservative market timezone inference for 'market-close-aware' as-of dates.
    We reuse the existing region classifier to avoid re-implementing symbol parsing.
    """
⋮----
region = infer_ppo_market_region(ticker.strip().upper())
⋮----
region = "us"
name = "Asia/Seoul" if region != "us" else "America/New_York"
⋮----
# Windows/packaging edge cases: fall back to dateutil (handles many environments).
dtz = dateutil_tz.gettz(name)
⋮----
# Final fallback: fixed offsets (no DST for US in this mode).
⋮----
def _market_close_local_time(ticker: str) -> time
⋮----
# Conservative close cutoffs (local time). We avoid claiming 'today' is complete during auctions/delays.
⋮----
# KR: 15:30 KST (use 15:35 buffer). US: 16:00 ET (use 16:05 buffer).
⋮----
def _market_open_close_local_times(ticker: str) -> tuple[time, time]
⋮----
def _market_calendar_name_for_ticker(ticker: str) -> str
⋮----
"""
    Build future timestamps inside the exchange's regular sessions only.
    Uses pandas-market-calendars when installed; falls back to weekday sessions.
    Returned timestamps are timezone-aware UTC timestamps.
    """
n = max(0, int(periods))
⋮----
last = pd.Timestamp(last_ts)
⋮----
last = last.tz_localize("UTC")
⋮----
last = last.tz_convert("UTC")
⋮----
out: list[pd.Timestamp] = []
cal_name = _market_calendar_name_for_ticker(ticker)
⋮----
cal = mcal.get_calendar(cal_name)
horizon_days = max(14, int(n * 4))
start_day = last.tz_convert("UTC").date()
⋮----
end_day = start_day + timedelta(days=horizon_days)
sched = cal.schedule(start_date=start_day, end_date=end_day)
⋮----
session_open = pd.Timestamp(row["market_open"]).tz_convert("UTC")
session_close = pd.Timestamp(row["market_close"]).tz_convert("UTC")
ts = session_open
⋮----
ts = ts + step
⋮----
out = []
⋮----
# Fallback: weekdays only, with conservative regular-session hours.
⋮----
tz = _market_tz_for_ticker(ticker)
⋮----
cursor_day = last.astimezone(tz).date()
⋮----
session_open = pd.Timestamp(datetime.combine(cursor_day, open_t, tzinfo=tz)).tz_convert("UTC")
session_close = pd.Timestamp(datetime.combine(cursor_day, close_t, tzinfo=tz)).tz_convert("UTC")
⋮----
cursor_day = cursor_day + timedelta(days=1)
⋮----
def _roll_back_to_weekday(d: date) -> date
⋮----
# 0=Mon .. 6=Sun
if d.weekday() == 5:  # Sat
⋮----
if d.weekday() == 6:  # Sun
⋮----
def _last_completed_trading_day(ticker: str, *, now_utc: datetime | None = None) -> date
⋮----
"""
    Compute the last completed *daily* bar date for the ticker's market.
    - Weekend: roll back to Friday.
    - Weekday before market close: roll back to previous weekday.
    Holiday calendars are intentionally not modeled in this first pass.
    """
⋮----
close_t = _market_close_local_time(ticker)
⋮----
now = now_utc or datetime.now(timezone.utc)
⋮----
now = now.replace(tzinfo=timezone.utc)
local = now.astimezone(tz)
⋮----
local_d = local.date()
# Weekend: the latest completed daily bar is Friday, regardless of clock time.
⋮----
d = local_d
# Weekday before market close: today's daily candle isn't complete yet.
⋮----
d = _roll_back_to_weekday(d - timedelta(days=1))
⋮----
def _inference_start_end_dates(ticker: str, *, lookback_days: int = 800, now_utc: datetime | None = None) -> tuple[str, str]
⋮----
"""
    Return (start_iso, end_iso_exclusive) for yfinance download.
    end is set to (last_completed_trading_day + 1) to make the completed day inclusive in practice.
    """
bar_date = _last_completed_trading_day(ticker, now_utc=now_utc)
start_d = bar_date - timedelta(days=int(lookback_days))
end_excl = bar_date + timedelta(days=1)
⋮----
def _yahoo_chart_json(symbol: str, *, interval: str, range_param: str) -> dict[str, Any] | None
⋮----
url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
⋮----
r = requests.get(
⋮----
def _parse_yahoo_chart_to_df(js: dict[str, Any]) -> pd.DataFrame
⋮----
res = js.get("chart", {}).get("result")
⋮----
r0 = res[0]
ts = r0.get("timestamp") or []
quote = (r0.get("indicators") or {}).get("quote", [{}])[0]
⋮----
rows: list[tuple[int, float, float, float, float, float]] = []
opens = quote.get("open", [])
highs = quote.get("high", [])
lows = quote.get("low", [])
closes = quote.get("close", [])
vols = quote.get("volume", [])
n = min(len(ts), len(closes))
⋮----
# Keep a continuous time grid by filling missing candles with the previous close.
# Kronos official predictor expects consistent sequence lengths; yfinance/yahoo may
# return None-filled holes even if timestamps remain.
prev_close: float | None = None
⋮----
raw_c = closes[i]
⋮----
c = prev_close if prev_close is not None else 0.0
⋮----
c = float(raw_c)
⋮----
raw_o = opens[i] if i < len(opens) else None
raw_h = highs[i] if i < len(highs) else None
raw_l = lows[i] if i < len(lows) else None
o = float(raw_o) if raw_o is not None else c
h = float(raw_h) if raw_h is not None else c
l = float(raw_l) if raw_l is not None else c
v_raw = vols[i] if i < len(vols) else 0
v = float(v_raw or 0.0)
⋮----
v = 0.0
⋮----
prev_close = c
⋮----
idx = [pd.Timestamp(datetime.fromtimestamp(t, tz=timezone.utc)) for (t, *_rest) in rows]
df = pd.DataFrame(
⋮----
"adj_close": [r[4] for r in rows],  # Yahoo chart doesn't provide adj_close in this payload
⋮----
# Keep UTC-aware timestamps all the way to the response to avoid local-time misinterpretation.
df = df.sort_index()
df = df[~df.index.duplicated(keep="last")]
⋮----
def fetch_ohlcv_yahoo_chart(symbol: str, *, interval: str, range_param: str) -> pd.DataFrame
⋮----
js = _yahoo_chart_json(symbol, interval=interval, range_param=range_param)
⋮----
def _bars_per_trading_day(df: pd.DataFrame, fallback: int) -> int
⋮----
counts: dict[str, int] = {}
⋮----
key = ts.tz_convert("Asia/Seoul").strftime("%Y-%m-%d") if ts.tzinfo else ts.strftime("%Y-%m-%d")
⋮----
vals = sorted(v for v in counts.values() if v > 0)
⋮----
mid = len(vals) // 2
median = int(round((vals[mid - 1] + vals[mid]) / 2)) if len(vals) % 2 == 0 else int(vals[mid])
⋮----
def _log_kronos_fetch(kind: str, ticker: str, chosen_symbol: str, df: pd.DataFrame, fetch_meta: dict[str, Any], bars_per_day: int, forecast_days: int) -> None
⋮----
last_ts = pd.Timestamp(df.index[-1]).to_pydatetime().isoformat() if len(df) else "n/a"
⋮----
attempts = fetch_meta.get("attempts") or []
⋮----
def _yahoo_symbol_looks_valid(symbol: str) -> bool
⋮----
js = _yahoo_chart_json(symbol, interval="1d", range_param="5d")
⋮----
returned = ((res[0].get("meta") or {}).get("symbol") or "").upper()
# If meta.symbol is missing, still treat as valid if we have timestamps/quotes.
⋮----
df = _parse_yahoo_chart_to_df(js)
⋮----
def _kr_market_from_exchange_kor(label: str | None) -> str | None
⋮----
"""Naver polling `stockExchangeType.nameKor` → KOSPI / KOSDAQ."""
⋮----
s = str(label).strip()
⋮----
def _kr_yahoo_symbol_from_yahoo_search(code: str) -> str | None
⋮----
"""Yahoo finance/search: first quote whose symbol is this 6-digit code + .KS/.KQ."""
c = code.zfill(6)
url = "https://query2.finance.yahoo.com/v1/finance/search"
⋮----
js = r.json()
⋮----
sym = (qu.get("symbol") or "").strip().upper()
⋮----
base = sym.split(".")[0].zfill(6)
⋮----
def _resolve_kr_yahoo_symbol(code: str) -> tuple[str, str, str] | None
⋮----
"""
    Map a bare 6-digit KR code to the single Yahoo listing symbol.
    Order: Naver listing (코스피/코스닥) → Yahoo search → chart meta validation (.KS/.KQ).
    """
⋮----
hit = _KR_YAHOO_RESOLVE_CACHE.get(c)
⋮----
mob = fetch_naver_mobile_enrichment(c)
mk = _kr_market_from_exchange_kor(mob.exchange_kor)
⋮----
sym = f"{c}.KQ"
⋮----
tup = (sym, "KOSDAQ", "naver")
⋮----
sym = f"{c}.KS"
⋮----
tup = (sym, "KOSPI", "naver")
⋮----
sr = _kr_yahoo_symbol_from_yahoo_search(c)
⋮----
mk = "KOSDAQ" if sr.endswith(".KQ") else "KOSPI"
tup = (sr, mk, "yahoo_search")
⋮----
sym = f"{c}{suf}"
⋮----
mk = "KOSPI" if suf == ".KS" else "KOSDAQ"
tup = (sym, mk, "yahoo_chart_probe")
⋮----
def fetch_ohlcv_yahoo_chart_with_fallback(symbol: str, *, interval: str, range_params: list[str]) -> pd.DataFrame
⋮----
df = fetch_ohlcv_yahoo_chart(symbol, interval=interval, range_param=rp)
⋮----
def _resample_intraday_ohlcv_keep_tz(ohlcv: pd.DataFrame, rule: str) -> pd.DataFrame
⋮----
df = ohlcv.copy()
idx = pd.DatetimeIndex(pd.to_datetime(df.index))
⋮----
agg = {
out = df.resample(rule).agg(agg).dropna(subset=["open", "high", "low", "close", "adj_close"])
out = out[out["volume"].notna()].copy()
⋮----
"""
    Keep context length fixed while expanding the input calendar window dynamically.
    For KR/KQ, the market has fewer bars/day, so we may need a wider date window
    or a finer source interval (e.g. 15m -> 30m) to reach the target context bar count.
    """
attempts_meta: list[str] = []
best_short: tuple[pd.DataFrame, str, dict[str, Any]] | None = None
best_short_len = 0
⋮----
def _interval_to_delta(interval: str) -> pd.Timedelta
⋮----
s = interval.strip().lower()
⋮----
def _try(interval: str, ranges: list[str], *, resample_rule: str | None = None) -> tuple[pd.DataFrame, str, dict[str, Any]] | None
⋮----
df = fetch_ohlcv_yahoo_chart(sym, interval=interval, range_param=rp)
⋮----
df = _resample_intraday_ohlcv_keep_tz(df, resample_rule)
validate_delta = expected_delta if resample_rule else _interval_to_delta(interval)
⋮----
best_short_len = int(len(df))
best_short = (
⋮----
# Short Kronos: prefer native 30m, then resample 15m/5m to 30m.
# Keep ladders compact to avoid long waits on unsupported large intraday ranges.
hit = _try("30m", ["60d", "30d", "14d", "7d"])
⋮----
hit = _try("15m", ["60d", "30d"], resample_rule="30min")
⋮----
hit = _try("5m", ["60d", "30d", "7d"], resample_rule="30min")
⋮----
# Final compatibility fallback: use raw 5m sequence when 30m-resampled context
# cannot reach `need` (common on symbols with sparse intraday history).
hit = _try("5m", ["60d", "30d", "7d"])
⋮----
# Yahoo Chart rejects 15m ranges longer than 60d. Start with the
# longest supported range so normal success does not emit noisy failures.
hit = _try("15m", ["60d", "30d", "14d"])
⋮----
hit = _try("5m", ["60d", "30d", "7d"], resample_rule="15min")
⋮----
# Yahoo Chart supports 5m only on recent intraday ranges; 60d is enough
# for the 22 trading-day context on normal US/KR sessions.
hit = _try("5m", ["60d", "30d", "14d", "7d"])
⋮----
# 1h context for ~120 trading days needs a wide calendar window (~6–8 bars/day * 120).
hit = _try("60m", ["2y", "1y", "6mo", "3mo", "60d", "30d", "14d"])
⋮----
# Fallback: resample 30m → 1h when native 1h is short or unavailable.
hit = _try("30m", ["2y", "1y", "6mo", "60d", "30d"], resample_rule="1h")
⋮----
# Graceful degradation: if strict context length can't be met, still run Kronos with
# the longest validated sequence to avoid hard 500s on sparse-history symbols.
⋮----
meta = {
⋮----
"""
    Fetch daily candles for swing-horizon prediction.
    We keep timestamps UTC-aware (from Yahoo chart) but the Kronos predictor will
    convert them to the market's local timezone for TemporalEmbedding.
    """
⋮----
df = fetch_ohlcv_yahoo_chart(sym, interval="1d", range_param=rp)
⋮----
# Basic cadence sanity: daily bars should have ~1d median spacing.
⋮----
def _validate_intraday_cadence(df: pd.DataFrame, expected: pd.Timedelta) -> bool
⋮----
"""
    yfinance may silently return coarser candles (e.g. daily) even when an intraday
    interval was requested. We treat that as a fetch failure so we can try the next
    symbol candidate (e.g. .KS vs .KQ).
    """
⋮----
deltas = pd.Series(idx).diff().dropna()
⋮----
median = deltas.median()
⋮----
# Require the median cadence to be close to the expected cadence.
# This filters out silent fallbacks to daily candles.
⋮----
def _resample_ohlcv(ohlcv: pd.DataFrame, rule: str) -> pd.DataFrame
⋮----
def _action_label(action_index: int) -> str
⋮----
mapping = {
⋮----
def _is_kr_numeric_ticker(ticker: str) -> bool
⋮----
base = ticker.strip().upper().replace(".KS", "").replace(".KQ", "")
⋮----
def _kr_base_code(ticker: str) -> str
⋮----
def _model_ticker_candidates(ticker: str) -> list[str]
⋮----
t = ticker.strip().upper()
out = [t]
⋮----
base = _kr_base_code(t)
⋮----
# preserve order while removing duplicates
seen: set[str] = set()
dedup: list[str] = []
⋮----
def _safe_ticker_for_filename(ticker: str) -> str
⋮----
def _xgb_unified_paths_for_region(region: str) -> tuple[Path, Path, Path | None, Path | None, Path | None, Path | None]
⋮----
artifacts = Path(__file__).resolve().parent / "artifacts"
prof = (os.getenv("SECTOR_MODEL_PROFILE") or "markets").strip().lower()
tag = ppo_tag_for_profile(prof, "us" if region == "us" else "kr")
⋮----
class _XgbMeanEnsembleBooster
⋮----
"""
    Mean prediction across several XGBoost JSON boosters (purged-CV fold models).

    Matches ``xgb_unified.backfill_unified_xgb_probabilities(..., mode="inference_full")``:
    live inference must not use only ``model_file`` (full-data retrain) when fold
    ensemble artifacts are present, or outputs diverge from OOF / SQLite backfill.
    """
⋮----
__slots__ = ("_boosters",)
⋮----
def __init__(self, boosters: list[Any])
⋮----
def predict(self, dmat: Any) -> Any
⋮----
stacked = np.vstack([np.asarray(b.predict(dmat), dtype=float) for b in self._boosters])
⋮----
def get_score(self, importance_type: str = "gain") -> dict[str, Any]
⋮----
def _resolved_artifact_path(artifacts: Path, rel: str) -> Path
⋮----
p = Path(rel.strip())
⋮----
def load_xgb_for_ticker(ticker: str) -> tuple[Any, Any | None, Any | None, Any | None, Any | None, list[str]]
⋮----
"""
    Load unified regional XGBoost Booster(s) + feature order meta.
    Region selection matches PPO (infer_ppo_market_region).

    When ``ensemble_models`` in the meta JSON lists fold boosters and all files exist,
    regression and (if present) fold quantile boosters are loaded as **means across folds**,
    consistent with ``xgb_unified.backfill_unified_xgb_probabilities(..., mode="inference_full")``.
    Otherwise falls back to ``model_file`` and path-based Q10/Q25/Q75/Q90 files.
    """
⋮----
region = infer_ppo_market_region(t)
⋮----
artifacts = _artifacts_dir()
⋮----
raw_meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
meta = raw_meta if isinstance(raw_meta, dict) else {}
⋮----
meta = {}
⋮----
model_file = str(meta.get("model_file") or "").strip()
resolved_model_path = _resolved_artifact_path(artifacts, model_file) if model_file else model_path
⋮----
resolved_model_path = artifacts / resolved_model_path
⋮----
ensemble_rel = [str(x).strip() for x in (meta.get("ensemble_models") or []) if str(x).strip()]
ensemble_paths = [_resolved_artifact_path(artifacts, rel) for rel in ensemble_rel]
use_ensemble = bool(ensemble_paths) and all(p.is_file() for p in ensemble_paths)
⋮----
sig_paths: list[Path] = list(ensemble_paths) if use_ensemble else [resolved_model_path]
⋮----
artifact_sig = "_".join(str(int(p.stat().st_mtime)) for p in sig_paths) + f"_{int(meta_path.stat().st_mtime)}"
⋮----
artifact_sig = "0_0"
cache_key = f"__XGB_REG__{region}__{artifact_sig}"
q10_key = f"__XGB_Q10__{region}__{artifact_sig}"
q25_key = f"__XGB_Q25__{region}__{artifact_sig}"
q75_key = f"__XGB_Q75__{region}__{artifact_sig}"
q90_key = f"__XGB_Q90__{region}__{artifact_sig}"
meta_key = f"__XGB_META__{region}__{artifact_sig}"
⋮----
import xgboost as xgb  # optional dependency
⋮----
cols = list(meta.get("feature_names") or [])
⋮----
fold_boosters: list[Any] = []
⋮----
b = xgb.Booster()
⋮----
reg: Any = _XgbMeanEnsembleBooster(fold_boosters)
⋮----
reg = xgb.Booster()
⋮----
q10_booster = None
q25_booster = None
q75_booster = None
q90_booster = None
⋮----
n_fold = len(ensemble_paths) if use_ensemble else 0
q10_rels = [str(x).strip() for x in (meta.get("ensemble_models_q10") or []) if str(x).strip()]
q90_rels = [str(x).strip() for x in (meta.get("ensemble_models_q90") or []) if str(x).strip()]
q10_ens_paths = [_resolved_artifact_path(artifacts, rel) for rel in q10_rels]
q90_ens_paths = [_resolved_artifact_path(artifacts, rel) for rel in q90_rels]
use_q_ensemble = (
⋮----
b10 = []
⋮----
q10_booster = _XgbMeanEnsembleBooster(b10)
⋮----
q10_booster = xgb.Booster()
⋮----
q25_booster = xgb.Booster()
⋮----
q75_booster = xgb.Booster()
⋮----
b90 = []
⋮----
q90_booster = _XgbMeanEnsembleBooster(b90)
⋮----
q90_booster = xgb.Booster()
⋮----
def load_xgb_metainfo_for_ticker(ticker: str) -> dict[str, Any]
⋮----
"""
    Return the unified XGB meta JSON dict for the ticker's region.
    Safe: returns {} on failure.
    """
⋮----
artifact_sig = str(int(meta_path.stat().st_mtime))
⋮----
artifact_sig = "0"
meta_key = f"__XGB_METAINFO__{region}__{artifact_sig}"
⋮----
meta = json.loads(meta_path.read_text(encoding="utf-8"))
⋮----
def _xgb_feature_columns_from_aligned(aligned: pd.DataFrame, allowlist: list[str] | None) -> list[str]
⋮----
exclude = {
⋮----
# News disabled
⋮----
def _norm_cdf(x: float) -> float
⋮----
# Abramowitz-Stegun approximation (good enough for UI probability mapping).
z = float(x)
t = 1.0 / (1.0 + 0.2316419 * abs(z))
d = 0.3989423 * np.exp(-z * z / 2.0)
p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))))
cdf = 1.0 - p
⋮----
def _xgb_sigma_from_meta(ticker: str) -> float | None
⋮----
meta = load_xgb_metainfo_for_ticker(ticker)
⋮----
sigma = float(meta.get("oof_residual_sigma", np.nan))
⋮----
"""
    Prefer dynamic spread (p90-p10) / (2 * z_0.9) when quantiles are valid;
    otherwise fall back to global OOF residual sigma from meta.
    """
⋮----
floor = float(meta.get("dynamic_sigma_floor", 1e-9))
⋮----
floor = 1e-9
⋮----
raw = (float(p90) - float(p10)) / float(P10_P90_WIDTH_Z)
⋮----
def _xgb_probability_from_distribution(mu: float, *, sigma: float | None, threshold: float) -> float
⋮----
"""
    Predict model-horizon forward return (continuous) with optional quantile interval, plus gain top features.
    Robust fallback: (0.0, None, None, []).
    """
⋮----
meta_inf = load_xgb_metainfo_for_ticker(ticker)
cols = _xgb_feature_columns_from_aligned(aligned, cols_all)
⋮----
last = aligned.iloc[-1]
# Enforce unified feature order; missing columns are filled with 0.0.
x = (
# Unified boosters are saved from numpy matrices, so they may not carry
# feature names. Keep the column order from meta, but avoid name checks.
dmat = xgb.DMatrix(x)
is_clf = str(meta_inf.get("model_type", "")).strip() == "binary_classification"
⋮----
margin = float(np.asarray(reg.predict(dmat), dtype=float).ravel()[0])
prob_pos = float(1.0 / (1.0 + np.exp(-np.clip(margin, -30.0, 30.0))))
score = reg.get_score(importance_type="gain") or {}
mapped: list[tuple[str, float]] = []
⋮----
name = k
⋮----
i = int(k[1:])
⋮----
name = cols_all[i]
⋮----
top = mapped[:3]
denom = sum(w for _n, w in top) or 1.0
imp = [FeatureImportanceItem(feature_name=n, weight=float(w / denom)) for n, w in top]
⋮----
target_scale = float(meta_inf.get("target_scale", 1.0)) or 1.0
⋮----
target_scale = 1.0
⋮----
mu = float(reg.predict(dmat)[0]) / target_scale
⋮----
p10 = float(q10.predict(dmat)[0]) / target_scale if q10 is not None else None
⋮----
p10 = None
⋮----
p25 = float(q25.predict(dmat)[0]) / target_scale if q25 is not None else None
⋮----
p25 = None
⋮----
p75 = float(q75.predict(dmat)[0]) / target_scale if q75 is not None else None
⋮----
p75 = None
⋮----
p90 = float(q90.predict(dmat)[0]) / target_scale if q90 is not None else None
⋮----
p90 = None
⋮----
sigma = _xgb_sigma_from_meta(ticker)
⋮----
p10 = p10 if p10 is not None else float(mu - 1.281552 * sigma)
p25 = p25 if p25 is not None else float(mu - 0.674490 * sigma)
p75 = p75 if p75 is not None else float(mu + 0.674490 * sigma)
p90 = p90 if p90 is not None else float(mu + 1.281552 * sigma)
⋮----
# Map f{idx} -> feature name if necessary.
⋮----
def _kr_market_symbols_and_meta(ticker: str) -> tuple[list[str], dict[str, Any]]
⋮----
"""
    Bare 6-digit KR codes: resolve KOSPI vs KOSDAQ first (Naver listing, then Yahoo search),
    then use that Yahoo symbol as the primary fetch target — not a blind .KS/.KQ ordering.
    """
⋮----
meta: dict[str, Any] = {}
⋮----
resolved = _resolve_kr_yahoo_symbol(base)
⋮----
def _market_symbol_candidates(ticker: str) -> list[str]
⋮----
def _artifacts_dir() -> Path
⋮----
def _ppo_model_path_for_region(region: str) -> Path
⋮----
fn = ppo_model_filename_for_profile(prof, "us" if region == "us" else "kr")
⋮----
def _r55_cache_key(region: str, model_path: Path) -> str
⋮----
"""Include file mtime so a retrained zip invalidates the in-process PPO cache."""
⋮----
mt = int(model_path.stat().st_mtime)
⋮----
mt = 0
⋮----
def _purge_stale_r55_cache(region: str, keep_key: str) -> None
⋮----
prefix = f"__R55_{region}__"
⋮----
"""Match observation vector to loaded policy: legacy K-dim or flattened frame-stack (N*K)."""
exp = int(model.observation_space.shape[0])
k = state_feature_dim()
stacks = infer_stack_size_from_obs_dim(exp, k)
⋮----
# Legacy PPO models (pre abs_* features and without balance ratio) used 24-dim obs.
⋮----
legacy_cols = list(LEGACY_STATE_COLUMNS_V1)
⋮----
legacy_cols = []
legacy_k = int(len(legacy_cols)) if legacy_cols else 0
legacy_stacks = infer_stack_size_from_obs_dim(exp, legacy_k) if legacy_k > 0 else None
⋮----
# Build legacy latest-row vector or legacy stacked obs.
⋮----
# Ensure required placeholders exist.
last = aligned.iloc[-1].copy()
⋮----
vec_legacy = last.reindex(legacy_cols).to_numpy(dtype=np.float32)
vec_legacy = np.nan_to_num(vec_legacy, nan=0.0, posinf=1.0, neginf=-1.0)
vec_legacy = np.clip(vec_legacy, -1.0, 1.0)
⋮----
# For legacy stacked policies, reuse the existing stack builder by temporarily projecting aligned to legacy cols.
proj = aligned.copy()
⋮----
# Build N×K by taking last N rows of legacy columns and flattening C-order.
ss = int(legacy_stacks)
tail = proj.iloc[-ss:][legacy_cols].to_numpy(dtype=np.float32)
tail = np.nan_to_num(tail, nan=0.0, posinf=1.0, neginf=-1.0)
tail = np.clip(tail, -1.0, 1.0)
⋮----
pad = ss - tail.shape[0]
first = tail[0:1, :] if tail.shape[0] else np.zeros((1, legacy_k), dtype=np.float32)
tail = np.vstack([np.repeat(first, pad, axis=0), tail])
flat = np.clip(tail.reshape(-1), -1.0, 1.0).astype(np.float32)
⋮----
flat = np.asarray(state, dtype=np.float32).reshape(-1)
⋮----
out = build_flat_stacked_observation(aligned, stacks)
⋮----
def load_model_for_ticker(ticker: str, explicit_path: str | None = None) -> PPO
⋮----
"""Load US55 or KR55 unified PPO from sector membership of the ticker."""
if PPO is None:  # pragma: no cover
⋮----
key = f"{ticker.upper()}::{explicit_path or ''}"
⋮----
p = Path(explicit_path)
⋮----
model = PPO.load(str(p))
⋮----
region = infer_ppo_market_region(ticker)
model_path = _ppo_model_path_for_region(region)
⋮----
label = ppo_model_filename_for_profile(prof, "us" if region == "us" else "kr")
⋮----
cache_key = _r55_cache_key(region, model_path)
⋮----
model = _MODEL_CACHE[cache_key]
⋮----
model = PPO.load(str(model_path))
⋮----
# Do not cache under per-ticker key: mtime-based region key must be the single source of truth
# after retraining, otherwise stale PPO instances would be returned forever.
⋮----
def _collect_latest_news(ticker: str) -> list[dict[str, Any]]
⋮----
# News features are disabled from the RL/XGB pipeline.
⋮----
def _build_news_feature_frame(ticker: str, model_name: str, ollama_url: str) -> pd.DataFrame
⋮----
# News features are disabled. Keep an empty frame for align_and_impute compatibility.
⋮----
def load_aligned_with_latest_xgb(ticker: str) -> tuple[pd.DataFrame, str]
⋮----
"""
    Full aligned daily feature frame with latest-row XGB-derived `xgb_prob_5d` on [-1, 1].
    Shared by legacy single-day inference and swing execution stacking.
    """
⋮----
fred_api_key = os.getenv("FRED_API_KEY")
fmp_api_key = os.getenv("FMP_API_KEY")
⋮----
ohlcv = None
last_err: Exception | None = None
chosen_symbol = t
⋮----
ohlcv = fetch_ohlcv_yf(sym, start, end)
chosen_symbol = sym
⋮----
last_err = exc
⋮----
tech = compute_technical_features(ohlcv)
macro = fetch_macro_fred(start, end, fred_api_key)
fund = fetch_fundamentals_fmp_or_mock(
news = _build_news_feature_frame(t, model_name="", ollama_url="")
⋮----
reg = infer_ppo_market_region(t)
bench_sym = "SPY" if reg == "us" else "^KS11"
bench = fetch_ohlcv_yf(bench_sym, start, end)
⋮----
bench = None
aligned = align_and_impute(
⋮----
meta_xgb = load_xgb_metainfo_for_ticker(t)
threshold = float(meta_xgb.get("probability_threshold", 0.005))
⋮----
threshold = 0.005
⋮----
meta_xgb = {}
⋮----
is_bin = str(meta_xgb.get("model_type", "")).strip() == "binary_classification"
⋮----
prob = float(np.clip(xgb_mu, 0.0, 1.0))
⋮----
eps = 1e-7
pc = float(np.clip(prob, eps, 1.0 - eps))
⋮----
prob = _xgb_probability_from_distribution(
⋮----
aligned = aligned.copy()
⋮----
asof = str(last["date"])
⋮----
def build_latest_state_vector(ticker: str) -> tuple[np.ndarray, str]
⋮----
"""
    Latest row only: length K = len(STATE_COLUMNS).

    Stacked N×K vectors for MlpPolicy are built in predict_v2 via _expand_state_for_model /
    build_flat_stacked_observation; do not use this helper for that path (no callers today).
    """
⋮----
vector = last[STATE_COLUMNS].to_numpy(dtype=np.float32)
vector = np.clip(vector, -1.0, 1.0)
⋮----
def _predict_action_with_probs(model: PPO, state: np.ndarray) -> tuple[int, str, dict[str, float], float]
⋮----
"""
    Return (action_index, action_label, prob_map, confidence).

    Continuous PPO models emit a direct buy-confidence score in [0, 1].
    Discrete legacy models fall back to softmax action probabilities.
    """
⋮----
arr = np.asarray(action, dtype=np.float32).reshape(-1)
conf = float(np.clip(arr[0], 0.0, 1.0)) if arr.size else 0.0
⋮----
conf = 0.0
idx = 2 if conf >= 0.5 else 0
label = _action_label(idx)
prob_map = {"sell": float(1.0 - conf), "hold": 0.0, "buy": float(conf)}
⋮----
arr = np.asarray(action).reshape(-1)
idx = int(arr[0]) if arr.size else 1
⋮----
idx = 1
idx = int(np.clip(idx, 0, 2))
⋮----
prob_map: dict[str, float] = {"sell": 0.0, "hold": 0.0, "buy": 0.0}
conf = 1.0 / 3.0
⋮----
dist = model.policy.get_distribution(obs_tensor)
probs = dist.distribution.probs.detach().cpu().numpy().reshape(-1)
⋮----
prob_map = {"sell": float(probs[0]), "hold": float(probs[1]), "buy": float(probs[2])}
conf = float(prob_map.get(label, float(np.max(probs))))
⋮----
prob_map = {"sell": 0.0, "hold": 1.0, "buy": 0.0}
conf = float(prob_map[label])
conf = float(np.clip(conf, 0.0, 1.0))
⋮----
@router.get("/api/predict/v2/{ticker}", response_model=PredictResponse)
def predict_v2(ticker: str)
⋮----
model = load_model_for_ticker(ticker=t)
⋮----
latest_price = None
⋮----
latest_price = float(last[price_col])
⋮----
xgb_meta = load_xgb_metainfo_for_ticker(t)
xgb_target_kind = str(xgb_meta.get("target_kind") or "") or None
xgb_benchmark_symbol = str(xgb_meta.get("benchmark_symbol") or "") or None
⋮----
xgb_horizon_days = int(xgb_meta.get("horizon_days"))
⋮----
xgb_horizon_days = None
⋮----
prob_threshold = float(xgb_meta.get("probability_threshold", 0.005))
⋮----
prob_threshold = 0.005
⋮----
is_bin_meta = str(xgb_meta.get("model_type", "")).strip() == "binary_classification"
⋮----
xgb_prob = float(np.clip(xgb_mu, 0.0, 1.0))
xgb_sigma = None
xgb_variance = None
prob_kind = "Pr(y=1)_binary_5d"
xgb_return_legacy = float(xgb_prob)
⋮----
xgb_sigma = _xgb_effective_sigma_for_probability(t, xgb_p10, xgb_p90)
xgb_variance = float(xgb_sigma * xgb_sigma) if xgb_sigma is not None else None
xgb_prob = _xgb_probability_from_distribution(xgb_mu, sigma=xgb_sigma, threshold=prob_threshold)
prob_kind = "p(target>=threshold)"
xgb_return_legacy = float(xgb_mu)
⋮----
state = last[STATE_COLUMNS].to_numpy(dtype=np.float32)
state = np.clip(state, -1.0, 1.0)
⋮----
state = _expand_state_for_model(model, state, t, aligned=aligned)
⋮----
feature_cutoff = str(aligned.iloc[-2]["date"]) if len(aligned) >= 2 else asof
⋮----
feature_cutoff = asof
⋮----
ppo_fn = ppo_model_filename_for_profile(prof, "us" if reg == "us" else "kr")
k_feat = state_feature_dim()
obs_exp = int(model.observation_space.shape[0])
stack_n = infer_stack_size_from_obs_dim(obs_exp, k_feat)
⋮----
stack_n = 1
⋮----
@router.get("/api/predict/kronos/{ticker}", response_model=KronosPredictResponse)
def predict_kronos(ticker: str)
⋮----
if KronosPredictor is None:  # pragma: no cover
⋮----
# Short pipeline: **15m** input (~N trading days), **1h** forecast horizons over `_KRONOS_SHORT_FORECAST_DAYS` trading days.
fetch_need = int(_KRONOS_SHORT_CONTEXT_TRADING_DAYS) * int(_KRONOS_SHORT_BPD_FETCH_CAP)
⋮----
steps_input = _bars_per_trading_day(ohlcv_short, fallback=26)
want = int(_KRONOS_SHORT_CONTEXT_TRADING_DAYS) * int(steps_input)
⋮----
ohlcv_short = ohlcv_short.tail(want)
⋮----
# Forecast horizon uses the same 15m session cadence as the input context.
steps_forecast = int(steps_input)
⋮----
ctx_len = int(len(ohlcv_short))
# Historic window for UI: hard-fixed last ~5 sessions at **15m** resolution.
hist_need = _KRONOS_HISTORY_DAYS * steps_input
hist = ohlcv_short.tail(min(hist_need + 1, len(ohlcv_short)))
hist_close = (hist["adj_close"] if "adj_close" in hist.columns else hist["close"]).astype(float)
history = [{"ts": pd.Timestamp(ts).to_pydatetime().isoformat(), "close": float(v)} for ts, v in hist_close.items()]
⋮----
predictor = KronosPredictor(
last_ts = pd.to_datetime(ohlcv_short.index[-1])
expected_pred_len = int(_KRONOS_SHORT_FORECAST_DAYS) * int(steps_forecast)
forecast_timestamps_dt = _generate_session_future_timestamps(
res = predictor.predict(
⋮----
cadence_min = int(pd.Series(pd.DatetimeIndex(ohlcv_short.index)).diff().dropna().median().total_seconds() / 60)
⋮----
cadence_min = None
⋮----
asof = pd.Timestamp(ohlcv_short.index[-1]).to_pydatetime().isoformat()
# Forecast timestamps align exactly with the session-aware timestamps fed to Kronos.
forecast_timestamps = [
⋮----
@router.get("/api/predict/kronos_5m_1d/{ticker}", response_model=KronosPredictResponse)
def predict_kronos_5m_1d(ticker: str)
⋮----
"""
    Ultra-short Kronos:
      - input: native 5m candles, last 22 trading days
      - forecast: next 1 trading day at the same 5m session cadence
      - chart: previous 3 trading days connected to the forecast from T
    """
⋮----
fetch_need = int(_KRONOS_5M_CONTEXT_TRADING_DAYS) * int(_KRONOS_5M_BPD_FETCH_CAP)
⋮----
steps_input = _bars_per_trading_day(ohlcv_5m, fallback=78)
want = int(_KRONOS_5M_CONTEXT_TRADING_DAYS) * int(steps_input)
⋮----
ohlcv_5m = ohlcv_5m.tail(want)
⋮----
ctx_len = int(len(ohlcv_5m))
hist_need = int(_KRONOS_5M_HISTORY_DAYS) * int(steps_input)
hist = ohlcv_5m.tail(min(hist_need + 1, len(ohlcv_5m)))
⋮----
last_ts = pd.to_datetime(ohlcv_5m.index[-1])
expected_pred_len = int(_KRONOS_5M_FORECAST_DAYS) * int(steps_forecast)
⋮----
cadence_min = int(pd.Series(pd.DatetimeIndex(ohlcv_5m.index)).diff().dropna().median().total_seconds() / 60)
⋮----
asof = pd.Timestamp(ohlcv_5m.index[-1]).to_pydatetime().isoformat()
⋮----
@router.get("/api/predict/kronos_2h_10d/{ticker}", response_model=KronosPredictResponse)
def predict_kronos_2h_10d(ticker: str)
⋮----
"""
    Longer horizon Kronos:
      - input: daily candles (1d)
      - context: last 63 daily bars
      - forecast: 20 trading days ahead at daily resolution (AR steps = 20)
      - model: Kronos-base (override via KRONOS_LONG_MODEL_ID)
      - samples: base * multiplier (default 2.5x, override via KRONOS_LONG_SAMPLE_MULT)
    """
⋮----
need = int(_KRONOS_LONG_DAILY_CONTEXT_BARS)
⋮----
steps_per_day = 1
# Historic window for UI: hard-fixed T-5D .. T using actual trading bars/day.
hist_need = int(_KRONOS_LONG_HISTORY_DAYS_UI) * steps_per_day
hist = ohlcv_1d.tail(hist_need + 1)  # include T
⋮----
# Forecast length is hard-fixed by trading days, not 24h calendar hours.
base_samples = int(os.getenv("KRONOS_SAMPLE_COUNT", "30"))
long_samples = max(1, min(200, int(round(base_samples * float(_KRONOS_LONG_SAMPLE_MULT)))))
⋮----
res = predictor.predict(ohlcv_1d, ticker=t)
⋮----
cadence_min = int(pd.Series(pd.DatetimeIndex(ohlcv_1d.index)).diff().dropna().median().total_seconds() / 60)
⋮----
asof = pd.Timestamp(ohlcv_1d.index[-1]).to_pydatetime().isoformat()
last_ts = pd.to_datetime(ohlcv_1d.index[-1])
step = pd.Timedelta(days=1)
⋮----
@router.get("/api/debug/kronos/compare/{ticker}", response_model=list[KronosCandleCompareSummary])
def debug_compare_kronos_inputs(ticker: str, n_tail: int = 200)
⋮----
"""
    Compare 'true' Yahoo Chart candles vs what Kronos would consume (tail window).
    This is meant to diagnose timestamp/value drift, especially on KR/KQ symbols.
    """
⋮----
n = max(50, min(int(n_tail), 2000))
⋮----
def _compare_for(interval: str, range_param: str, expected_delta: pd.Timedelta, context_need: int) -> KronosCandleCompareSummary
⋮----
true_df = None
⋮----
df = fetch_ohlcv_yahoo_chart_with_fallback(sym, interval=interval, range_params=[range_param])
⋮----
true_df = df
⋮----
# This is the exact slice Kronos uses as input.
input_df = true_df.sort_index().tail(context_need)
⋮----
true_close = true_df["close"].astype(float)
input_close = input_df["close"].astype(float)
⋮----
# Align by exact timestamps (UTC-aware); compute diffs on overlapping points.
aligned = pd.DataFrame({"true": true_close, "input": input_close}).dropna()
# Note: since input is a tail of true, overlap is essentially input rows; keep generic.
tail = aligned.tail(n)
diffs = (tail["true"] - tail["input"]).abs()
sample = []
⋮----
out: list[KronosCandleCompareSummary] = []
⋮----
# Standalone server mode support.
````

## File: backend/ml/kr300_router.py
````python
"""Expose GET /api/predict/kr300 using KR artifacts under prediction/artifacts/kr."""
⋮----
_REPO_ROOT = Path(__file__).resolve().parents[2]
_PRED_ROOT = _REPO_ROOT / "prediction"
⋮----
sp = str(_p)
⋮----
router = APIRouter(tags=["kr300-predict"])
⋮----
_predict_ticker = None
⋮----
def _get_predict()
⋮----
from predict import predict_ticker as pt  # type: ignore[import-untyped]
⋮----
_predict_ticker = pt
⋮----
resp = _get_predict()(ticker, as_of_date, market="kr")
````

## File: backend/ml/kronos_official/__init__.py
````python
__all__ = ["KronosTokenizer", "Kronos", "KronosPredictor"]
````

## File: backend/ml/kronos_official/kronos.py
````python
from .module import *  # upstream design: exports nn, F, Transformer blocks, etc.
⋮----
class KronosTokenizer(nn.Module, PyTorchModelHubMixin)
⋮----
"""
    Vendored from `shiyu-coder/Kronos` (model/kronos.py), with import-path fixes for this repo.
    """
⋮----
def forward(self, x)
⋮----
z = self.embed(x)
⋮----
z = layer(z)
⋮----
z = self.quant_embed(z)
⋮----
quantized_pre = quantized[:, :, : self.s1_bits]
z_pre = self.post_quant_embed_pre(quantized_pre)
⋮----
z = self.post_quant_embed(quantized)
⋮----
z_pre = layer(z_pre)
z_pre = self.head(z_pre)
⋮----
z = self.head(z)
⋮----
def indices_to_bits(self, x, half=False)
⋮----
x1 = x[0]
x2 = x[1]
mask = 2 ** torch.arange(self.codebook_dim // 2, device=x1.device, dtype=torch.long)
x1 = (x1.unsqueeze(-1) & mask) != 0
x2 = (x2.unsqueeze(-1) & mask) != 0
x = torch.cat([x1, x2], dim=-1)
⋮----
mask = 2 ** torch.arange(self.codebook_dim, device=x.device, dtype=torch.long)
x = (x.unsqueeze(-1) & mask) != 0
⋮----
x = x.float() * 2 - 1
q_scale = 1.0 / (self.codebook_dim**0.5)
x = x * q_scale
⋮----
def encode(self, x, half=False)
⋮----
def decode(self, x, half=False)
⋮----
quantized = self.indices_to_bits(x, half)
⋮----
class Kronos(nn.Module, PyTorchModelHubMixin)
⋮----
def _init_weights(self, module)
⋮----
def forward(self, s1_ids, s2_ids, stamp=None, padding_mask=None, use_teacher_forcing=False, s1_targets=None)
⋮----
x = self.embedding([s1_ids, s2_ids])
⋮----
time_embedding = self.time_emb(stamp)
x = x + time_embedding
x = self.token_drop(x)
⋮----
x = layer(x, key_padding_mask=padding_mask)
⋮----
x = self.norm(x)
⋮----
s1_logits = self.head(x)
⋮----
sibling_embed = self.embedding.emb_s1(s1_targets)
⋮----
s1_probs = F.softmax(s1_logits.detach(), dim=-1)
sample_s1_ids = torch.multinomial(s1_probs.view(-1, self.s1_vocab_size), 1).view(s1_ids.shape)
sibling_embed = self.embedding.emb_s1(sample_s1_ids)
⋮----
x2 = self.dep_layer(x, sibling_embed, key_padding_mask=padding_mask)
s2_logits = self.head.cond_forward(x2)
⋮----
def decode_s1(self, s1_ids, s2_ids, stamp=None, padding_mask=None)
⋮----
def decode_s2(self, context, s1_ids, padding_mask=None)
⋮----
sibling_embed = self.embedding.emb_s1(s1_ids)
x2 = self.dep_layer(context, sibling_embed, key_padding_mask=padding_mask)
⋮----
def top_k_top_p_filtering(logits, top_k: int = 0, top_p: float = 1.0, filter_value: float = -float("Inf"), min_tokens_to_keep: int = 1)
⋮----
top_k = min(max(top_k, min_tokens_to_keep), logits.size(-1))
indices_to_remove = logits < torch.topk(logits, top_k)[0][..., -1, None]
⋮----
cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
⋮----
sorted_indices_to_remove = cumulative_probs > top_p
⋮----
indices_to_remove = sorted_indices_to_remove.scatter(1, sorted_indices, sorted_indices_to_remove)
⋮----
def sample_from_logits(logits, temperature=1.0, top_k=None, top_p=None, sample_logits=True)
⋮----
logits = logits / temperature
⋮----
logits = top_k_top_p_filtering(logits, top_k=top_k, top_p=top_p)
⋮----
probs = F.softmax(logits, dim=-1)
⋮----
x = torch.multinomial(probs, num_samples=1)
⋮----
"""
    Vendored from upstream. This repo adds `return_samples` so we can build a fan chart
    from multiple forecast paths instead of averaging them inside the generator.
    """
⋮----
x = torch.clip(x, -clip, clip)
⋮----
device = x.device
x = x.unsqueeze(1).repeat(1, sample_count, 1, 1).reshape(-1, x.size(1), x.size(2)).to(device)
x_stamp = x_stamp.unsqueeze(1).repeat(1, sample_count, 1, 1).reshape(-1, x_stamp.size(1), x_stamp.size(2)).to(device)
y_stamp = y_stamp.unsqueeze(1).repeat(1, sample_count, 1, 1).reshape(-1, y_stamp.size(1), y_stamp.size(2)).to(device)
⋮----
x_token = tokenizer.encode(x, half=True)
⋮----
initial_seq_len = x.size(1)
batch_size = x_token[0].size(0)
total_seq_len = initial_seq_len + pred_len
full_stamp = torch.cat([x_stamp, y_stamp], dim=1)
⋮----
generated_pre = x_token[0].new_empty(batch_size, pred_len)
generated_post = x_token[1].new_empty(batch_size, pred_len)
⋮----
pre_buffer = x_token[0].new_zeros(batch_size, max_context)
post_buffer = x_token[1].new_zeros(batch_size, max_context)
buffer_len = min(initial_seq_len, max_context)
⋮----
start_idx = max(0, initial_seq_len - max_context)
⋮----
ran = trange if verbose else range
⋮----
current_seq_len = initial_seq_len + i
window_len = min(current_seq_len, max_context)
⋮----
input_tokens = [pre_buffer[:, :window_len], post_buffer[:, :window_len]]
⋮----
input_tokens = [pre_buffer, post_buffer]
⋮----
context_end = current_seq_len
context_start = max(0, context_end - max_context)
current_stamp = full_stamp[:, context_start:context_end, :].contiguous()
⋮----
s1_logits = s1_logits[:, -1, :]
sample_pre = sample_from_logits(s1_logits, temperature=T, top_k=top_k, top_p=top_p, sample_logits=True)
⋮----
s2_logits = model.decode_s2(context, sample_pre)
s2_logits = s2_logits[:, -1, :]
sample_post = sample_from_logits(s2_logits, temperature=T, top_k=top_k, top_p=top_p, sample_logits=True)
⋮----
full_pre = torch.cat([x_token[0], generated_pre], dim=1)
full_post = torch.cat([x_token[1], generated_post], dim=1)
⋮----
context_start = max(0, total_seq_len - max_context)
input_tokens = [full_pre[:, context_start:total_seq_len].contiguous(), full_post[:, context_start:total_seq_len].contiguous()]
z = tokenizer.decode(input_tokens, half=True)
z = z.reshape(-1, sample_count, z.size(1), z.size(2))  # (B, S, T, F)
preds = z.cpu().numpy()
⋮----
def calc_time_stamps(x_timestamp)
⋮----
time_df = pd.DataFrame()
⋮----
class KronosPredictor
⋮----
def __init__(self, model, tokenizer, device=None, max_context=512, clip=5)
⋮----
device = "cuda:0"
⋮----
device = "mps"
⋮----
device = "cpu"
⋮----
# Inference-only usage in this repo: ensure eval mode so attention dropout is disabled.
# Some HF configs may set dropout fields to None; leaving the model in train mode can
# propagate None into dropout paths inside scaled_dot_product_attention.
⋮----
def generate(self, x, x_stamp, y_stamp, pred_len, T, top_k, top_p, sample_count, verbose, *, return_samples: bool = False)
⋮----
x_tensor = torch.from_numpy(np.array(x).astype(np.float32)).to(self.device)
x_stamp_tensor = torch.from_numpy(np.array(x_stamp).astype(np.float32)).to(self.device)
y_stamp_tensor = torch.from_numpy(np.array(y_stamp).astype(np.float32)).to(self.device)
⋮----
preds = auto_regressive_inference(
⋮----
def predict(self, df, x_timestamp, y_timestamp, pred_len, T=1.0, top_k=0, top_p=0.9, sample_count=1, verbose=True, *, return_samples: bool = False)
⋮----
df = df.copy()
⋮----
x_time_df = calc_time_stamps(x_timestamp)
y_time_df = calc_time_stamps(y_timestamp)
⋮----
x = df[self.price_cols + [self.vol_col, self.amt_vol]].values.astype(np.float32)
x_stamp = x_time_df.values.astype(np.float32)
y_stamp = y_time_df.values.astype(np.float32)
⋮----
x = (x - x_mean) / (x_std + 1e-5)
x = np.clip(x, -self.clip, self.clip)
⋮----
x = x[np.newaxis, :]
x_stamp = x_stamp[np.newaxis, :]
y_stamp = y_stamp[np.newaxis, :]
⋮----
preds = self.generate(x, x_stamp, y_stamp, pred_len, T, top_k, top_p, sample_count, verbose, return_samples=return_samples)
⋮----
preds = preds.squeeze(0)  # (S, pred_len, F)
preds = preds * (x_std + 1e-5) + x_mean
⋮----
preds = preds.squeeze(0)
⋮----
pred_df = pd.DataFrame(preds, columns=self.price_cols + [self.vol_col, self.amt_vol], index=y_timestamp)
````

## File: backend/ml/kronos_official/module.py
````python
class DifferentiableEntropyFunction(Function)
⋮----
@staticmethod
    def forward(ctx, zq, basis, K, eps)
⋮----
zb = (zq + 1) / 2
zi = ((zb * basis).sum(-1)).to(torch.int64)
cnt = torch.scatter_reduce(
prob = (cnt + eps) / (cnt + eps).sum()
H = -(prob * torch.log(prob)).sum()
⋮----
@staticmethod
    def backward(ctx, grad_output)
⋮----
grad_array = -grad_output * (torch.log(prob) + 1) / zi.numel() / ctx.K
reord_grad = grad_array[zi.flatten()].reshape(zi.shape)
grad_input = reord_grad.unsqueeze(-1) * zq
⋮----
def codebook_entropy(zq, basis, K, eps=1e-4)
⋮----
class BinarySphericalQuantizer(nn.Module)
⋮----
"""
        Paper link: https://arxiv.org/pdf/2406.07548.pdf
        Here we use the official implementation of the BinarySphericalQuantizer.
        """
⋮----
self.beta = beta  # loss weight for commit loss
self.gamma0 = gamma0  # loss weight for entropy penalty
self.gamma = gamma  # loss weight for entropy penalty
self.zeta = zeta  # loss weight for entire entropy penalty
⋮----
# we only need to keep the codebook portion up to the group size
# because we approximate the H loss with this subcode
group_codes = torch.arange(2**self.group_size)
group_codebook = self.indexes_to_codes(group_codes).float()[:, -group_size:]
⋮----
self.soft_entropy = soft_entropy  # soft_entropy: Sec 3.2 of https://arxiv.org/pdf/1911.05894.pdf
⋮----
def quantize(self, z)
⋮----
zhat = torch.where(
⋮----
def forward(self, z, collect_metrics=True)
⋮----
zq = self.quantize(z)
⋮----
q_scale = 1.0 / (self.embed_dim**0.5) if self.l2_norm else 1.0
⋮----
zq = zq * q_scale
⋮----
indices = self.codes_to_indexes(zq.detach())
group_indices = self.codes_to_group_indexes(zq.detach())
⋮----
used_codes = torch.unique(indices, return_counts=False)
⋮----
used_codes = None
⋮----
entropy_penalty = self.gamma0 * persample_entropy - self.gamma * cb_entropy
⋮----
zb_by_sample = ((zq + 1) / 2).reshape(z.shape[0], -1, z.shape[-1]).to(torch.float32)
persample_entropy = self.get_hard_per_sample_entropy(zb_by_sample)
cb_entropy = codebook_entropy(zq, self.basis, self.embed_dim)
⋮----
# commit loss
commit_loss = self.beta * torch.mean(((zq.detach() - z) ** 2).sum(dim=-1))
⋮----
def soft_entropy_loss(self, z)
⋮----
# if we divide the code in subgroups of size group_size, the codebook will be of size 2 ** group_size
# the sub-code is the last group_size bits of the full code
group_code_book = self.group_codebook / (self.embed_dim**0.5 if self.l2_norm else 1)
divided_z = rearrange(z, "... (g c) -> ... g c", c=self.group_size)
⋮----
# we calculate the distance between the divided_z and the codebook for each subgroup
distance = -2 * torch.einsum("... g c, d c ->... g d", divided_z, group_code_book)
prob = (-distance * self.inv_temperature).softmax(dim=-1)
⋮----
p = torch.sigmoid(-4 * z / (self.embed_dim**0.5) * self.inv_temperature)
⋮----
p = torch.sigmoid(-4 * z * self.inv_temperature)
prob = torch.stack([p, 1 - p], dim=-1)
per_sample_entropy = self.get_entropy(prob, dim=-1, normalize=False).sum(dim=-1).mean()
⋮----
# macro average of the probability of each subgroup
avg_prob = reduce(prob, "... g d ->g d", "mean")
codebook_entropy = self.get_entropy(avg_prob, dim=-1, normalize=False)
⋮----
# the approximation of the entropy is the sum of the entropy of each subgroup
⋮----
def get_hard_per_sample_entropy(self, zb_by_sample)
⋮----
probs_per_dim = zb_by_sample.sum(1) / zb_by_sample.shape[1]
persample_entropy = -probs_per_dim * torch.log(probs_per_dim + 1e-8) - (1 - probs_per_dim) * torch.log(1 - probs_per_dim + 1e-8)
persample_entropy = persample_entropy.sum(-1)
⋮----
def codes_to_indexes(self, zhat)
⋮----
"""Converts a `code` to an index in the codebook.
        Args:
            zhat: A tensor of shape (B, ..., C) containing the codes. must be in {-1, 1}
        """
⋮----
def codes_to_group_indexes(self, zhat)
⋮----
"""Converts a `code` to a list of indexes (in groups) in the codebook.
        Args:
            zhat: A tensor of shape (B, ..., C) containing the codes. must be in {-1, 1}
        """
zhat_in_group = rearrange(zhat, "b ... (g c) -> b ... g c", c=self.group_size)
⋮----
def indexes_to_codes(self, indices)
⋮----
"""Inverse of `indexes_to_codes`."""
indices = indices.unsqueeze(-1)
codes_non_centered = torch.remainder(torch.floor_divide(indices, self.basis), 2)
⋮----
def group_indexes_to_codes(self, group_indices)
⋮----
"""Inverse of `group_indexes_to_codes`."""
group_indices = group_indices.unsqueeze(-1)
codes_non_centered = torch.remainder(torch.floor_divide(group_indices, self.group_basis), 2)
codes_non_centered = rearrange(codes_non_centered, "b ... g c -> b ... (g c)")
⋮----
def get_entropy(self, count, dim=-1, eps=1e-4, normalize=True)
⋮----
probs = (count + eps) / (count + eps).sum(dim=dim, keepdim=True)
⋮----
probs = count
H = -(probs * torch.log(probs + 1e-8)).sum(dim=dim)
⋮----
def get_group_codebook_entry(self, group_indices)
⋮----
z_q = self.group_indexes_to_codes(group_indices)
⋮----
z_q = z_q * q_scale
⋮----
z_q = rearrange(z_q, "b (h w) c -> b c h w", h=h)
⋮----
def get_codebook_entry(self, indices)
⋮----
z_q = self.indexes_to_codes(indices)
⋮----
class BSQuantizer(nn.Module)
⋮----
def __init__(self, s1_bits, s2_bits, beta, gamma0, gamma, zeta, group_size)
⋮----
def bits_to_indices(self, bits)
⋮----
bits = (bits >= 0).to(torch.long)
indices = 2 ** torch.arange(0, bits.shape[-1], 1, dtype=torch.long, device=bits.device)
⋮----
def forward(self, z, half=False, collect_metrics=True)
⋮----
z = F.normalize(z, dim=-1)
⋮----
q_pre = quantized[:, :, : self.s1_bits]
q_post = quantized[:, :, self.s1_bits :]
z_indices = [self.bits_to_indices(q_pre), self.bits_to_indices(q_post)]
⋮----
z_indices = self.bits_to_indices(quantized)
⋮----
class RMSNorm(torch.nn.Module)
⋮----
def __init__(self, dim: int, eps: float = 1e-5)
⋮----
def _norm(self, x)
⋮----
def forward(self, x)
⋮----
output = self._norm(x.float()).type_as(x)
⋮----
class FeedForward(nn.Module)
⋮----
def __init__(self, d_model, ff_dim, ffn_dropout_p=0.0)
⋮----
class RotaryPositionalEmbedding(nn.Module)
⋮----
def __init__(self, dim)
⋮----
inv_freq = 1.0 / (10000 ** (torch.arange(0, dim, 2).float() / dim))
⋮----
def _update_cos_sin_cache(self, x, seq_len)
⋮----
cache_ok = (
⋮----
# Build local tensors first. FastAPI can run multiple Kronos requests
# concurrently with different sequence lengths; returning local tensors
# avoids a shared mutable cache being observed half-updated.
t = torch.arange(seq_len, device=x.device).type_as(self.inv_freq)
freqs = torch.einsum("i,j->ij", t, self.inv_freq)
emb = torch.cat((freqs, freqs), dim=-1).to(x.device)
cos = emb.cos()[None, None, :, :]
sin = emb.sin()[None, None, :, :]
⋮----
def forward(self, q, k)
⋮----
# NOTE:
# In cross-attention, query length (q_len) can differ from key length (k_len).
# Upstream RoPE code assumed q_len == k_len and used a single (cos, sin) cache,
# which can trigger tensor size mismatches like:
#   "The size of tensor a (513) must match the size of tensor b (2016) ..."
q_len = int(q.shape[-2])
k_len = int(k.shape[-2])
seq_len = max(q_len, k_len)
⋮----
cos_q = cos[:, :, :q_len, :]
sin_q = sin[:, :, :q_len, :]
cos_k = cos[:, :, :k_len, :]
sin_k = sin[:, :, :k_len, :]
q_out = (q * cos_q) + (self._rotate_half(q) * sin_q)
k_out = (k * cos_k) + (self._rotate_half(k) * sin_k)
⋮----
def _rotate_half(self, x)
⋮----
class MultiHeadAttentionWithRoPE(nn.Module)
⋮----
def __init__(self, d_model, n_heads, attn_dropout_p=0.0, resid_dropout_p=0.0)
⋮----
def forward(self, x, key_padding_mask=None)
⋮----
q = self.q_proj(x).view(batch_size, seq_len, self.n_heads, self.head_dim).transpose(1, 2)
k = self.k_proj(x).view(batch_size, seq_len, self.n_heads, self.head_dim).transpose(1, 2)
v = self.v_proj(x).view(batch_size, seq_len, self.n_heads, self.head_dim).transpose(1, 2)
⋮----
attn_mask = key_padding_mask.unsqueeze(1).unsqueeze(2)
attn_mask = attn_mask.expand(-1, self.n_heads, seq_len, -1)
⋮----
attn_mask = None
⋮----
attn_output = F.scaled_dot_product_attention(
⋮----
attn_output = attn_output.transpose(1, 2).contiguous().view(batch_size, seq_len, self.d_model)
⋮----
class MultiHeadCrossAttentionWithRoPE(nn.Module)
⋮----
def __init__(self, d_model, n_heads, attn_dropout_p=0.0, resid_dropout=0.0)
⋮----
def forward(self, query, key, value, key_padding_mask=None)
⋮----
q = self.q_proj(query).view(batch_size, q_len, self.n_heads, self.head_dim).transpose(1, 2)
k = self.k_proj(key).view(batch_size, seq_len, self.n_heads, self.head_dim).transpose(1, 2)
v = self.v_proj(value).view(batch_size, seq_len, self.n_heads, self.head_dim).transpose(1, 2)
⋮----
attn_mask = attn_mask.expand(-1, self.n_heads, q_len, -1)
⋮----
is_causal_flag = self.training
⋮----
attn_output = attn_output.transpose(1, 2).contiguous().view(batch_size, q_len, self.d_model)
⋮----
class HierarchicalEmbedding(nn.Module)
⋮----
def __init__(self, s1_bits, s2_bits, d_model=256)
⋮----
vocab_s1 = 2**s1_bits
vocab_s2 = 2**s2_bits
⋮----
def split_token(self, token_ids: torch.Tensor, s2_bits: int)
⋮----
t = token_ids.long()
mask = (1 << s2_bits) - 1
s2_ids = t & mask
s1_ids = t >> s2_bits
⋮----
def forward(self, token_ids)
⋮----
s1_emb = self.emb_s1(s1_ids) * math.sqrt(self.d_model)
s2_emb = self.emb_s2(s2_ids) * math.sqrt(self.d_model)
⋮----
class DependencyAwareLayer(nn.Module)
⋮----
def __init__(self, d_model, n_heads=4, attn_dropout_p=0.0, resid_dropout=0.0)
⋮----
def forward(self, hidden_states, sibling_embed, key_padding_mask=None)
⋮----
attn_out = self.cross_attn(query=sibling_embed, key=hidden_states, value=hidden_states, key_padding_mask=key_padding_mask)
⋮----
class TransformerBlock(nn.Module)
⋮----
def __init__(self, d_model, n_heads, ff_dim=1024, ffn_dropout_p=0.0, attn_dropout_p=0.0, resid_dropout_p=0.0)
⋮----
residual = x
x = self.norm1(x)
attn_out = self.self_attn(x, key_padding_mask=key_padding_mask)
x = residual + attn_out
⋮----
x = self.norm2(x)
ffn_out = self.ffn(x)
x = residual + ffn_out
⋮----
class DualHead(nn.Module)
⋮----
def __init__(self, s1_bits, s2_bits, d_model)
⋮----
def compute_loss(self, s1_logits, s2_logits, s1_targets, s2_targets, padding_mask=None)
⋮----
valid_mask = padding_mask == 0
s1_logits = s1_logits[valid_mask]
s2_logits = s2_logits[valid_mask]
s1_targets = s1_targets[valid_mask]
s2_targets = s2_targets[valid_mask]
ce_s1 = F.cross_entropy(s1_logits, s1_targets)
ce_s2 = F.cross_entropy(s2_logits, s2_targets)
⋮----
ce_s1 = F.cross_entropy(s1_logits.reshape(-1, self.vocab_s1), s1_targets.reshape(-1))
ce_s2 = F.cross_entropy(s2_logits.reshape(-1, self.vocab_s2), s2_targets.reshape(-1))
ce_loss = (ce_s1 + ce_s2) / 2
⋮----
def cond_forward(self, x2)
⋮----
class FixedEmbedding(nn.Module)
⋮----
def __init__(self, c_in, d_model)
⋮----
w = torch.zeros(c_in, d_model).float()
⋮----
position = torch.arange(0, c_in).float().unsqueeze(1)
div_term = (torch.arange(0, d_model, 2).float() * -(math.log(10000.0) / d_model)).exp()
⋮----
class TemporalEmbedding(nn.Module)
⋮----
def __init__(self, d_model, learn_pe)
⋮----
minute_size = 60
hour_size = 24
weekday_size = 7
day_size = 32
month_size = 13
⋮----
Embed = FixedEmbedding if not learn_pe else nn.Embedding
⋮----
x = x.long()
⋮----
minute_x = self.minute_embed(x[:, :, 0])
hour_x = self.hour_embed(x[:, :, 1])
weekday_x = self.weekday_embed(x[:, :, 2])
day_x = self.day_embed(x[:, :, 3])
month_x = self.month_embed(x[:, :, 4])
````

## File: backend/ml/kronos_predictor.py
````python
# Official implementation vendored from shiyu-coder/Kronos
⋮----
REAL_MODEL_LOADED = True
⋮----
REAL_MODEL_LOADED = False
⋮----
_CORE_LOCK = threading.Lock()
_CORE_CACHE: dict[tuple[str, str, str, int], KronosCorePredictor] = {}
_CORE_ERR_CACHE: dict[tuple[str, str, str, int], Exception] = {}
⋮----
# Cache the last few inference results to keep UI responsive.
# Keyed by (ticker, asof_ts, pred_len, sample_count, context_length, model_id, tokenizer_id, top_p, temperature, device).
# IMPORTANT: include ticker to avoid cross-ticker cache collisions.
_PRED_CACHE: dict[Tuple[str, str, int, int, int, str, str, float, float, str], Tuple[float, Dict[str, Any]]] = {}
_PRED_CACHE_TTL_SEC = float(os.getenv("KRONOS_PRED_CACHE_TTL_SEC", "300"))
⋮----
def _infer_market_tz(ticker: str) -> str
⋮----
"""
    Kronos official TemporalEmbedding is sensitive to intraday seasonality (hour/minute).
    We must feed timestamps in the exchange's local timezone, not UTC.
    """
t = (ticker or "").strip().upper()
# KR: Yahoo uses .KS/.KQ; UI may also pass bare 6-digit codes.
⋮----
# Default to US equities timezone for everything else.
⋮----
def _ensure_tz_aware(idx: pd.DatetimeIndex) -> pd.DatetimeIndex
⋮----
di = pd.DatetimeIndex(pd.to_datetime(idx))
⋮----
# Our fetch pipeline typically returns UTC-aware timestamps (Yahoo chart).
# If a caller passes naive timestamps, assume UTC to avoid local-machine ambiguity.
di = di.tz_localize("UTC")
⋮----
tz = _infer_market_tz(ticker)
x_utc = _ensure_tz_aware(x_idx)
x_local = x_utc.tz_convert(tz)
⋮----
y_di = pd.DatetimeIndex(pd.to_datetime(y_idx))
⋮----
y_di = y_di.tz_localize(x_utc.tz or "UTC")
y_local = y_di.tz_convert(tz)
⋮----
# Pandas Series with datetime64[ns, tz] so `.dt` works in official predictor.
⋮----
def _default_device() -> str
⋮----
forced = os.getenv("KRONOS_DEVICE", "").strip()
⋮----
"""
    Load Kronos tokenizer+model once per (model, tokenizer, device, max_context).
    This is critical; loading from HF can take minutes on first run.
    """
⋮----
tok_id = (tokenizer_id or os.getenv("KRONOS_TOKENIZER_ID", "NeoQuasar/Kronos-Tokenizer-2k")).strip()
mod_id = (model_id or os.getenv("KRONOS_MODEL_ID", "NeoQuasar/Kronos-mini")).strip()
dev = (device or _default_device()).strip()
⋮----
# Context-window safety: some Kronos pairs have an effective context < 2048 (e.g. 2036).
# Choose a conservative default based on the configured tokenizer/model.
⋮----
use_2k = ("2k" in tok_id.lower()) or ("2k" in mod_id.lower()) or ("kronos-mini" in mod_id.lower()) or ("kronos-base" in mod_id.lower())
default_ctx = 2036 if use_2k else 512
requested_ctx = int(os.getenv("KRONOS_MAX_CONTEXT", str(default_ctx)))
ctx = min(int(default_ctx), int(requested_ctx)) if requested_ctx > 0 else int(default_ctx)
⋮----
ctx = int(max_context)
⋮----
key = (mod_id, tok_id, dev, int(ctx))
hit = _CORE_CACHE.get(key)
⋮----
hit2 = _CORE_CACHE.get(key)
⋮----
tokenizer = KronosTokenizer.from_pretrained(tok_id)
model = Kronos.from_pretrained(mod_id)
core = KronosCorePredictor(model, tokenizer, device=dev, max_context=int(ctx))
⋮----
except Exception as e:  # pragma: no cover
⋮----
def _prewarm_core() -> None:  # pragma: no cover
⋮----
"""
    Best-effort prewarm so first user request isn't dominated by HF download/init.
    Controlled by KRONOS_PREWARM (default: on).
    """
⋮----
# Ignore; runtime path will surface real error if needed.
⋮----
anchor = float(last_price)
⋮----
final_paths = np.asarray(close_paths, dtype=float)[:, -1]
final_paths = final_paths[np.isfinite(final_paths)]
upside_ratio = float(np.mean(final_paths > anchor)) if final_paths.size else None
⋮----
class KronosPredictorWrapper
⋮----
# Default: shorter horizon for speed/UX.
⋮----
# User can override without code changes.
# Default is conservative because real Kronos inference is expensive on CPU.
⋮----
# Default sampling params tuned for forecasting stability:
# if env vars are not set, use a slightly more deterministic setup.
⋮----
# Implementation of the predict method
# Ensure ohlcv has lowercase columns for the predictor
df = ohlcv.copy()
⋮----
df = df.sort_index()
⋮----
# We need 'close' and 'open' etc.
# inference_api.py passes a df with 'adj_close' usually, let's map it
⋮----
# Enforce context window (mini default max_context 2048)
⋮----
df = df.tail(int(self.context_length))
⋮----
target_len = self.prediction_length
kronos_err: str | None = None
⋮----
# Prepare timestamps for the predictor (match input cadence)
idx = _ensure_tz_aware(pd.DatetimeIndex(pd.to_datetime(df.index)))
last_dt = idx[-1]
⋮----
future_dates = list(pd.DatetimeIndex(pd.to_datetime(forecast_timestamps)))
⋮----
future_dates = [last_dt + forecast_step * (i + 1) for i in range(target_len)]
⋮----
inferred = pd.infer_freq(idx)
⋮----
step = pd.tseries.frequencies.to_offset(inferred)
⋮----
deltas = pd.Series(idx).diff().dropna()
step = deltas.median() if not deltas.empty else pd.Timedelta(hours=6)
⋮----
step = pd.Timedelta(hours=6)
future_dates = [last_dt + (step * (i + 1)) for i in range(target_len)]
# Feed **local exchange time** into TemporalEmbedding, not UTC.
⋮----
model_id = (self.model_id_override or os.getenv("KRONOS_MODEL_ID", "NeoQuasar/Kronos-mini")).strip()
tokenizer_id = (self.tokenizer_id_override or os.getenv("KRONOS_TOKENIZER_ID", "NeoQuasar/Kronos-Tokenizer-2k")).strip()
device = str(getattr(self.predictor, "device", _default_device()))
⋮----
fc_step_repr = f"explicit:{future_dates[0]}:{future_dates[-1]}:{len(future_dates)}"
⋮----
fc_step_repr = repr(forecast_step) if forecast_step is not None else "infer_step"
cache_key = (
now = time.time()
hit = _PRED_CACHE.get(cache_key)
⋮----
# Official KronosPredictor can generate multiple paths if we keep samples.
# return shape: (sample_count, pred_len, feat) for a single series.
samples = self.predictor.predict(
⋮----
# close is index 3 in [open, high, low, close, volume, amount]
close_paths = samples[:, :, 3]
p10 = np.percentile(close_paths, 10, axis=0)
p25 = np.percentile(close_paths, 25, axis=0)
p50 = np.percentile(close_paths, 50, axis=0)
p75 = np.percentile(close_paths, 75, axis=0)
p90 = np.percentile(close_paths, 90, axis=0)
adj_close = df["adj_close"] if "adj_close" in df.columns else df["close"]
last_price = float(adj_close.iloc[-1])
distribution_metrics = _distribution_metrics_from_paths(
⋮----
out = {
⋮----
# Keep a full traceback in logs to diagnose upstream model/tokenizer edge cases.
⋮----
kronos_err = str(e)
⋮----
kronos_err = "Unknown Kronos inference error"
⋮----
# --- Mock / Simulation Fallback ---
adj_close = df['adj_close'] if 'adj_close' in df.columns else df['close']
last_price = adj_close.iloc[-1]
volatility = adj_close.pct_change().std() if len(adj_close) > 2 else 0.02
if np.isnan(volatility) or volatility == 0: volatility = 0.02
⋮----
paths = np.zeros((int(self.sample_count), target_len))
⋮----
shock = np.random.normal(0, volatility, paths.shape[0])
⋮----
p10 = np.percentile(paths, 10, axis=0)
p25 = np.percentile(paths, 25, axis=0)
p50 = np.percentile(paths, 50, axis=0)
p75 = np.percentile(paths, 75, axis=0)
p90 = np.percentile(paths, 90, axis=0)
⋮----
# For backward compatibility with inference_api.py
KronosPredictor = KronosPredictorWrapper
````

## File: backend/ml/news_label_schema.py
````python
SentimentLabel = Literal[
⋮----
LevelLabel = Literal[
⋮----
SENTIMENT_LABELS: list[str] = [
⋮----
LEVEL_LABELS: list[str] = [
⋮----
SENTIMENT_TO_FLOAT: dict[str, float] = {
⋮----
LEVEL_TO_FLOAT_01: dict[str, float] = {
⋮----
def clamp_label(v: str, allowed: list[str], default: str) -> str
⋮----
t = (v or "").strip()
⋮----
def encode_sentiment(label: str) -> float
⋮----
def encode_level_01(label: str) -> float
⋮----
@dataclass(frozen=True)
class ArticleLabelV2
⋮----
sentiment_label: str
impact_label: str
urgency_label: str
category: str
⋮----
def normalized(self) -> "ArticleLabelV2"
````

## File: backend/ml/ppo_evaluation.py
````python
"""
PPO swing execution evaluation: AHP, action IC vs forward 10d return,
annualized turnover, Sharpe, Calmar, MDD — and comparison to XGB direction / long-only baseline.
"""
⋮----
except ImportError:  # pragma: no cover
⋮----
from ppo_obs import infer_stack_size_from_obs_dim, state_feature_dim, wrap_ppo_frame_stack  # type: ignore
⋮----
def pearson_ic(x: np.ndarray, y: np.ndarray) -> float
⋮----
a = np.asarray(x, dtype=np.float64).ravel()
b = np.asarray(y, dtype=np.float64).ravel()
m = np.isfinite(a) & np.isfinite(b)
⋮----
a = a[m] - a[m].mean()
b = b[m] - b[m].mean()
d = np.sqrt((a * a).sum()) * np.sqrt((b * b).sum())
⋮----
def compute_average_holding_period(positions: np.ndarray, eps: float = 1e-6) -> float
⋮----
"""
    Average length (in steps) of non-flat segments; a new segment starts on sign change
    or from flat to non-flat.
    """
p = np.asarray(positions, dtype=np.float64)
⋮----
segments: list[int] = []
i = 0
n = len(p)
⋮----
sign = np.sign(p[i])
start = i
⋮----
def annualized_turnover_pct(sum_abs_delta: float, n_steps: int) -> float
⋮----
def max_drawdown_from_equity(equity: np.ndarray) -> float
⋮----
"""Returns most negative drawdown as a fraction (e.g. -0.2 for -20%)."""
e = np.asarray(equity, dtype=np.float64)
⋮----
peak = np.maximum.accumulate(e)
dd = (e - peak) / np.maximum(peak, 1e-12)
⋮----
def max_drawdown_recovery_days(equity: np.ndarray) -> float | None
⋮----
"""
    Trading days from the max drawdown trough until equity recovers the prior peak.

    Returns 0.0 when there is no drawdown, None when the max drawdown has not
    recovered by the end of the series.
    """
⋮----
e = e[np.isfinite(e)]
⋮----
trough_i = int(np.argmin(dd))
⋮----
prior_peak = float(peak[trough_i])
⋮----
def sharpe_ratio(daily_returns: np.ndarray, trading_days_per_year: int = 252) -> float
⋮----
r = np.asarray(daily_returns, dtype=np.float64)
r = r[np.isfinite(r)]
⋮----
s = float(r.std())
⋮----
def _action_confidence_softmax(model: PPO, obs: np.ndarray, action_index: int) -> float
⋮----
"""
    For discrete PPO policies, return softmax prob of `action_index` under the policy.
    Returns NaN if unavailable.
    """
⋮----
dist = model.policy.get_distribution(obs_tensor)
probs = dist.distribution.probs.detach().cpu().numpy().reshape(-1)
⋮----
def _annualized_return(total_return: float, n_days: int) -> float
⋮----
years = n_days / 252.0
⋮----
def calmar_from_return_and_mdd(total_return: float, mdd_frac: float, n_days: int) -> float
⋮----
"""Calmar = annualized return / |MDD|; mdd_frac negative (e.g. -0.25)."""
ann = _annualized_return(total_return, n_days)
⋮----
def long_only_xgb_equity_curve(df: pd.DataFrame) -> tuple[np.ndarray, float]
⋮----
"""
    Long-only: full weight when xgb_prob_5d (or legacy xgb_prob_10d) predicts up.
    Uses state column on [-1,1]; long when > 0.
    """
work = df.copy().reset_index(drop=True)
prob_col = "xgb_prob_5d" if "xgb_prob_5d" in work.columns else "xgb_prob_10d"
⋮----
c = pd.to_numeric(work[prob_col], errors="coerce").fillna(0.0)
⋮----
c = (c.clip(0.0, 1.0) * 2.0) - 1.0
pos = (c > 0.0).astype(float)
close = pd.to_numeric(work["close"], errors="coerce").ffill().to_numpy()
⋮----
eq = np.ones(len(close), dtype=np.float64)
⋮----
ret = (close[t + 1] - close[t]) / max(close[t], 1e-12)
⋮----
tr = float(eq[-1] / eq[0] - 1.0)
⋮----
@dataclass
class PPOEvalConfig
⋮----
trading_days_per_year: int = 252
eps_position: float = 1e-6
ic_forward_days: int = 5
⋮----
"""
    Run one full episode on `df` and compute screening metrics.
    """
cfg = config or PPOEvalConfig()
k = state_feature_dim()
stacks = infer_stack_size_from_obs_dim(int(model.observation_space.shape[0]), k)
⋮----
base = StockTradingEnv(df, is_eval=True)
env = wrap_ppo_frame_stack(base, stacks) if stacks > 1 else base
⋮----
equities: list[float] = [float(info0.get("equity", env.initial_cash))]
confidences: list[float] = []
fwd_returns: list[float] = []
⋮----
terminated = truncated = False
⋮----
arr = np.asarray(action, dtype=np.float32).reshape(-1)
confidence = float(np.clip(arr[0], 0.0, 1.0)) if arr.size else 0.0
⋮----
confidence = 0.0
⋮----
eq = np.asarray(equities, dtype=np.float64)
total_return = float(eq[-1] / max(eq[0], 1e-12) - 1.0)
n_steps = len(confidences)
n_days = len(eq)
⋮----
mdd = max_drawdown_from_equity(eq)
mdd_pct = float(mdd * 100.0)
# Per-step series: daily returns aligned with each env step (see StockTradingEnv).
sharpe = sharpe_ratio(np.asarray(fwd_returns, dtype=np.float64), cfg.trading_days_per_year)
calmar = calmar_from_return_and_mdd(total_return, mdd, max(1, n_steps))
⋮----
conf_arr = np.asarray(confidences, dtype=np.float64)
fwd_arr = np.asarray(fwd_returns, dtype=np.float64)
finite = np.isfinite(conf_arr) & np.isfinite(fwd_arr)
conf_valid = conf_arr[finite]
fwd_valid = fwd_arr[finite]
ic_ppo = pearson_ic(conf_valid, fwd_valid) if len(conf_valid) else float("nan")
⋮----
work = env.df.copy()
xgb_sig = np.asarray(
⋮----
xgb_sig = xgb_sig[: len(fwd_arr)]
finite_xgb = np.isfinite(xgb_sig) & np.isfinite(fwd_arr)
ic_xgb_corr = pearson_ic(xgb_sig[finite_xgb], fwd_arr[finite_xgb]) if finite_xgb.any() else float("nan")
⋮----
# Top-decile confidence forward return
top_decile_return = float("nan")
top_decile_hit_rate = float("nan")
⋮----
q = float(np.quantile(conf_valid, 0.9))
top_mask = conf_valid >= q
⋮----
top_slice = fwd_valid[top_mask]
top_decile_return = float(np.mean(top_slice))
top_decile_hit_rate = float(np.mean(top_slice > 0.0) * 100.0)
⋮----
# Confidence quintile hit-rate profile
quintile_hit_rates: list[dict[str, Any]] = []
⋮----
order = np.argsort(conf_valid)
conf_sorted = conf_valid[order]
fwd_sorted = fwd_valid[order]
n = len(conf_sorted)
⋮----
a = int(qi * n / 5)
b = int((qi + 1) * n / 5) if qi < 4 else n
⋮----
c = conf_sorted[a:b]
r = fwd_sorted[a:b]
⋮----
# Confidence calibration (deciles)
confidence_calibration: list[dict[str, Any]] = []
⋮----
bins = np.linspace(0.0, 1.0, 11)
⋮----
lo = bins[i]
hi = bins[i + 1]
⋮----
m = (conf_valid >= lo) & (conf_valid <= hi)
⋮----
m = (conf_valid >= lo) & (conf_valid < hi)
⋮----
xb_mdd = max_drawdown_from_equity(xb_eq) if len(xb_eq) else 0.0
ppo_mdd_recovery_days = max_drawdown_recovery_days(eq)
xgb_mdd_recovery_days = max_drawdown_recovery_days(xb_eq) if len(xb_eq) else None
mdd_recovery_advantage_days: float | None = None
⋮----
mdd_recovery_advantage_days = float(xgb_mdd_recovery_days - ppo_mdd_recovery_days)
mdd_defense_pct: float | None = None
⋮----
mdd_defense_pct = float((abs(xb_mdd) - abs(mdd)) / abs(xb_mdd) * 100.0)
⋮----
verdict: dict[str, Any] = {
⋮----
"""Load SQLite data, split eval tail, load PPO zip, run `evaluate_ppo_rollout`."""
⋮----
model_path = Path(model_path)
⋮----
df = load_state_daily_from_sqlite(ticker=ticker, db_path=db_path, state_table=state_table)
⋮----
model = PPO.load(str(model_path))
out = evaluate_ppo_rollout(model, eval_df, deterministic=deterministic)
````

## File: backend/ml/ppo_obs.py
````python
"""
PPO observation layout: frame stack + flatten for MlpPolicy alignment (train + inference).
"""
⋮----
except ImportError:  # pragma: no cover
from env_stock_trading import STATE_COLUMNS  # type: ignore
⋮----
def resolve_ppo_frame_stack() -> int
⋮----
"""Stack depth N (default 1). Set PPO_FRAME_STACK to override train/inference."""
raw = (os.environ.get("PPO_FRAME_STACK") or "").strip()
⋮----
n = int(raw, 10)
⋮----
def state_feature_dim() -> int
⋮----
def flat_stacked_obs_dim(stack_size: int) -> int
⋮----
def infer_stack_size_from_obs_dim(expected_flat: int, k: int | None = None) -> int | None
⋮----
"""
    Map policy observation size to frame count. Single-frame legacy: expected == k -> 1.
    Returns None if expected is not a multiple of k.
    """
kk = k if k is not None else state_feature_dim()
⋮----
n = int(expected_flat) // int(kk)
⋮----
def wrap_ppo_frame_stack(base_env: gym.Env, stack_size: int) -> gym.Env
⋮----
"""Stack last `stack_size` observations, then flatten to 1D for MlpPolicy."""
ss = max(1, int(stack_size))
env = FrameStackObservation(base_env, stack_size=ss)
⋮----
def build_flat_stacked_observation(aligned: pd.DataFrame, stack_size: int) -> np.ndarray
⋮----
"""
    Build the same 1D vector as FlattenObservation(FrameStackObservation(Env)) at the last step:
    rows are time-ordered oldest -> newest, shape (stack_size, K) then C-order flatten.
    Short history: left-pad by repeating the first available row (matches warm-up style).
    """
⋮----
k = state_feature_dim()
⋮----
tail = aligned.iloc[-ss:].copy()
mat = tail[STATE_COLUMNS].to_numpy(dtype=np.float32)
mat = np.nan_to_num(mat, nan=0.0, posinf=1.0, neginf=-1.0)
mat = np.clip(mat, -1.0, 1.0)
n = mat.shape[0]
⋮----
pad = ss - n
first = mat[0:1, :]
⋮----
first = np.zeros((1, k), dtype=np.float32)
pad_block = np.repeat(first, pad, axis=0)
mat = np.vstack([pad_block, mat])
flat = mat.reshape(-1)
````

## File: backend/ml/rebuild_state_universe.py
````python
@dataclass
class RebuildResult
⋮----
tickers_total: int
tickers_ok: int
tickers_failed: int
⋮----
tickers = build_sector_us55_universe() if region == "us" else build_sector_kr55_universe()
ok = 0
failed = 0
⋮----
def parse_args() -> argparse.Namespace
⋮----
p = argparse.ArgumentParser(description="Rebuild state_daily_v2 rows for a full regional universe.")
⋮----
def main() -> None
⋮----
args = parse_args()
res = rebuild_universe(
````

## File: backend/ml/sector_train_api.py
````python
except Exception as exc:  # pragma: no cover
⋮----
router = APIRouter(tags=["hybrid-sector-training"])
⋮----
class StartSectorTrainRequest(BaseModel)
⋮----
profile: str = Field(
start: str = Field(default="2014-01-01")
end: str = Field(default_factory=lambda: date.today().isoformat())
db_path: str | None = Field(
timesteps: int = Field(
eval_ratio: float = Field(default=0.2, gt=0.0, lt=0.9)
seed: int = Field(default=42)
max_tickers: int = Field(default=0, ge=0)
use_mock_fundamentals: bool = Field(default=False)
phases: Literal["all", "data_only", "train_only"] = Field(
⋮----
class StartSectorTrainResponse(BaseModel)
⋮----
job_id: str
⋮----
@dataclass
class JobState
⋮----
created_at: float
running: bool
done: bool
ok: bool
current_index: int
total: int
current_ticker: str
stage: str
message: str
errors: list[str]
ok_pipeline: int
ok_train: int
fail_pipeline: int
fail_train: int
# Post-pipeline unified train (XGB×2 + backfill×2 + PPO×2): 0..6 after each sub-step completes.
unified_steps_completed: int = 0
train_unified_steps_total: int = 6
progress_pct: float = 0.0
progress_profile: str = "all"
⋮----
_JOBS: dict[str, JobState] = {}
_LOCK = threading.Lock()
⋮----
def _canonical_model_key(ticker: str) -> str
⋮----
t = ticker.strip().upper()
base = t.replace(".KS", "").replace(".KQ", "")
⋮----
def _safe_ticker_for_filename(ticker: str) -> str
⋮----
def _hybrid_artifacts_for_ticker(ticker: str) -> tuple[Path, Path]
⋮----
art = Path(__file__).resolve().parent / "artifacts"
ppo = art / f"best_model_{_canonical_model_key(ticker)}.zip"
xgb = art / f"xgb_model_{_safe_ticker_for_filename(ticker)}.json"
⋮----
_PIPELINE_PROGRESS_WEIGHT = 65.0
_TRAIN_PROGRESS_WEIGHT = 35.0
⋮----
def _compute_progress_pct(js: JobState) -> float
⋮----
"""Default all: pipeline ~65%; six unified train steps ~35%. Specialized profiles use a single 0–100 band."""
prof = (getattr(js, "progress_profile", None) or "all").strip().lower()
⋮----
st_done = (js.stage or "").strip().lower()
⋮----
tot = max(int(js.total), 1)
st = (js.stage or "").strip().lower()
⋮----
c = max(0, min(int(js.unified_steps_completed), TRAIN_UNIFIED_STEPS))
⋮----
def _set_job(job_id: str, **patch: Any) -> None
⋮----
js = _JOBS.get(job_id)
⋮----
def _append_job_error(job_id: str, msg: str) -> None
⋮----
def _phase_params(job: StartSectorTrainRequest) -> SectorTrainPhaseParams
⋮----
def _run_job(job: StartSectorTrainRequest, job_id: str) -> None
⋮----
phase_mode = (job.phases or "all").strip().lower()
params = _phase_params(job)
⋮----
tickers = resolve_universe(job.profile)
⋮----
tickers = tickers[: job.max_tickers]
total = len(tickers)
resolved_db = resolve_ml_data_db_path(job.db_path)
⋮----
ok_pipeline = ok_train = fail_pipeline = fail_train = 0
failures: list[str] = []
data_total = total
data_resolved_db = resolved_db
⋮----
progress = lambda d: _set_job(job_id, **d)
error_sink = lambda m: _append_job_error(job_id, m)
⋮----
dr = run_sector_data_phase(params, progress=progress, error_sink=error_sink)
ok_pipeline = dr.ok_pipeline
fail_pipeline = dr.fail_pipeline
⋮----
data_total = dr.total
data_resolved_db = dr.resolved_db
⋮----
msg = dr.failures[0] if dr.failures else "No tickers resolved for data phase."
⋮----
ok = ok_pipeline > 0
summary = (
⋮----
tr = run_sector_model_train_phase(
ok_train = tr.ok_train
fail_train = tr.fail_train
⋮----
ok = fail_train == 0
⋮----
@router.post("/api/train/sector-universe/start", response_model=StartSectorTrainResponse)
def start_sector_universe_train(body: StartSectorTrainRequest)
⋮----
prof = body.profile.strip().lower()
⋮----
job_id = uuid.uuid4().hex
state = JobState(
⋮----
th = threading.Thread(target=_run_job, args=(body, job_id), daemon=True)
⋮----
class SectorTrainStatusResponse(BaseModel)
⋮----
train_unified_steps_total: int = TRAIN_UNIFIED_STEPS
⋮----
class HybridLegModel(BaseModel)
⋮----
ticker: str
ppo: bool
xgb: bool
⋮----
class HybridSectorRowModel(BaseModel)
⋮----
sector_id: str
us: HybridLegModel
kr: HybridLegModel
⋮----
class HybridInventoryResponse(BaseModel)
⋮----
"""Profile-aware unified XGB + unified PPO artifacts (legacy fields kept for UI compatibility)."""
⋮----
profile: str
artifact_dir: str
us55_ppo_present: bool
kr55_ppo_present: bool
us55_ppo_filename: str
kr55_ppo_filename: str
us55_xgb_present: bool = False
kr55_xgb_present: bool = False
us55_xgb_filename: str = ""
kr55_xgb_filename: str = ""
sectors: list[HybridSectorRowModel]
⋮----
@router.get("/api/train/sector-hybrid-inventory", response_model=HybridInventoryResponse)
def get_sector_hybrid_inventory(profile: str = "markets")
⋮----
"""Report unified XGB + unified PPO artifact presence (sectors kept for legacy UI)."""
profile = (profile or "markets").strip().lower()
artifact_root = Path(__file__).resolve().parent / "artifacts"
us_tag = ppo_tag_for_profile(profile, "us")
kr_tag = ppo_tag_for_profile(profile, "kr")
us_ppo_fn = ppo_model_filename_for_profile(profile, "us")
kr_ppo_fn = ppo_model_filename_for_profile(profile, "kr")
⋮----
us_ok = (artifact_root / us_ppo_fn).is_file()
kr_ok = (artifact_root / kr_ppo_fn).is_file()
us_xgb_ok = (artifact_root / us_xgb_fn).is_file() and (artifact_root / us_xgb_meta_fn).is_file()
kr_xgb_ok = (artifact_root / kr_xgb_fn).is_file() and (artifact_root / kr_xgb_meta_fn).is_file()
rows: list[HybridSectorRowModel] = []
⋮----
us_t = US_SECTOR_TICKERS[sid][0]
kr_t = KR_SECTOR_TICKERS[sid][0]
⋮----
# Legacy: per-sector XGB files are deprecated; reflect unified presence.
⋮----
@router.get("/api/train/sector-universe/status/{job_id}", response_model=SectorTrainStatusResponse)
def get_sector_universe_train_status(job_id: str)
⋮----
raw = asdict(js)
````

## File: backend/ml/sector_train_phases.py
````python
"""
US/KR 하이브리드 섹터 학습을 **데이터 적재**(티커별 `run_pipeline`)와 **모델 학습**(통합 XGB + backfill + PPO) 단계로 분리.

- UI/API 전체 플로우: `run_sector_data_phase` → `run_sector_model_train_phase`.
- 터미널: 각 함수를 단독 호출 가능 (학습 단계는 DB에 `state_daily_v2`가 이미 채워졌다는 가정).
"""
⋮----
TRAIN_UNIFIED_STEPS = 6
⋮----
def _cleanup_legacy_ppo_zips(artifact_root: Path) -> list[str]
⋮----
removed: list[str] = []
⋮----
def _cleanup_misc_artifacts(artifact_root: Path) -> list[str]
⋮----
keep_latest = {"latest_model_US55.zip", "latest_model_KR55.zip", "latest_model_US300.zip", "latest_model_KR300.zip"}
⋮----
def _cleanup_legacy_xgb_json(artifact_root: Path) -> list[str]
⋮----
keep: set[str] = set()
⋮----
def ml_artifacts_dir() -> Path
⋮----
@dataclass
class SectorTrainPhaseParams
⋮----
"""Shared fields for data and train phases (mirrors API request body)."""
⋮----
profile: str
start: str
end: str
db_path: str | None
timesteps: int
eval_ratio: float
seed: int
max_tickers: int
use_mock_fundamentals: bool
⋮----
@dataclass
class DataPhaseResult
⋮----
resolved_db: Path
tickers: list[str]
total: int
ok_pipeline: int
fail_pipeline: int
failures: list[str]
⋮----
@dataclass
class TrainPhaseResult
⋮----
ok_train: int
fail_train: int
⋮----
ProgressPatch = Callable[[dict[str, Any]], None]
ErrorSink = Callable[[str], None]
⋮----
"""
    For each ticker in `resolve_universe(profile)`, run `run_pipeline` into SQLite (`state_daily_v2`).
    Per-ticker failures are recorded; the loop does not abort the whole phase.
    """
resolved_db = resolve_ml_data_db_path(params.db_path)
⋮----
tickers = resolve_universe(params.profile)
⋮----
msg = f"resolve_universe | {type(exc).__name__}: {exc}"
⋮----
tickers = tickers[: params.max_tickers]
total = len(tickers)
ok_pipeline = fail_pipeline = 0
failures: list[str] = []
⋮----
msg = f"{t} | pipeline | {type(exc).__name__}: {exc}"
⋮----
"""
    Assumes DB already populated for US55/KR55 ticker sets (typically after `run_sector_data_phase`).

    Cleans legacy artifacts, trains unified XGB (US + KR), backfills probabilities, trains regional PPO.
    """
db = resolved_db if resolved_db is not None else resolve_ml_data_db_path(params.db_path)
art = artifacts_dir if artifacts_dir is not None else ml_artifacts_dir()
⋮----
removed = _cleanup_legacy_ppo_zips(art)
⋮----
removed_misc = _cleanup_misc_artifacts(art)
⋮----
removed_xgb = _cleanup_legacy_xgb_json(art)
⋮----
msg = f"regional_training_tickers | {type(exc).__name__}: {exc}"
⋮----
total = max(1, int(data_phase_total_tickers or 1))
us_tag = ppo_tag_for_profile(params.profile, "us")
kr_tag = ppo_tag_for_profile(params.profile, "kr")
us_path = art / ppo_model_filename_for_profile(params.profile, "us")
kr_path = art / ppo_model_filename_for_profile(params.profile, "kr")
⋮----
ok_train = fail_train = 0
⋮----
unified_done = 0
⋮----
def bump_progress(ticker_label: str, msg: str) -> None
⋮----
res = train_unified_xgb_from_state_table(
⋮----
msg = f"UNIFIED_{us_tag}_XGB | train | {type(exc).__name__}: {exc}"
⋮----
bf = backfill_unified_xgb_probabilities(
⋮----
msg = f"UNIFIED_{us_tag}_XGB_BACKFILL | train | {type(exc).__name__}: {exc}"
⋮----
msg = f"UNIFIED_{kr_tag}_XGB | train | {type(exc).__name__}: {exc}"
⋮----
msg = f"UNIFIED_{kr_tag}_XGB_BACKFILL | train | {type(exc).__name__}: {exc}"
⋮----
msg = f"UNIFIED_{us_tag} | train | {type(exc).__name__}: {exc}"
⋮----
msg = f"UNIFIED_{kr_tag} | train | {type(exc).__name__}: {exc}"
````

## File: backend/ml/SECTOR_TRAIN.md
````markdown
# 하이브리드 섹터 학습 (US55 / KR55)

## 앱 헤더 버튼

**US·KR 섹터 학습**은 `POST /api/train/sector-universe/start` 에서 기본값 `phases=all`, **`profile=markets`** 로 **`run_sector_data_phase`(SQLite `state_daily_v2` 적재) → `run_sector_model_train_phase`(통합 XGB·backfill·PPO)** 를 연속 실행합니다.

`markets` 프로필은 `data/markets/us/universe.csv` + `data/markets/kr/universe.csv` 를 읽으며, 각 300행이면 데이터 파이프라인 단계 **`total`** 는 **600** 과 일치해야 합니다(동적 `expanded` 프로필은 섹터당 이중 소스라 티커 수가 더 큼).

```bash
python scripts/export_market_universe.py --market both --strategy balanced
```

## API 옵션 `phases`

- `all` (기본): 데이터 적재 후 학습 (버튼과 동일).
- `data_only`: 티커별 파이프라인만 실행.
- `train_only`: **이미 같은 DB에 US55/KR55 티커 상태가 채워졌다는 가정** 하에 학습만 실행 (`data_only` 또는 `all`과 동일 `profile`, `start`/`end`, `db_path` 권장).

## 터미널 (코드 분리)

레포 루트에서 (기본 `profile=markets`):

```bash
python scripts/sector_hybrid.py data
python scripts/sector_hybrid.py train
python scripts/sector_hybrid.py all
```

학습 단독은 `data` 결과가 디스크(SQlite)에 있을 때 의미 있습니다. 코드는 [`sector_train_phases.py`](sector_train_phases.py) 에서 단계별로 분리되어 있습니다.
````

## File: backend/ml/storage.py
````python
@contextmanager
def sqlite_conn(db_path: str | Path | None = None)
⋮----
path = resolve_ml_data_db_path(db_path)
⋮----
conn = sqlite3.connect(path, timeout=120)
⋮----
def ensure_schema(conn: sqlite3.Connection) -> None
⋮----
key_columns = list(key_columns)
cols = list(df.columns)
update_cols = [c for c in cols if c not in key_columns]
⋮----
placeholders = ", ".join(["?"] * len(cols))
col_sql = ", ".join(cols)
conflict_sql = ", ".join(key_columns)
updates = ", ".join([f"{c}=excluded.{c}" for c in update_cols]) or "date=date"
⋮----
sql = (
⋮----
rows = []
⋮----
cooked = []
````

## File: backend/ml/tests/__init__.py
````python

````

## File: backend/ml/tests/test_pit_alpha_refactor.py
````python
class TestPitRollingZScore(unittest.TestCase)
⋮----
def test_rolling_zscore_is_point_in_time(self)
⋮----
idx = pd.date_range("2020-01-01", periods=300, freq="B")
s = pd.Series(np.linspace(0, 10, len(idx)), index=idx)
⋮----
z1 = _rolling_zscore_clip(s, window=252, min_periods=60, clip=3.0)
⋮----
# Append "future" data and recompute; past outputs must be identical.
idx2 = pd.date_range(idx[-1] + pd.Timedelta(days=1), periods=50, freq="B")
s2 = pd.concat([s, pd.Series(np.linspace(100, 120, len(idx2)), index=idx2)])
z2 = _rolling_zscore_clip(s2, window=252, min_periods=60, clip=3.0)
⋮----
# Compare only the original period.
a = z1.reindex(idx).to_numpy()
b = z2.reindex(idx).to_numpy()
⋮----
class TestFundamentalsAvailability(unittest.TestCase)
⋮----
def test_first_business_day_after(self)
⋮----
# 2024-03-08 is Friday, +1 day => Saturday -> roll to Monday (2024-03-11)
out = _first_business_day_after(pd.Timestamp("2024-03-08 13:00:00"))
⋮----
def test_pick_fmp_available_date_prefers_acceptedDate(self)
⋮----
row = pd.Series({"acceptedDate": "2024-03-08 17:30:00"})
statement_date = pd.Timestamp("2024-02-29")
out = _pick_fmp_available_date(row, statement_date, fallback_lag_days=60)
⋮----
def test_pick_fmp_available_date_fallback_lag(self)
⋮----
row = pd.Series({"date": "2024-02-29"})
⋮----
# fallback is statement_date + lag, then "first business day after" (adds +1 day)
⋮----
class TestPurgedCV(unittest.TestCase)
⋮----
def test_purged_splits_respect_bands(self)
⋮----
uniq = pd.date_range("2022-01-03", periods=220, freq="B")
df_dates = pd.Series([d.strftime("%Y-%m-%d") for d in uniq for _ in range(3)])
⋮----
purge = 10
embargo = 10
splits = _purged_kfold_time_splits(df_dates, n_splits=5, purge_trading_days=purge, embargo_trading_days=embargo)
⋮----
all_dt = pd.to_datetime(df_dates).dt.normalize()
uniq2 = pd.DatetimeIndex(sorted(pd.unique(all_dt))).normalize()
pos = {pd.Timestamp(d): i for i, d in enumerate(uniq2)}
⋮----
tr_dates = pd.DatetimeIndex(all_dt.iloc[tr].unique()).normalize()
va_dates = pd.DatetimeIndex(all_dt.iloc[va].unique()).normalize()
vstart = pd.Timestamp(min(va_dates))
vend = pd.Timestamp(max(va_dates))
vstart_pos = pos[vstart]
vend_pos = pos[vend]
⋮----
left_ok = {d for d in tr_dates if pos[d] < vstart_pos}
right_ok = {d for d in tr_dates if pos[d] > vend_pos}
⋮----
class TestPpoEvaluationRisk(unittest.TestCase)
⋮----
def test_max_drawdown_recovery_days(self)
⋮----
equity = np.array([1.00, 1.10, 0.90, 1.05, 1.10, 1.12])
⋮----
def test_max_drawdown_recovery_days_unrecovered(self)
⋮----
equity = np.array([1.00, 1.10, 0.90, 1.00, 1.05])
⋮----
class TestScreeningCriticalFixes(unittest.TestCase)
⋮----
def _build_minimal_aligned_inputs(self, n: int = 220)
⋮----
idx = pd.date_range("2020-01-01", periods=n, freq="B")
ohlcv = pd.DataFrame(
tech = pd.DataFrame(
fund = pd.DataFrame(
macro = pd.DataFrame(
news = pd.DataFrame(index=idx)
⋮----
def test_meta_mcap_removed_from_state_columns_and_pipeline_output(self)
⋮----
aligned = align_and_impute(
⋮----
def test_xgb_gate_soft_and_hard(self)
⋮----
n = 80
idx = pd.date_range("2021-01-01", periods=n, freq="B")
close = np.linspace(100.0, 110.0, n)
df = pd.DataFrame(
env_s = StockTradingEnv(df, reward_config=RewardConfig(gate_mode="soft"))
⋮----
env_h = StockTradingEnv(df, reward_config=RewardConfig(gate_mode="hard"))
⋮----
def test_stock_env_is_box_and_uses_daily_return_reward(self)
⋮----
n = 120
⋮----
close = np.exp(np.linspace(0, 0.3, n))
open_px = close * 0.999
⋮----
env = StockTradingEnv(df, is_eval=True)
⋮----
def test_xgb_oof_training_raises_without_target_column(self)
⋮----
df = pd.DataFrame({"date": ["2022-01-01", "2022-01-02"], "feature_a": [0.1, 0.2]})
⋮----
def test_train_agent_mdp_gamma_and_gae(self)
⋮----
src = Path(train_agent.__file__).read_text(encoding="utf-8")
⋮----
def test_unified_backfill_train_oof_updates_only_oof_rows(self)
⋮----
tmp_path = Path(tmp)
db_path = tmp_path / "tmp.db"
⋮----
conn = sqlite3.connect(db_path)
⋮----
oof = pd.DataFrame(
⋮----
bf = backfill_unified_xgb_probabilities(
⋮----
got = pd.read_sql_query(
⋮----
vals = dict(zip(got["date"], got["xgb_prob_5d"]))
⋮----
mu_vals = dict(zip(got["date"], got["xgb_mu_5d"]))
⋮----
def test_p10_p90_width_matches_two_tail_normal_quantiles(self)
⋮----
def test_binary_params_and_jitter_mask(self)
⋮----
params = _xgb_binary_params(n_jobs=4, random_state=123)
⋮----
mask = _jitter_mask(["tech_rsi", "macro_vix_scaled", "fund_pe_z", "abs_vol_20", "xgb_prob_5d"])
⋮----
def test_inference_full_requires_ensemble_models(self)
⋮----
db_path = tmp_path / "tmp2.db"
⋮----
class TestPpoFrameStack(unittest.TestCase)
⋮----
def test_flat_stacked_dim_and_builder(self)
⋮----
k = len(STATE_COLUMNS)
stack = 5
⋮----
idx = pd.date_range("2021-01-01", periods=20, freq="B")
df = pd.DataFrame({"date": idx.strftime("%Y-%m-%d")})
⋮----
flat = build_flat_stacked_observation(df, stack)
⋮----
def test_wrap_frame_stack_matches_flattened_shape(self)
⋮----
base = StockTradingEnv(df, is_eval=True)
env = wrap_ppo_frame_stack(base, 5)
⋮----
def test_infer_stack_size_for_legacy_and_flattened_stack(self)
⋮----
"""predict_v2 exposes ppo_stack_depth from the same mapping as train/inference."""
⋮----
k = state_feature_dim()
````

## File: backend/ml/tests/test_universe_balanced.py
````python
"""Offline tests for sector quotas and balanced selection (no network)."""
⋮----
def test_allocate_sector_quotas_sums_to_n()
⋮----
q = allocate_sector_quotas(n, SECTOR_ORDER)
⋮----
def test_band_targets_exact_matches_quota()
⋮----
t = _band_targets_exact(quota, (0.25, 0.45, 0.25, 0.05))
⋮----
@pytest.mark.parametrize("use_amt", [False, True])
def test_select_balanced_rows_quotas_unique(use_amt)
⋮----
sectors = ["technology", "financials"]
quotas = allocate_sector_quotas(22, sectors)
⋮----
rows: list[dict] = []
⋮----
row = {"ticker": f"{sector[0]}_{si}_{i}", "sector": sector, "mcap_score": 10000.0 - i - si * 0.01}
⋮----
cand = pd.DataFrame(rows)
⋮----
tickers = [t for t, _ in out]
⋮----
def test_select_balanced_truncates_to_feasible_size_not_global_overflow()
⋮----
"""Pool smaller than requested n ⇒ n_eff=min; sector split stays proportional (no mcap-global dump)."""
sectors = SECTOR_ORDER[:3]
n_requested = 12
rows = []
⋮----
def test_redistribute_quotas_softens_tight_sectors()
⋮----
order = ["A", "B", "C"]
caps = {"A": 40, "B": 40, "C": 1}
q = allocate_sector_quotas(30, order)
⋮----
def test_select_balanced_duplicate_ticker_cross_sector_removed()
⋮----
"""Same ticker id in two sector rows can only appear once globally in output."""
cand = pd.DataFrame(
````

## File: backend/ml/tests/test_xgbppo_random_backtest.py
````python
class TestXgbPpoRandomBacktestHelpers(unittest.TestCase)
⋮----
def _minimal_state_df(self, n: int = 100) -> pd.DataFrame
⋮----
idx = pd.date_range("2022-01-03", periods=n, freq="B")
df = pd.DataFrame(
⋮----
def _rule_state_df(self, n: int = 100) -> pd.DataFrame
⋮----
df = self._minimal_state_df(n)
# Make 5-trading-day forward returns exceed +2% in the early trend regime.
growth = 100.0 * np.power(1.005, np.arange(50))
flat = np.full(n - 50, growth[-1])
path = np.concatenate([growth, flat])
⋮----
def test_parse_ticker_file_dedup_and_upper(self)
⋮----
p = Path(tmp) / "tickers.txt"
⋮----
got = parse_ticker_file(p)
⋮----
def test_kr_db_candidates_fallback_order(self)
⋮----
def test_choose_window_is_seed_reproducible(self)
⋮----
df = pd.DataFrame({"date": pd.date_range("2020-01-01", periods=500, freq="B"), "x": np.arange(500)})
rng1 = np.random.default_rng(123)
rng2 = np.random.default_rng(123)
w1 = choose_window(df, 120, rng1)
w2 = choose_window(df, 120, rng2)
⋮----
def test_aggregate_counts_include_skips(self)
⋮----
results = [
agg = _build_aggregate(results)
⋮----
def test_realistic_daily_execution_uses_daily_returns(self)
⋮----
class ConstantModel
⋮----
def predict(self, state, deterministic=True)
⋮----
metrics = evaluate_realistic_daily_execution(ConstantModel(), self._minimal_state_df())
⋮----
def test_predictive_metrics_capture_monotonic_confidence(self)
⋮----
conf = np.repeat(np.linspace(0.05, 0.95, 10), 10)
fwd = np.repeat(np.linspace(-0.05, 0.05, 10), 10)
metrics = _confidence_predictive_metrics(conf, fwd)
⋮----
def test_csv_output_prioritizes_predictive_columns(self)
⋮----
csv_path = Path(tmp) / "out.csv"
result = SampleResult(
⋮----
cols = list(pd.read_csv(csv_path, nrows=0).columns)
⋮----
def test_rule_strategy_reports_buy_sell_reliability(self)
⋮----
class SequenceModel
⋮----
def __init__(self)
⋮----
# Buy during uptrend, then switch to sells only after `_rule_state_df` flat segment
# so 5d forward returns at sell rows are near zero (daily flat close path).
⋮----
value = 0.96
⋮----
value = 0.50
⋮----
value = 0.05
⋮----
metrics = evaluate_rule_strategy(SequenceModel(), self._rule_state_df())
````

## File: backend/ml/train_agent.py
````python
except ImportError:  # pragma: no cover
⋮----
from ppo_obs import resolve_ppo_frame_stack, wrap_ppo_frame_stack  # type: ignore
⋮----
# Optional: match PPO env XGB gate (none | soft | hard)
⋮----
@dataclass
class TrainResult
⋮----
ticker: str
train_rows: int
eval_rows: int
model_path: str
total_timesteps: int
⋮----
def _safe_ticker_for_filename(ticker: str) -> str
⋮----
t = ticker.strip().upper()
⋮----
n = len(df)
emb = max(0, int(embargo_steps))
n_eval = max(60, int(n * eval_ratio))
n_eval = min(n_eval, n - 60 - emb)
⋮----
split_idx = n - n_eval
train_end = split_idx - emb
⋮----
train_df = df.iloc[:train_end].reset_index(drop=True)
eval_df = df.iloc[split_idx:].reset_index(drop=True)
⋮----
def make_env(df: pd.DataFrame, *, is_eval: bool = False, stack_size: int | None = None)
⋮----
ss = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()
base = StockTradingEnv(df=df, is_eval=is_eval)
⋮----
class UnifiedTickerSampleEnv(gym.Env[Any, np.ndarray])
⋮----
"""
    Each reset samples one ticker from the universe and builds StockTradingEnv
    using only STATE_COLUMNS (no ticker-id leakage).
    """
⋮----
metadata = {"render_modes": []}
⋮----
df = load_state_daily_from_sqlite(ticker=t, db_path=db_path, state_table=state_table)
⋮----
t0 = next(iter(self.train_dfs))
probe = wrap_ppo_frame_stack(StockTradingEnv(self.train_dfs[t0], is_eval=True), self._stack_size)
⋮----
def _pool(self) -> dict[str, pd.DataFrame]
⋮----
def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None)
⋮----
pool = self._pool()
valid = [t for t in self.universe if t in pool]
⋮----
# Some tickers may degrade to too-few usable rows after preprocessing.
# Resample a different ticker instead of crashing the whole training run.
last_exc: Exception | None = None
obs = None
info: dict[str, Any] = {}
t = ""
⋮----
t = str(self._rng.choice(valid))
⋮----
base = StockTradingEnv(pool[t], is_eval=(self.phase != "train"))
⋮----
last_exc = None
⋮----
last_exc = exc
⋮----
info = dict(info)
⋮----
def step(self, action: np.ndarray)
⋮----
def close(self) -> None
⋮----
table = (state_table or "state_daily").strip()
⋮----
artifacts_dir = Path(__file__).resolve().parent / "artifacts"
safe = _safe_ticker_for_filename(ticker)
xgb_path = artifacts_dir / f"xgb_model_{safe}.json"
⋮----
df = load_state_daily_from_sqlite(ticker=ticker, db_path=db_path, state_table=state_table)
⋮----
train_env = DummyVecEnv([lambda ss=ss: make_env(train_df, is_eval=False, stack_size=ss)])
eval_env = DummyVecEnv([lambda ss=ss: make_env(eval_df, is_eval=True, stack_size=ss)])
⋮----
model_path = Path(model_out_path)
⋮----
model_path = artifacts_dir / f"best_model_{ticker.upper()}.zip"
⋮----
log_dir = artifacts_dir / f"logs_{ticker.upper()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
⋮----
model = PPO(
⋮----
eval_callback = EvalCallback(
⋮----
fallback_latest = model_path.parent / f"latest_model_{ticker.upper()}.zip"
⋮----
# EvalCallback best-model filename is fixed ("best_model.zip"), so rename if needed.
cb_best = model_path.parent / "best_model.zip"
⋮----
"""
    Single PPO policy over a ticker universe (e.g. US55 or KR55): random ticker per episode,
    observation includes ticker index in [-1,1] (same as inference).
    """
ts = total_timesteps if total_timesteps is not None else int(os.getenv("PPO_UNIFIED_TIMESTEPS", "2000000"))
uni = list(ticker_universe) if ticker_universe is not None else build_sector_us55_universe()
tag = (log_tag or "UNIFIED").strip() or "UNIFIED"
⋮----
resolved = resolve_ml_data_db_path(db_path)
ss_unified = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()
⋮----
train_env = DummyVecEnv(
eval_env = DummyVecEnv(
⋮----
model_path = artifacts_dir / US55_MODEL_FILENAME
⋮----
log_dir = artifacts_dir / f"logs_{tag}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
⋮----
fallback_latest = model_path.parent / f"latest_model_{tag.upper()}.zip"
⋮----
def parse_args() -> argparse.Namespace
⋮----
parser = argparse.ArgumentParser(description="Train PPO agent on state_daily dataset.")
⋮----
def main() -> None
⋮----
args = parse_args()
result = train_ppo(
````

## File: backend/ml/train_sector_universe.py
````python
except ImportError:  # pragma: no cover
⋮----
_ML_DIR = Path(__file__).resolve().parent
⋮----
def resolve_ml_data_db_path(db_path: str | Path | None) -> Path:  # type: ignore[misc]
⋮----
s = str(db_path).strip()
⋮----
p = Path(s)
⋮----
posix = p.as_posix()
⋮----
US_SECTOR_TICKERS: dict[str, list[str]] = {
⋮----
KR_SECTOR_TICKERS: dict[str, list[str]] = {
⋮----
SECTOR_ORDER = list(US_SECTOR_TICKERS.keys())
⋮----
def repo_root_from_ml() -> Path
⋮----
"""backend/ml -> repo root."""
⋮----
def markets_universe_csv_paths(repo: Path | None = None) -> tuple[Path, Path]
⋮----
r = repo or repo_root_from_ml()
⋮----
def _kr_symbol6_to_yf_suffix_map(asof: str | None = None) -> dict[str, str]
⋮----
"""Map 6-digit KR code -> '.KS' or '.KQ' from latest cap snapshot (network)."""
⋮----
from dynamic_universe import _fetch_kr_market_cap_frame, load_kr_cap_frame_pykrx  # type: ignore
⋮----
cap = _fetch_kr_market_cap_frame(asof=asof)
⋮----
cap = load_kr_cap_frame_pykrx(asof)
⋮----
out: dict[str, str] = {}
⋮----
sym = str(r["Symbol"]).strip().zfill(6)
mkt = str(r.get("Market", "")).strip().upper()
⋮----
def load_markets_universe_split(*, asof: str | None = None) -> tuple[list[str], list[str]]
⋮----
"""
    Read `data/markets/{us,kr}/universe.csv` (same source as balanced export).
    US: column ticker for yfinance. KR: 6-digit codes -> add .KS/.KQ from cap market.
    """
⋮----
us_df = pd.read_csv(us_p, dtype={"ticker": str})
kr_df = pd.read_csv(kr_p, dtype={"ticker": str})
⋮----
us_list = [str(x).strip().upper() for x in us_df["ticker"].tolist() if str(x).strip()]
kr_codes = [str(x).strip().zfill(6) for x in kr_df["ticker"].tolist() if str(x).strip()]
sfx = _kr_symbol6_to_yf_suffix_map(asof=asof)
kr_yf: list[str] = []
⋮----
suf = sfx.get(c, ".KS")
⋮----
def _dedupe(xs: list[str]) -> list[str]
⋮----
seen: set[str] = set()
o: list[str] = []
⋮----
def regional_training_tickers(profile: str) -> tuple[list[str], list[str]]
⋮----
"""Regional pools passed to unified XGB + PPO; must match tickers populated in SQLite."""
p = profile.strip().lower()
⋮----
@dataclass
class RunRow
⋮----
ticker: str
stage: str
ok: bool
message: str
⋮----
def _flatten_unique(src: dict[str, list[str]]) -> list[str]
⋮----
seen = set()
out: list[str] = []
⋮----
def resolve_universe(profile: str) -> list[str]
⋮----
profile = profile.lower()
top_n = int(os.getenv("SECTOR_UNIVERSE_TOP_N", "15"))
asof = os.getenv("SECTOR_UNIVERSE_ASOF") or None
⋮----
uni = build_dynamic_universe(top_n=top_n, asof=asof)
⋮----
def _canonical_model_key(ticker: str) -> str
⋮----
t = ticker.strip().upper()
base = t.replace(".KS", "").replace(".KQ", "")
⋮----
def parse_args() -> argparse.Namespace
⋮----
p = argparse.ArgumentParser(
⋮----
def main() -> None
⋮----
args = parse_args()
⋮----
resolved_db = resolve_ml_data_db_path(args.db_path)
tickers = resolve_universe(args.profile)
⋮----
tickers = tickers[: args.max_tickers]
⋮----
rows: list[RunRow] = []
⋮----
res = run_pipeline(
⋮----
model_out = Path(__file__).resolve().parent / "artifacts" / f"best_model_{_canonical_model_key(ticker)}.zip"
tr = train_ppo(
⋮----
stage = "train" if args.only_train else "pipeline/train"
⋮----
ok_count = sum(1 for r in rows if r.ok and r.stage == "train")
fail_count = sum(1 for r in rows if not r.ok)
````

## File: backend/ml/unified_universe.py
````python
"""
US55 / KR55 regional universes: 11 sectors × 5 representative tickers each.

Stable order → PPO observation `ticker_idx_scaled` ∈ [-1, 1] per regional model.
Inference picks US55 vs KR55 zip from sector membership of the searched symbol.
"""
⋮----
# Lazy sector maps avoid import cycles: train_sector_universe → train_agent → unified_universe.
_us55_cached: tuple[str, ...] | None = None
_kr55_cached: tuple[str, ...] | None = None
_dynamic_maps_cached: tuple[int, str | None, dict[str, list[str]], dict[str, list[str]], list[str]] | None = None
⋮----
def _sector_maps()
⋮----
def _dynamic_sector_maps(top_n: int = 15) -> tuple[dict[str, list[str]], dict[str, list[str]], list[str]]
⋮----
asof = os.getenv("SECTOR_UNIVERSE_ASOF") or None
⋮----
us = build_dynamic_us_sector_tickers(top_n=top_n)
kr = build_dynamic_kr_sector_tickers(top_n=top_n, asof=asof)
_dynamic_maps_cached = (top_n, asof, kr, us, list(SECTOR_ORDER))
⋮----
def build_sector_us55_universe() -> list[str]
⋮----
out: list[str] = []
⋮----
def build_sector_kr55_universe() -> list[str]
⋮----
def build_sector110_universe() -> list[str]
⋮----
"""Expanded data pipeline universe (dynamic if available, static 110 fallback)."""
⋮----
def sector_us55_tuple() -> tuple[str, ...]
⋮----
_us55_cached = tuple(build_sector_us55_universe())
⋮----
def sector_kr55_tuple() -> tuple[str, ...]
⋮----
_kr55_cached = tuple(build_sector_kr55_universe())
⋮----
US55_MODEL_FILENAME = "best_model_UNIFIED_US55.zip"
KR55_MODEL_FILENAME = "best_model_UNIFIED_KR55.zip"
US300_MODEL_FILENAME = "best_model_UNIFIED_US300.zip"
KR300_MODEL_FILENAME = "best_model_UNIFIED_KR300.zip"
⋮----
def _profile_key(profile: str | None) -> str
⋮----
def ppo_tag_for_profile(profile: str | None, region: Literal["us", "kr"]) -> str
⋮----
"""
    Unified PPO artifact tag for the requested training/inference profile.
    - markets: US300/KR300
    - else: US55/KR55 (legacy default)
    """
p = _profile_key(profile)
⋮----
def ppo_model_filename_for_profile(profile: str | None, region: Literal["us", "kr"]) -> str
⋮----
tag = ppo_tag_for_profile(profile, region)
⋮----
def _norm_key(sym: str) -> str
⋮----
t = sym.strip().upper()
base = t.replace(".KS", "").replace(".KQ", "")
⋮----
def _tickers_match(a: str, b: str) -> bool
⋮----
def scale_idx(i: int, n: int) -> float
⋮----
"""Map 0..n-1 → [-1, 1]."""
⋮----
def infer_ppo_market_region(ticker: str) -> Literal["us", "kr"]
⋮----
"""
    Decide which regional PPO (US55 vs KR55) applies.
    KR lists are checked first (numeric / .KS symbols), then US.
    """
t_raw = ticker.strip().upper()
⋮----
# Fallback: allow PPO for arbitrary tickers by inferring region from the symbol format.
# - Numeric KR codes (optionally with .KS/.KQ) -> KR model
# - Otherwise -> US model
base = t_raw.replace(".KS", "").replace(".KQ", "")
⋮----
def resolve_us55_index(ticker: str) -> tuple[int, str]
⋮----
universe = sector_us55_tuple()
⋮----
base = si * 5
us_full = US_SECTOR_TICKERS[sec]
⋮----
# Unknown US ticker: map to a stable default (middle of universe) so inference doesn't crash.
mid = max(0, (len(universe) - 1) // 2)
⋮----
def resolve_kr55_index(ticker: str) -> tuple[int, str]
⋮----
universe = sector_kr55_tuple()
⋮----
kr_full = KR_SECTOR_TICKERS[sec]
⋮----
# Unknown KR ticker: same strategy as US.
⋮----
def ticker_idx_scaled_us55(ticker: str) -> float
⋮----
def ticker_idx_scaled_kr55(ticker: str) -> float
````

## File: backend/ml/universe_balanced.py
````python
"""Balanced US/KR universe selection: equal sector quotas + mcap (and KR amount) bands."""
⋮----
def allocate_sector_quotas(n_total: int, sector_order: list[str] | None = None) -> dict[str, int]
⋮----
order = sector_order or list(SECTOR_ORDER)
nsec = len(order)
⋮----
base = n_total // nsec
rem = n_total % nsec
⋮----
def sector_candidate_caps(candidates: pd.DataFrame, order: list[str]) -> dict[str, int]
⋮----
"""Counts rows per canonical sector (one row per ticker in our pools)."""
⋮----
"""Clamp quotas to per-sector caps; spread freed seats round-robin among sectors under cap."""
warns: list[str] = []
q = dict(quotas)
guard = 0
⋮----
freed = 0
⋮----
c = caps.get(s, 0)
⋮----
dq = deque([s for s in order if q[s] < caps.get(s, 0)])
safety = freed * len(order) + 10
⋮----
s = dq.popleft()
⋮----
def _band_targets_exact(quota: int, weights: tuple[float, float, float, float]) -> list[int]
⋮----
"""Largest-remainder apportionment; sum == quota."""
w = list(weights)
s = sum(w)
⋮----
raw = [quota * x / s for x in w]
fl = [math.floor(x) for x in raw]
r = quota - sum(fl)
order_idx = sorted(range(4), key=lambda i: raw[i] - fl[i], reverse=True)
out = list(fl)
⋮----
def gather_us_candidates(max_per_sector: int = 200) -> pd.DataFrame
⋮----
"""IWB equity rows + S&P500 names; per-sector cap; `mcap_score` = ETF weight (USD)."""
df = _read_ishares_csv(IWB_HOLDINGS_URL)
needed = {"Ticker", "Sector", "Market Value"}
⋮----
work = df.copy()
ac = work.get("Asset Class", pd.Series(["Equity"] * len(work)))
work = work[ac.astype(str).str.lower().eq("equity")].copy()
⋮----
work = work.dropna(subset=["sector", "ticker", "mcap_score"])
work = work.sort_values("mcap_score", ascending=False)
⋮----
parts: list[pd.DataFrame] = []
⋮----
sub = work.loc[work["sector"] == sector, ["ticker", "sector", "mcap_score"]].head(max_per_sector)
⋮----
out = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["ticker", "sector", "mcap_score"])
⋮----
sp = _fetch_sp500_table()
sp_work = sp.copy()
⋮----
sp_work = sp_work.dropna(subset=["sector", "ticker"])
extras: list[dict[str, Any]] = []
⋮----
sec_mv = work.loc[work["sector"] == sector, "mcap_score"]
floor_w = float(sec_mv.min()) * 0.25 if len(sec_mv) > 0 else 1.0
existing = set(out.loc[out["sector"] == sector, "ticker"].astype(str))
⋮----
t = str(r["ticker"])
⋮----
out = pd.concat([out, pd.DataFrame(extras)], ignore_index=True)
⋮----
out = out.sort_values("mcap_score", ascending=False).drop_duplicates(subset=["ticker"], keep="first")
⋮----
def gather_kr_candidates(max_per_sector: int = 200, asof: str | None = None) -> pd.DataFrame
⋮----
"""Per (market, sector) mcap-sorted head; KOSDAQ quality filter; optional `avg_amount` for dormant band."""
master = pd.read_csv(KR_STOCK_MASTER_URL, dtype={"Symbol": str, "Industy_code": str})
master = master[master["Listing"].astype(str).str.lower().eq("true")].copy()
⋮----
cap_all = _fetch_kr_market_cap_frame(asof=asof)
⋮----
cap_all = load_kr_cap_frame_pykrx(asof)
⋮----
records: list[dict[str, Any]] = []
⋮----
cap = cap_all[cap_all["Market"].astype(str).str.upper().eq(market)].copy()
cap = cap.merge(master[["Symbol", "__sector"]], on="Symbol", how="inner")
⋮----
cap = _filter_kosdaq_quality(cap)
cap = cap.dropna(subset=["__sector", "__mcap"]).sort_values("__mcap", ascending=False)
⋮----
sub = cap.loc[cap["__sector"] == sector].head(max_per_sector)
⋮----
amt = r.get("__avg_amount_20d")
⋮----
out = pd.DataFrame(records)
⋮----
def _band_bounds(n: int) -> tuple[int, int, int]
⋮----
"""Indices on mcap-desc rows: [0,a), [a,b), [b,c), [c,n) = large/mid/small/dormant(mcap)."""
⋮----
a = max(1, math.ceil(n * 0.25))
b = max(a, math.ceil(n * 0.70))
c = max(b, math.ceil(n * 0.95))
c = min(c, n)
b = min(b, c)
a = min(a, b)
⋮----
"""
    Returns (ticker, sector) rows up to n_total, per-sector counts, warnings.

    Sector counts stay near-even only if each sector's candidate pool is large enough. Quotas are
    clamped to observed pool sizes; freed seats round-robin to other sectors. **Never** appended by
    a global cross-sector mcap sort (that distorted KR counts before).
    """
⋮----
warnings: list[str] = []
selected: set[str] = set()
rows: list[tuple[str, str]] = []
⋮----
unique_tickers = int(candidates["ticker"].astype(str).nunique())
n_eff = min(n_total, unique_tickers)
⋮----
caps = sector_candidate_caps(candidates, order)
quotas = allocate_sector_quotas(n_eff, order)
⋮----
need_avg = use_amount_dormant and "avg_amount" in candidates.columns
⋮----
q = quotas.get(sector, 0)
⋮----
sec_df = candidates.loc[candidates["sector"] == sector].copy()
⋮----
sec_df = sec_df.sort_values("mcap_score", ascending=False).reset_index(drop=True)
n = len(sec_df)
⋮----
pool_large = sec_df.iloc[:a]["ticker"].astype(str).tolist()
pool_mid = sec_df.iloc[a:b]["ticker"].astype(str).tolist()
pool_small = sec_df.iloc[b:c]["ticker"].astype(str).tolist()
pool_dorm_mcap = sec_df.iloc[c:n]["ticker"].astype(str).tolist()
⋮----
pool_dorm_amt: list[str] = []
⋮----
amt_df = sec_df.dropna(subset=["avg_amount"]).sort_values("avg_amount", ascending=True)
⋮----
nd = max(1, min(len(amt_df), max(1, math.ceil(q * band_weights[3] / sum(band_weights)))))
pool_dorm_amt = amt_df.head(nd)["ticker"].astype(str).tolist()
⋮----
# Dormant: prefer low-amount names, then mcap tail; keep order unique
pool_dorm: list[str] = []
seen_b: set[str] = set()
⋮----
pools: list[list[str]] = [pool_large, pool_mid, pool_small, pool_dorm]
targets = _band_targets_exact(q, band_weights)
⋮----
ptrs = [0, 0, 0, 0]
picks: list[str] = []
picks_set: set[str] = set()
max_iter = q * 12
it = 0
⋮----
progressed = False
⋮----
t = pools[bi][ptrs[bi]]
⋮----
progressed = True
⋮----
# fill sector quota from any remaining rows
⋮----
t = str(sec_df.iloc[i]["ticker"])
⋮----
filled = sum(1 for tt, ss in rows if ss == sector)
⋮----
counts = {s: sum(1 for t, ss in rows if ss == s) for s in order}
⋮----
def balanced_us_univ_rows(n: int, max_per_sector: int = 200) -> tuple[list[tuple[str, str]], dict[str, int], list[str]]
⋮----
cand = gather_us_candidates(max_per_sector=max_per_sector)
⋮----
cand = gather_kr_candidates(max_per_sector=max_per_sector, asof=asof)
````

## File: backend/ml/us300_router.py
````python
"""Expose GET /api/predict/us300 using `prediction/` package artifacts."""
⋮----
_REPO_ROOT = Path(__file__).resolve().parents[2]
_PRED_ROOT = _REPO_ROOT / "prediction"
⋮----
sp = str(_p)
⋮----
router = APIRouter(tags=["us300-predict"])
⋮----
_predict_ticker = None
⋮----
def _get_predict()
⋮----
from predict import predict_ticker as pt  # type: ignore[import-untyped]
⋮----
_predict_ticker = pt
⋮----
resp = _get_predict()(ticker, as_of_date, market="us")
````

## File: backend/ml/v2_resume_tools.py
````python
def _coverage_sql() -> str
⋮----
# Must match the rows the extractor can reasonably process.
# We count only rows with non-empty headline; published_at is required by schema.
⋮----
def cmd_coverage(db_path: str, ticker: str, start: str, end: str) -> int
⋮----
conn = sqlite3.connect(db_path)
⋮----
total_rows = int(total_rows or 0)
processed_rows = int(processed_rows or 0)
out = {
⋮----
def cmd_first_incomplete(db_path: str, tickers_json: str, start: str, end: str) -> int
⋮----
tickers = json.loads(tickers_json or "[]")
⋮----
sql = _coverage_sql()
⋮----
ticker = str(t)
⋮----
def cmd_reset_derived(db_path: str, ticker: str, start: str, end: str) -> int
⋮----
targets: dict[str, tuple[str, tuple[str, str, str]]] = {
deleted: dict[str, int] = {}
⋮----
count = conn.execute(f"SELECT COUNT(1) FROM {table} WHERE {where_sql}", params).fetchone()[0]
⋮----
def main() -> int
⋮----
p = argparse.ArgumentParser(description="V2 resume helpers (coverage/first-incomplete/reset).")
sub = p.add_subparsers(dest="cmd", required=True)
⋮----
pc = sub.add_parser("coverage", help="Print JSON coverage for one ticker.")
⋮----
pf = sub.add_parser("first-incomplete", help="Print JSON for first incomplete ticker (or empty).")
⋮----
pr = sub.add_parser("reset-derived", help="Delete derived v2 rows for ticker/date range; prints JSON counts.")
⋮----
args = p.parse_args()
````

## File: backend/ml/XGB_PPO_DATA_CONTRACT.md
````markdown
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
````

## File: backend/ml/xgb_unified.py
````python
# Scale clipped fractional returns for gradient stability; inverse-transform before DB/OOF storage.
TARGET_SCALE_DEFAULT = 100.0
# Normal approximation: P10–P90 interval width ≈ 2 * z_{0.90} * sigma = 2 * 1.281552 * sigma
P10_P90_WIDTH_Z = 2.0 * 1.281552
⋮----
except Exception as exc:  # pragma: no cover
xgb = None  # type: ignore[assignment]
_XGB_IMPORT_ERROR = exc
⋮----
_XGB_IMPORT_ERROR = None
⋮----
def xgb_filenames_for_tag(tag: str) -> tuple[str, str, str, str, str, str, str]
⋮----
t = (tag or "").strip().upper()
⋮----
model = f"xgb_reg_UNIFIED_{t}.json"
meta = f"xgb_reg_UNIFIED_{t}.meta.json"
oof = f"xgb_oof_UNIFIED_{t}.csv"
q10 = f"xgb_q10_UNIFIED_{t}.json"
q25 = f"xgb_q25_UNIFIED_{t}.json"
q75 = f"xgb_q75_UNIFIED_{t}.json"
q90 = f"xgb_q90_UNIFIED_{t}.json"
⋮----
# Backward-compatible constants retained for imports/status checks.
US55_XGB_FILENAME, US55_XGB_META_FILENAME, US55_XGB_OOF_FILENAME, US55_XGB_Q10_FILENAME, US55_XGB_Q25_FILENAME, US55_XGB_Q75_FILENAME, US55_XGB_Q90_FILENAME = xgb_filenames_for_tag(  # type: ignore[misc]
⋮----
KR55_XGB_FILENAME, KR55_XGB_META_FILENAME, KR55_XGB_OOF_FILENAME, KR55_XGB_Q10_FILENAME, KR55_XGB_Q25_FILENAME, KR55_XGB_Q75_FILENAME, KR55_XGB_Q90_FILENAME = xgb_filenames_for_tag(  # type: ignore[misc]
⋮----
DEFAULT_PROBABILITY_THRESHOLD_5D = 0.02
# target_5d_voladj > 0.5 ⇔ meaningful move > 0.5×ATR over 5d
VOLADJ_UP_THRESHOLD = 0.5
⋮----
def _exclude_cols() -> set[str]
⋮----
# Keep this consistent with inference_api column selection.
⋮----
# News disabled from RL/XGB pipeline
⋮----
def _feature_cols(df: pd.DataFrame) -> list[str]
⋮----
ex = _exclude_cols()
cols = [
# stable order
⋮----
def _xgb_brf_params(*, n_jobs: int, random_state: int) -> dict[str, float | int | str]
⋮----
"""Legacy regression defaults (quantile/auxiliary helpers). Unified training uses `_xgb_binary_params`."""
⋮----
def _xgb_binary_params(*, n_jobs: int, random_state: int) -> dict[str, float | int | str]
⋮----
"""Unified single-stock screening: 5d forward return > threshold (binary)."""
⋮----
def _xgb_regression_params(*, n_jobs: int, random_state: int) -> dict[str, float | int | str]
⋮----
"""Unified pooled regression on volatility-adjusted target (target_5d_voladj)."""
⋮----
def _xgb_quantile_params(*, n_jobs: int, random_state: int, quantile_alpha: float) -> dict[str, float | int | str]
⋮----
base = _xgb_brf_params(n_jobs=n_jobs, random_state=random_state)
out = dict(base)
⋮----
def _jitter_mask(cols: list[str]) -> np.ndarray
⋮----
"""
    Purged time splits on trading-day axis.

    - Validation is a contiguous block of dates.
    - Train set excludes any dates within purge/embargo bands around validation.
    - Train includes both past and future dates outside embargo (Lopez de Prado style).
    """
dt = pd.to_datetime(dates, errors="coerce").dt.normalize()
uniq = pd.DatetimeIndex(sorted(pd.unique(dt.dropna()))).normalize()
⋮----
# First block is "warmup"; remaining blocks are validation folds.
blocks = np.array_split(uniq.to_numpy(), n_splits + 1)
val_blocks = [b for b in blocks[1:] if len(b) > 0]
⋮----
splits: list[tuple[np.ndarray, np.ndarray]] = []
# Map each unique date to its position for trading-day offsets.
pos = {pd.Timestamp(d): i for i, d in enumerate(uniq)}
⋮----
vstart = pd.Timestamp(vb[0]).normalize()
vend = pd.Timestamp(vb[-1]).normalize()
vstart_pos = pos.get(vstart, 0)
vend_pos = pos.get(vend, vstart_pos)
⋮----
train_left_end = max(0, vstart_pos - int(purge_trading_days))
train_right_start = min(len(uniq), vend_pos + 1 + int(embargo_trading_days))
⋮----
train_dates = set(uniq[:train_left_end]).union(set(uniq[train_right_start:]))
val_dates = set(pd.DatetimeIndex(vb).normalize())
⋮----
train_idx = np.where(dt.isin(train_dates).to_numpy())[0]
val_idx = np.where(dt.isin(val_dates).to_numpy())[0]
# Keep this splitter generic: do not enforce absolute sample thresholds here.
# Callers can decide whether they have enough rows to train/evaluate.
⋮----
def _sigmoid_np(x: np.ndarray | float) -> np.ndarray
⋮----
z = np.asarray(x, dtype=float)
⋮----
def _prob_to_logit_np(p: np.ndarray, *, eps: float = 1e-7) -> np.ndarray
⋮----
p2 = np.clip(np.asarray(p, dtype=float), eps, 1.0 - eps)
⋮----
"""Binary label: 1 iff open-to-open horizon return strictly exceeds `threshold`."""
open_px = pd.to_numeric(df.get("open"), errors="coerce")
⋮----
open_px = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
fwd = pd.to_numeric(fwd_ret, errors="coerce")
out = pd.Series(np.nan, index=df.index, dtype=float)
m = fwd.notna()
⋮----
def _atr20_ratio_from_ohlc(df: pd.DataFrame) -> pd.Series
⋮----
"""ATR20/Close ratio from OHLC (PiT)."""
high = pd.to_numeric(df.get("high"), errors="coerce")
low = pd.to_numeric(df.get("low"), errors="coerce")
close = pd.to_numeric(df.get("close"), errors="coerce")
prev_close = close.shift(1)
tr = pd.concat([(high - low), (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
atr20 = tr.rolling(20, min_periods=20).mean()
ratio = (atr20 / close.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
⋮----
def _build_target_5d_voladj(df: pd.DataFrame, *, horizon_days: int = 5) -> pd.Series
⋮----
"""Vol-adjusted target: open-to-open horizon return divided by ATR20/Close ratio at time t."""
⋮----
atr_ratio = _atr20_ratio_from_ohlc(df).clip(lower=1e-8)
out = pd.to_numeric(fwd_ret, errors="coerce") / pd.to_numeric(atr_ratio, errors="coerce")
⋮----
def _build_target_5d_open_return(df: pd.DataFrame, *, horizon_days: int = 5) -> pd.Series
⋮----
out = pd.to_numeric(fwd_ret, errors="coerce")
⋮----
"""
    Beta-adjusted excess return target (PiT):

      target(t) = stock_fwd_ret(t) - beta(t) * bench_fwd_ret(t)

    beta(t) is estimated from daily returns using a rolling window and shifted by 1
    so that beta(t) uses only information strictly prior to t.
    """
⋮----
idx = pd.to_datetime(df["date"], errors="coerce")
open_raw = pd.to_numeric(df.get("open"), errors="coerce")
⋮----
open_raw = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
open_px = pd.Series(open_raw.to_numpy(dtype=float), index=idx).sort_index()
⋮----
bidx = pd.to_datetime(bench_open.index, errors="coerce")
bopen = pd.Series(pd.to_numeric(bench_open, errors="coerce").to_numpy(dtype=float), index=bidx).sort_index()
bopen = bopen.reindex(open_px.index).ffill()
⋮----
stock_r1 = open_px.pct_change(1)
bench_r1 = bopen.pct_change(1)
⋮----
cov = stock_r1.rolling(beta_window_days, min_periods=beta_window_days).cov(bench_r1)
var = bench_r1.rolling(beta_window_days, min_periods=beta_window_days).var(ddof=0)
beta = (cov / var.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan).shift(1)
beta = beta.fillna(1.0).clip(-3.0, 3.0)
⋮----
stock_fwd = (open_px.shift(-horizon_days) / open_px) - 1.0
bench_fwd = (bopen.shift(-horizon_days) / bopen) - 1.0
target = (stock_fwd - beta * bench_fwd).replace([np.inf, -np.inf], np.nan)
⋮----
# IMPORTANT: return a Series indexed like df (positional index) to avoid
# pandas alignment issues when assigning back into df.
aligned = target.reindex(pd.to_datetime(df["date"], errors="coerce"))
aligned = pd.to_numeric(aligned, errors="coerce")
aligned = aligned.replace([np.inf, -np.inf], np.nan)
⋮----
@dataclass
class UnifiedXgbTrainResult
⋮----
region: Literal["us", "kr"]
model_path: str
meta_path: str
rows_labeled: int
rows_total: int
feature_count: int
y_mean: float
y_std: float
⋮----
@dataclass
class UnifiedXgbBackfillResult
⋮----
tickers_seen: int
tickers_updated: int
rows_updated: int
target_kind: str
probability_threshold: float
mode: str
⋮----
def _norm_cdf(x: float) -> float
⋮----
z = float(x)
t = 1.0 / (1.0 + 0.2316419 * abs(z))
d = 0.3989423 * np.exp(-z * z / 2.0)
p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))))
cdf = 1.0 - p
⋮----
mu_arr = np.asarray(mu, dtype=float)
s = np.asarray(sigma, dtype=float)
⋮----
s = np.full_like(mu_arr, float(s), dtype=float)
⋮----
s = np.broadcast_to(s, mu_arr.shape)
out = np.zeros_like(mu_arr, dtype=float)
bad = ~np.isfinite(s) | (s <= 1e-9)
⋮----
ok = ~bad
⋮----
z = (float(threshold) - mu_arr[ok]) / s[ok]
⋮----
"""
    Per-row sigma from quantile spread; invalid spread uses fallback_sigma.
    """
p10a = np.asarray(p10, dtype=float)
p90a = np.asarray(p90, dtype=float)
spread = p90a - p10a
raw = spread / P10_P90_WIDTH_Z
valid = np.isfinite(raw) & np.isfinite(spread) & (spread > 1e-12)
sigma_out = np.full(spread.shape[0], float(fallback_sigma), dtype=float)
⋮----
"""
    Write unified XGB probabilities back into state_daily_v2.xgb_prob_5d.

    This is required before PPO training: PPO consumes xgb_prob_5d from SQLite, so
    training must not leave the column at pipeline fallback 0.5 after unified XGB is trained.
    """
⋮----
resolved_artifacts = Path(artifacts_dir) if artifacts_dir else (Path(__file__).resolve().parent / "artifacts")
resolved_tag = (tag or ppo_tag_for_profile(None, region)).strip().upper()
⋮----
meta_path = resolved_artifacts / meta_fn
oof_path = resolved_artifacts / oof_fn
⋮----
boosters: list[object] = []
boosters_q10: list[object] = []
boosters_q90: list[object] = []
meta: dict[str, object] = {}
cols: list[str] = []
target_scale_inf = 1.0
is_classification = False
isotonic_rel = ""
sigma_cap_f = float("nan")
sigma_conformal = float("nan")
⋮----
if xgb is None:  # pragma: no cover
⋮----
meta = json.loads(meta_path.read_text(encoding="utf-8"))
cols = list(meta.get("feature_names") or [])
⋮----
model_type = str(meta.get("model_type", "")).strip()
is_classification = model_type == "binary_classification"
isotonic_rel = str(meta.get("isotonic_model") or "").strip()
⋮----
sigma_cap_f = float(meta.get("sigma_cap"))  # type: ignore[arg-type]
⋮----
sigma_conformal = float(meta.get("sigma_conformal"))  # type: ignore[arg-type]
⋮----
target_scale_inf = float(meta.get("target_scale", 1.0) or 1.0)
⋮----
ensemble_models = [str(x) for x in list(meta.get("ensemble_models") or []) if str(x).strip()]
⋮----
p = resolved_artifacts / rel
⋮----
b = xgb.Booster()
⋮----
bq = xgb.Booster()
⋮----
oof_df = pd.read_csv(oof_path)
required = {"ticker", "date", "xgb_prob_5d", "xgb_mu_5d"}
⋮----
oof_df = oof_df.dropna(subset=["date", "xgb_prob_5d", "xgb_mu_5d"]).copy()
⋮----
tickers_seen = 0
tickers_updated = 0
rows_updated = 0
path = Path(db_path)
conn = sqlite3.connect(path)
⋮----
df = pd.read_sql_query(
⋮----
X = df.reindex(columns=cols).apply(pd.to_numeric, errors="coerce").fillna(0.0).astype(float).to_numpy()
dmat = xgb.DMatrix(X, feature_names=cols)
⋮----
margins = [np.asarray(b.predict(dmat), dtype=float) for b in boosters]
margin_mean = np.mean(np.vstack(margins), axis=0)
probs = _sigmoid_np(margin_mean)
logits = _prob_to_logit_np(np.clip(probs, 1e-7, 1.0 - 1e-7))
rows = [
sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ? WHERE rowid = ?"
⋮----
preds = [np.asarray(b.predict(dmat), dtype=float) for b in boosters]
mu = np.mean(np.vstack(preds), axis=0) / target_scale_inf
sigma = float(sigma_conformal) if np.isfinite(sigma_conformal) and sigma_conformal > 0 else 1.0
⋮----
sigma = float(np.clip(sigma, 1e-9, sigma_cap_f))
⋮----
z = (float(VOLADJ_UP_THRESHOLD) - mu) / float(max(sigma, 1e-9))
p_raw = np.asarray([1.0 - _norm_cdf(float(v)) for v in z], dtype=float)
p_raw = np.clip(p_raw, 0.0, 1.0)
⋮----
p_cal = p_raw
⋮----
iso_path = resolved_artifacts / isotonic_rel
⋮----
from joblib import load as joblib_load  # type: ignore
except Exception:  # pragma: no cover
joblib_load = None  # type: ignore
⋮----
iso = joblib_load(str(iso_path))
⋮----
iso = pickle.loads(iso_path.read_bytes())
⋮----
p_cal = np.asarray(iso.predict(p_raw), dtype=float)
⋮----
p_cal = np.clip(p_cal, 0.0, 1.0)
⋮----
sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ?, xgb_sigma_5d = ? WHERE rowid = ?"
⋮----
key = df[["ticker", "date", "rowid"]].copy()
⋮----
m = key.merge(oof_df, how="inner", on=["ticker", "date"])
⋮----
meta_path = resolved_artifacts / meta_filename
oof_path = resolved_artifacts / oof_filename
⋮----
loaded: list[pd.DataFrame] = []
min_dt: pd.Timestamp | None = None
max_dt: pd.Timestamp | None = None
⋮----
df = load_state_daily_from_sqlite(ticker=t, db_path=db_path, state_table=state_table, min_rows=260)
⋮----
df = df.copy()
⋮----
dt = pd.to_datetime(df["date"], errors="coerce")
⋮----
dmin = pd.Timestamp(dt.min())
dmax = pd.Timestamp(dt.max())
min_dt = dmin if min_dt is None else min(min_dt, dmin)
max_dt = dmax if max_dt is None else max(max_dt, dmax)
⋮----
# Absolute-return regime: keep benchmark symbol for metadata only.
bench_sym = "SPY" if region == "us" else "^KS11"
⋮----
frames: list[pd.DataFrame] = []
⋮----
# IMPORTANT: build daily targets first, then downsample to non-overlapping
# rebalance rows. Filtering first would turn shift(-5) into ~25 trading days.
⋮----
rebalance_mask = pd.to_numeric(df["is_rebalance_5d"], errors="coerce").fillna(0).astype(int) == 1
⋮----
rebalance_mask = None
⋮----
df = df[rebalance_mask].copy()
⋮----
df = df.iloc[::5].copy()
⋮----
pooled = pd.concat(frames, ignore_index=True)
pooled = pooled.dropna(subset=["date", "target_5d_voladj", "target_5d_up"]).copy()
⋮----
pooled = pooled.dropna(subset=["target_5d_voladj"]).copy()
⋮----
cols = _feature_cols(pooled)
⋮----
y_vol = pooled["target_5d_voladj"].to_numpy(dtype=float)
y_up = pooled["target_5d_up"].to_numpy(dtype=int)
⋮----
X_orig = pooled[cols].apply(pd.to_numeric, errors="coerce").fillna(0.0).astype(float).to_numpy()
⋮----
rng_seed = 4242 if region == "us" else 4342
⋮----
n_jobs = max(1, (os.cpu_count() or 2) - 1)
cv_results: list[dict[str, float]] = []
fold_artifacts: list[str] = []
fold_artifacts_q10: list[str] = []
fold_artifacts_q90: list[str] = []
⋮----
splits = _purged_kfold_time_splits(
⋮----
oof_mu = np.full(len(pooled), np.nan, dtype=float)
oof_y = np.full(len(pooled), np.nan, dtype=float)
oof_up = np.full(len(pooled), np.nan, dtype=float)
fold_prefix = model_filename.replace(".json", "")
⋮----
rs = (4242 + i) if region == "us" else (4342 + i)
m_cv = xgb.XGBRegressor(**_xgb_regression_params(n_jobs=n_jobs, random_state=rs))
⋮----
mu_va = np.asarray(m_cv.predict(X_orig[va]), dtype=float)
⋮----
fold_name = f"{fold_prefix}_fold{i}.json"
⋮----
mae = float(mean_absolute_error(y_vol[va], mu_va))
⋮----
oof_mask = np.isfinite(oof_mu) & np.isfinite(oof_y) & np.isfinite(oof_up)
# Tag-based quantile filenames (kept for legacy compatibility; may be unused).
q10_fn = q10_fn
q90_fn = q90_fn
full_rs = 5142 if region == "us" else 5242
m_full = xgb.XGBRegressor(**_xgb_regression_params(n_jobs=n_jobs, random_state=full_rs))
⋮----
oof_df = pooled.loc[oof_mask, ["ticker", "date"]].copy()
mu_hat = oof_mu[oof_mask]
y_hat = oof_y[oof_mask]
up_true = oof_up[oof_mask].astype(int)
resid = np.abs(y_hat - mu_hat)
q = float(np.nanquantile(resid, 0.90)) if np.isfinite(resid).any() else 1.0
sigma_raw = float(q) / 1.281552
sigma = float(np.clip(sigma_raw, 0.5, 5.0))
⋮----
sigma = 1.0
z = (float(VOLADJ_UP_THRESHOLD) - mu_hat) / float(max(sigma, 1e-9))
⋮----
iso = IsotonicRegression(out_of_bounds="clip")
⋮----
iso_filename = f"isotonic_UNIFIED_{resolved_tag}.pkl"
iso_path = resolved_artifacts / iso_filename
⋮----
from joblib import dump as joblib_dump  # type: ignore
⋮----
joblib_dump = None  # type: ignore
⋮----
pos_rate = float(np.mean(up_true))
prob_vals = p_cal
````

## File: backend/naver_finance_enrich.py
````python
"""
네이버 페이 증권 종목 메인 페이지 보강: Jina Reader + (선택) Scrapling/requests HTML.
전일가·시세·기업개요·시총·뉴스 등 API/Yahoo 공백을 채운다.
"""
⋮----
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
⋮----
def _num(s: str | None) -> float | None
⋮----
t = s.replace(",", "").replace(" ", "").strip()
⋮----
v = float(t)
⋮----
def naver_item_main_url(code: str) -> str
⋮----
c = code.strip().zfill(6) if code.strip().isdigit() else code.strip()
⋮----
def _try_scrapling_html(url: str) -> str | None
⋮----
page = Fetcher.get(url, stealthy_headers=True, timeout=45)
text = getattr(page, "text", None)
⋮----
body = getattr(page, "body", None)
⋮----
def _try_requests_html(url: str) -> str | None
⋮----
r = requests.get(
⋮----
def fetch_naver_page_html(url: str) -> str | None
⋮----
"""Scrapling(가능 시) → 일반 requests 순."""
h = _try_scrapling_html(url)
⋮----
def parse_naver_from_plain_text(text: str, code: str) -> dict[str, Any]
⋮----
"""Jina text/markdown에서 추출."""
out: dict[str, Any] = {
⋮----
m = re.search(r"종목명\s+([^\n\r]+?)(?:\n|$)", text)
⋮----
m = re.search(r"종목코드\s+" + re.escape(code) + r"\s+([^\n\r]+)", text)
⋮----
ex = m.group(1).strip()
⋮----
m = re.search(r"전일가\s+_?([0-9,]+)_?", text)
⋮----
m = re.search(r"전일\s+_?([0-9,]+)_?", text)
⋮----
m = re.search(r"현재가\s+_?([0-9,]+)_?", text)
⋮----
m = re.search(r"오늘의시세\s+_?([0-9,]+)_?", text)
⋮----
m = re.search(r"시가\s+_?([0-9,]+)_?", text)
⋮----
m = re.search(r"고가\s+_?([0-9,]+)_?", text)
⋮----
m = re.search(r"저가\s+_?([0-9,]+)_?", text)
⋮----
# 시가총액: "1,063조 7,589억" / 단일 억
m = re.search(
⋮----
jo = _num(m.group(1)) or 0.0
eok = _num(m.group(2)) or 0.0
millions = jo * 1_000_000.0 + eok * 100.0
⋮----
m2 = re.search(
⋮----
eok = _num(m2.group(1))
⋮----
m = re.search(r"상장주식수\s*\|?\s*_?([0-9,]+)_?", text)
⋮----
m = re.search(r"상장주식수[^\d]{0,20}([0-9,]{6,})", text)
⋮----
# 기업개요: #### 기업개요 다음 블록
⋮----
blob = m.group(1).strip()
blob = re.sub(r"^[_*\s]+|[_*\s]+$", "", blob)
blob = re.sub(r"\s+", " ", blob)
⋮----
def parse_naver_news_from_text(text: str, code: str, limit: int = 25) -> list[dict[str, Any]]
⋮----
"""Jina 마크다운 본문에서 뉴스·공시 헤드라인 후보 추출."""
items: list[dict[str, Any]] = []
⋮----
# * "제목" … _MM/DD_  또는  * 제목 _MM/DD_
⋮----
title = (m.group(1) or m.group(2) or "").strip()
⋮----
d_s = m.group(3)
⋮----
now = datetime.now()
dt = datetime(now.year, int(mo), int(da))
⋮----
dt = datetime(now.year - 1, int(mo), int(da))
ts = int(dt.timestamp())
⋮----
ts = int(datetime.now().timestamp())
q = quote(title[:80])
⋮----
def parse_naver_from_html(html: str, code: str) -> dict[str, Any]
⋮----
"""HTML(Scrapling/requests)에서 보조 추출 — 텍스트 파서가 비었을 때 보강."""
⋮----
def rx(pat: str, group: int = 1) -> str | None
⋮----
m = re.search(pat, html, re.I | re.S)
⋮----
# 전일가 blind + 다음 td/em
⋮----
v = rx(r'blind">전일가</span>[^<]*</th>\s*<td[^>]*>\s*<em[^>]*>([0-9,]+)</em>')
⋮----
v = rx(r"전일가[^0-9]{0,40}([0-9,]{2,12})")
⋮----
v = rx(r'blind">오늘</span>[^<]*</span>\s*<em[^>]*>([0-9,]+)</em>')
⋮----
v = rx(r"id=\"_nowVal\"[^>]*>([0-9,]+)<")
⋮----
v = rx(r'<h2[^>]*class="wrap_company_h2"[^>]*>\s*<a[^>]*>([^<]+)</a>')
⋮----
v = rx(r"<title>([^<]+)\s*:\s*Npay")
⋮----
v = rx(
⋮----
tot = jo * 1_000_000.0 + eok * 100.0
⋮----
v = rx(r"상장주식수[^0-9]{0,40}([0-9,]{6,})")
⋮----
def parse_naver_news_from_html(html: str, code: str, limit: int = 20) -> list[dict[str, Any]]
⋮----
seen: set[str] = set()
⋮----
path = m.group(1)
title = re.sub(r"\s+", " ", m.group(2).strip())
⋮----
url = f"https://finance.naver.com{path}"
⋮----
_HTML_OVERRIDES_JINA_PRICE_KEYS = frozenset(
⋮----
def _overwrite_price_fields_from_html(merged: dict[str, Any], hf: dict[str, Any]) -> None
⋮----
"""Jina 마크다운이 잘못된 전일가 등을 먼저 넣어도, HTML 파싱이 있으면 가격 필드는 HTML이 우선."""
⋮----
v = hf.get(k)
⋮----
@dataclass
class NaverEnrichBundle
⋮----
fields: dict[str, Any] = field(default_factory=dict)
news: list[dict[str, Any]] = field(default_factory=list)
sources: list[str] = field(default_factory=list)
⋮----
def enrich_from_naver_finance(code: str) -> NaverEnrichBundle
⋮----
"""
    Jina → HTML(Scrapling/requests) 순으로 페이지를 받아 필드·뉴스 병합.
    """
url = naver_item_main_url(code)
bundle = NaverEnrichBundle()
merged: dict[str, Any] = {
all_news: list[dict[str, Any]] = []
⋮----
jina_text = jina_reader_fetch(url)
⋮----
jf = parse_naver_from_plain_text(jina_text, code)
⋮----
html = fetch_naver_page_html(url)
hf: dict[str, Any] = {}
⋮----
hf = parse_naver_from_html(html, code)
⋮----
# 중복 헤드라인 제거
seen_h: set[str] = set()
uniq: list[dict[str, Any]] = []
⋮----
h = n.get("headline") or ""
⋮----
SCRAPLING_FETCHER_AVAILABLE = False
⋮----
from scrapling.fetchers import Fetcher as _SF  # noqa: F401
⋮----
SCRAPLING_FETCHER_AVAILABLE = True
````

## File: backend/naver_mobile_api.py
````python
"""
네이버 모바일/폴링 공개 JSON API — HTML·Jina 없이 시총·밸류·시세·종목 뉴스·리서치 수집.
`/api/news/stock/{code}` 로 일반 뉴스를 가져오며, PC 증권 페이지 차단 시에도 동작하는 1차 소스.
"""
⋮----
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
REF_M = "https://m.stock.naver.com/"
REF_PC = "https://finance.naver.com/"
⋮----
def _headers_m() -> dict[str, str]
⋮----
def _headers_poll() -> dict[str, str]
⋮----
def _to_int(x: Any) -> int | None
⋮----
v = int(float(str(x).replace(",", "")))
⋮----
def _float_from_kr_ratio(s: str | None) -> float | None
⋮----
m = re.search(r"([0-9]+\.?[0-9]*)", str(s).replace(",", ""))
⋮----
v = float(m.group(1))
⋮----
def _parse_jo_eok_millions(s: str | None) -> float | None
⋮----
"""시가총액 문자열 → profile.marketCapitalization 단위(백만 KRW)."""
⋮----
t = str(s).replace(",", "")
jo = 0.0
eok = 0.0
mj = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*조", t)
⋮----
jo = float(mj.group(1))
me = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*억", t)
⋮----
eok = float(me.group(1))
⋮----
@dataclass
class NaverMobileEnrichment
⋮----
market_cap_krw: float | None = None
market_cap_millions: float | None = None
shares_outstanding: float | None = None
close: float | None = None
previous_close: float | None = None
open_p: float | None = None
high_p: float | None = None
low_p: float | None = None
pe: float | None = None
pb: float | None = None
dividend_yield_pct: float | None = None
stock_name: str | None = None
exchange_kor: str | None = None
description: str | None = None
# 네이버 모바일 integration industryCode — 거시 뉴스·섹터 감성용
industry_code: int | None = None
news: list[dict[str, Any]] = field(default_factory=list)
sources: list[str] = field(default_factory=list)
⋮----
def _fetch_polling(code: str) -> dict[str, Any] | None
⋮----
url = f"https://polling.finance.naver.com/api/realtime/domestic/stock/{code}"
⋮----
r = requests.get(url, headers=_headers_poll(), timeout=20)
⋮----
js = r.json()
rows = js.get("datas") or []
⋮----
def _fetch_integration(code: str) -> dict[str, Any] | None
⋮----
url = f"https://m.stock.naver.com/api/stock/{code}/integration"
⋮----
r = requests.get(url, headers=_headers_m(), timeout=20)
⋮----
def _parse_naver_news_datetime(s: str | None) -> int
⋮----
"""모바일 API datetime 문자열(YYYYMMDDHHmm 등) → Unix 초."""
⋮----
d = s.strip()
⋮----
def _strip_news_body(raw: str | None) -> str
⋮----
t = html_lib.unescape(str(raw))
t = re.sub(r"<[^>]+>", " ", t)
t = re.sub(r"\s+", " ", t).strip()
⋮----
def _flatten_naver_news_json(js: Any) -> list[dict[str, Any]]
⋮----
"""API 응답(리스트·단일 객체)에서 기사 dict 목록 추출."""
raw_items: list[dict[str, Any]] = []
⋮----
def _raw_news_item_to_entry(it: dict[str, Any], c: str) -> dict[str, Any] | None
⋮----
tit = it.get("titleFull") or it.get("title")
⋮----
title = str(tit).strip()[:200]
nid = str(it.get("id") or "")
url_n = str(it.get("mobileNewsUrl") or "").strip()
⋮----
url_n = f"https://n.news.naver.com/mnews/article/{oid}/{aid}"
ts = _parse_naver_news_datetime(str(it.get("datetime") or ""))
office = str(it.get("officeName") or "네이버 뉴스").strip() or "네이버 뉴스"
body = _strip_news_body(it.get("body"))
img = str(it.get("imageOriginLink") or "").strip()
⋮----
"""
    네이버 모바일 증권 공개 JSON — PC 스크래핑 없이 종목 뉴스 수집.
    `page` 를 올려 여러 페이지를 이어 붙이고, 헤드라인 기준 중복은 제거한다.

    https://m.stock.naver.com/api/news/stock/{code}?page=&pageSize=
    """
c = code.strip().zfill(6) if code.strip().isdigit() else code.strip()
out: list[dict[str, Any]] = []
seen: set[str] = set()
⋮----
url = f"https://m.stock.naver.com/api/news/stock/{c}?page={page}&pageSize={page_size}"
⋮----
r = requests.get(url, headers=_headers_m(), timeout=22)
⋮----
raw_items = _flatten_naver_news_json(js)
⋮----
added = 0
⋮----
entry = _raw_news_item_to_entry(it, c)
⋮----
# 새 기사가 하나도 없으면(전부 중복) 또는 한 페이지에 신규가 없으면 이후도 의미 없음
⋮----
def _apply_polling(row: dict[str, Any], out: NaverMobileEnrichment) -> None
⋮----
c = _to_int(row.get("closePriceRaw"))
chg = _to_int(row.get("compareToPreviousClosePriceRaw"))
⋮----
o = _to_int(row.get("openPriceRaw"))
h = _to_int(row.get("highPriceRaw"))
lo = _to_int(row.get("lowPriceRaw"))
⋮----
mvr = _to_int(row.get("marketValueFullRaw"))
⋮----
nm = row.get("stockName")
⋮----
ste = row.get("stockExchangeType") or {}
⋮----
nk = ste.get("nameKor") or ste.get("name")
⋮----
def _total_info_map(integ: dict[str, Any]) -> dict[str, dict[str, Any]]
⋮----
m: dict[str, dict[str, Any]] = {}
⋮----
c = x.get("code")
⋮----
def _apply_integration(integ: dict[str, Any], out: NaverMobileEnrichment) -> None
⋮----
nm = integ.get("stockName")
⋮----
desc = integ.get("description")
⋮----
ic = integ.get("industryCode")
⋮----
ti = _total_info_map(integ)
⋮----
mv = ti.get("marketValue", {}).get("value")
mm = _parse_jo_eok_millions(str(mv) if mv else "")
⋮----
per_v = ti.get("per", {}).get("value")
pbr_v = ti.get("pbr", {}).get("value")
div_v = ti.get("dividendYieldRatio", {}).get("value")
pe = _float_from_kr_ratio(str(per_v) if per_v else "")
pb = _float_from_kr_ratio(str(pbr_v) if pbr_v else "")
⋮----
dv = _float_from_kr_ratio(str(div_v).replace("%", " "))
⋮----
lc = ti.get("lastClosePrice", {}).get("value")
⋮----
v = _to_int(str(lc).replace(",", ""))
⋮----
nid = r.get("id")
tit = r.get("tit")
⋮----
title = str(tit).strip()
⋮----
wdt = str(r.get("wdt") or "")
ts = int(datetime.now().timestamp())
⋮----
ts = int(datetime.strptime(wdt[:8], "%Y%m%d").timestamp())
⋮----
url = f"https://finance.naver.com/research/company_read.naver?nid={nid}"
⋮----
def fetch_naver_mobile_enrichment(code: str) -> NaverMobileEnrichment
⋮----
out = NaverMobileEnrichment()
⋮----
poll = _fetch_polling(c)
⋮----
integ = _fetch_integration(c)
⋮----
api_news = fetch_naver_stock_news_api(c)
⋮----
# 일반 뉴스를 앞에 두고 리서치·기타는 뒤에 유지 (병합 단계에서 날짜순 정렬됨)
````

## File: backend/news
````

````

## File: backend/requirements.txt
````
fastapi>=0.115.0
uvicorn[standard]>=0.32.0
requests>=2.31.0
aiohttp>=3.9.0
cachetools>=5.3.0
python-multipart>=0.0.12
python-dotenv>=1.0.0
pandas>=2.2.0
pyarrow>=15.0.0
numpy>=1.26.0
yfinance>=0.2.48
pandas-market-calendars
pykrx>=1.2.7
python-dateutil>=2.9.0
ta>=0.11.0
xgboost>=2.1.0
scikit-learn>=1.4.0
gymnasium>=0.29.1
stable-baselines3>=2.3.2
torch>=2.2.0
tensorboard>=2.15.0
transformers>=4.40.0
sentencepiece
tiktoken
einops==0.8.1
tqdm==4.67.1
huggingface_hub>=1.5.0,<2.0
safetensors==0.6.2
# optional:
# fredapi>=0.5.2
````

## File: backend/train_kr_sector_multimodal.ps1
````powershell
param(
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [string]$DbPath = "ml\data_lake.db",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$Seed = 42,
  [switch]$SkipPipeline,
  [switch]$SkipTrain
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}

$krTickers = @(
  "005930.KS","000660.KS","006400.KS","011070.KS","042700.KS",
  "207940.KS","068270.KS","000100.KS","028300.KQ","302440.KS",
  "105560.KS","055550.KS","086790.KS","138040.KS","032830.KS",
  "005380.KS","000270.KS","012330.KS","008770.KS","035250.KS",
  "097950.KS","033780.KS","051900.KS","271560.KS","282330.KS",
  "096770.KS","010950.KS","078930.KS","267250.KS","017940.KS",
  "329180.KS","012450.KS","028260.KS","034020.KS","011200.KS",
  "005490.KS","051910.KS","010130.KS","011780.KS","086520.KQ",
  "365550.KS","395400.KS","330590.KS","352770.KS","293940.KS",
  "035420.KS","035720.KS","017670.KS","030200.KS","032640.KS",
  "015760.KS","036460.KS","004690.KS","017390.KS","117580.KS"
)

Write-Host "[KR multimodal] tickers=$($krTickers.Count) start=$Start end=$End db=$DbPath"
Write-Host "[KR multimodal] steps: data_pipeline -> train_agent (Finnhub/Ollama news pipeline removed)"

foreach ($ticker in $krTickers) {
  Write-Host ""
  Write-Host "=== $ticker ==="

  if (-not $SkipPipeline) {
    Write-Host " [1/2] data pipeline -> state_daily ($ticker)"
    py -m ml.data_pipeline `
      --ticker $ticker `
      --start $Start `
      --end $End `
      --db-path $DbPath `
      --fred-api-key $env:FRED_API_KEY `
      --fmp-api-key $env:FMP_API_KEY
  }

  if (-not $SkipTrain) {
    Write-Host " [2/2] PPO train -> best_model ($ticker)"
    py -m ml.train_agent `
      --ticker $ticker `
      --db-path $DbPath `
      --timesteps $Timesteps `
      --eval-ratio $EvalRatio `
      --seed $Seed
  }
}

Write-Host ""
Write-Host "[KR multimodal] DONE"
````

## File: backend/train_sector_drl.ps1
````powershell
param(
  [string]$Profile = "sector11-all",
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [string]$DbPath = "ml\\data_lake_v2.db",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$MaxTickers = 0,
  [switch]$UseMockFundamentals,
  [switch]$OnlyPipeline,
  [switch]$OnlyTrain,
  [switch]$DryRun
)

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}

$args = @(
  "-m", "ml.train_sector_universe",
  "--profile", $Profile,
  "--start", $Start,
  "--end", $End,
  "--db-path", $DbPath,
  "--timesteps", "$Timesteps",
  "--eval-ratio", "$EvalRatio"
)

if ($MaxTickers -gt 0) {
  $args += @("--max-tickers", "$MaxTickers")
}
if ($UseMockFundamentals) {
  $args += "--use-mock-fundamentals"
}
if ($OnlyPipeline) {
  $args += "--only-pipeline"
}
if ($OnlyTrain) {
  $args += "--only-train"
}
if ($DryRun) {
  $args += "--dry-run"
}

Write-Host "[train_sector_drl] Running: py $($args -join ' ')" -ForegroundColor Cyan
py @args
````

## File: backend/train_us_kr_from_csv_v2.ps1
````powershell
param(
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [string]$DbPath = "ml\data_lake_v2.db",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$Seed = 42,

  [switch]$OnlyUS,
  [switch]$OnlyKR,
  [switch]$SkipPipeline,
  [switch]$SkipTrain,
  [switch]$ContinueOnError,
  [ValidateSet("all","us1","us2","us3","us4","kr1","kr2")]
  [string]$Shard = "all"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}
if ($DbPath -eq "ml\data_lake_v2.db" -and $Shard -ne "all") {
  $DbPath = "ml\data_lake_v2_$($Shard).db"
}

function Get-TickerFromCsvPath([string]$fullPath) {
  $name = [System.IO.Path]::GetFileNameWithoutExtension($fullPath)
  if ($name.EndsWith("_news")) {
    return $name.Substring(0, $name.Length - 5).ToUpper()
  }
  return $name.ToUpper()
}

function Add-CsvFiles([System.Collections.Generic.List[object]]$acc, [string]$region) {
  $dir = Join-Path "ml\news" $region
  if (-not (Test-Path $dir)) { return }
  $files = Get-ChildItem -Path $dir -Filter "*_news.csv" -File | Sort-Object Name
  foreach ($f in $files) {
    $ticker = Get-TickerFromCsvPath $f.FullName
    $acc.Add([pscustomobject]@{
      region = $region
      ticker = $ticker
      csv = $f.FullName
    })
  }
}

$jobs = New-Object 'System.Collections.Generic.List[object]'
if (-not $OnlyKR) { Add-CsvFiles $jobs "us" }
if (-not $OnlyUS) { Add-CsvFiles $jobs "kr" }

if ($jobs.Count -eq 0) {
  throw "No CSV found. Expected files under ml\news\us or ml\news\kr (e.g. AAPL_news.csv)."
}

# Shard filter — split into N contiguous slices (remainder distributed to early shards).
function Get-ArrayShardSlice([object[]]$arr, [int]$numShards, [int]$shardIndex0) {
  $n = $arr.Count
  if ($n -eq 0 -or $numShards -lt 1) { return @() }
  if ($shardIndex0 -lt 0 -or $shardIndex0 -ge $numShards) { throw "shard index out of range: $shardIndex0 (numShards=$numShards)" }
  $base = [int][Math]::Floor($n / [double]$numShards)
  $rem = $n % $numShards
  $start = 0
  for ($i = 0; $i -lt $shardIndex0; $i++) {
    $chunk = if ($i -lt $rem) { $base + 1 } else { $base }
    $start += $chunk
  }
  $take = if ($shardIndex0 -lt $rem) { $base + 1 } else { $base }
  return @($arr | Select-Object -Skip $start -First $take)
}

$jobsArr = @($jobs.ToArray())
$usArr = @($jobsArr | Where-Object { $_.region -eq "us" } | Sort-Object ticker)
$krArr = @($jobsArr | Where-Object { $_.region -eq "kr" } | Sort-Object ticker)
$selected = @()
switch ($Shard) {
  "all" { $selected = @($jobsArr) }
  "us1" { $selected = @(Get-ArrayShardSlice $usArr 4 0) }
  "us2" { $selected = @(Get-ArrayShardSlice $usArr 4 1) }
  "us3" { $selected = @(Get-ArrayShardSlice $usArr 4 2) }
  "us4" { $selected = @(Get-ArrayShardSlice $usArr 4 3) }
  "kr1" { $selected = @(Get-ArrayShardSlice $krArr 2 0) }
  "kr2" { $selected = @(Get-ArrayShardSlice $krArr 2 1) }
}

$jobs = New-Object 'System.Collections.Generic.List[object]'
foreach ($j in $selected) { $jobs.Add($j) }

if ($jobs.Count -eq 0) {
  throw "No jobs selected after shard filter. shard=$Shard us_count=$($usArr.Count) kr_count=$($krArr.Count)"
}

Write-Host "[from-csv-v2] shard=$Shard count=$($jobs.Count) start=$Start end=$End db=$DbPath"
Write-Host "[from-csv-v2] steps: data_pipeline (state_daily_v2) -> train_agent (Google batch news extractor removed)"

$ok = 0
$fail = 0
$failedTickers = New-Object System.Collections.ArrayList

foreach ($job in $jobs) {
  Write-Host ""
  Write-Host "=== [$($job.region.ToUpper())] $($job.ticker) ==="
  Write-Host " csv: $($job.csv)"
  try {
    if (-not $SkipPipeline) {
      Write-Host " [1/2] data_pipeline (state_daily_v2) — XGBoost Predictor 학습/OOF 확률 생성 포함"
      $pipeArgs = @(
        "-m","ml.data_pipeline",
        "--ticker",$job.ticker,
        "--start",$Start,
        "--end",$End,
        "--db-path",$DbPath,
        "--state-table","state_daily_v2"
      )
      & py @pipeArgs
    }

    if (-not $SkipTrain) {
      Write-Host " [2/2] train_agent (state_daily_v2) — PPO Executor 학습"
      $trainArgs = @(
        "-m","ml.train_agent",
        "--ticker",$job.ticker,
        "--db-path",$DbPath,
        "--state-table","state_daily_v2",
        "--timesteps","$Timesteps",
        "--eval-ratio","$EvalRatio",
        "--seed","$Seed"
      )
      & py @trainArgs
    }

    $ok += 1
  }
  catch {
    $fail += 1
    [void]$failedTickers.Add("$($job.ticker): $($_.Exception.Message)")
    Write-Host " FAILED: $($_.Exception.Message)"
    if (-not $ContinueOnError) { throw }
  }
}

Write-Host ""
Write-Host "[from-csv-v2] done ok=$ok fail=$fail"
if ($fail -gt 0) {
  Write-Host "[from-csv-v2] failures:"
  foreach ($x in $failedTickers) { Write-Host " - $x" }
}
````

## File: backend/train_us_kr_from_csv.ps1
````powershell
param(
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [string]$DbPath = "ml\data_lake.db",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$Seed = 42,
  [switch]$OnlyUS,
  [switch]$OnlyKR,
  [switch]$SkipPipeline,
  [switch]$SkipTrain,
  [switch]$ContinueOnError,
  [ValidateSet("all","us-half1","us-half2","kr-all")]
  [string]$Shard = "all"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}
if ($DbPath -eq "ml\data_lake.db" -and $Shard -ne "all") {
  $DbPath = "ml\data_lake_$($Shard).db"
}

function Get-TickerFromCsvPath([string]$fullPath) {
  $name = [System.IO.Path]::GetFileNameWithoutExtension($fullPath)
  if ($name.EndsWith("_news")) {
    return $name.Substring(0, $name.Length - 5).ToUpper()
  }
  return $name.ToUpper()
}

function Add-CsvFiles([System.Collections.Generic.List[object]]$acc, [string]$region) {
  $dir = Join-Path "ml\news" $region
  if (-not (Test-Path $dir)) { return }
  $files = Get-ChildItem -Path $dir -Filter "*_news.csv" -File | Sort-Object Name
  foreach ($f in $files) {
    $ticker = Get-TickerFromCsvPath $f.FullName
    $acc.Add([pscustomobject]@{
      region = $region
      ticker = $ticker
      csv = $f.FullName
    })
  }
}

$jobs = New-Object 'System.Collections.Generic.List[object]'
if (-not $OnlyKR) { Add-CsvFiles $jobs "us" }
if (-not $OnlyUS) { Add-CsvFiles $jobs "kr" }

if ($jobs.Count -eq 0) {
  throw "No CSV found. Expected files under ml\news\us or ml\news\kr (e.g. AAPL_news.csv)."
}

# Shard filter: split US list into first/second half for parallel runs.
# Generic List -> array conversion can fail with @($jobs) in some shells, use ToArray() safely.
$jobsArr = @($jobs.ToArray())
$usArr = @($jobsArr | Where-Object { $_.region -eq "us" } | Sort-Object ticker)
$krArr = @($jobsArr | Where-Object { $_.region -eq "kr" } | Sort-Object ticker)
$usMid = [int][Math]::Ceiling($usArr.Count / 2.0)
$selected = @()
switch ($Shard) {
  "all"      { $selected = @($jobsArr) }
  "us-half1" {
    if ($usMid -gt 0) {
      $selected = @($usArr | Select-Object -First $usMid)
    }
    else {
      $selected = @()
    }
  }
  "us-half2" {
    if ($usArr.Count -gt $usMid) {
      $selected = @($usArr | Select-Object -Skip $usMid)
    }
    else {
      $selected = @()
    }
  }
  "kr-all"   { $selected = @($krArr) }
}

$jobs = New-Object 'System.Collections.Generic.List[object]'
foreach ($j in $selected) { $jobs.Add($j) }

if ($jobs.Count -eq 0) {
  throw "No jobs selected after shard filter. shard=$Shard us_count=$($usArr.Count) kr_count=$($krArr.Count)"
}

Write-Host "[from-csv] shard=$Shard count=$($jobs.Count) start=$Start end=$End db=$DbPath"
Write-Host "[from-csv] steps: data_pipeline -> train_agent (LLM news extraction removed)"

function Add-OptionalArg([System.Collections.Generic.List[string]]$args, [string]$flag, [string]$value) {
  if (-not [string]::IsNullOrWhiteSpace($value)) {
    $args.Add($flag) | Out-Null
    $args.Add($value) | Out-Null
  }
}

$ok = 0
$fail = 0
$failedTickers = New-Object System.Collections.ArrayList

foreach ($job in $jobs) {
  Write-Host ""
  Write-Host "=== [$($job.region.ToUpper())] $($job.ticker) ==="
  Write-Host " csv: $($job.csv)"

  try {
    if (-not $SkipPipeline) {
      Write-Host " [1/2] data_pipeline"
      $pipeArgs = New-Object 'System.Collections.Generic.List[string]'
      @(
        "-m","ml.data_pipeline",
        "--ticker",$job.ticker,
        "--start",$Start,
        "--end",$End,
        "--db-path",$DbPath
      ) | ForEach-Object { $pipeArgs.Add([string]$_) | Out-Null }
      Add-OptionalArg $pipeArgs "--fred-api-key" $env:FRED_API_KEY
      Add-OptionalArg $pipeArgs "--fmp-api-key" $env:FMP_API_KEY
      & py @pipeArgs
    }

    if (-not $SkipTrain) {
      Write-Host " [2/2] train_agent"
      $trainArgs = @(
        "-m","ml.train_agent",
        "--ticker",$job.ticker,
        "--db-path",$DbPath,
        "--timesteps","$Timesteps",
        "--eval-ratio","$EvalRatio",
        "--seed","$Seed"
      )
      & py @trainArgs
    }

    $ok += 1
  }
  catch {
    $fail += 1
    [void]$failedTickers.Add("$($job.ticker): $($_.Exception.Message)")
    Write-Host " FAILED: $($_.Exception.Message)"
    if (-not $ContinueOnError) {
      throw
    }
  }
}

Write-Host ""
Write-Host "[from-csv] done ok=$ok fail=$fail"
if ($fail -gt 0) {
  Write-Host "[from-csv] failures:"
  foreach ($x in $failedTickers) { Write-Host " - $x" }
}
````

## File: backend/web_fundamentals_fallback.py
````python
"""
US/KR 공통: r.jina.ai Reader로 Google Finance·Yahoo·네이버 페이지를 텍스트로 받아
시가총액, P/E, P/B, EV/EBITDA 등 공백 필드를 보완한다.
"""
⋮----
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
JINA_PREFIX = "https://r.jina.ai/"
⋮----
def jina_reader_fetch(url: str) -> str | None
⋮----
ju = JINA_PREFIX + url
r = requests.get(
⋮----
def _fpat(text: str, patterns: list[str]) -> float | None
⋮----
m = re.search(pat, text, re.I | re.M)
⋮----
raw = m.group(1).replace(",", "").replace(" ", "").replace("−", "-")
⋮----
def parse_market_cap_millions(text: str, market: Literal["US", "KR"]) -> float | None
⋮----
"""
    profile.marketCapitalization 단위와 동일하게 반환.
    US: 백만 USD, KR: 백만 KRW.
    """
⋮----
m = re.search(
⋮----
jo = float(m.group(1).replace(",", ""))
⋮----
m2 = re.search(
⋮----
eok = float(m2.group(1).replace(",", ""))
⋮----
suf = m2.group(2).upper()
mult = 1.0
⋮----
mult = 1_000_000.0
⋮----
mult = 1000.0
⋮----
def _usd_suffix_to_millions_usd(val: float, suffix: str) -> float | None
⋮----
def parse_valuation_from_text(text: str) -> dict[str, float | None]
⋮----
out: dict[str, float | None] = {
⋮----
def _google_suffix_us(exchange: str | None) -> str
⋮----
e = exchange.upper().replace(" ", "")
⋮----
urls: list[str] = []
y = (yahoo_symbol or ticker).strip()
⋮----
raw = ticker.replace(".KS", "").replace(".KQ", "").strip()
code = raw.zfill(6) if raw.isdigit() else raw
ys = y
⋮----
ys = f"{code}.KQ"
⋮----
ys = f"{code}.KS"
suf = "KOSDAQ" if ".KQ" in ys.upper() else "KRX"
# 네이버 증권 우선 (국내 시총·밸류 정확도), 야후 보조, 구글은 최후
⋮----
suf = _google_suffix_us(exchange)
⋮----
"""
    (metric에 넣을 부분 필드, profile.marketCapitalization 보정값)
    보정값 단위: US 백만 USD / KR 백만 KRW.
    """
metric: dict[str, float | None] = {
mcap_millions: float | None = None
⋮----
body = jina_reader_fetch(url)
⋮----
mcap = parse_market_cap_millions(body, market)
⋮----
mcap_millions = mcap
vals = parse_valuation_from_text(body)
⋮----
def merge_metric_patch(dst: dict[str, Any], patch: dict[str, float | None]) -> None
````

## File: index.html
````html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>StockLens AI — 다계층 뉴스 인텔리전스 + LLM 주식 분석</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
````

## File: package.json
````json
{
  "name": "react-vite-tailwind",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "backtest:quick": "tsx src/scripts/quickBacktest.ts"
  },
  "dependencies": {
    "clsx": "2.1.1",
    "lucide-react": "^1.7.0",
    "react": "19.2.3",
    "react-dom": "19.2.3",
    "recharts": "^3.8.1",
    "tailwind-merge": "3.4.0"
  },
  "devDependencies": {
    "@tailwindcss/vite": "4.1.17",
    "@types/node": "^22.0.0",
    "@types/react": "19.2.7",
    "@types/react-dom": "19.2.3",
    "@vitejs/plugin-react": "5.1.1",
    "tailwindcss": "4.1.17",
    "tsx": "^4.21.0",
    "typescript": "5.9.3",
    "vite": "7.2.4",
    "vite-plugin-singlefile": "2.3.0"
  }
}
````

## File: prediction/config.py
````python
"""Single source of truth for pipeline constants."""
⋮----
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
⋮----
MACRO_RET_1 = 1
MACRO_RET_5 = 5
MACRO_RET_20 = 20
MACRO_Z_WINDOW = 252
REGIME_Z_TH = 1.0
FEAR_EXTREME = 25
GREED_EXTREME = 75
⋮----
N_US_UNIVERSE = 300
N_KR_UNIVERSE = 300
N_UNIVERSE = N_US_UNIVERSE
⋮----
def n_universe(market: str | None = None) -> int
⋮----
"""Return fixed universe row count for `us` or `kr` (default from PREDICTION_MARKET env)."""
⋮----
m = str(market or os.environ.get("PREDICTION_MARKET", "us")).strip().lower()
````

## File: prediction/README.md
````markdown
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
````

## File: prediction/requirements.txt
````
numpy==1.26.4
pandas==2.2.2
pyarrow==16.1.0
scikit-learn==1.5.0
lightgbm==4.3.0
fastapi==0.111.0
uvicorn==0.30.1
joblib==1.4.2
pydantic==2.7.4
````

## File: prediction/scripts/check_universe_ohlcv.py
````python
#!/usr/bin/env python3
"""Verify universe.csv tickers normalize and OHLCV files exist (prep for training).

Run from repo root: python prediction/scripts/check_universe_ohlcv.py
Or: cd prediction && python scripts/check_universe_ohlcv.py
"""
⋮----
_PRED = Path(__file__).resolve().parents[1]
⋮----
def scan(market: str) -> tuple[list[str], list[tuple[str, str]]]
⋮----
# reload-ish: paths uses env at call time via market_id()
u = load_universe(market)
od = ohlcv_dir(market)
missing: list[str] = []
bad_norm: list[tuple[str, str]] = []
⋮----
t = str(r["ticker"]).strip()
⋮----
k = normalize_ticker_file_key(t, market)
⋮----
def main() -> int
⋮----
any_bad = False
⋮----
u = load_universe(m)
mc = macro_csv(m)
macro_ok = mc.is_file()
⋮----
any_bad = True
⋮----
preview = ", ".join(miss[:20])
more = f" (+{len(miss) - 20} more)" if len(miss) > 20 else ""
⋮----
smoke = "--smoke-panel" in sys.argv
⋮----
rows = len(panel_raw)
tks = summary.loaded_tickers
````

## File: prediction/src/__init__.py
````python

````

## File: prediction/src/api.py
````python
"""Standalone FastAPI app — from prediction/: uvicorn src.api:app --reload."""
⋮----
app = FastAPI(title="US300 LightGBM Predict", version="1.0")
⋮----
@app.on_event("startup")
def _startup() -> None
⋮----
@app.get("/health")
def health() -> dict[str, str]
````

## File: prediction/src/calibration.py
````python
"""Probability calibration (isotonic)."""
⋮----
def fit_isotonic(p_raw: np.ndarray, y_binary: np.ndarray) -> IsotonicRegression
⋮----
iso = IsotonicRegression(out_of_bounds="clip")
⋮----
def transform(iso: IsotonicRegression, p_raw: np.ndarray) -> np.ndarray
⋮----
def save_iso(path: Path, iso: IsotonicRegression) -> None
⋮----
def load_iso(path: Path) -> IsotonicRegression
⋮----
obj = joblib.load(path)
````

## File: prediction/src/conformal.py
````python
"""Conformalized quantile regression adjustment (CQR)."""
⋮----
def nonconformity_scores(q10_hat: np.ndarray, q90_hat: np.ndarray, z_actual: np.ndarray) -> np.ndarray
⋮----
def compute_qhat_calib(s: np.ndarray, quantile: float = 0.80) -> float
⋮----
def adjusted_intervals(q10_hat: np.ndarray, q90_hat: np.ndarray, qhat: float) -> tuple[np.ndarray, np.ndarray]
⋮----
lz = q10_hat - qhat
uz = q90_hat + qhat
⋮----
def restore_y_scale(lz: np.ndarray, uz: np.ndarray, z_mean_hat: np.ndarray, sigma60: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]
⋮----
y_mean = z_mean_hat * sigma60
y_low = lz * sigma60
y_high = uz * sigma60
⋮----
def save_qhat(path: Path, qhat: float, meta: dict | None = None) -> None
⋮----
d = {"qhat": qhat, **(meta or {})}
⋮----
def load_conformal_state(path: Path) -> tuple[float, dict]
⋮----
d = json.loads(path.read_text())
````

## File: prediction/src/cross_sectional.py
````python
"""Cross-sectional mean/std for stock numeric features (1–37 only)."""
⋮----
def compute_cs_stats(panel: pd.DataFrame) -> pd.DataFrame
⋮----
"""Uses rows where all STOCK_NUMERIC_FEATURES are non-null per (date, ticker)."""
dates = sorted(panel["date"].unique())
rows = []
⋮----
g = panel.loc[panel["date"] == d, STOCK_NUMERIC_FEATURES].dropna(how="any")
⋮----
mu = g.mean(axis=0, numeric_only=True)
sig = g.std(axis=0, ddof=0, numeric_only=True).replace(0, np.nan).fillna(0.0)
rec = {"date": d}
⋮----
s = float(sig[f])
⋮----
def apply_cs_row(row: pd.Series, cs_row: pd.Series) -> pd.Series
⋮----
out = row.copy()
⋮----
mu = float(cs_row[f"{f}__mu"])
sd = float(cs_row[f"{f}__sigma"])
⋮----
v = float(row[f])
⋮----
def lookup_cs_stats_date(as_of: pd.Timestamp, cs_stats: pd.DataFrame) -> pd.Timestamp | None
⋮----
prior = cs_stats.index[cs_stats.index <= as_of]
⋮----
def apply_cs(panel: pd.DataFrame, cs_stats: pd.DataFrame) -> pd.DataFrame
⋮----
df = panel.merge(cs_stats, left_on="date", right_index=True, how="left")
⋮----
mu = df[f"{f}__mu"].astype(float)
sig = df[f"{f}__sigma"].astype(float)
sig_safe = sig.replace(0, np.nan)
x = df[f].astype(float)
````

## File: prediction/src/cv.py
````python
"""Walk-forward CV fold indices (train_dates_full only)."""
⋮----
@dataclass(frozen=True)
class Fold
⋮----
train_dates: np.ndarray
val_dates: np.ndarray
⋮----
def make_walk_forward_folds(train_dates_full: np.ndarray) -> list[Fold]
⋮----
"""train_dates_full ascending unique trading dates inside training region."""
td = np.asarray(train_dates_full)
L = len(td)
folds: list[Fold] = []
⋮----
val_end_idx = L - 1 - k * VAL_DAYS
val_start_idx = L - VAL_DAYS - k * VAL_DAYS
⋮----
train_end_idx = val_start_idx - GAP_DAYS - 1
⋮----
train_part = td[: train_end_idx + 1]
val_part = td[val_start_idx : val_end_idx + 1]
````

## File: prediction/src/data_provider.py
````python
"""Load universe, OHLCV, macro CSVs — no downloads."""
⋮----
import paths  # noqa: F401 — inserts prediction root on sys.path for `config`
⋮----
OHLCV_COLS = ["date", "open", "high", "low", "close", "adj_close", "volume"]
⋮----
MACRO_INTERNAL_COLS = [
⋮----
# KR daily macro file uses Korean-labelled headers → same internal slots as US (features_macro unchanged).
COLUMN_MAP_KR: dict[str, str] = {
⋮----
def _market(m: str | None) -> str
⋮----
def normalize_ticker_file_key(ticker: str, market: str | None = None) -> str
⋮----
"""Universe ticker key and OHLCV basename (uppercase US; 6-digit KR)."""
t = str(ticker).strip().upper()
m = _market(market)
⋮----
t = re.sub(r"\.(KS|KQ)$", "", t)
⋮----
def load_universe(market: str | None = None) -> pd.DataFrame
⋮----
uni_path = universe_csv(m)
n_exp = n_universe(m)
df = pd.read_csv(uni_path, dtype={"ticker": str, "sector": str})
⋮----
def apply_adjusted_prices(raw: pd.DataFrame) -> pd.DataFrame
⋮----
"""adj_factor = adj_close / close; scale OHLC."""
df = raw.copy()
cf = df["adj_close"].astype(float) / df["close"].astype(float).replace(0, float("nan"))
⋮----
def load_ohlcv_ticker(ticker: str, market: str | None = None) -> pd.DataFrame
⋮----
file_key = normalize_ticker_file_key(ticker, m)
path = ohlcv_dir(m) / f"{file_key}.csv"
⋮----
df = pd.read_csv(path, dtype={"date": str})
⋮----
df = df.sort_values("date").reset_index(drop=True)
df = df.dropna(subset=["open", "high", "low", "close", "adj_close", "volume"])
⋮----
def _rename_kr_macro_columns(df: pd.DataFrame) -> pd.DataFrame
⋮----
"""Map Korean-labelled macro headers to internal role columns."""
rename_map: dict[str, str] = {}
⋮----
out = df.rename(columns=rename_map)
⋮----
def load_macro_raw(market: str | None = None) -> pd.DataFrame
⋮----
csv_path = macro_csv(m)
⋮----
df = pd.read_csv(csv_path)
⋮----
df = _rename_kr_macro_columns(df)
⋮----
_ = df[c]
````

## File: prediction/src/dataset.py
````python
"""Date splits, sample masks, winsorization helpers."""
⋮----
import paths  # noqa: F401
⋮----
def training_numeric_cols() -> list[str]
⋮----
def valid_sample_mask(panel: pd.DataFrame, eligible_dates: set | None = None) -> pd.Series
⋮----
"""Rows usable if all features + label + sigma60 complete and date in cs-eligible."""
nc = training_numeric_cols()
feat_ok = panel[nc].notna().all(axis=1)
lbl_ok = panel[["y", "sigma60", "z", "up"]].notna().all(axis=1)
sig_ok = panel["sigma60"] != 0
⋮----
dd = panel["date"].isin(eligible_dates)
⋮----
def macro_warmup_eligible_dates(panel: pd.DataFrame) -> set
⋮----
"""Dates where merged macro rolling z252 exists (macro itself must have warmed up)."""
ok = panel[MACRO_FEATURE_NAMES].notna().all(axis=1)
⋮----
def cs_eligible_dates(panel: pd.DataFrame) -> set
⋮----
dates = sorted(panel["date"].unique())
eligible = []
⋮----
sub = panel.loc[
⋮----
def split_all_dates(unique_sorted_dates: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]
⋮----
test_dates = unique_sorted_dates[-TEST_DAYS:]
cal_dates = unique_sorted_dates[-TEST_DAYS - CALIBRATION_DAYS : -TEST_DAYS]
train_dates_full = unique_sorted_dates[: -TEST_DAYS - CALIBRATION_DAYS]
⋮----
def winsor_fit(panel_train: pd.DataFrame, cols: list[str]) -> dict[str, tuple[float, float]]
⋮----
bounds: dict[str, tuple[float, float]] = {}
⋮----
s = pd.to_numeric(panel_train[c], errors="coerce").dropna()
⋮----
lo = float(np.percentile(s, 0.5, method="linear"))
hi = float(np.percentile(s, 99.5, method="linear"))
⋮----
def winsor_apply(panel: pd.DataFrame, bounds: dict[str, tuple[float, float]], cols: list[str]) -> pd.DataFrame
⋮----
out = panel.copy()
⋮----
def save_winsor_bounds(path: Path, bounds: dict[str, tuple[float, float]]) -> None
⋮----
ser = {k: {"lo": v[0], "hi": v[1]} for k, v in bounds.items()}
⋮----
def load_winsor_bounds(path: Path) -> dict[str, tuple[float, float]]
⋮----
d = json.loads(path.read_text())
⋮----
def winsor_row(row: pd.Series, bounds: dict[str, tuple[float, float]], cols: list[str]) -> pd.Series
⋮----
out = row.copy()
````

## File: prediction/src/features_macro.py
````python
"""Macro / regime features 40–60 on macro calendar; merge as-of later."""
⋮----
import paths  # noqa: F401
⋮----
MACRO_FEATURE_NAMES = [
⋮----
def _ts_z252(s: pd.Series, window: int = MACRO_Z_WINDOW) -> pd.Series
⋮----
m = s.rolling(window, min_periods=window).mean()
sd = s.rolling(window, min_periods=window).std(ddof=1)
out = (s - m) / sd.replace(0, np.nan)
⋮----
def build_macro_features(macro: pd.DataFrame) -> pd.DataFrame
⋮----
"""Expect sorted macro by date; returns same index with 40–60 columns."""
df = macro.sort_values("date").copy()
vix = df["vix_close"].astype(float)
dxy = df["dxy_close"].astype(float)
us10y = df["us10y_yield"].astype(float) / 100.0
us2y = df["us2y_yield"].astype(float) / 100.0
effr_d = df["effr"].astype(float) / 100.0
fear = df["fear_greed"].astype(float)
⋮----
vix_log = np.log(vix.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
dxy_log = np.log(dxy.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
⋮----
def logret(series: pd.Series, lag: int) -> pd.Series
⋮----
prev = series.shift(lag)
⋮----
vix_ret_1 = logret(vix, MACRO_RET_1)
vix_ret_5 = logret(vix, MACRO_RET_5)
vix_ret_20 = logret(vix, MACRO_RET_20)
dxy_ret_1 = logret(dxy, MACRO_RET_1)
dxy_ret_5 = logret(dxy, MACRO_RET_5)
dxy_ret_20 = logret(dxy, MACRO_RET_20)
⋮----
us10y_level = us10y
us2y_level = us2y
effr_level = effr_d
yc_slope = us10y - us2y
us10y_chg_5 = us10y - us10y.shift(MACRO_RET_5)
us2y_chg_5 = us2y - us2y.shift(MACRO_RET_5)
effr_chg_20 = effr_d - effr_d.shift(MACRO_RET_20)
fear_centered = (fear - 50.0) / 50.0
fear_chg_5 = fear - fear.shift(MACRO_RET_5)
⋮----
vix_log_z252 = _ts_z252(vix_log)
dxy_log_z252 = _ts_z252(dxy_log)
yc_slope_z252 = _ts_z252(yc_slope)
fear_centered_z252 = _ts_z252(fear_centered)
⋮----
diag_vix_close = vix.astype(float)
diag_dxy_close = dxy.astype(float)
diag_fear_greed = fear.astype(float)
⋮----
out = pd.DataFrame(
⋮----
def merge_macro_asof(stock_dates: pd.DataFrame, macro_feat: pd.DataFrame) -> pd.DataFrame
⋮----
"""Left: rows with column 'date'; right: macro_feat with 'date'."""
left = stock_dates.sort_values("date").copy()
right = macro_feat.sort_values("date").copy()
merged = pd.merge_asof(left, right, on="date", direction="backward")
````

## File: prediction/src/features_stock.py
````python
"""Stock numeric features 1–37 per spec (+ adj prices + r1 for macro join)."""
⋮----
import paths  # noqa: F401
⋮----
STOCK_NUMERIC_FEATURES = [
⋮----
def _zero_div(num: pd.Series | float, den: pd.Series | float) -> pd.Series
⋮----
"""Elementwise num/den; den==0 → 0."""
⋮----
num = pd.Series(num) if isinstance(num, (int, float)) else num
den = pd.Series(den) if isinstance(den, (int, float)) else den.astype(float).replace(0, np.nan)
out = num.astype(float) / den
⋮----
def _linreg_slope_60(close_adj: pd.Series) -> pd.Series
⋮----
x = np.arange(60, dtype=float)
xmean = x.mean()
xdm = x - xmean
den = float(np.dot(xdm, xdm))
⋮----
slopes = []
vals = close_adj.astype(float).values
n = len(vals)
out = np.full(n, np.nan)
⋮----
y = vals[i - 59 : i + 1]
ymean = y.mean()
ydm = y - ymean
⋮----
def _wilder_rsi(close_adj: pd.Series, period: int = RSI_PERIOD) -> pd.Series
⋮----
delta = close_adj.diff()
gain = delta.clip(lower=0.0)
loss = (-delta.clip(upper=0.0))
n = len(close_adj)
rsi = np.full(n, np.nan)
avg_g = np.nan
avg_l = np.nan
⋮----
avg_g = float(gain.iloc[i - period + 1 : i + 1].mean())
avg_l = float(loss.iloc[i - period + 1 : i + 1].mean())
⋮----
avg_g = (avg_g * (period - 1) + float(gain.iloc[i])) / period
avg_l = (avg_l * (period - 1) + float(loss.iloc[i])) / period
⋮----
rs = avg_g / avg_l
⋮----
def compute_stock_features(ohlcv_adj: pd.DataFrame) -> pd.DataFrame
⋮----
"""
    Input: daily OHLCV with open_adj, high_adj, low_adj, close_adj, volume (>=0).
    Output: same index, feature columns + r1 (for labels).
    """
c = ohlcv_adj["close_adj"].astype(float)
h = ohlcv_adj["high_adj"].astype(float)
lo = ohlcv_adj["low_adj"].astype(float)
vol = ohlcv_adj["volume"].astype(float).clip(lower=0.0)
⋮----
r1 = np.log(c / c.shift(1).replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
⋮----
def sum_logret(w: int) -> pd.Series
⋮----
ret_1 = r1
ret_5 = sum_logret(5)
ret_10 = sum_logret(10)
ret_20 = sum_logret(20)
ret_60 = sum_logret(60)
⋮----
def rv(w: int) -> pd.Series
⋮----
rv_10 = rv(10)
rv_20 = rv(20)
rv_60 = rv(60)
rv_ratio_10_60 = _zero_div(rv_10, rv_60)
rv_ratio_20_60 = _zero_div(rv_20, rv_60)
⋮----
sma_5 = c.rolling(5, min_periods=5).mean()
sma_20 = c.rolling(20, min_periods=20).mean()
sma_60 = c.rolling(60, min_periods=60).mean()
close_sma5 = _zero_div(c, sma_5) - 1.0
close_sma20 = _zero_div(c, sma_20) - 1.0
close_sma60 = _zero_div(c, sma_60) - 1.0
⋮----
ema12 = c.ewm(span=EMA_FAST, adjust=False).mean()
ema26 = c.ewm(span=EMA_SLOW, adjust=False).mean()
macd = ema12 - ema26
macd_signal = macd.ewm(span=MACD_SIGNAL, adjust=False).mean()
macd_hist = macd - macd_signal
⋮----
linreg_slope_60 = _linreg_slope_60(c)
linreg_slope_60_norm = _zero_div(linreg_slope_60, c)
⋮----
bb_mid = sma_20
bb_std = c.rolling(BB_PERIOD, min_periods=BB_PERIOD).std(ddof=1)
bb_upper = bb_mid + BB_K * bb_std
bb_lower = bb_mid - BB_K * bb_std
bb_width = _zero_div(bb_upper - bb_lower, bb_mid)
z_close_20 = _zero_div(c - bb_mid, bb_std)
⋮----
tr1 = h - lo
tr2 = (h - c.shift(1)).abs()
tr3 = (lo - c.shift(1)).abs()
tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
atr_14 = tr.rolling(ATR_PERIOD, min_periods=ATR_PERIOD).mean()
atr14_norm = _zero_div(atr_14, c)
⋮----
rsi_14 = _wilder_rsi(c, RSI_PERIOD)
⋮----
ll = lo.rolling(STOCH_PERIOD, min_periods=STOCH_PERIOD).min()
hh = h.rolling(STOCH_PERIOD, min_periods=STOCH_PERIOD).max()
rng = hh - ll
stoch_k_14 = _zero_div(100.0 * (c - ll), rng)
stoch_d_3 = stoch_k_14.rolling(STOCH_D_PERIOD, min_periods=STOCH_D_PERIOD).mean()
⋮----
log_volume = np.log1p(vol)
log_dollar_volume = np.log1p(c * vol)
lv_mean = log_volume.rolling(VOL_Z_WINDOW, min_periods=VOL_Z_WINDOW).mean()
lv_std = log_volume.rolling(VOL_Z_WINDOW, min_periods=VOL_Z_WINDOW).std(ddof=1)
vol_z_20 = _zero_div(log_volume - lv_mean, lv_std.replace(0, np.nan))
⋮----
abs_r1 = r1.abs()
denom = c * vol + 1e-12
illiq_u = _zero_div(abs_r1, denom)
amihud_illiquidity_20 = illiq_u.rolling(ILLIQ_WINDOW, min_periods=ILLIQ_WINDOW).mean()
⋮----
feat = pd.DataFrame(
````

## File: prediction/src/features.py
````python
"""Build ticker × date panel: raw stock features + macro (merge-as-of)."""
⋮----
def _brief_exc(exc: BaseException, max_len: int = 480) -> str
⋮----
name = type(exc).__name__
msg = str(exc).strip() or "(no message)"
s = f"{name}: {msg}"
⋮----
@dataclass
class PanelBuildSummary
⋮----
"""Per-ticker OHLCV/feature failures are collected; training continues with the rest."""
⋮----
market: str
universe_rows: int
loaded_tickers: int
failures: list[tuple[str, str]]
⋮----
def to_report_dict(self) -> dict[str, Any]
⋮----
def _print_panel_build_summary(summary: PanelBuildSummary) -> None
⋮----
n = summary.universe_rows
ok = summary.loaded_tickers
fail_n = len(summary.failures)
⋮----
show = summary.failures[:40]
⋮----
ell = err if len(err) <= 220 else err[:217] + "..."
⋮----
tail = fail_n - len(show)
⋮----
def universe_cat_mappings(universe: pd.DataFrame) -> tuple[dict[str, int], dict[str, int], list[str], list[str]]
⋮----
"""Ticker alphabetical → 0..N-1; sector alphabetical → 0..K-1."""
u = universe.copy()
⋮----
tick_sorted = sorted(u["ticker"].unique())
sec_sorted = sorted({str(s) for s in u["sector"]})
ticker_id_map = {t: i for i, t in enumerate(tick_sorted)}
sector_id_map = {s: i for i, s in enumerate(sec_sorted)}
⋮----
"""
    panel: raw stock numeric + macro + ids + labels helpers (close_adj, r1, y, sigma60, z, up)
    macro_feat: enriched macro calendar
    summary: tickers that failed (any exception) are skipped; see printed summary and report.json
    """
mkt = paths.market_id(market)
universe = load_universe(mkt)
⋮----
macro_raw = load_macro_raw(mkt)
macro_feat = build_macro_features(macro_raw)
⋮----
parts: list[pd.DataFrame] = []
failures: list[tuple[str, str]] = []
nu = len(universe)
⋮----
tkr = str(row["ticker"]).strip().upper()
sec = str(row["sector"])
⋮----
ohlc = load_ohlcv_ticker(tkr, mkt)
ohlc = ohlc.sort_values("date").reset_index(drop=True)
sub = ohlc[["open_adj", "high_adj", "low_adj", "close_adj", "volume"]].copy()
feats = compute_stock_features(sub)
⋮----
blk = feats.copy()
⋮----
blk = blk.sort_values("date").reset_index(drop=True)
⋮----
blk = merge_macro_asof(blk, macro_feat)
⋮----
summary = PanelBuildSummary(
⋮----
panel = pd.concat(parts, ignore_index=True)
panel = panel.loc[panel["date"] >= macro_feat["date"].min()].reset_index(drop=True)
⋮----
g_close = panel.groupby("ticker")["close_adj"]
⋮----
numeric_cols = STOCK_NUMERIC_FEATURES + MACRO_FEATURE_NAMES
⋮----
FEATURE_COLUMNS_ORDER = STOCK_NUMERIC_FEATURES + MACRO_FEATURE_NAMES + ["ticker_id", "sector_id"]
````

## File: prediction/src/models.py
````python
"""LightGBM constructors — fixed hyperparameters."""
⋮----
COMMON_LGBM_PARAMS: dict[str, Any] = {
⋮----
N_ESTIMATORS = 4000
EARLY_STOPPING_ROUNDS = 200
⋮----
CATEGORICAL_FEATURES = ["ticker_id", "sector_id"]
⋮----
def _merge(params: dict[str, Any]) -> dict[str, Any]
⋮----
def build_regressor_mean() -> dict[str, Any]
⋮----
def build_quantile(alpha: float) -> dict[str, Any]
⋮----
def build_binary(scale_pos_weight: float) -> dict[str, Any]
⋮----
valid_sets = [train_set, val_set]
callbacks = [lgb.early_stopping(EARLY_STOPPING_ROUNDS)]
⋮----
valid_sets = [train_set]
callbacks = []
⋮----
booster = lgb.train(
bi = getattr(booster, "best_iteration", None)
⋮----
bi = booster.current_iteration()
````

## File: prediction/src/paths.py
````python
"""Repo root / prediction-root path resolution (US vs KR via PREDICTION_MARKET or explicit `market=`)."""
⋮----
_PRED_SRC = Path(__file__).resolve().parent
_PREDICTION_ROOT = _PRED_SRC.parent
⋮----
REPO_ROOT = _PREDICTION_ROOT.parent
⋮----
_ENV_MARKET = "PREDICTION_MARKET"
⋮----
def market_id(explicit: str | None = None) -> str
⋮----
m = (explicit or os.environ.get(_ENV_MARKET, "us")).strip().lower()
⋮----
def data_dir(market: str | None = None) -> Path
⋮----
m = market_id(market)
nested = REPO_ROOT / "data" / "markets" / m
⋮----
legacy = REPO_ROOT / "data"
⋮----
def universe_csv(market: str | None = None) -> Path
⋮----
def ohlcv_dir(market: str | None = None) -> Path
⋮----
def macro_csv(market: str | None = None) -> Path
⋮----
base = data_dir(market) / "macro"
⋮----
p = base / "macro_daily.csv"
⋮----
leg = REPO_ROOT / "data" / "macro" / "macro_daily.csv"
⋮----
def artifacts_dir(market: str | None = None) -> Path
⋮----
nested = _PREDICTION_ROOT / "artifacts" / m
⋮----
legacy = _PREDICTION_ROOT / "artifacts"
````

## File: prediction/src/predict.py
````python
"""Single-ticker inference using saved artifacts."""
⋮----
import paths  # noqa: F401
⋮----
from schemas import Diagnostics, MacroRegimeDiag, PredInterval, PredictResponse  # noqa: TC001
⋮----
OOD_MACRO_FOR_SCORE = [
⋮----
_CACHE: dict[str, dict[str, object]] = {}
⋮----
def _artifact(rel: Path | str, market: str) -> Path
⋮----
def load_models_and_stats(market: str | None = None) -> None
⋮----
"""Load CSV/Parquet/boosters once per market (safe to repeat)."""
m = paths.market_id(market)
c = _CACHE.setdefault(m, {})
⋮----
ad = paths.artifacts_dir(m)
⋮----
cs_path = _artifact("cs_stats.parquet", m)
⋮----
rounds = rounds or {}
_fb = 4000
⋮----
meta_path = _artifact("report.json", m)
⋮----
rep = json.loads(meta_path.read_text())
wr = float(rep.get("calibration_W_ref_y", 0.0))
⋮----
uni = load_universe(m)
⋮----
def _confidence(y_low: float, y_high: float, W_ref: float, feats_for_ood: dict[str, float]) -> tuple[float, float]
⋮----
"""Returns (confidence, ood_score)."""
selected = STOCK_NUMERIC_FEATURES + OOD_MACRO_FOR_SCORE
violations = 0
⋮----
v = feats_for_ood.get(j, 0.0)
⋮----
ood_score = violations / max(len(selected), 1)
W = y_high - y_low
⋮----
conf_interval = 0.0
⋮----
conf_interval = exp(-W / W_ref)
conf = float(np.clip(conf_interval * (1.0 - ood_score), 0.0, 1.0))
⋮----
c = _CACHE[m]
⋮----
tku = normalize_ticker_file_key(ticker, m)
⋮----
uni = c["univ_df"]  # type: ignore[assignment]
sec = str(uni.loc[uni["ticker"].str.strip().str.upper() == tku, "sector"].iloc[0])
⋮----
ohlc = load_ohlcv_ticker(tku, m)
⋮----
as_of = pd.Timestamp(as_of_date)
⋮----
as_of = pd.Timestamp(ohlc["date"].max())
ohlc = ohlc.loc[ohlc["date"] <= as_of].reset_index(drop=True)
⋮----
as_of_eff = pd.Timestamp(ohlc["date"].max())
⋮----
sub_oh = ohlc[["open_adj", "high_adj", "low_adj", "close_adj", "volume"]].copy()
feats = compute_stock_features(sub_oh)
⋮----
sigma60 = (
⋮----
macro_raw = load_macro_raw(m)
macro_f = build_macro_features(macro_raw)
blk = merge_macro_asof(feats.sort_values("date"), macro_f.sort_values("date")).reset_index(drop=True)
⋮----
row = blk.loc[blk["date"] == as_of_eff]
⋮----
row = blk.iloc[[-1]]
as_of_eff = pd.Timestamp(row["date"].iloc[0])
⋮----
row = row.iloc[[0]]
⋮----
r0 = row.iloc[0]
miss = [col for col in STOCK_NUMERIC_FEATURES + MACRO_FEATURE_NAMES if pd.isna(r0.get(col, np.nan))]
missing_msg = f"missing features: {','.join(miss[:12])}" + ("…" if len(miss) > 12 else "") if miss else None
⋮----
sig60 = float(r0["sigma60"])
⋮----
raw = pd.Series({**{c: float(r0[c]) for c in STOCK_NUMERIC_FEATURES}, **{c: float(r0[c]) for c in MACRO_FEATURE_NAMES}})
⋮----
cs_stats: pd.DataFrame = c["cs_stats"]  # type: ignore[assignment]
cs_d = lookup_cs_stats_date(as_of_eff, cs_stats)
⋮----
cs_row = cs_stats.loc[cs_d]
cs_applied = apply_cs_row(raw, cs_row)
bounds = c["bounds"]  # type: ignore[assignment]
win = winsor_row(cs_applied, bounds, training_numeric_cols())
⋮----
X = win[FEATURE_COLUMNS_ORDER].to_frame().T.copy()
⋮----
Rm = c["rounds"]["mean"]  # type: ignore[index]
R10 = c["rounds"]["q10"]  # type: ignore[index]
R90 = c["rounds"]["q90"]  # type: ignore[index]
Rb = c["rounds"]["bin"]  # type: ignore[index]
⋮----
zm = c["b_mean"].predict(X, num_iteration=Rm)  # type: ignore[union-attr]
q10 = c["b_q10"].predict(X, num_iteration=R10)  # type: ignore[union-attr]
q90 = c["b_q90"].predict(X, num_iteration=R90)  # type: ignore[union-attr]
qhat_val = float(c["qhat"])  # type: ignore[arg-type]
⋮----
raw_bin = c["b_bin"].predict(X, num_iteration=Rb)  # type: ignore[union-attr]
iso = c["iso"]  # type: ignore[assignment]
p_up = float(np.clip(iso.predict(raw_bin.astype(float)), 0.0, 1.0)[0])
⋮----
ood_feats = {k: float(win[k]) for k in STOCK_NUMERIC_FEATURES + OOD_MACRO_FOR_SCORE}
W_ref = float(c["W_ref"])  # type: ignore[arg-type]
⋮----
fg = float(r0.get("diag_fear_greed", np.nan))
yc = float(r0.get("diag_yc_slope", np.nan))
vz = float(r0["vix_log_z252"])
dz = float(r0["dxy_log_z252"])
⋮----
diag = Diagnostics(
````

## File: prediction/src/schemas.py
````python
"""Pydantic response models."""
⋮----
class PredInterval(BaseModel)
⋮----
lower: float
upper: float
⋮----
class MacroRegimeDiag(BaseModel)
⋮----
vix_high: bool
dxy_strong: bool
curve_inverted: bool
extreme_fear: bool
extreme_greed: bool
⋮----
class Diagnostics(BaseModel)
⋮----
ood_score: float
used_cs_stats_date: str | None = None
missing_data_warning: str | None = None
macro_regime: MacroRegimeDiag
⋮----
class PredictResponse(BaseModel)
⋮----
ticker: str
as_of_date: str
horizon_days: int = Field(5, description="5 trading days")
pred_return_5d: float = Field(description="Mean forecast: 5d cumulative log-return y")
pred_interval_80: PredInterval
p_up: float
confidence: float = Field(ge=0, le=1)
diagnostics: Diagnostics
````

## File: prediction/src/train.py
````python
"""Train LightGBM stack, CQR calibration — run from prediction/: python -m src.train [--market us|kr]"""
⋮----
def _bootstrap_prediction_market_from_argv() -> None
⋮----
argv = sys.argv[1:]
⋮----
import paths  # noqa: F401
⋮----
def slice_panel(panel_w: pd.DataFrame, dates: np.ndarray) -> pd.DataFrame
⋮----
def fold_xyz(sub: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]
⋮----
X = sub[FEATURE_COLUMNS_ORDER].copy()
⋮----
z = sub["z"].astype(np.float64).values
up = sub["up"].astype(np.int32).values
⋮----
def median_round(iters: list[int]) -> int
⋮----
def cs_input(panel_v: pd.DataFrame) -> pd.DataFrame
⋮----
def run_training() -> dict
⋮----
art = artifacts_dir()
⋮----
elig = macro_warmup_eligible_dates(panel_raw) & cs_eligible_dates(panel_raw)
panel_v = panel_raw.loc[valid_sample_mask(panel_raw, eligible_dates=elig)].reset_index(drop=True)
⋮----
all_dates = np.sort(panel_v["date"].unique())
⋮----
cs_stats = compute_cs_stats(cs_input(panel_v))
⋮----
panel_cs = apply_cs(panel_v.copy(), cs_stats)
⋮----
tr_mask = panel_cs["date"].isin(train_d)
bounds = winsor_fit(panel_cs.loc[tr_mask], training_numeric_cols())
⋮----
panel_w = winsor_apply(panel_cs, bounds, training_numeric_cols())
⋮----
folds = make_walk_forward_folds(train_d)
best_mean: list[int] = []
best_q10: list[int] = []
best_q90: list[int] = []
best_bin: list[int] = []
⋮----
sub_tr = slice_panel(panel_w, fold.train_dates)
sub_va = slice_panel(panel_w, fold.val_dates)
⋮----
pos = int((up_tr == 1).sum())
neg = int((up_tr == 0).sum())
spw = float(neg / max(pos, 1))
⋮----
fnames = list(FEATURE_COLUMNS_ORDER)
⋮----
sub_full = slice_panel(panel_w, train_d)
⋮----
pos = int((up_full == 1).sum())
neg = int((up_full == 0).sum())
spw_full = float(neg / max(pos, 1))
⋮----
sub_cal = slice_panel(panel_w, cal_d)
⋮----
sig_cal = sub_cal["sigma60"].astype(np.float64).values
⋮----
z_mean_hat_cal = b_mean.predict(X_cal, num_iteration=Rm)
q10_hat_cal = b_q10.predict(X_cal, num_iteration=R10)
q90_hat_cal = b_q90.predict(X_cal, num_iteration=R90)
raw_bin_cal = b_bin.predict(X_cal, num_iteration=Rb)
⋮----
s = nonconformity_scores(q10_hat_cal, q90_hat_cal, z_cal)
qhat = compute_qhat_calib(s, 0.80)
⋮----
iso_model = fit_isotonic(raw_bin_cal, up_cal)
⋮----
sub_te = slice_panel(panel_w, test_d)
⋮----
y_te = sub_te["y"].astype(np.float64).values
sig_te = sub_te["sigma60"].astype(np.float64).values
⋮----
pred_z = b_mean.predict(X_te, num_iteration=Rm)
q10_te = b_q10.predict(X_te, num_iteration=R10)
q90_te = b_q90.predict(X_te, num_iteration=R90)
⋮----
raw_bin_te = b_bin.predict(X_te, num_iteration=Rb)
p_up_te = np.clip(iso_model.predict(raw_bin_te), 1e-9, 1 - 1e-9)
⋮----
ic = float(np.corrcoef(pred_z, z_te)[0, 1]) if len(pred_z) > 1 else float("nan")
mse = float(mean_squared_error(z_te, pred_z))
mae = float(mean_absolute_error(z_te, pred_z))
covered = (y_te >= y_low) & (y_te <= y_high)
cov = float(np.mean(covered))
width_mean = float(np.mean(y_high - y_low))
ll = float(log_loss(up_te, p_up_te))
⋮----
auc = float(roc_auc_score(up_te, p_up_te)) if len(np.unique(up_te)) > 1 else float("nan")
⋮----
auc = float("nan")
⋮----
W_ref = float(np.median(yU_c - yL_c))
⋮----
report = {
⋮----
def main() -> None
````

## File: prediction/tests/test_cv.py
````python
_PRED = Path(__file__).resolve().parent.parent
_SRC = _PRED / "src"
⋮----
from config import VAL_DAYS  # noqa: E402
from cv import make_walk_forward_folds  # noqa: E402
⋮----
def test_walk_forward_disjoint_train_val_and_length()
⋮----
rng = pd.bdate_range("2010-01-04", periods=1400, freq="C")
td = rng.values.astype("datetime64[ns]")
folds = make_walk_forward_folds(td)
⋮----
def test_merge_asof_backward_uses_prior_macro_day()
⋮----
macro = pd.DataFrame(
enriched = build_macro_features(macro)
left = pd.DataFrame({"date": pd.to_datetime(["2024-06-04"]), "tmp": [1]})
m = merge_macro_asof(left, enriched)
````

## File: prediction/tests/test_kr_macro_map.py
````python
"""KR macro CSV header renaming → internal roles."""
⋮----
_PRED = Path(__file__).resolve().parent.parent
_SRC = _PRED / "src"
⋮----
def test_kr_macro_columns_renamed_to_internal()
⋮----
tmp = Path(__file__).resolve().parent / "_kr_macro_sample.csv"
rows = {
⋮----
df = pd.read_csv(tmp)
out = _rename_kr_macro_columns(df)
````

## File: README.md
````markdown
# Stock Analysis App (Technical-Only)

Kronos + XGB/PPO 기반 **기술적 분석 전용** 앱입니다.
뉴스/거시/AI 종합 리포트/재무/애널리스트 탭은 제거되었고, 기술 분석·예측·학습 운영 기능만 유지합니다.

## 유지 기능

- 단일 기술 분석 UI (`src/App.tsx` + `src/components/TechnicalTab.tsx`)
- DRL v2 하이브리드 예측 (`/api/predict/v2/{ticker}`)
- Kronos 단기/장기 예측 (`/api/predict/kronos/{ticker}`, `/api/predict/kronos_2h_10d/{ticker}`)
- US55/KR55 섹터 학습 및 상태 조회 (`/api/train/sector-universe/*`, `/api/train/sector-hybrid-inventory`)
- 종목 검색 및 캔들 로딩 (`/api/kr/*`, `/api/yahoo/candles`)
- TypeScript 기반 빠른 백테스트 (`npm run backtest:quick`)

## 실행

### 1) 백엔드

`backend` 디렉토리에서:

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8765
```

헬스체크:

```bash
curl http://127.0.0.1:8765/api/health
```

### 2) 프론트엔드

루트 디렉토리에서:

```bash
npm install
npm run dev
```

## 백테스트

```bash
npm run backtest:quick -- AMD
```

PowerShell:

```powershell
$env:BACKEND_BASE_URL="http://127.0.0.1:8765"
npm run backtest:quick -- AMD
```

## 핵심 API

- `GET /api/health`
- `GET /api/kr/search?q=...`
- `GET /api/kr/stock/{ticker}`
- `GET /api/yahoo/candles?...`
- `GET /api/predict/v2/{ticker}`
- `GET /api/predict/kronos/{ticker}`
- `GET /api/predict/kronos_2h_10d/{ticker}`
- `POST /api/train/sector-universe/start`
- `GET /api/train/sector-universe/status/{job_id}`
- `GET /api/train/sector-hybrid-inventory`

## 검증 명령

```bash
npx tsc --noEmit
npm run build
```
````

## File: repo_xgbppo.bat
````batch
@echo off
setlocal EnableExtensions EnableDelayedExpansion

cd /d "%~dp0"

REM Collect only XGB-PPO data-loading related code into one markdown file.
set "OUT=repomix-xgbppo-data-loading.md"

echo [repo_xgbppo.bat] Building "%OUT%"...

if exist "%OUT%" del /f /q "%OUT%"

(
  echo # XGB-PPO Data Loading Code Bundle
  echo.
  echo Generated by `repo_xgbppo.bat`
  echo.
  echo ## Included Files
  echo - backend/ml/data_pipeline.py
  echo - backend/ml/env_stock_trading.py
  echo - backend/ml/train_agent.py
  echo - backend/ml/xgb_unified.py
  echo.
) > "%OUT%"

set "FILES=backend\ml\data_pipeline.py backend\ml\env_stock_trading.py backend\ml\train_agent.py backend\ml\xgb_unified.py"

for %%F in (%FILES%) do (
  if exist "%%F" (
    (
      echo ---
      echo.
      echo ## File: %%F
      echo.
      echo ```python
    ) >> "%OUT%"
    powershell -NoProfile -Command "Get-Content -Path '%%F'" >> "%OUT%"
    (
      echo ```
      echo.
    ) >> "%OUT%"
  ) else (
    (
      echo ---
      echo.
      echo ## File: %%F
      echo.
      echo ^> Missing file
      echo.
    ) >> "%OUT%"
  )
)

echo [repo_xgbppo.bat] Done: "%OUT%"
endlocal
````

## File: repo.bat
````batch
@echo off
setlocal EnableExtensions

cd /d "%~dp0"

REM Repomix: pack repository into a single AI-friendly file,
REM excluding caches, artifacts, logs, DBs, build outputs.

set "OUT=repomix-output.md"
set "STYLE=markdown"

REM Comma-separated ignore patterns for repomix (-i/--ignore)
set "IGNORE=node_modules/**,dist/**,build/**,.vite/**,.next/**,coverage/**,__pycache__/**,**/__pycache__/**,*.pyc,.venv/**,venv/**,**/.pytest_cache/**,**/.mypy_cache/**,**/.ruff_cache/**,.env,backend/.env,**/*.cache,**/*.zip.cache,backend/corp_map_cache.json,backend/corpCode.xml.zip.cache,**/*.db,**/*.sqlite,**/*.sqlite3,**/*.csv,**/*.parquet,**/*.feather,backend/ml/artifacts/**,**/backend/ml/artifacts/**,**/artifacts/**,**/logs_*/**,**/latest_model_*.zip,**/best_model_*.zip,**/*.zip,**/*.tar,**/*.gz,**/*.7z,**/*.bin,**/*.onnx,**/*.pt,**/*.pth,repomix-output.*,**/repomix-output.*,.cursor/**,**/.cursor/**,.vscode/**,**/.vscode/**,start_run*.txt,tsc_output.txt"
set "IGNORE=node_modules/**,dist/**,build/**,.vite/**,.next/**,coverage/**,__pycache__/**,**/__pycache__/**,*.pyc,.venv/**,venv/**,**/.pytest_cache/**,**/.mypy_cache/**,**/.ruff_cache/**,.env,backend/.env,**/*.cache,**/*.zip.cache,backend/corp_map_cache.json,backend/corpCode.xml.zip.cache,**/*.db,**/*.sqlite,**/*.sqlite3,**/*.csv,**/*.parquet,**/*.feather,backend/ml/artifacts/**,**/backend/ml/artifacts/**,**/artifacts/**,**/logs_*/**,**/latest_model_*.zip,**/best_model_*.zip,**/*.zip,**/*.tar,**/*.gz,**/*.7z,**/*.bin,**/*.onnx,**/*.pt,**/*.pth,repomix-output.*,**/repomix-output.*,.cursor/**,**/.cursor/**,.vscode/**,**/.vscode/**,start_run*.txt,tsc_output.txt,backend/ml/rl_harness/test_results.txt"

echo [repo.bat] Running repomix...
echo   output: "%OUT%"
echo   style : %STYLE%

npx --yes repomix --style %STYLE% --output "%OUT%" --parsable-style --compress -i "%IGNORE%"
if errorlevel 1 (
  echo [repo.bat] ERROR: repomix failed.
  exit /b 1
)

echo [repo.bat] Done: "%OUT%"
endlocal
````

## File: repomix-xgbppo-data-loading.md
````markdown
# XGB-PPO Data Loading Code Bundle

Generated by `repo_xgbppo.bat`

## Included Files
- backend/ml/data_pipeline.py
- backend/ml/env_stock_trading.py
- backend/ml/train_agent.py
- backend/ml/xgb_unified.py

---

## File: backend\ml\data_pipeline.py

```python
from __future__ import annotations

import argparse
import os
import time
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import yfinance as yf

try:
    from .storage import ensure_schema, sqlite_conn, upsert_dataframe
    from .xgb_unified import (
        TARGET_SCALE_DEFAULT,
        _dynamic_sigma_from_p10_p90,
        _xgb_brf_params,
        _xgb_quantile_params,
    )
except ImportError:  # pragma: no cover
    from storage import ensure_schema, sqlite_conn, upsert_dataframe
    from xgb_unified import (
        TARGET_SCALE_DEFAULT,
        _dynamic_sigma_from_p10_p90,
        _xgb_brf_params,
        _xgb_quantile_params,
    )


FRED_SERIES = {
    "vix": "VIXCLS",
    "t10y2y": "T10Y2Y",
    "dxy": "DTWEXBGS",
    "fed_rate": "DFF",
}
DEFAULT_PROBABILITY_THRESHOLD_5D = 0.02

# Yahoo Finance class-share symbols (source lists sometimes omit the hyphen).
_YF_TICKER_ALIASES: dict[str, str] = {
    "BRKB": "BRK-B",
    "BRKA": "BRK-A",
}


def _resolve_yfinance_ticker(ticker: str) -> str:
    k = str(ticker).strip().upper().replace("/", "-").replace(".", "-")
    return _YF_TICKER_ALIASES.get(k, str(ticker).strip())


def _norm_cdf(x: float) -> float:
    z = float(x)
    t = 1.0 / (1.0 + 0.2316419 * abs(z))
    d = 0.3989423 * np.exp(-z * z / 2.0)
    p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))))
    cdf = 1.0 - p
    return float(cdf if z >= 0 else 1.0 - cdf)


def _prob_target_ge_threshold(
    mu: np.ndarray, *, sigma: float | np.ndarray, threshold: float
) -> np.ndarray:
    mu_arr = np.asarray(mu, dtype=float)
    s = np.asarray(sigma, dtype=float)
    if s.ndim == 0:
        s = np.full_like(mu_arr, float(s), dtype=float)
    elif s.shape != mu_arr.shape:
        s = np.broadcast_to(s, mu_arr.shape)
    out = np.zeros_like(mu_arr, dtype=float)
    bad = ~np.isfinite(s) | (s <= 1e-9)
    out[bad] = np.where(mu_arr[bad] >= float(threshold), 1.0, 0.0)
    ok = ~bad
    if np.any(ok):
        z = (float(threshold) - mu_arr[ok]) / s[ok]
        out[ok] = np.asarray([1.0 - _norm_cdf(float(v)) for v in z], dtype=float)
    return np.clip(out, 0.0, 1.0)


def _purged_kfold_time_splits(
    dates: pd.Series,
    *,
    n_splits: int,
    purge_trading_days: int,
    embargo_trading_days: int,
) -> list[tuple[np.ndarray, np.ndarray]]:
    """
    Purged time splits on trading-day axis.

    Validation is a contiguous date block; train rows within the purge/embargo
    bands around validation are excluded to avoid overlapping-label leakage.
    """
    dt = pd.to_datetime(dates, errors="coerce").dt.normalize()
    uniq = pd.DatetimeIndex(sorted(pd.unique(dt.dropna()))).normalize()
    if len(uniq) < max(30, n_splits * 5):
        return []

    blocks = np.array_split(uniq.to_numpy(), n_splits + 1)
    val_blocks = [b for b in blocks[1:] if len(b) > 0]
    if len(val_blocks) < 2:
        return []

    splits: list[tuple[np.ndarray, np.ndarray]] = []
    pos = {pd.Timestamp(d): i for i, d in enumerate(uniq)}

    for vb in val_blocks:
        vstart = pd.Timestamp(vb[0]).normalize()
        vend = pd.Timestamp(vb[-1]).normalize()
        vstart_pos = pos.get(vstart, 0)
        vend_pos = pos.get(vend, vstart_pos)

        train_left_end = max(0, vstart_pos - int(purge_trading_days))
        train_right_start = min(len(uniq), vend_pos + 1 + int(embargo_trading_days))

        train_dates = set(uniq[:train_left_end]).union(set(uniq[train_right_start:]))
        val_dates = set(pd.DatetimeIndex(vb).normalize())

        train_idx = np.where(dt.isin(train_dates).to_numpy())[0]
        val_idx = np.where(dt.isin(val_dates).to_numpy())[0]
        if len(train_idx) == 0 or len(val_idx) == 0:
            continue
        splits.append((train_idx, val_idx))

    return splits


@dataclass
class PipelineResult:
    ticker: str
    rows_state: int
    rows_price: int
    rows_fund: int
    rows_macro: int


def _to_date_index(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.index = pd.to_datetime(out.index).tz_localize(None).normalize()
    return out


def _zscore_clip(series: pd.Series, clip: float = 3.0) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce")
    std = s.std(ddof=0)
    if std is None or std == 0 or np.isnan(std):
        return pd.Series(np.zeros(len(s)), index=s.index)
    z = (s - s.mean()) / std
    return z.clip(-clip, clip) / clip


def _rolling_zscore_clip(
    series: pd.Series,
    *,
    window: int = 252,
    min_periods: int = 60,
    clip: float = 3.0,
) -> pd.Series:
    """
    Point-in-time z-score: for each row t, compute z-score using ONLY information
    strictly prior to t (rolling mean/std are shifted by 1).

    Output is scaled to [-1, 1] by clipping to +/-clip and dividing by clip.
    """
    s = pd.to_numeric(series, errors="coerce")
    if s.empty:
        return pd.Series(np.zeros(0, dtype=float), index=s.index)

    roll = s.rolling(window=window, min_periods=min_periods)
    mu = roll.mean().shift(1)
    sigma = roll.std(ddof=0).shift(1)
    sigma = sigma.replace(0, np.nan)
    z = (s - mu) / sigma
    z = z.replace([np.inf, -np.inf], np.nan).fillna(0.0)
    return z.clip(-clip, clip) / clip


def _scale_clip(series: pd.Series, low: float, high: float) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce")
    return ((s - low) / (high - low)).clip(0.0, 1.0)


def fetch_ohlcv_yf(
    ticker: str,
    start: str,
    end: str,
    *,
    interval: str = "1d",
    normalize_index: bool = True,
) -> pd.DataFrame:
    ticker = _resolve_yfinance_ticker(ticker)
    df = yf.download(
        tickers=ticker,
        start=start,
        end=end,
        auto_adjust=False,
        progress=False,
        interval=interval,
        threads=False,
    )
    if df.empty:
        raise ValueError(f"No OHLCV returned for ticker={ticker}")

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0].lower().replace(" ", "_") for c in df.columns]
    else:
        df.columns = [str(c).lower().replace(" ", "_") for c in df.columns]

    if "adj_close" not in df.columns:
        df["adj_close"] = df.get("close")

    needed = ["open", "high", "low", "close", "adj_close", "volume"]
    miss = [c for c in needed if c not in df.columns]
    if miss:
        raise ValueError(f"Missing OHLCV fields: {miss}")

    adj_ratio = pd.to_numeric(df["adj_close"], errors="coerce") / pd.to_numeric(df["close"], errors="coerce")
    df["open"] = pd.to_numeric(df["open"], errors="coerce") * adj_ratio
    df["high"] = pd.to_numeric(df["high"], errors="coerce") * adj_ratio
    df["low"] = pd.to_numeric(df["low"], errors="coerce") * adj_ratio
    df["volume"] = pd.to_numeric(df["volume"], errors="coerce") / adj_ratio
    df["close"] = pd.to_numeric(df["adj_close"], errors="coerce")

    out = df[needed].copy()
    out.index = pd.to_datetime(out.index).tz_localize(None)
    if normalize_index:
        out.index = out.index.normalize()
    out = out.sort_index()
    out = out[~out.index.duplicated(keep="last")]
    return out


def _fetch_fred_series(series_id: str, start: str, end: str, api_key: str) -> pd.Series:
    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "observation_start": start,
        "observation_end": end,
    }

    # FRED can return transient 5xx/429. We retry a few times and then fall back to empty series.
    last_err: str | None = None
    for attempt in range(3):
        try:
            resp = requests.get(url, params=params, timeout=30)
            if resp.status_code in (429, 500, 502, 503, 504):
                last_err = f"status={resp.status_code}"
                # small exponential backoff
                time.sleep(min(2.0, 0.4 * (2**attempt)))
                continue
            resp.raise_for_status()
            obs = resp.json().get("observations", [])
            rows = []
            for item in obs:
                v = item.get("value")
                if v in (None, ".", ""):
                    continue
                rows.append((pd.to_datetime(item["date"]), float(v)))
            if not rows:
                return pd.Series(dtype=float)
            idx = [x[0] for x in rows]
            vals = [x[1] for x in rows]
            return pd.Series(vals, index=idx, dtype=float)
        except (requests.RequestException, ValueError, KeyError) as exc:
            last_err = f"{type(exc).__name__}: {exc}"
            time.sleep(min(2.0, 0.4 * (2**attempt)))

    try:
        print(f"[data_pipeline] fred_fetch_failed series_id={series_id} err={last_err}")
    except Exception:
        pass
    return pd.Series(dtype=float)


def fetch_macro_fred(start: str, end: str, fred_api_key: str | None) -> pd.DataFrame:
    idx = pd.date_range(start=start, end=end, freq="D")
    out = pd.DataFrame(index=idx)
    if not fred_api_key:
        out["vix"] = np.nan
        out["t10y2y"] = np.nan
        out["dxy_ret"] = np.nan
        out["fed_rate"] = np.nan
        return out

    # Each series fetch is isolated; any single failure should not break the whole pipeline.
    try:
        vix = _fetch_fred_series(FRED_SERIES["vix"], start, end, fred_api_key)
    except Exception:
        vix = pd.Series(dtype=float)
    try:
        t10y2y = _fetch_fred_series(FRED_SERIES["t10y2y"], start, end, fred_api_key)
    except Exception:
        t10y2y = pd.Series(dtype=float)
    try:
        dxy = _fetch_fred_series(FRED_SERIES["dxy"], start, end, fred_api_key)
    except Exception:
        dxy = pd.Series(dtype=float)
    try:
        fed = _fetch_fred_series(FRED_SERIES["fed_rate"], start, end, fred_api_key)
    except Exception:
        fed = pd.Series(dtype=float)

    out["vix"] = vix.reindex(out.index)
    out["t10y2y"] = t10y2y.reindex(out.index)
    # pandas FutureWarning: pct_change default fill_method='pad' will change.
    out["dxy_ret"] = dxy.reindex(out.index).pct_change(fill_method=None)
    out["fed_rate"] = fed.reindex(out.index)
    out.index = out.index.normalize()
    return out


def _mock_fundamentals(ohlcv: pd.DataFrame) -> pd.DataFrame:
    price = ohlcv["adj_close"].ffill()
    rolling = price.rolling(252, min_periods=20)
    vol = price.pct_change().rolling(63, min_periods=20).std().fillna(0.02)

    pe = (18 + (price / rolling.mean().fillna(price)).clip(0.5, 1.8) * 4).clip(6, 42)
    pb = (1.2 + vol * 20).clip(0.5, 8)
    roe = (0.08 + (rolling.mean().pct_change().fillna(0) * 2)).clip(-0.2, 0.4)
    debt_to_equity = (0.6 + vol * 12).clip(0.05, 3.0)
    altman_z = (2.5 + (1 / (debt_to_equity + 0.5))).clip(0.2, 8.0)

    df = pd.DataFrame(
        {
            "pe": pe,
            "pb": pb,
            "roe": roe,
            "debt_to_equity": debt_to_equity,
            "altman_z": altman_z,
        },
        index=ohlcv.index,
    )
    # Conservative PiT behavior: even for mock fundamentals, delay availability so that
    # the pipeline does not implicitly assume instant post-quarter reporting.
    lag_days = int(os.getenv("FUNDAMENTALS_FALLBACK_LAG_DAYS", "60") or "60")
    df = df.copy()
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize() + pd.Timedelta(days=lag_days)
    df = df.sort_index()
    return df.resample("B").ffill()


def _first_business_day_after(ts: pd.Timestamp) -> pd.Timestamp:
    t = pd.to_datetime(ts).tz_localize(None).normalize()
    # If it's a weekend, roll forward to next business day; otherwise add 1 day then roll.
    t = t + pd.Timedelta(days=1)
    while t.weekday() >= 5:
        t = t + pd.Timedelta(days=1)
    return t


def _pick_fmp_available_date(row: pd.Series, statement_date: pd.Timestamp, fallback_lag_days: int) -> pd.Timestamp:
    """
    Determine the first *tradable* day a fundamentals row is known.
    Prefer accepted/filing-style timestamps when present, otherwise apply a conservative lag.
    """
    # FMP field names vary across endpoints and versions; check common candidates.
    for key in ("acceptedDate", "filingDate", "fillingDate", "reportedDate", "accepted_date", "filing_date"):
        if key in row.index:
            v = row.get(key)
            if v not in (None, "", ".", np.nan):
                dt = pd.to_datetime(v, errors="coerce")
                if pd.notna(dt):
                    return _first_business_day_after(pd.Timestamp(dt))
    return _first_business_day_after(pd.Timestamp(statement_date) + pd.Timedelta(days=fallback_lag_days))


def fetch_fundamentals_fmp_or_mock(
    ticker: str,
    start: str,
    end: str,
    ohlcv: pd.DataFrame,
    fmp_api_key: str | None,
    force_mock: bool = False,
) -> pd.DataFrame:
    if force_mock or not fmp_api_key:
        return _mock_fundamentals(ohlcv)

    ratio_url = f"https://financialmodelingprep.com/api/v3/ratios/{ticker}"
    key_metric_url = f"https://financialmodelingprep.com/api/v3/key-metrics/{ticker}"
    params = {"limit": 160, "period": "quarter", "apikey": fmp_api_key}

    try:
        ratio_resp = requests.get(ratio_url, params=params, timeout=30)
        ratio_resp.raise_for_status()
        ratio_data = ratio_resp.json()

        metric_resp = requests.get(key_metric_url, params=params, timeout=30)
        metric_resp.raise_for_status()
        metric_data = metric_resp.json()
    except requests.RequestException:
        return _mock_fundamentals(ohlcv)

    ratio_df = pd.DataFrame(ratio_data) if isinstance(ratio_data, list) else pd.DataFrame()
    metric_df = pd.DataFrame(metric_data) if isinstance(metric_data, list) else pd.DataFrame()
    if ratio_df.empty:
        return _mock_fundamentals(ohlcv)

    fallback_lag_days = int(os.getenv("FUNDAMENTALS_FALLBACK_LAG_DAYS", "60") or "60")

    ratio_df["date"] = pd.to_datetime(ratio_df["date"], errors="coerce")
    metric_df["date"] = pd.to_datetime(metric_df.get("date"), errors="coerce")
    ratio_df = ratio_df.dropna(subset=["date"]).set_index("date").sort_index()
    metric_df = metric_df.dropna(subset=["date"]).set_index("date").sort_index()

    # Map each quarterly row to its *availability* date (PiT).
    ratio_rows = ratio_df.reset_index().rename(columns={"date": "statement_date"})
    ratio_rows["available_date"] = ratio_rows.apply(
        lambda r: _pick_fmp_available_date(
            r,
            statement_date=pd.Timestamp(r["statement_date"]),
            fallback_lag_days=fallback_lag_days,
        ),
        axis=1,
    )
    ratio_rows = ratio_rows.set_index("available_date").sort_index()

    out = pd.DataFrame(
        {
            "pe": pd.to_numeric(ratio_rows.get("priceEarningsRatio"), errors="coerce"),
            "pb": pd.to_numeric(ratio_rows.get("priceToBookRatio"), errors="coerce"),
            "roe": pd.to_numeric(ratio_rows.get("returnOnEquity"), errors="coerce"),
            "debt_to_equity": pd.to_numeric(ratio_rows.get("debtEquityRatio"), errors="coerce"),
        },
        index=ratio_rows.index,
    )

    # Altman Z from key metrics, also mapped to availability date if possible.
    if not metric_df.empty and "altmanZScore" in metric_df.columns:
        metric_rows = metric_df.reset_index().rename(columns={"date": "statement_date"})
        metric_rows["available_date"] = metric_rows.apply(
            lambda r: _pick_fmp_available_date(
                r,
                statement_date=pd.Timestamp(r["statement_date"]),
                fallback_lag_days=fallback_lag_days,
            ),
            axis=1,
        )
        metric_rows = metric_rows.set_index("available_date").sort_index()
        out["altman_z"] = pd.to_numeric(metric_rows.get("altmanZScore"), errors="coerce").reindex(out.index)
    else:
        out["altman_z"] = np.nan

    out = out.loc[(out.index >= pd.to_datetime(start)) & (out.index <= pd.to_datetime(end))].sort_index()
    if out.empty:
        return _mock_fundamentals(ohlcv)
    return out.resample("B").ffill()


def compute_technical_features(ohlcv: pd.DataFrame) -> pd.DataFrame:
    close = ohlcv["adj_close"].astype(float)
    high = ohlcv["high"].astype(float)
    low = ohlcv["low"].astype(float)
    volume = ohlcv["volume"].astype(float)

    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14, min_periods=14).mean()
    loss = (-delta.clip(upper=0)).rolling(14, min_periods=14).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    macd_hist = macd - macd_signal

    bb_mid = close.rolling(20, min_periods=20).mean()
    bb_std = close.rolling(20, min_periods=20).std(ddof=0)
    bb_upper = bb_mid + 2 * bb_std
    bb_lower = bb_mid - 2 * bb_std
    bollinger_pctb = (close - bb_lower) / (bb_upper - bb_lower).replace(0, np.nan)

    tr = pd.concat(
        [
            (high - low),
            (high - close.shift(1)).abs(),
            (low - close.shift(1)).abs(),
        ],
        axis=1,
    ).max(axis=1)
    atr = tr.rolling(14, min_periods=14).mean()
    atr_ratio = atr / close.replace(0, np.nan)

    sma5 = close.rolling(5, min_periods=5).mean()
    sma20 = close.rolling(20, min_periods=20).mean()
    sma60 = close.rolling(60, min_periods=60).mean()
    sma120 = close.rolling(120, min_periods=120).mean()

    # PiT: shorter window for swing horizon volume surprise
    vol_z = _rolling_zscore_clip(np.log1p(volume), window=60, min_periods=20, clip=3.0)

    vol_sma5 = volume.rolling(5, min_periods=5).mean()
    vol_sma20 = volume.rolling(20, min_periods=20).mean()
    vol_ratio = (vol_sma5 / vol_sma20.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan).fillna(1.0)
    tech_vol_ratio_5_20 = np.tanh(np.log(vol_ratio.clip(lower=1e-8)) * 2.0).clip(-1.0, 1.0)

    price_change_sign = np.sign(close.diff().fillna(0.0))
    signed_volume = price_change_sign * volume
    bp = signed_volume.rolling(5, min_periods=5).sum() / volume.rolling(5, min_periods=5).sum().replace(0, np.nan)
    tech_buy_pressure_5 = bp.replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-1.0, 1.0)

    hl = (high - low).replace(0, np.nan)
    clv = (((close - low) - (high - close)) / hl).replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-1.0, 1.0)
    cmf = (clv * volume).rolling(10, min_periods=10).sum() / volume.rolling(10, min_periods=10).sum().replace(0, np.nan)
    tech_cmf_10 = cmf.replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-1.0, 1.0)

    feat = pd.DataFrame(
        {
            "tech_rsi": ((rsi - 50) / 50).clip(-1, 1),
            "tech_macd_hist": np.tanh(macd_hist.fillna(0) * 3),
            "tech_bollinger_pctb": (bollinger_pctb.fillna(0.5).clip(0, 1) * 2) - 1,
            "tech_atr_ratio": (atr_ratio.fillna(0).clip(0, 0.08) / 0.04) - 1,
            "tech_sma_gap_5_20": ((sma5 - sma20) / close).fillna(0).clip(-0.2, 0.2) / 0.2,
            "tech_sma_gap_20_60": ((sma20 - sma60) / close).fillna(0).clip(-0.3, 0.3) / 0.3,
            "tech_sma_gap_60_120": ((sma60 - sma120) / close).fillna(0).clip(-0.4, 0.4) / 0.4,
            "tech_momentum_5": close.pct_change(5).fillna(0).clip(-0.2, 0.2) / 0.2,
            "tech_momentum_20": close.pct_change(20).fillna(0).clip(-0.4, 0.4) / 0.4,
            "tech_volume_z": vol_z.fillna(0).clip(-1, 1),
            "tech_vol_ratio_5_20": tech_vol_ratio_5_20,
            "tech_buy_pressure_5": tech_buy_pressure_5,
            "tech_cmf_10": tech_cmf_10,
        },
        index=ohlcv.index,
    )
    return feat


def load_news_features_daily(conn, ticker: str, start: str, end: str) -> pd.DataFrame:
    # Prefer v2 daily features if present in the selected DB.
    table_rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('news_features_daily_v2', 'news_features_daily')"
    ).fetchall()
    names = {str(r[0]) for r in (table_rows or [])}

    if "news_features_daily_v2" in names:
        q = """
        SELECT date, sentiment_score, impact_magnitude, urgency
        FROM news_features_daily_v2
        WHERE ticker = ? AND date BETWEEN ? AND ?
        ORDER BY date
        """
    else:
        q = """
        SELECT date, sentiment_score, impact_magnitude, urgency
        FROM news_features_daily
        WHERE ticker = ? AND date BETWEEN ? AND ?
        ORDER BY date
        """

    rows = pd.read_sql_query(q, conn, params=(ticker, start, end))
    if rows.empty:
        return pd.DataFrame(
            columns=["news_sentiment_score", "news_impact_magnitude", "news_urgency"],
            index=pd.DatetimeIndex([], name="date"),
        )
    rows["date"] = pd.to_datetime(rows["date"])
    rows = rows.set_index("date")
    rows = rows.rename(
        columns={
            "sentiment_score": "news_sentiment_score",
            "impact_magnitude": "news_impact_magnitude",
            "urgency": "news_urgency",
        }
    )
    return rows


def align_and_impute(
    ticker: str,
    ohlcv: pd.DataFrame,
    tech_df: pd.DataFrame,
    fund_df: pd.DataFrame,
    macro_df: pd.DataFrame,
    news_df: pd.DataFrame,
    *,
    benchmark_ohlcv: pd.DataFrame | None = None,
) -> pd.DataFrame:
    base = ohlcv.copy()
    base["ticker"] = ticker
    df = base.join(tech_df, how="left")
    df = df.join(fund_df, how="left")
    df = df.join(macro_df, how="left")
    # News features are intentionally disabled from the RL/XGB pipeline.
    # Do not join news_df and do not compute any news-derived columns.

    for col in ["pe", "pb", "roe", "debt_to_equity", "altman_z", "vix", "t10y2y", "dxy_ret", "fed_rate"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df[["pe", "pb", "roe", "debt_to_equity", "altman_z", "vix", "t10y2y", "dxy_ret", "fed_rate"]] = df[
        ["pe", "pb", "roe", "debt_to_equity", "altman_z", "vix", "t10y2y", "dxy_ret", "fed_rate"]
    ].ffill()

    # Drop any incoming news columns if present.
    df = df.drop(
        columns=["news_sentiment_score", "news_impact_magnitude", "news_urgency", "news_sentiment_ma3"],
        errors="ignore",
    )

    # PiT: rolling z-scores for fundamentals (avoid full-sample leakage)
    df["fund_pe_z"] = _rolling_zscore_clip(df["pe"]).fillna(0)
    df["fund_pb_z"] = _rolling_zscore_clip(df["pb"]).fillna(0)
    df["fund_roe_z"] = _rolling_zscore_clip(df["roe"]).fillna(0)
    df["fund_debt_to_equity_z"] = _rolling_zscore_clip(df["debt_to_equity"]).fillna(0)
    df["fund_altman_z_z"] = _rolling_zscore_clip(df["altman_z"]).fillna(0)

    df["macro_vix_scaled"] = (_scale_clip(df["vix"], 10, 80) * 2 - 1).fillna(0)
    df["macro_t10y2y_z"] = _rolling_zscore_clip(df["t10y2y"]).fillna(0)
    df["macro_dxy_ret_scaled"] = (df["dxy_ret"].fillna(0).clip(-0.03, 0.03) / 0.03).fillna(0)
    df["macro_fed_rate_scaled"] = (df["fed_rate"].fillna(0).clip(0, 10) / 10).fillna(0)

    # ------------------------------------------------------------------
    # ATR20 ratio (volatility proxy) ??used for vol-adjusted targets.
    # Note: keep both raw (unshifted) and shifted (model input) versions.
    # ------------------------------------------------------------------
    try:
        high = pd.to_numeric(df["high"], errors="coerce")
        low = pd.to_numeric(df["low"], errors="coerce")
        close = pd.to_numeric(df["close"], errors="coerce")
        prev_close = close.shift(1)
        tr = pd.concat([(high - low), (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
        atr20 = tr.rolling(20, min_periods=20).mean()
        atr20_ratio_raw = (atr20 / close.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
        df["atr20_ratio_raw"] = atr20_ratio_raw
        # Model input: shifted in predictive_cols block below.
        df["atr20_ratio"] = atr20_ratio_raw
    except Exception:
        df["atr20_ratio_raw"] = np.nan
        df["atr20_ratio"] = np.nan

    # ------------------------------------------------------------------
    # Absolute-return meta-features (no benchmark dependency)
    # ------------------------------------------------------------------
    # 1) Absolute momentum (20d), scaled to [-1, 1]
    try:
        mom20 = pd.to_numeric(df["adj_close"], errors="coerce").pct_change(20)
        df["abs_momentum_20"] = (mom20.fillna(0.0).clip(-0.2, 0.2) / 0.2).astype(float)
    except Exception:
        df["abs_momentum_20"] = 0.0

    # 2) Absolute volatility (20d std of daily returns), scaled to [-1, 1]
    try:
        r1 = pd.to_numeric(df["adj_close"], errors="coerce").pct_change(1)
        vol20 = r1.rolling(20, min_periods=20).std(ddof=0)
        vol20 = vol20.replace([np.inf, -np.inf], np.nan).fillna(vol20.median())
        vmin = 0.005
        vmax = 0.060
        scaled = ((vol20.clip(vmin, vmax) - vmin) / max(1e-9, (vmax - vmin))) * 2.0 - 1.0
        df["abs_vol_20"] = scaled.astype(float).fillna(0.0)
    except Exception:
        df["abs_vol_20"] = 0.0

    predictive_cols = [
        "tech_rsi",
        "tech_macd_hist",
        "tech_bollinger_pctb",
        "tech_atr_ratio",
        "tech_sma_gap_5_20",
        "tech_sma_gap_20_60",
        "tech_sma_gap_60_120",
        "tech_momentum_5",
        "tech_momentum_20",
        "tech_volume_z",
        "tech_vol_ratio_5_20",
        "tech_buy_pressure_5",
        "tech_cmf_10",
        "fund_pe_z",
        "fund_pb_z",
        "fund_roe_z",
        "fund_debt_to_equity_z",
        "fund_altman_z_z",
        "macro_vix_scaled",
        "macro_t10y2y_z",
        "macro_dxy_ret_scaled",
        "macro_fed_rate_scaled",
        "atr20_ratio",
        "abs_momentum_20",
        "abs_vol_20",
    ]
    df[predictive_cols] = df[predictive_cols].shift(1)

    # Portfolio state placeholders for offline supervised DRL dataset build.
    df["portfolio_position"] = 0.0
    df["portfolio_balance_ratio"] = 1.0

    required_cols = predictive_cols + ["portfolio_position", "portfolio_balance_ratio"]
    missing_count = df[required_cols].isna().sum(axis=1)
    df["missing_required_count"] = missing_count.astype(int)
    df["no_lookahead_pass"] = 1

    df = df.dropna(subset=["open", "high", "low", "close", "adj_close", "volume"])
    df = df[df["missing_required_count"] == 0].copy()
    # Rebalance anchor: first valid row is anchor, then every 5 trading rows.
    df["is_rebalance_5d"] = (np.arange(len(df)) % 5 == 0).astype(int)
    df["date"] = df.index.strftime("%Y-%m-%d")
    return df


def _to_sql_price(ticker: str, ohlcv: pd.DataFrame) -> pd.DataFrame:
    df = ohlcv.copy()
    df["ticker"] = ticker
    df["date"] = df.index.strftime("%Y-%m-%d")
    df["source"] = "yfinance"
    return df.reset_index(drop=True)[
        ["ticker", "date", "open", "high", "low", "close", "adj_close", "volume", "source"]
    ]


def _to_sql_fund(ticker: str, fund: pd.DataFrame, source: str) -> pd.DataFrame:
    if fund.empty:
        return pd.DataFrame(columns=["ticker", "date", "pe", "pb", "roe", "debt_to_equity", "altman_z", "source"])
    df = fund.copy()
    df["ticker"] = ticker
    df["date"] = pd.to_datetime(df.index).strftime("%Y-%m-%d")
    df["source"] = source
    return df.reset_index(drop=True)[
        ["ticker", "date", "pe", "pb", "roe", "debt_to_equity", "altman_z", "source"]
    ]


def _to_sql_macro(macro: pd.DataFrame, source: str) -> pd.DataFrame:
    if macro.empty:
        return pd.DataFrame(columns=["date", "vix", "t10y2y", "dxy_ret", "fed_rate", "source"])
    df = macro.copy()
    df["date"] = pd.to_datetime(df.index).strftime("%Y-%m-%d")
    df["source"] = source
    return df.reset_index(drop=True)[["date", "vix", "t10y2y", "dxy_ret", "fed_rate", "source"]]


def _to_sql_state(ticker: str, aligned: pd.DataFrame, *, state_table: str) -> pd.DataFrame:
    out = aligned.copy()
    out["ticker"] = ticker
    cols = [
        "ticker",
        "date",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "tech_rsi",
        "tech_macd_hist",
        "tech_bollinger_pctb",
        "tech_atr_ratio",
        "tech_sma_gap_5_20",
        "tech_sma_gap_20_60",
        "tech_sma_gap_60_120",
        "tech_momentum_5",
        "tech_momentum_20",
        "tech_volume_z",
        "tech_vol_ratio_5_20",
        "tech_buy_pressure_5",
        "tech_cmf_10",
        "fund_pe_z",
        "fund_pb_z",
        "fund_roe_z",
        "fund_debt_to_equity_z",
        "fund_altman_z_z",
        "macro_vix_scaled",
        "macro_t10y2y_z",
        "macro_dxy_ret_scaled",
        "macro_fed_rate_scaled",
        "atr20_ratio",
        "portfolio_position",
        "portfolio_balance_ratio",
        *(
            [
                *(
                    ["is_rebalance_5d"]
                    if "is_rebalance_5d" in out.columns
                    else []
                ),
                *(
                    ["xgb_prob_5d"]
                    if "xgb_prob_5d" in out.columns
                    else []
                ),
                *(
                    ["xgb_mu_5d"]
                    if "xgb_mu_5d" in out.columns
                    else []
                ),
                *(
                    ["xgb_prob_10d"]
                    if "xgb_prob_10d" in out.columns
                    else []
                ),
            ]
            if state_table == "state_daily_v2"
            else []
        ),
        "no_lookahead_pass",
        "missing_required_count",
    ]
    return out.reset_index(drop=True)[cols]


def _ensure_sqlite_column(conn, table: str, column: str, decl: str) -> None:
    try:
        rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
        existing = {str(r[1]) for r in (rows or [])}
        if column in existing:
            return
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")
    except Exception:
        # Non-fatal: pipeline should still run even if schema update fails.
        return


def _safe_ticker_for_filename(ticker: str) -> str:
    return "".join([c if c.isalnum() else "_" for c in ticker.strip().upper()]) or "TICKER"


def _build_xgb_target_5d(
    aligned: pd.DataFrame,
    horizon_days: int = 5,
    up_threshold: float = DEFAULT_PROBABILITY_THRESHOLD_5D,
) -> pd.DataFrame:
    df = aligned.copy()
    open_px = pd.to_numeric(df["open"], errors="coerce")
    fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
    df["target_5d_ret"] = pd.to_numeric(fwd_ret, errors="coerce")
    # Vol-adjusted target (unitless): 5d return divided by ATR20 ratio at time t.
    # IMPORTANT: use unshifted raw ATR20 ratio for target construction.
    atr_raw = pd.to_numeric(df.get("atr20_ratio_raw"), errors="coerce")
    atr_safe = atr_raw.clip(lower=1e-8)
    voladj = pd.to_numeric(fwd_ret, errors="coerce") / atr_safe
    df["target_5d_voladj"] = pd.to_numeric(voladj, errors="coerce")

    # Binary label for calibration/eval: meaningful move > 0.5Ã—ATR over horizon.
    df["target_5d_up"] = (df["target_5d_voladj"] > 0.5).astype("float")
    df.loc[df["target_5d_voladj"].isna(), "target_5d_up"] = np.nan
    return df


def _train_xgb_oof_probabilities(
    ticker: str,
    aligned_with_target: pd.DataFrame,
    *,
    artifacts_dir: Path,
    n_splits: int = 5,
) -> tuple[pd.Series, pd.Series, str | None]:
    """
    Strict OOF probabilities using purged time splits to prevent leakage.
    Also trains a final model on all labeled rows and saves it to JSON for inference.
    """
    try:
        import xgboost as xgb  # optional dependency
    except Exception as exc:
        raise RuntimeError(f"xgboost import failed: {exc}") from exc

    try:
        from sklearn.metrics import mean_absolute_error, mean_squared_error
    except Exception:
        mean_absolute_error = None  # type: ignore[assignment]
        mean_squared_error = None  # type: ignore[assignment]

    df = aligned_with_target.copy()
    if "target_5d_ret" not in df.columns:
        raise ValueError("target_5d_ret column is missing for local XGB training")

    if "is_rebalance_5d" in df.columns:
        df = df[pd.to_numeric(df["is_rebalance_5d"], errors="coerce").fillna(0).astype(int) == 1].copy()
    else:
        df = df.iloc[::5].copy()

    labeled_mask = df["target_5d_ret"].notna()
    if not labeled_mask.any():
        raise ValueError("No labeled rows found for local XGB training")

    exclude = {
        "ticker",
        "date",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "no_lookahead_pass",
        "missing_required_count",
        "is_rebalance_5d",
        "target_5d_ret",
        "target_5d_up",
        "target_10d_up",
        "xgb_mu_5d",
        "xgb_sigma_5d",
        "xgb_prob_5d",
        "xgb_prob_10d",
        # News disabled
        "news_sentiment_score",
        "news_impact_magnitude",
        "news_urgency",
        "news_sentiment_ma3",
    }
    feature_cols = [
        c
        for c in df.columns
        if c not in exclude and not str(c).endswith("_label") and pd.api.types.is_numeric_dtype(df[c])
    ]
    if not feature_cols:
        raise ValueError("No numeric feature columns available for local XGB training")

    labeled = df.loc[labeled_mask].copy()
    y = pd.to_numeric(labeled["target_5d_ret"], errors="coerce").clip(-0.6, 0.6).to_numpy(dtype=float)
    X = labeled[feature_cols].astype(float).to_numpy()
    if not np.isfinite(y).any():
        raise ValueError("Need finite target_5d_ret values for local XGB training")

    target_scale = float(TARGET_SCALE_DEFAULT)
    y_scaled = y * target_scale

    n_jobs = max(1, (os.cpu_count() or 2) - 1)
    oof_pred = np.full(len(labeled), np.nan, dtype=float)
    oof_p10 = np.full(len(labeled), np.nan, dtype=float)
    oof_p90 = np.full(len(labeled), np.nan, dtype=float)
    fold_metrics: list[tuple[float, float]] = []

    splits = _purged_kfold_time_splits(
        labeled["date"],
        n_splits=n_splits,
        # Data is already sampled on 5-trading-day rebalance rows; one CV step
        # is therefore one full holding horizon.
        purge_trading_days=1,
        embargo_trading_days=1,
    )
    if not splits:
        raise ValueError("Purged CV split construction failed: no valid train/validation folds")

    for fold_i, (tr_idx, va_idx) in enumerate(splits):
        rs = 42 + fold_i * 3
        model = xgb.XGBRegressor(**_xgb_brf_params(n_jobs=n_jobs, random_state=rs))
        model.fit(X[tr_idx], y_scaled[tr_idx])
        pred = model.predict(X[va_idx]) / target_scale
        oof_pred[va_idx] = pred

        m10 = xgb.XGBRegressor(**_xgb_quantile_params(n_jobs=n_jobs, random_state=rs + 1000, quantile_alpha=0.1))
        m10.fit(X[tr_idx], y_scaled[tr_idx])
        oof_p10[va_idx] = m10.predict(X[va_idx]) / target_scale

        m90 = xgb.XGBRegressor(**_xgb_quantile_params(n_jobs=n_jobs, random_state=rs + 2000, quantile_alpha=0.9))
        m90.fit(X[tr_idx], y_scaled[tr_idx])
        oof_p90[va_idx] = m90.predict(X[va_idx]) / target_scale

        if mean_squared_error is not None and mean_absolute_error is not None:
            try:
                mse = float(mean_squared_error(y[va_idx], pred))
                mae = float(mean_absolute_error(y[va_idx], pred))
                if np.isfinite(mse) and np.isfinite(mae):
                    fold_metrics.append((mse, mae))
            except Exception:
                pass

    final_model = xgb.XGBRegressor(**_xgb_brf_params(n_jobs=n_jobs, random_state=4242))
    final_model.fit(X, y_scaled)

    finite_oof = np.isfinite(oof_pred)
    residual = y[finite_oof] - oof_pred[finite_oof]
    sigma = float(np.std(residual)) if residual.size else float("nan")
    sigma_floor = max(1e-9, 0.01 * sigma) if np.isfinite(sigma) and sigma > 0 else 1e-9
    sigma_row = _dynamic_sigma_from_p10_p90(
        oof_p10,
        oof_p90,
        fallback_sigma=sigma,
        sigma_floor=sigma_floor,
    )

    if fold_metrics:
        mse_vals = [m[0] for m in fold_metrics]
        mae_vals = [m[1] for m in fold_metrics]
        try:
            print(
                f"[data_pipeline] xgb_oof_mse_mean={float(np.mean(mse_vals)):.6f} "
                f"xgb_oof_mae_mean={float(np.mean(mae_vals)):.6f} "
                f"xgb_oof_residual_sigma={sigma:.6f} folds={len(fold_metrics)} labeled_rows={int(len(labeled))}"
            )
        except Exception:
            pass

    artifacts_dir.mkdir(parents=True, exist_ok=True)
    safe = _safe_ticker_for_filename(ticker)
    model_path = artifacts_dir / f"xgb_model_{safe}.json"
    try:
        final_model.get_booster().save_model(str(model_path))
    except Exception as exc:
        raise RuntimeError(f"Failed to save local XGB model artifact: {exc}") from exc
    saved_path: str | None = str(model_path)

    full_X = df[feature_cols].astype(float).to_numpy()
    full_mu = np.asarray(final_model.predict(full_X), dtype=float) / target_scale
    mu = pd.Series(full_mu, index=df.index, name="xgb_mu_5d").astype(float)
    probs = pd.Series(
        _prob_target_ge_threshold(full_mu, sigma=sigma, threshold=DEFAULT_PROBABILITY_THRESHOLD_5D),
        index=df.index,
        name="xgb_prob_5d",
    ).astype(float)

    labeled_index = labeled.index
    oof_probs = np.full(len(labeled), np.nan, dtype=float)
    oof_ok = np.isfinite(oof_pred)
    oof_probs[oof_ok] = _prob_target_ge_threshold(
        oof_pred[oof_ok],
        sigma=sigma_row[oof_ok],
        threshold=DEFAULT_PROBABILITY_THRESHOLD_5D,
    )
    mu.loc[labeled_index] = pd.Series(oof_pred, index=labeled_index).combine_first(mu.loc[labeled_index])
    probs.loc[labeled_index] = pd.Series(oof_probs, index=labeled_index).combine_first(probs.loc[labeled_index])
    mu = mu.fillna(0.0)
    probs = probs.fillna(0.5).clip(0.0, 1.0)
    return probs, mu, saved_path


def run_pipeline(
    ticker: str,
    start: str,
    end: str,
    db_path: str | Path | None = None,
    fred_api_key: str | None = None,
    fmp_api_key: str | None = None,
    force_mock_fundamentals: bool = False,
    state_table: str = "state_daily",
    train_xgb: bool = True,
) -> PipelineResult:
    ticker = _resolve_yfinance_ticker(ticker)
    ohlcv = fetch_ohlcv_yf(ticker, start, end)
    # Benchmark (for meta features): US -> SPY, KR -> KOSPI
    try:
        t_up = ticker.strip().upper()
        is_kr = t_up.endswith(".KS") or t_up.endswith(".KQ") or t_up.replace(".KS", "").replace(".KQ", "").isdigit()
        bench_sym = "^KS11" if is_kr else "SPY"
        bench_ohlcv = fetch_ohlcv_yf(bench_sym, start, end)
    except Exception:
        bench_ohlcv = None

    tech_df = compute_technical_features(ohlcv)
    macro_df = fetch_macro_fred(start, end, fred_api_key=fred_api_key)
    if fred_api_key:
        macro_cols = ["vix", "t10y2y", "dxy_ret", "fed_rate"]
        if all(c in macro_df.columns and macro_df[c].isna().all() for c in macro_cols):
            raise RuntimeError("FRED_API_KEY provided, but all macro series fetches failed")
    fund_df = fetch_fundamentals_fmp_or_mock(
        ticker=ticker,
        start=start,
        end=end,
        ohlcv=ohlcv,
        fmp_api_key=fmp_api_key,
        force_mock=force_mock_fundamentals,
    )

    with sqlite_conn(db_path) as conn:
        ensure_schema(conn)
        news_df = load_news_features_daily(conn, ticker, start, end)
        aligned = align_and_impute(
            ticker,
            ohlcv,
            tech_df,
            fund_df,
            macro_df,
            news_df,
            benchmark_ohlcv=bench_ohlcv,
        )
        aligned = _build_xgb_target_5d(aligned, horizon_days=5, up_threshold=DEFAULT_PROBABILITY_THRESHOLD_5D)

        artifacts_dir = Path(__file__).resolve().parent / "artifacts"
        if train_xgb:
            train_aligned = aligned[aligned["is_rebalance_5d"] == 1].copy()
            xgb_probs, xgb_mu, xgb_model_path = _train_xgb_oof_probabilities(
                ticker,
                train_aligned,
                artifacts_dir=artifacts_dir,
            )
            aligned["xgb_prob_5d"] = (
                pd.to_numeric(xgb_probs, errors="coerce")
                .reindex(aligned.index)
                .ffill()
                .fillna(0.5)
                .clip(0.0, 1.0)
            )
            aligned["xgb_mu_5d"] = (
                pd.to_numeric(xgb_mu, errors="coerce")
                .reindex(aligned.index)
                .ffill()
                .fillna(0.0)
            )
            # Legacy alias for older consumers still reading xgb_prob_10d.
            aligned["xgb_prob_10d"] = aligned["xgb_prob_5d"]
            if aligned["xgb_prob_5d"].isna().any():
                raise RuntimeError("Local XGB training produced NaN probabilities")
        else:
            aligned["xgb_prob_5d"] = 0.5
            aligned["xgb_mu_5d"] = 0.0
            aligned["xgb_prob_10d"] = 0.5
            xgb_model_path = None

        rows_price = upsert_dataframe(conn, _to_sql_price(ticker, ohlcv), "price_daily", ["ticker", "date"])
        rows_fund = upsert_dataframe(
            conn,
            _to_sql_fund(ticker, fund_df, source=("mock" if force_mock_fundamentals or not fmp_api_key else "fmp")),
            "fundamentals_daily",
            ["ticker", "date"],
        )
        rows_macro = upsert_dataframe(conn, _to_sql_macro(macro_df, source=("fred" if fred_api_key else "none")), "macro_daily", ["date"])
        table = state_table.strip() or "state_daily"
        if table not in ("state_daily", "state_daily_v2"):
            raise ValueError(f"Unsupported state_table={table!r}")
        if table == "state_daily_v2":
            _ensure_sqlite_column(conn, table, "xgb_prob_10d", "REAL")
            _ensure_sqlite_column(conn, table, "xgb_prob_5d", "REAL")
            _ensure_sqlite_column(conn, table, "xgb_mu_5d", "REAL")
            _ensure_sqlite_column(conn, table, "xgb_sigma_5d", "REAL")
            _ensure_sqlite_column(conn, table, "is_rebalance_5d", "INTEGER")
            _ensure_sqlite_column(conn, table, "abs_momentum_20", "REAL")
            _ensure_sqlite_column(conn, table, "abs_vol_20", "REAL")
            _ensure_sqlite_column(conn, table, "atr20_ratio", "REAL")
            _ensure_sqlite_column(conn, table, "tech_vol_ratio_5_20", "REAL")
            _ensure_sqlite_column(conn, table, "tech_buy_pressure_5", "REAL")
            _ensure_sqlite_column(conn, table, "tech_cmf_10", "REAL")
        else:
            aligned = aligned.drop(columns=["xgb_prob_10d"], errors="ignore")
            aligned = aligned.drop(columns=["xgb_prob_5d"], errors="ignore")

        rows_state = upsert_dataframe(conn, _to_sql_state(ticker, aligned, state_table=table), table, ["ticker", "date"])
        if xgb_model_path:
            print(f"[data_pipeline] saved_xgb_model={xgb_model_path}")

    return PipelineResult(
        ticker=ticker,
        rows_state=rows_state,
        rows_price=rows_price,
        rows_fund=rows_fund,
        rows_macro=rows_macro,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build aligned multi-modal state dataset.")
    parser.add_argument("--ticker", required=True, help="Ticker symbol, e.g., AAPL or 005930.KS")
    parser.add_argument("--start", default="2014-01-01", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", default=date.today().isoformat(), help="End date (YYYY-MM-DD)")
    parser.add_argument("--db-path", default=None, help="SQLite path (default: backend/ml/data_lake.db)")
    parser.add_argument(
        "--state-table",
        default="state_daily",
        choices=["state_daily", "state_daily_v2"],
        help="Output table for aligned state rows",
    )
    parser.add_argument("--fred-api-key", default=os.getenv("FRED_API_KEY"), help="FRED API key")
    parser.add_argument("--fmp-api-key", default=os.getenv("FMP_API_KEY"), help="FMP API key")
    parser.add_argument("--use-mock-fundamentals", action="store_true", help="Force deterministic mock fundamentals")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_pipeline(
        ticker=args.ticker.strip().upper(),
        start=args.start,
        end=args.end,
        db_path=args.db_path,
        fred_api_key=args.fred_api_key,
        fmp_api_key=args.fmp_api_key,
        force_mock_fundamentals=args.use_mock_fundamentals,
        state_table=args.state_table,
    )
    print(
        f"[data_pipeline] ticker={result.ticker} "
        f"rows_state={result.rows_state} rows_price={result.rows_price} "
        f"rows_fund={result.rows_fund} rows_macro={result.rows_macro}"
    )


if __name__ == "__main__":
    main()
```

---

## File: backend\ml\env_stock_trading.py

```python
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import gymnasium as gym
import numpy as np
import pandas as pd
from gymnasium import spaces

try:
    from . import DEFAULT_DB_PATH, resolve_ml_data_db_path
except ImportError:  # pragma: no cover
    from __init__ import DEFAULT_DB_PATH, resolve_ml_data_db_path


def _default_gate_mode() -> str:
    m = (os.environ.get("PPO_XGB_GATE_MODE") or "none").strip().lower()
    return m if m in ("none", "soft", "hard") else "none"


# Market + alpha features only (no live portfolio injection in stacked frames).
BASE_STATE_COLUMNS = [
    # Tech (13)
    "tech_rsi",
    "tech_macd_hist",
    "tech_bollinger_pctb",
    "tech_atr_ratio",
    "tech_sma_gap_5_20",
    "tech_sma_gap_20_60",
    "tech_sma_gap_60_120",
    "tech_momentum_5",
    "tech_momentum_20",
    "tech_volume_z",
    "tech_vol_ratio_5_20",
    "tech_buy_pressure_5",
    "tech_cmf_10",
    # Fund (5)
    "fund_pe_z",
    "fund_pb_z",
    "fund_roe_z",
    "fund_debt_to_equity_z",
    "fund_altman_z_z",
    # Macro (4)
    "macro_vix_scaled",
    "macro_t10y2y_z",
    "macro_dxy_ret_scaled",
    "macro_fed_rate_scaled",
    # Meta-features (2): absolute-return regime
    "abs_momentum_20",
    "abs_vol_20",
    # Predictor (1): XGBoost probability scaled to [-1, 1]
    "xgb_prob_5d",
]

# Full row layout for SQLite / inference alignment (includes portfolio placeholders).
STATE_COLUMNS = BASE_STATE_COLUMNS + [
    "portfolio_position",
    "portfolio_balance_ratio",
]

# Legacy PPO observation (24-dim) compatibility:
# - older policies were trained before abs_* meta-features existed
# - and used only `portfolio_position` (no balance ratio)
LEGACY_STATE_COLUMNS_V1 = [
    c
    for c in STATE_COLUMNS
    if c not in ("abs_momentum_20", "abs_vol_20", "portfolio_balance_ratio")
]


@dataclass
class RewardConfig:
    trade_cost: float = 0.0015
    base_slippage: float = 0.0005
    vix_slippage_mult: float = 0.0020
    atr_slippage_mult: float = 0.0010
    high_vix_threshold: float = 0.55
    high_vix_penalty_mult: float = 0.0012
    holding_penalty_daily: float = 0.0001
    horizon_days: int = 5
    risk_aversion_coef: float = 0.005
    volatility_penalty_coef: float = 0.01
    gate_mode: str = field(default_factory=_default_gate_mode)


def load_state_daily_from_sqlite(
    ticker: str,
    db_path: str | Path | None = None,
    state_table: str = "state_daily",
    min_rows: int = 260,
) -> pd.DataFrame:
    import sqlite3

    path = resolve_ml_data_db_path(db_path) if db_path is not None else resolve_ml_data_db_path(None)
    if not path.exists():
        raise FileNotFoundError(f"SQLite DB not found: {path}")

    conn = sqlite3.connect(path)
    try:
        table = (state_table or "state_daily").strip()
        if table not in ("state_daily", "state_daily_v2"):
            raise ValueError(f"Unsupported state_table={table!r}")
        q = """
        SELECT *
        FROM {table}
        WHERE ticker = ?
        ORDER BY date ASC
        """
        df = pd.read_sql_query(q.format(table=table), conn, params=(ticker.upper(),))
    finally:
        conn.close()

    if df.empty:
        raise ValueError(f"No state_daily rows for ticker={ticker}")
    if len(df) < min_rows:
        raise ValueError(f"Need at least {min_rows} rows; got {len(df)}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "close"]).sort_values("date").reset_index(drop=True)
    return df


DEFAULT_WINDOW_SIZE = 5


def _prep_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Daily steps: PiT daily returns + optional 5d forward label for diagnostics."""
    out = df.copy().reset_index(drop=True)
    if "xgb_prob_5d" in BASE_STATE_COLUMNS and "xgb_prob_5d" not in out.columns:
        if "xgb_prob_10d" in out.columns:
            out["xgb_prob_5d"] = pd.to_numeric(out["xgb_prob_10d"], errors="coerce").fillna(0.5)
        else:
            out["xgb_prob_5d"] = 0.5

    need = set(BASE_STATE_COLUMNS + ["open", "close", "date"])
    missing = [c for c in need if c not in out.columns]
    if missing:
        raise ValueError(f"state_daily missing columns: {missing}")

    out["open"] = pd.to_numeric(out["open"], errors="coerce").ffill()
    out["close"] = pd.to_numeric(out["close"], errors="coerce").ffill()
    out["daily_return"] = out["close"].pct_change()
    fwd_ret = (out["open"].shift(-5) / out["open"]) - 1.0
    out["forward_ret_5d"] = pd.to_numeric(fwd_ret, errors="coerce")

    out = out.dropna(subset=["daily_return"]).copy()
    out = out.sort_values("date").reset_index(drop=True)

    for c in BASE_STATE_COLUMNS:
        out[c] = pd.to_numeric(out[c], errors="coerce").fillna(0.0)
    if "xgb_prob_5d" in out.columns:
        out["xgb_prob_5d"] = (out["xgb_prob_5d"].clip(0.0, 1.0) * 2.0) - 1.0

    if "portfolio_position" not in out.columns:
        out["portfolio_position"] = 0.0
    if "portfolio_balance_ratio" not in out.columns:
        out["portfolio_balance_ratio"] = 0.0
    out["portfolio_position"] = pd.to_numeric(out["portfolio_position"], errors="coerce").fillna(0.0)
    out["portfolio_balance_ratio"] = pd.to_numeric(out["portfolio_balance_ratio"], errors="coerce").fillna(0.0)
    out[STATE_COLUMNS] = out[STATE_COLUMNS].replace([np.inf, -np.inf], 0.0).fillna(0.0).clip(-1.0, 1.0)
    return out


class StockTradingEnv(gym.Env[np.ndarray, np.ndarray]):
    """
    Long-only environment with continuous target weights.

    Action space:
      Box([0.0], [1.0]) = target long weight / exposure for the **next** day.

    Episode:
      Chronological daily steps with carried position; reward uses prior-day exposure
      against today's close-to-close return, turnover costs on weight changes, and
      quadratic risk penalties. XGB gating (soft default, hard optional via env).
    """

    metadata = {"render_modes": ["human"], "render_fps": 5}

    def __init__(
        self,
        df: pd.DataFrame,
        reward_config: RewardConfig | None = None,
        initial_cash: float = 1.0,
        is_eval: bool = False,
        render_mode: str | None = None,
    ) -> None:
        super().__init__()
        self.reward_cfg = reward_config or RewardConfig()
        self.initial_cash = float(initial_cash)
        self.is_eval = bool(is_eval)
        self.render_mode = render_mode

        self.df = _prep_dataframe(df)

        min_len = 15
        if len(self.df) < min_len:
            raise ValueError(f"Need at least {min_len} rows for screening episode.")

        self._start_step = 0
        self._max_step_index = len(self.df) - 1
        if self._max_step_index < self._start_step:
            raise ValueError("Not enough rows for episode.")

        self.observation_space = spaces.Box(
            low=-1.0,
            high=1.0,
            shape=(len(STATE_COLUMNS),),
            dtype=np.float32,
        )
        self.action_space = spaces.Box(low=0.0, high=1.0, shape=(1,), dtype=np.float32)

        self.current_step = 0
        self.position = 0.0
        self.cash = self.initial_cash
        self.equity = self.initial_cash
        self.last_action = 0.0
        self.total_reward = 0.0
        self.trades = 0

    def _apply_xgb_gate(self, raw: float, xgb_scaled: float) -> float:
        """Staged gating: `xgb_scaled` is in [-1,1] (0 == 50% prob)."""
        p = float(np.clip((xgb_scaled + 1.0) / 2.0, 0.0, 1.0))
        mode = (self.reward_cfg.gate_mode or "none").strip().lower()
        if mode not in ("none", "soft", "hard"):
            mode = "none"
        if mode == "none":
            return float(raw)
        if mode == "hard" and p < 0.5:
            return 0.0
        if mode == "soft" and p < 0.5:
            return float(raw * (2.0 * p))
        return float(raw)

    def _get_obs(self) -> np.ndarray:
        row = self.df.iloc[self.current_step]
        vec = row[STATE_COLUMNS].to_numpy(dtype=np.float32)
        vec = np.nan_to_num(vec, nan=0.0, posinf=1.0, neginf=-1.0)
        vec = np.clip(vec, -1.0, 1.0)
        try:
            i_pos = STATE_COLUMNS.index("portfolio_position")
            i_bal = STATE_COLUMNS.index("portfolio_balance_ratio")
            vec[i_pos] = np.float32(np.clip(2.0 * self.position - 1.0, -1.0, 1.0))
            eq_r = float(self.equity / max(self.initial_cash, 1e-12))
            vec[i_bal] = np.float32(np.clip(eq_r - 1.0, -1.0, 1.0))
        except Exception:
            pass
        return np.clip(vec.astype(np.float32), -1.0, 1.0)

    def _calc_reward(
        self,
        *,
        prev_position: float,
        target_weight: float,
        daily_return: float,
        row: pd.Series,
    ) -> tuple[float, float, float, float, float, float]:
        """Returns (reward, trade_cost, slippage, quadratic_penalty, high_vix_penalty, gross_pnl)."""
        delta_w = abs(float(target_weight) - float(prev_position))
        trade_cost = self.reward_cfg.trade_cost * delta_w

        vix_scaled = float(row.get("macro_vix_scaled", 0.0))
        vix01 = np.clip((vix_scaled + 1.0) / 2.0, 0.0, 1.0)
        atr_scaled = float(row.get("tech_atr_ratio", 0.0))
        atr01 = np.clip((atr_scaled + 1.0) / 2.0, 0.0, 1.0)
        slippage = delta_w * (
            self.reward_cfg.base_slippage
            + self.reward_cfg.vix_slippage_mult * vix01
            + self.reward_cfg.atr_slippage_mult * atr01
        )

        gross_pnl = float(prev_position) * float(daily_return)
        risk_quad = self.reward_cfg.risk_aversion_coef * (float(target_weight) ** 2)
        vol_pen = self.reward_cfg.volatility_penalty_coef * vix01 * (float(target_weight) ** 2)
        holding_penalty = self.reward_cfg.holding_penalty_daily * float(target_weight)

        high_vix_loss_penalty = 0.0
        if vix01 >= self.reward_cfg.high_vix_threshold and target_weight > 0 and gross_pnl < 0:
            high_vix_loss_penalty = self.reward_cfg.high_vix_penalty_mult * abs(gross_pnl) * (1 + 2 * vix01)

        net_ret = gross_pnl - trade_cost - slippage - holding_penalty - risk_quad - vol_pen
        net_ret = float(np.clip(net_ret, -0.999999, None))
        log_reward = float(np.log1p(net_ret))
        reward = log_reward - high_vix_loss_penalty
        quad_total = risk_quad + vol_pen
        return (
            float(reward),
            float(trade_cost),
            float(slippage),
            float(quad_total),
            float(high_vix_loss_penalty),
            float(gross_pnl),
        )

    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        super().reset(seed=seed)
        self.current_step = self._start_step
        self.position = 0.0
        self.cash = self.initial_cash
        self.equity = self.initial_cash
        self.last_action = 0.0
        self.total_reward = 0.0
        self.trades = 0
        obs = self._get_obs()
        info = {
            "equity": self.equity,
            "position": 0.0,
            "date": str(self.df.iloc[self.current_step]["date"]),
            "holding_days": 0,
        }
        return obs, info

    def step(self, action: np.ndarray):
        arr = np.asarray(action, dtype=np.float32).reshape(-1)
        if arr.size == 0:
            raise ValueError(f"Invalid action: {action!r}")
        raw_confidence = float(np.clip(arr[0], 0.0, 1.0))

        row = self.df.iloc[self.current_step]
        xgb_scaled = float(pd.to_numeric(row.get("xgb_prob_5d"), errors="coerce"))
        confidence = self._apply_xgb_gate(raw_confidence, xgb_scaled)

        daily_ret = float(pd.to_numeric(row.get("daily_return"), errors="coerce"))
        prev_pos = self.position

        reward, trade_cost_term, slippage, quad_pen, high_vix_penalty, gross_pnl = self._calc_reward(
            prev_position=prev_pos,
            target_weight=confidence,
            daily_return=daily_ret,
            row=row,
        )
        self.total_reward += reward

        net_flow = gross_pnl - trade_cost_term - slippage - quad_pen
        self.equity = self.equity * (1.0 + net_flow)
        self.cash = self.equity
        if abs(confidence - prev_pos) > 1e-8:
            self.trades += 1
        self.position = confidence
        self.last_action = confidence

        self.current_step += 1
        terminated = self.current_step > self._max_step_index
        truncated = False

        if terminated:
            self.current_step = self._max_step_index
        obs = self._get_obs()
        step_date = (
            str(self.df.iloc[self.current_step]["date"])
            if self.current_step < len(self.df)
            else str(self.df.iloc[-1]["date"])
        )
        info = {
            "equity": float(self.equity),
            "position": float(confidence),
            "date": step_date,
            "step_return": float(daily_ret),
            "reward": float(reward),
            "total_reward": float(self.total_reward),
            "trades": int(self.trades),
            "action": float(confidence),
            "raw_action": float(raw_confidence),
            "gross_pnl": float(gross_pnl),
            "turnover": float(abs(confidence - prev_pos)),
            "delta_weight": float(abs(confidence - prev_pos)),
            "slippage": float(slippage),
            "trade_cost": float(trade_cost_term),
            "quadratic_risk_penalty": float(quad_pen),
            "high_vix_penalty": float(high_vix_penalty),
            "holding_days": 1 if confidence > 1e-8 else 0,
        }
        return obs, float(reward), terminated, truncated, info

    def render(self):
        row = self.df.iloc[min(self.current_step, len(self.df) - 1)]
        print(
            f"step={self.current_step} date={row['date']} close={row['close']:.2f} "
            f"position={self.position:.2f} equity={self.equity:.4f} total_reward={self.total_reward:.4f}"
        )
```

---

## File: backend\ml\train_agent.py

```python
from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import gymnasium as gym
import numpy as np
import pandas as pd
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import EvalCallback
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv

try:
    from . import resolve_ml_data_db_path
    from .env_stock_trading import StockTradingEnv, load_state_daily_from_sqlite
    from .ppo_obs import resolve_ppo_frame_stack, wrap_ppo_frame_stack
    from .unified_universe import US55_MODEL_FILENAME, build_sector_us55_universe
except ImportError:  # pragma: no cover
    from ml import resolve_ml_data_db_path
    from env_stock_trading import StockTradingEnv, load_state_daily_from_sqlite
    from ppo_obs import resolve_ppo_frame_stack, wrap_ppo_frame_stack  # type: ignore
    from unified_universe import US55_MODEL_FILENAME, build_sector_us55_universe

# Optional: match PPO env XGB gate (none | soft | hard)
os.environ.setdefault("PPO_XGB_GATE_MODE", "none")


@dataclass
class TrainResult:
    ticker: str
    train_rows: int
    eval_rows: int
    model_path: str
    total_timesteps: int


def _safe_ticker_for_filename(ticker: str) -> str:
    t = ticker.strip().upper()
    return "".join([c if c.isalnum() else "_" for c in t]) or "TICKER"


def split_train_eval(
    df: pd.DataFrame,
    eval_ratio: float = 0.2,
    embargo_steps: int = 1,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    n = len(df)
    emb = max(0, int(embargo_steps))
    n_eval = max(60, int(n * eval_ratio))
    n_eval = min(n_eval, n - 60 - emb)
    if n_eval < 60:
        raise ValueError(f"Not enough rows for split with embargo_steps={emb}; need >= {60 + 60 + emb}, got {n}")
    split_idx = n - n_eval
    train_end = split_idx - emb
    if train_end < 60:
        raise ValueError(f"Train rows too short after embargo_steps={emb}; got {train_end}")
    train_df = df.iloc[:train_end].reset_index(drop=True)
    eval_df = df.iloc[split_idx:].reset_index(drop=True)
    return train_df, eval_df


def make_env(df: pd.DataFrame, *, is_eval: bool = False, stack_size: int | None = None):
    ss = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()
    base = StockTradingEnv(df=df, is_eval=is_eval)
    return Monitor(wrap_ppo_frame_stack(base, ss))


class UnifiedTickerSampleEnv(gym.Env[Any, np.ndarray]):
    """
    Each reset samples one ticker from the universe and builds StockTradingEnv
    using only STATE_COLUMNS (no ticker-id leakage).
    """

    metadata = {"render_modes": []}

    def __init__(
        self,
        ticker_universe: list[str],
        db_path: str | Path,
        state_table: str,
        phase: str,
        eval_ratio: float = 0.2,
        embargo_steps: int = 1,
        seed: int = 0,
        stack_size: int | None = None,
    ) -> None:
        super().__init__()
        self.universe = [t.strip().upper() for t in ticker_universe]
        self.db_path = db_path
        self.state_table = state_table
        self.phase = phase
        self._stack_size = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()
        self._rng = np.random.default_rng(seed)
        self.eval_ratio = float(eval_ratio)
        self.embargo_steps = int(embargo_steps)
        self.train_dfs: dict[str, pd.DataFrame] = {}
        self.eval_dfs: dict[str, pd.DataFrame] = {}
        for t in self.universe:
            try:
                df = load_state_daily_from_sqlite(ticker=t, db_path=db_path, state_table=state_table)
                train_df, eval_df = split_train_eval(
                    df,
                    eval_ratio=self.eval_ratio,
                    embargo_steps=self.embargo_steps,
                )
                if len(train_df) < 80 or len(eval_df) < 60:
                    print(f"[unified] skip {t}: insufficient rows after split")
                    continue
                self.train_dfs[t] = train_df
                self.eval_dfs[t] = eval_df
            except Exception as exc:
                print(f"[unified] skip {t}: {exc}")
        if not self.train_dfs:
            raise ValueError("Unified PPO: no tickers produced valid train/eval splits.")
        t0 = next(iter(self.train_dfs))
        probe = wrap_ppo_frame_stack(StockTradingEnv(self.train_dfs[t0], is_eval=True), self._stack_size)
        self.observation_space = probe.observation_space
        self.action_space = probe.action_space
        probe.close()
        self._env: gym.Env | None = None

    def _pool(self) -> dict[str, pd.DataFrame]:
        return self.train_dfs if self.phase == "train" else self.eval_dfs

    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        super().reset(seed=seed)
        pool = self._pool()
        valid = [t for t in self.universe if t in pool]
        if not valid:
            raise RuntimeError("UnifiedTickerSampleEnv: empty ticker pool")
        # Some tickers may degrade to too-few usable rows after preprocessing.
        # Resample a different ticker instead of crashing the whole training run.
        last_exc: Exception | None = None
        obs = None
        info: dict[str, Any] = {}
        t = ""
        for _ in range(min(50, len(valid))):
            t = str(self._rng.choice(valid))
            try:
                if self._env is not None:
                    self._env.close()
                base = StockTradingEnv(pool[t], is_eval=(self.phase != "train"))
                self._env = wrap_ppo_frame_stack(base, self._stack_size)
                obs, info = self._env.reset(seed=seed, options=options)
                last_exc = None
                break
            except Exception as exc:
                last_exc = exc
                continue
        if last_exc is not None or obs is None:
            raise RuntimeError(f"UnifiedTickerSampleEnv: failed to reset after resampling; last_err={last_exc}") from last_exc
        info = dict(info)
        info["ticker"] = t
        return obs, info

    def step(self, action: np.ndarray):
        assert self._env is not None
        return self._env.step(action)

    def close(self) -> None:
        if self._env is not None:
            self._env.close()
            self._env = None


def train_ppo(
    ticker: str,
    db_path: str | Path | None,
    state_table: str = "state_daily",
    total_timesteps: int = 200_000,
    eval_ratio: float = 0.2,
    model_out_path: str | Path | None = None,
    seed: int = 42,
    embargo_steps: int = 1,
    stack_size: int | None = None,
) -> TrainResult:
    table = (state_table or "state_daily").strip()
    print(f"[train_agent] stage=PPO_EXECUTOR ticker={ticker.upper()} state_table={table} timesteps={int(total_timesteps)} seed={int(seed)}")
    if table == "state_daily_v2":
        artifacts_dir = Path(__file__).resolve().parent / "artifacts"
        safe = _safe_ticker_for_filename(ticker)
        xgb_path = artifacts_dir / f"xgb_model_{safe}.json"
        if xgb_path.exists():
            print(f"[train_agent] xgb_artifact=found path={xgb_path}")
        else:
            print(f"[train_agent] xgb_artifact=missing expected={xgb_path.name} (PPO will still train; predictor may fallback at inference)")

    df = load_state_daily_from_sqlite(ticker=ticker, db_path=db_path, state_table=state_table)
    train_df, eval_df = split_train_eval(df, eval_ratio=eval_ratio, embargo_steps=embargo_steps)

    ss = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()
    train_env = DummyVecEnv([lambda ss=ss: make_env(train_df, is_eval=False, stack_size=ss)])
    eval_env = DummyVecEnv([lambda ss=ss: make_env(eval_df, is_eval=True, stack_size=ss)])

    artifacts_dir = Path(__file__).resolve().parent / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    if model_out_path:
        model_path = Path(model_out_path)
    else:
        model_path = artifacts_dir / f"best_model_{ticker.upper()}.zip"

    log_dir = artifacts_dir / f"logs_{ticker.upper()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    log_dir.mkdir(parents=True, exist_ok=True)

    model = PPO(
        "MlpPolicy",
        train_env,
        verbose=1,
        seed=seed,
        learning_rate=3e-4,
        n_steps=2048,
        batch_size=128,
        n_epochs=10,
        gamma=0.0,
        gae_lambda=1.0,
        clip_range=0.2,
        ent_coef=0.005,
        vf_coef=0.5,
        policy_kwargs={
            "net_arch": [256, 128, 64],
        },
        tensorboard_log=str(log_dir),
    )

    eval_callback = EvalCallback(
        eval_env,
        best_model_save_path=str(model_path.parent),
        log_path=str(log_dir),
        eval_freq=5000,
        deterministic=True,
        render=False,
        n_eval_episodes=3,
    )

    model.learn(total_timesteps=total_timesteps, callback=eval_callback, progress_bar=False)

    fallback_latest = model_path.parent / f"latest_model_{ticker.upper()}.zip"
    model.save(str(fallback_latest))
    if not model_path.exists():
        # EvalCallback best-model filename is fixed ("best_model.zip"), so rename if needed.
        cb_best = model_path.parent / "best_model.zip"
        if cb_best.exists():
            cb_best.replace(model_path)
        else:
            fallback_latest.replace(model_path)

    train_env.close()
    eval_env.close()

    return TrainResult(
        ticker=ticker.upper(),
        train_rows=len(train_df),
        eval_rows=len(eval_df),
        model_path=str(model_path),
        total_timesteps=total_timesteps,
    )


def train_ppo_unified(
    db_path: str | Path | None,
    state_table: str = "state_daily_v2",
    total_timesteps: int | None = None,
    eval_ratio: float = 0.2,
    embargo_steps: int = 1,
    model_out_path: str | Path | None = None,
    seed: int = 42,
    ticker_universe: list[str] | None = None,
    log_tag: str = "UNIFIED",
    train_result_label: str = "UNIFIED_REGIONAL",
    stack_size: int | None = None,
) -> TrainResult:
    """
    Single PPO policy over a ticker universe (e.g. US55 or KR55): random ticker per episode,
    observation includes ticker index in [-1,1] (same as inference).
    """
    ts = total_timesteps if total_timesteps is not None else int(os.getenv("PPO_UNIFIED_TIMESTEPS", "2000000"))
    uni = list(ticker_universe) if ticker_universe is not None else build_sector_us55_universe()
    tag = (log_tag or "UNIFIED").strip() or "UNIFIED"
    print(
        f"[train_agent] stage=PPO_UNIFIED tag={tag} universe={len(uni)} tickers state_table={state_table} "
        f"timesteps={int(ts)} seed={int(seed)}"
    )
    resolved = resolve_ml_data_db_path(db_path)
    ss_unified = int(stack_size) if stack_size is not None else resolve_ppo_frame_stack()

    train_env = DummyVecEnv(
        [
            lambda s=seed, ss=ss_unified: Monitor(
                UnifiedTickerSampleEnv(
                    uni,
                    resolved,
                    state_table,
                    "train",
                    eval_ratio=eval_ratio,
                    embargo_steps=embargo_steps,
                    seed=s,
                    stack_size=ss,
                )
            )
        ]
    )
    eval_env = DummyVecEnv(
        [
            lambda s=seed + 1, ss=ss_unified: Monitor(
                UnifiedTickerSampleEnv(
                    uni,
                    resolved,
                    state_table,
                    "eval",
                    eval_ratio=eval_ratio,
                    embargo_steps=embargo_steps,
                    seed=s,
                    stack_size=ss,
                )
            )
        ]
    )

    artifacts_dir = Path(__file__).resolve().parent / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    if model_out_path:
        model_path = Path(model_out_path)
    else:
        model_path = artifacts_dir / US55_MODEL_FILENAME

    log_dir = artifacts_dir / f"logs_{tag}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    log_dir.mkdir(parents=True, exist_ok=True)

    model = PPO(
        "MlpPolicy",
        train_env,
        verbose=1,
        seed=seed,
        learning_rate=3e-4,
        n_steps=2048,
        batch_size=128,
        n_epochs=10,
        gamma=0.0,
        gae_lambda=1.0,
        clip_range=0.2,
        ent_coef=0.005,
        vf_coef=0.5,
        policy_kwargs={
            "net_arch": [256, 128, 64],
        },
        tensorboard_log=str(log_dir),
    )

    eval_callback = EvalCallback(
        eval_env,
        best_model_save_path=str(model_path.parent),
        log_path=str(log_dir),
        eval_freq=10000,
        deterministic=True,
        render=False,
        n_eval_episodes=3,
    )

    model.learn(total_timesteps=int(ts), callback=eval_callback, progress_bar=False)

    fallback_latest = model_path.parent / f"latest_model_{tag.upper()}.zip"
    model.save(str(fallback_latest))
    if not model_path.exists():
        cb_best = model_path.parent / "best_model.zip"
        if cb_best.exists():
            cb_best.replace(model_path)
        else:
            fallback_latest.replace(model_path)

    train_env.close()
    eval_env.close()

    return TrainResult(
        ticker=train_result_label,
        train_rows=0,
        eval_rows=0,
        model_path=str(model_path),
        total_timesteps=int(ts),
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train PPO agent on state_daily dataset.")
    parser.add_argument("--ticker", required=True, help="Ticker symbol already prepared in state_daily")
    parser.add_argument("--db-path", default=None, help="Path to SQLite DB (default backend/ml/data_lake.db)")
    parser.add_argument(
        "--state-table",
        default="state_daily",
        choices=["state_daily", "state_daily_v2"],
        help="Input table for aligned state rows",
    )
    parser.add_argument("--timesteps", type=int, default=int(os.getenv("PPO_TIMESTEPS", "200000")))
    parser.add_argument("--eval-ratio", type=float, default=0.2)
    parser.add_argument("--embargo-steps", type=int, default=1)
    parser.add_argument("--model-out", default=None, help="Optional explicit model output path (.zip)")
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = train_ppo(
        ticker=args.ticker.strip().upper(),
        db_path=args.db_path,
        state_table=args.state_table,
        total_timesteps=args.timesteps,
        eval_ratio=args.eval_ratio,
        embargo_steps=args.embargo_steps,
        model_out_path=args.model_out,
        seed=args.seed,
    )
    print(
        f"[train_agent] ticker={result.ticker} train_rows={result.train_rows} "
        f"eval_rows={result.eval_rows} timesteps={result.total_timesteps} model={result.model_path}"
    )


if __name__ == "__main__":
    main()
```

---

## File: backend\ml\xgb_unified.py

```python
from __future__ import annotations

import json
import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Literal

import numpy as np
import pandas as pd

from .env_stock_trading import load_state_daily_from_sqlite
from .unified_universe import infer_ppo_market_region, ppo_tag_for_profile

# Scale clipped fractional returns for gradient stability; inverse-transform before DB/OOF storage.
TARGET_SCALE_DEFAULT = 100.0
# Normal approximation: P10?“P90 interval width ??2 * z_{0.90} * sigma = 2 * 1.281552 * sigma
P10_P90_WIDTH_Z = 2.0 * 1.281552

try:
    import xgboost as xgb
except Exception as exc:  # pragma: no cover
    xgb = None  # type: ignore[assignment]
    _XGB_IMPORT_ERROR = exc
else:
    _XGB_IMPORT_ERROR = None

def xgb_filenames_for_tag(tag: str) -> tuple[str, str, str, str, str, str, str]:
    t = (tag or "").strip().upper()
    if not t:
        raise ValueError("xgb tag must be non-empty")
    model = f"xgb_reg_UNIFIED_{t}.json"
    meta = f"xgb_reg_UNIFIED_{t}.meta.json"
    oof = f"xgb_oof_UNIFIED_{t}.csv"
    q10 = f"xgb_q10_UNIFIED_{t}.json"
    q25 = f"xgb_q25_UNIFIED_{t}.json"
    q75 = f"xgb_q75_UNIFIED_{t}.json"
    q90 = f"xgb_q90_UNIFIED_{t}.json"
    return model, meta, oof, q10, q25, q75, q90


# Backward-compatible constants retained for imports/status checks.
US55_XGB_FILENAME, US55_XGB_META_FILENAME, US55_XGB_OOF_FILENAME, US55_XGB_Q10_FILENAME, US55_XGB_Q25_FILENAME, US55_XGB_Q75_FILENAME, US55_XGB_Q90_FILENAME = xgb_filenames_for_tag(  # type: ignore[misc]
    "US55"
)
KR55_XGB_FILENAME, KR55_XGB_META_FILENAME, KR55_XGB_OOF_FILENAME, KR55_XGB_Q10_FILENAME, KR55_XGB_Q25_FILENAME, KR55_XGB_Q75_FILENAME, KR55_XGB_Q90_FILENAME = xgb_filenames_for_tag(  # type: ignore[misc]
    "KR55"
)
DEFAULT_PROBABILITY_THRESHOLD_5D = 0.02
# target_5d_voladj > 0.5 ??meaningful move > 0.5Ã—ATR over 5d
VOLADJ_UP_THRESHOLD = 0.5


def _exclude_cols() -> set[str]:
    # Keep this consistent with inference_api column selection.
    return {
        "ticker",
        "date",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "no_lookahead_pass",
        "missing_required_count",
        "target_10d_up",
        "target_10d_ret",
        "target_5d_ret",
        "target_5d_up",
        "xgb_prob_10d",
        "xgb_prob_5d",
        "xgb_mu_5d",
        "xgb_sigma_5d",
        # News disabled from RL/XGB pipeline
        "news_sentiment_score",
        "news_impact_magnitude",
        "news_urgency",
        "news_sentiment_ma3",
    }


def _feature_cols(df: pd.DataFrame) -> list[str]:
    ex = _exclude_cols()
    cols = [
        c
        for c in df.columns
        if c not in ex and not str(c).endswith("_label") and pd.api.types.is_numeric_dtype(df[c])
    ]
    # stable order
    return sorted(cols)


def _xgb_brf_params(*, n_jobs: int, random_state: int) -> dict[str, float | int | str]:
    """Legacy regression defaults (quantile/auxiliary helpers). Unified training uses `_xgb_binary_params`."""
    return {
        "n_estimators": 100,
        "max_depth": 3,
        "learning_rate": 0.03,
        "subsample": 0.6,
        "colsample_bytree": 0.6,
        "num_parallel_tree": 3,
        "reg_lambda": 2.0,
        "reg_alpha": 1.0,
        "objective": "reg:pseudohubererror",
        "random_state": int(random_state),
        "n_jobs": int(n_jobs),
    }


def _xgb_binary_params(*, n_jobs: int, random_state: int) -> dict[str, float | int | str]:
    """Unified single-stock screening: 5d forward return > threshold (binary)."""
    return {
        "n_estimators": 200,
        "max_depth": 4,
        "learning_rate": 0.05,
        "subsample": 0.8,
        "colsample_bytree": 0.8,
        "reg_lambda": 1.0,
        "reg_alpha": 0.0,
        "objective": "binary:logistic",
        "eval_metric": "logloss",
        "random_state": int(random_state),
        "n_jobs": int(n_jobs),
    }


def _xgb_regression_params(*, n_jobs: int, random_state: int) -> dict[str, float | int | str]:
    """Unified pooled regression on volatility-adjusted target (target_5d_voladj)."""
    return {
        "n_estimators": 800,
        "max_depth": 6,
        "learning_rate": 0.03,
        "subsample": 0.8,
        "colsample_bytree": 0.5,
        "reg_lambda": 2.0,
        "reg_alpha": 0.0,
        "objective": "reg:pseudohubererror",
        "random_state": int(random_state),
        "n_jobs": int(n_jobs),
    }


def _xgb_quantile_params(*, n_jobs: int, random_state: int, quantile_alpha: float) -> dict[str, float | int | str]:
    base = _xgb_brf_params(n_jobs=n_jobs, random_state=random_state)
    out = dict(base)
    out["objective"] = "reg:quantileerror"
    out["quantile_alpha"] = float(quantile_alpha)
    return out


def _jitter_mask(cols: list[str]) -> np.ndarray:
    return np.asarray([str(c).startswith("tech_") or str(c).startswith("macro_") for c in cols], dtype=bool)


def _purged_kfold_time_splits(
    dates: pd.Series,
    *,
    n_splits: int,
    purge_trading_days: int,
    embargo_trading_days: int,
) -> list[tuple[np.ndarray, np.ndarray]]:
    """
    Purged time splits on trading-day axis.

    - Validation is a contiguous block of dates.
    - Train set excludes any dates within purge/embargo bands around validation.
    - Train includes both past and future dates outside embargo (Lopez de Prado style).
    """
    dt = pd.to_datetime(dates, errors="coerce").dt.normalize()
    uniq = pd.DatetimeIndex(sorted(pd.unique(dt.dropna()))).normalize()
    if len(uniq) < max(30, n_splits * 5):
        return []

    # First block is "warmup"; remaining blocks are validation folds.
    blocks = np.array_split(uniq.to_numpy(), n_splits + 1)
    val_blocks = [b for b in blocks[1:] if len(b) > 0]
    if len(val_blocks) < 2:
        return []

    splits: list[tuple[np.ndarray, np.ndarray]] = []
    # Map each unique date to its position for trading-day offsets.
    pos = {pd.Timestamp(d): i for i, d in enumerate(uniq)}

    for vb in val_blocks:
        vstart = pd.Timestamp(vb[0]).normalize()
        vend = pd.Timestamp(vb[-1]).normalize()
        vstart_pos = pos.get(vstart, 0)
        vend_pos = pos.get(vend, vstart_pos)

        train_left_end = max(0, vstart_pos - int(purge_trading_days))
        train_right_start = min(len(uniq), vend_pos + 1 + int(embargo_trading_days))

        train_dates = set(uniq[:train_left_end]).union(set(uniq[train_right_start:]))
        val_dates = set(pd.DatetimeIndex(vb).normalize())

        train_idx = np.where(dt.isin(train_dates).to_numpy())[0]
        val_idx = np.where(dt.isin(val_dates).to_numpy())[0]
        # Keep this splitter generic: do not enforce absolute sample thresholds here.
        # Callers can decide whether they have enough rows to train/evaluate.
        if len(train_idx) == 0 or len(val_idx) == 0:
            continue
        splits.append((train_idx, val_idx))

    return splits


def _sigmoid_np(x: np.ndarray | float) -> np.ndarray:
    z = np.asarray(x, dtype=float)
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


def _prob_to_logit_np(p: np.ndarray, *, eps: float = 1e-7) -> np.ndarray:
    p2 = np.clip(np.asarray(p, dtype=float), eps, 1.0 - eps)
    return np.log(p2 / (1.0 - p2))


def _build_target_5d_up(
    df: pd.DataFrame,
    *,
    horizon_days: int = 5,
    threshold: float = DEFAULT_PROBABILITY_THRESHOLD_5D,
) -> pd.Series:
    """Binary label: 1 iff open-to-open horizon return strictly exceeds `threshold`."""
    open_px = pd.to_numeric(df.get("open"), errors="coerce")
    if open_px.isna().all():
        open_px = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
    fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
    fwd = pd.to_numeric(fwd_ret, errors="coerce")
    out = pd.Series(np.nan, index=df.index, dtype=float)
    m = fwd.notna()
    out.loc[m] = (fwd.loc[m] > float(threshold)).astype(float)
    return out


def _atr20_ratio_from_ohlc(df: pd.DataFrame) -> pd.Series:
    """ATR20/Close ratio from OHLC (PiT)."""
    high = pd.to_numeric(df.get("high"), errors="coerce")
    low = pd.to_numeric(df.get("low"), errors="coerce")
    close = pd.to_numeric(df.get("close"), errors="coerce")
    prev_close = close.shift(1)
    tr = pd.concat([(high - low), (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
    atr20 = tr.rolling(20, min_periods=20).mean()
    ratio = (atr20 / close.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
    return pd.to_numeric(ratio, errors="coerce")


def _build_target_5d_voladj(df: pd.DataFrame, *, horizon_days: int = 5) -> pd.Series:
    """Vol-adjusted target: open-to-open horizon return divided by ATR20/Close ratio at time t."""
    open_px = pd.to_numeric(df.get("open"), errors="coerce")
    if open_px.isna().all():
        open_px = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
    fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
    atr_ratio = _atr20_ratio_from_ohlc(df).clip(lower=1e-8)
    out = pd.to_numeric(fwd_ret, errors="coerce") / pd.to_numeric(atr_ratio, errors="coerce")
    return pd.to_numeric(out, errors="coerce")


def _build_target_5d_open_return(df: pd.DataFrame, *, horizon_days: int = 5) -> pd.Series:
    open_px = pd.to_numeric(df.get("open"), errors="coerce")
    if open_px.isna().all():
        open_px = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
    fwd_ret = (open_px.shift(-horizon_days) / open_px) - 1.0
    out = pd.to_numeric(fwd_ret, errors="coerce")
    out.loc[out.isna()] = np.nan
    return out


def _build_target_5d_beta_adjusted_excess_return(
    df: pd.DataFrame,
    *,
    bench_open: pd.Series,
    horizon_days: int = 5,
    beta_window_days: int = 60,
) -> pd.Series:
    """
    Beta-adjusted excess return target (PiT):

      target(t) = stock_fwd_ret(t) - beta(t) * bench_fwd_ret(t)

    beta(t) is estimated from daily returns using a rolling window and shifted by 1
    so that beta(t) uses only information strictly prior to t.
    """
    if df.empty:
        return pd.Series(dtype=float)

    idx = pd.to_datetime(df["date"], errors="coerce")
    open_raw = pd.to_numeric(df.get("open"), errors="coerce")
    if open_raw.isna().all():
        open_raw = pd.to_numeric(df["adj_close"], errors="coerce").fillna(pd.to_numeric(df["close"], errors="coerce"))
    open_px = pd.Series(open_raw.to_numpy(dtype=float), index=idx).sort_index()

    bidx = pd.to_datetime(bench_open.index, errors="coerce")
    bopen = pd.Series(pd.to_numeric(bench_open, errors="coerce").to_numpy(dtype=float), index=bidx).sort_index()
    bopen = bopen.reindex(open_px.index).ffill()

    stock_r1 = open_px.pct_change(1)
    bench_r1 = bopen.pct_change(1)

    cov = stock_r1.rolling(beta_window_days, min_periods=beta_window_days).cov(bench_r1)
    var = bench_r1.rolling(beta_window_days, min_periods=beta_window_days).var(ddof=0)
    beta = (cov / var.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan).shift(1)
    beta = beta.fillna(1.0).clip(-3.0, 3.0)

    stock_fwd = (open_px.shift(-horizon_days) / open_px) - 1.0
    bench_fwd = (bopen.shift(-horizon_days) / bopen) - 1.0
    target = (stock_fwd - beta * bench_fwd).replace([np.inf, -np.inf], np.nan)

    # IMPORTANT: return a Series indexed like df (positional index) to avoid
    # pandas alignment issues when assigning back into df.
    aligned = target.reindex(pd.to_datetime(df["date"], errors="coerce"))
    aligned = pd.to_numeric(aligned, errors="coerce")
    aligned = aligned.replace([np.inf, -np.inf], np.nan)
    return pd.Series(aligned.to_numpy(), index=df.index, dtype=float)


@dataclass
class UnifiedXgbTrainResult:
    region: Literal["us", "kr"]
    model_path: str
    meta_path: str
    rows_labeled: int
    rows_total: int
    feature_count: int
    y_mean: float
    y_std: float


@dataclass
class UnifiedXgbBackfillResult:
    region: Literal["us", "kr"]
    tickers_seen: int
    tickers_updated: int
    rows_updated: int
    target_kind: str
    probability_threshold: float
    mode: str


def _norm_cdf(x: float) -> float:
    z = float(x)
    t = 1.0 / (1.0 + 0.2316419 * abs(z))
    d = 0.3989423 * np.exp(-z * z / 2.0)
    p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))))
    cdf = 1.0 - p
    return float(cdf if z >= 0 else 1.0 - cdf)


def _prob_target_ge_threshold(
    mu: np.ndarray, *, sigma: float | np.ndarray, threshold: float
) -> np.ndarray:
    mu_arr = np.asarray(mu, dtype=float)
    s = np.asarray(sigma, dtype=float)
    if s.ndim == 0:
        s = np.full_like(mu_arr, float(s), dtype=float)
    elif s.shape != mu_arr.shape:
        s = np.broadcast_to(s, mu_arr.shape)
    out = np.zeros_like(mu_arr, dtype=float)
    bad = ~np.isfinite(s) | (s <= 1e-9)
    out[bad] = np.where(mu_arr[bad] >= float(threshold), 1.0, 0.0)
    ok = ~bad
    if np.any(ok):
        z = (float(threshold) - mu_arr[ok]) / s[ok]
        out[ok] = np.asarray([1.0 - _norm_cdf(float(v)) for v in z], dtype=float)
    return np.clip(out, 0.0, 1.0)


def _dynamic_sigma_from_p10_p90(
    p10: np.ndarray,
    p90: np.ndarray,
    *,
    fallback_sigma: float,
    sigma_floor: float,
) -> np.ndarray:
    """
    Per-row sigma from quantile spread; invalid spread uses fallback_sigma.
    """
    p10a = np.asarray(p10, dtype=float)
    p90a = np.asarray(p90, dtype=float)
    spread = p90a - p10a
    raw = spread / P10_P90_WIDTH_Z
    valid = np.isfinite(raw) & np.isfinite(spread) & (spread > 1e-12)
    sigma_out = np.full(spread.shape[0], float(fallback_sigma), dtype=float)
    if np.any(valid):
        sigma_out[valid] = np.maximum(raw[valid], float(sigma_floor))
    sigma_out[~valid] = float(fallback_sigma)
    return sigma_out


def backfill_unified_xgb_probabilities(
    *,
    db_path: str | Path,
    tickers: Iterable[str],
    region: Literal["us", "kr"],
    state_table: str = "state_daily_v2",
    artifacts_dir: str | Path | None = None,
    probability_threshold: float = DEFAULT_PROBABILITY_THRESHOLD_5D,
    mode: Literal["train_oof", "inference_full"] = "train_oof",
    tag: str | None = None,
) -> UnifiedXgbBackfillResult:
    """
    Write unified XGB probabilities back into state_daily_v2.xgb_prob_5d.

    This is required before PPO training: PPO consumes xgb_prob_5d from SQLite, so
    training must not leave the column at pipeline fallback 0.5 after unified XGB is trained.
    """
    if state_table not in ("state_daily", "state_daily_v2"):
        raise ValueError(f"Unsupported state_table={state_table!r}")
    if state_table != "state_daily_v2":
        raise ValueError("Unified XGB backfill requires state_daily_v2 because PPO expects xgb_prob_5d")

    resolved_artifacts = Path(artifacts_dir) if artifacts_dir else (Path(__file__).resolve().parent / "artifacts")
    resolved_tag = (tag or ppo_tag_for_profile(None, region)).strip().upper()
    _model_fn, meta_fn, oof_fn, _q10, _q25, _q75, _q90 = xgb_filenames_for_tag(resolved_tag)
    meta_path = resolved_artifacts / meta_fn
    oof_path = resolved_artifacts / oof_fn

    boosters: list[object] = []
    boosters_q10: list[object] = []
    boosters_q90: list[object] = []
    meta: dict[str, object] = {}
    cols: list[str] = []
    target_scale_inf = 1.0
    is_classification = False
    isotonic_rel = ""
    sigma_cap_f = float("nan")
    sigma_conformal = float("nan")
    if mode == "inference_full":
        if xgb is None:  # pragma: no cover
            raise RuntimeError(f"xgboost import failed: {_XGB_IMPORT_ERROR}")
        if not meta_path.is_file():
            raise FileNotFoundError(f"Unified XGB meta artifact missing for region={region}: {meta_path.name}")
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        cols = list(meta.get("feature_names") or [])
        if not cols:
            raise ValueError(f"Unified XGB meta has no feature_names: {meta_path}")
        model_type = str(meta.get("model_type", "")).strip()
        is_classification = model_type == "binary_classification"
        isotonic_rel = str(meta.get("isotonic_model") or "").strip()
        try:
            sigma_cap_f = float(meta.get("sigma_cap"))  # type: ignore[arg-type]
        except Exception:
            sigma_cap_f = float("nan")
        try:
            sigma_conformal = float(meta.get("sigma_conformal"))  # type: ignore[arg-type]
        except Exception:
            sigma_conformal = float("nan")
        try:
            target_scale_inf = float(meta.get("target_scale", 1.0) or 1.0)
        except Exception:
            target_scale_inf = 1.0
        if not np.isfinite(target_scale_inf) or target_scale_inf <= 0:
            target_scale_inf = 1.0
        ensemble_models = [str(x) for x in list(meta.get("ensemble_models") or []) if str(x).strip()]
        if not ensemble_models:
            raise ValueError("Unified XGB meta has no ensemble_models for inference_full mode")
        for rel in ensemble_models:
            p = resolved_artifacts / rel
            if not p.is_file():
                raise FileNotFoundError(f"Unified XGB ensemble model missing: {p}")
            b = xgb.Booster()
            b.load_model(str(p))
            boosters.append(b)
        if not is_classification:
            for rel in [str(x) for x in list(meta.get("ensemble_models_q10") or []) if str(x).strip()]:
                p = resolved_artifacts / rel
                if p.is_file():
                    bq = xgb.Booster()
                    bq.load_model(str(p))
                    boosters_q10.append(bq)
            for rel in [str(x) for x in list(meta.get("ensemble_models_q90") or []) if str(x).strip()]:
                p = resolved_artifacts / rel
                if p.is_file():
                    bq = xgb.Booster()
                    bq.load_model(str(p))
                    boosters_q90.append(bq)
    else:
        if not oof_path.is_file():
            raise FileNotFoundError(
                f"Unified XGB OOF artifact missing for region={region}: {oof_path.name}. "
                "Run train_unified_xgb_from_state_table first."
            )
        oof_df = pd.read_csv(oof_path)
        required = {"ticker", "date", "xgb_prob_5d", "xgb_mu_5d"}
        if not required.issubset(set(oof_df.columns)):
            raise ValueError(f"OOF artifact missing required columns: {sorted(required)}")
        oof_df["ticker"] = oof_df["ticker"].astype(str).str.strip().str.upper()
        oof_df["date"] = pd.to_datetime(oof_df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
        oof_df["xgb_prob_5d"] = pd.to_numeric(oof_df["xgb_prob_5d"], errors="coerce")
        oof_df["xgb_mu_5d"] = pd.to_numeric(oof_df["xgb_mu_5d"], errors="coerce")
        if "xgb_sigma_5d" in oof_df.columns:
            oof_df["xgb_sigma_5d"] = pd.to_numeric(oof_df["xgb_sigma_5d"], errors="coerce")
        oof_df = oof_df.dropna(subset=["date", "xgb_prob_5d", "xgb_mu_5d"]).copy()
        if oof_df.empty:
            raise ValueError(f"OOF artifact has no valid rows: {oof_path}")

    tickers_seen = 0
    tickers_updated = 0
    rows_updated = 0
    path = Path(db_path)
    conn = sqlite3.connect(path)
    try:
        conn.execute(f"ALTER TABLE {state_table} ADD COLUMN xgb_prob_5d REAL")
    except Exception:
        pass
    try:
        conn.execute(f"ALTER TABLE {state_table} ADD COLUMN xgb_mu_5d REAL")
    except Exception:
        pass
    try:
        conn.execute(f"ALTER TABLE {state_table} ADD COLUMN xgb_sigma_5d REAL")
    except Exception:
        pass
    try:
        for t in tickers:
            try:
                if infer_ppo_market_region(t) != region:
                    continue
            except Exception:
                continue
            tickers_seen += 1
            df = pd.read_sql_query(
                f"SELECT rowid, * FROM {state_table} WHERE ticker = ? ORDER BY date ASC",
                conn,
                params=(str(t).strip().upper(),),
            )
            if df.empty:
                continue
            if mode == "inference_full":
                if not boosters:
                    raise RuntimeError("No ensemble boosters loaded for inference_full mode")
                X = df.reindex(columns=cols).apply(pd.to_numeric, errors="coerce").fillna(0.0).astype(float).to_numpy()
                dmat = xgb.DMatrix(X, feature_names=cols)
                if is_classification:
                    margins = [np.asarray(b.predict(dmat), dtype=float) for b in boosters]
                    margin_mean = np.mean(np.vstack(margins), axis=0)
                    probs = _sigmoid_np(margin_mean)
                    logits = _prob_to_logit_np(np.clip(probs, 1e-7, 1.0 - 1e-7))
                    rows = [
                        (float(p), float(lo), int(rowid))
                        for p, lo, rowid in zip(probs, logits, df["rowid"].to_numpy(), strict=False)
                    ]
                    sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ? WHERE rowid = ?"
                else:
                    preds = [np.asarray(b.predict(dmat), dtype=float) for b in boosters]
                    mu = np.mean(np.vstack(preds), axis=0) / target_scale_inf
                    sigma = float(sigma_conformal) if np.isfinite(sigma_conformal) and sigma_conformal > 0 else 1.0
                    if np.isfinite(sigma_cap_f) and sigma_cap_f > 0:
                        sigma = float(np.clip(sigma, 1e-9, sigma_cap_f))

                    z = (float(VOLADJ_UP_THRESHOLD) - mu) / float(max(sigma, 1e-9))
                    p_raw = np.asarray([1.0 - _norm_cdf(float(v)) for v in z], dtype=float)
                    p_raw = np.clip(p_raw, 0.0, 1.0)

                    p_cal = p_raw
                    if isotonic_rel:
                        iso_path = resolved_artifacts / isotonic_rel
                        if iso_path.is_file():
                            try:
                                from joblib import load as joblib_load  # type: ignore
                            except Exception:  # pragma: no cover
                                joblib_load = None  # type: ignore
                            if joblib_load is not None:
                                iso = joblib_load(str(iso_path))
                            else:
                                import pickle

                                iso = pickle.loads(iso_path.read_bytes())
                            try:
                                p_cal = np.asarray(iso.predict(p_raw), dtype=float)
                            except Exception:
                                p_cal = p_raw
                            p_cal = np.clip(p_cal, 0.0, 1.0)

                    rows = [
                        (float(p), float(m), float(sigma), int(rowid))
                        for p, m, rowid in zip(p_cal, mu, df["rowid"].to_numpy(), strict=False)
                    ]
                    sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ?, xgb_sigma_5d = ? WHERE rowid = ?"
            else:
                key = df[["ticker", "date", "rowid"]].copy()
                key["ticker"] = key["ticker"].astype(str).str.strip().str.upper()
                key["date"] = pd.to_datetime(key["date"], errors="coerce").dt.strftime("%Y-%m-%d")
                m = key.merge(oof_df, how="inner", on=["ticker", "date"])
                if "xgb_sigma_5d" in m.columns:
                    rows = [
                        (float(p), float(mu), float(sig), int(rid))
                        for p, mu, sig, rid in zip(
                            m["xgb_prob_5d"].to_numpy(),
                            m["xgb_mu_5d"].to_numpy(),
                            m["xgb_sigma_5d"].to_numpy(),
                            m["rowid"].to_numpy(),
                            strict=False,
                        )
                    ]
                    sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ?, xgb_sigma_5d = ? WHERE rowid = ?"
                else:
                    rows = [
                        (float(p), float(mu), int(rid))
                        for p, mu, rid in zip(
                            m["xgb_prob_5d"].to_numpy(),
                            m["xgb_mu_5d"].to_numpy(),
                            m["rowid"].to_numpy(),
                            strict=False,
                        )
                    ]
                    sql_up = f"UPDATE {state_table} SET xgb_prob_5d = ?, xgb_mu_5d = ? WHERE rowid = ?"
                if not rows:
                    continue
            conn.executemany(sql_up, rows)
            rows_updated += len(rows)
            tickers_updated += 1
        conn.commit()
    finally:
        conn.close()

    return UnifiedXgbBackfillResult(
        region=region,
        tickers_seen=tickers_seen,
        tickers_updated=tickers_updated,
        rows_updated=rows_updated,
        target_kind=str(meta.get("target_kind") or ""),
        probability_threshold=float(probability_threshold),
        mode=str(mode),
    )


def train_unified_xgb_from_state_table(
    *,
    db_path: str | Path,
    tickers: Iterable[str],
    region: Literal["us", "kr"],
    state_table: str = "state_daily_v2",
    artifacts_dir: str | Path | None = None,
    horizon_days: int = 5,
    tag: str | None = None,
) -> UnifiedXgbTrainResult:
    if xgb is None:  # pragma: no cover
        raise RuntimeError(f"xgboost import failed: {_XGB_IMPORT_ERROR}")

    resolved_artifacts = Path(artifacts_dir) if artifacts_dir else (Path(__file__).resolve().parent / "artifacts")
    resolved_artifacts.mkdir(parents=True, exist_ok=True)
    resolved_tag = (tag or ppo_tag_for_profile(None, region)).strip().upper()
    model_filename, meta_filename, oof_filename, q10_fn, q25_fn, q75_fn, q90_fn = xgb_filenames_for_tag(resolved_tag)
    meta_path = resolved_artifacts / meta_filename
    oof_path = resolved_artifacts / oof_filename

    loaded: list[pd.DataFrame] = []
    min_dt: pd.Timestamp | None = None
    max_dt: pd.Timestamp | None = None

    for t in tickers:
        try:
            if infer_ppo_market_region(t) != region:
                continue
        except Exception:
            continue
        try:
            df = load_state_daily_from_sqlite(ticker=t, db_path=db_path, state_table=state_table, min_rows=260)
        except Exception:
            continue
        if df.empty:
            continue
        df = df.copy()
        df["ticker"] = str(t).strip().upper()
        dt = pd.to_datetime(df["date"], errors="coerce")
        if dt.notna().any():
            dmin = pd.Timestamp(dt.min())
            dmax = pd.Timestamp(dt.max())
            min_dt = dmin if min_dt is None else min(min_dt, dmin)
            max_dt = dmax if max_dt is None else max(max_dt, dmax)
        loaded.append(df)

    if not loaded:
        raise ValueError(f"Unified XGB: no tickers produced valid state rows for region={region}")

    # Absolute-return regime: keep benchmark symbol for metadata only.
    bench_sym = "SPY" if region == "us" else "^KS11"

    frames: list[pd.DataFrame] = []
    for df in loaded:
        if df.empty:
            continue

        # IMPORTANT: build daily targets first, then downsample to non-overlapping
        # rebalance rows. Filtering first would turn shift(-5) into ~25 trading days.
        if "is_rebalance_5d" in df.columns:
            rebalance_mask = pd.to_numeric(df["is_rebalance_5d"], errors="coerce").fillna(0).astype(int) == 1
        else:
            rebalance_mask = None

        df["target_5d_voladj"] = _build_target_5d_voladj(df, horizon_days=horizon_days)
        df["target_5d_up"] = (pd.to_numeric(df["target_5d_voladj"], errors="coerce") > float(VOLADJ_UP_THRESHOLD)).astype(float)
        df.loc[pd.to_numeric(df["target_5d_voladj"], errors="coerce").isna(), "target_5d_up"] = np.nan

        if rebalance_mask is not None:
            df = df[rebalance_mask].copy()
        else:
            df = df.iloc[::5].copy()
        if df.empty:
            continue
        frames.append(df)

    if not frames:
        raise ValueError(f"Unified XGB: no rows remain after 5d rebalance filtering for region={region}")

    pooled = pd.concat(frames, ignore_index=True)
    pooled = pooled.dropna(subset=["date", "target_5d_voladj", "target_5d_up"]).copy()
    if pooled.empty:
        raise ValueError(f"Unified XGB: no labeled rows after target build for region={region}")

    pooled["target_5d_voladj"] = pd.to_numeric(pooled["target_5d_voladj"], errors="coerce")
    pooled["target_5d_up"] = pd.to_numeric(pooled["target_5d_up"], errors="coerce").astype(int).clip(0, 1)
    pooled = pooled.dropna(subset=["target_5d_voladj"]).copy()

    cols = _feature_cols(pooled)
    if not cols:
        raise ValueError("Unified XGB: no numeric feature columns available")

    y_vol = pooled["target_5d_voladj"].to_numpy(dtype=float)
    y_up = pooled["target_5d_up"].to_numpy(dtype=int)
    if len(np.unique(y_up)) < 2:
        raise ValueError("Unified XGB: target_5d_up has only one class after filtering")
    X_orig = pooled[cols].apply(pd.to_numeric, errors="coerce").fillna(0.0).astype(float).to_numpy()

    rng_seed = 4242 if region == "us" else 4342

    n_jobs = max(1, (os.cpu_count() or 2) - 1)
    cv_results: list[dict[str, float]] = []
    fold_artifacts: list[str] = []
    fold_artifacts_q10: list[str] = []
    fold_artifacts_q90: list[str] = []
    try:
        from sklearn.metrics import mean_absolute_error
        from sklearn.isotonic import IsotonicRegression
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(f"sklearn is required for unified regression+isotonic: {exc}") from exc

    splits = _purged_kfold_time_splits(
        pooled["date"],
        n_splits=5,
        purge_trading_days=1,
        embargo_trading_days=1,
    )
    if not splits:
        raise ValueError("Unified XGB: failed to create purged CV splits; OOF backfill cannot proceed")

    oof_mu = np.full(len(pooled), np.nan, dtype=float)
    oof_y = np.full(len(pooled), np.nan, dtype=float)
    oof_up = np.full(len(pooled), np.nan, dtype=float)
    fold_prefix = model_filename.replace(".json", "")
    for i, (tr, va) in enumerate(splits, start=1):
        rs = (4242 + i) if region == "us" else (4342 + i)
        m_cv = xgb.XGBRegressor(**_xgb_regression_params(n_jobs=n_jobs, random_state=rs))
        m_cv.fit(X_orig[tr], y_vol[tr])
        mu_va = np.asarray(m_cv.predict(X_orig[va]), dtype=float)
        oof_mu[va] = mu_va
        oof_y[va] = y_vol[va]
        oof_up[va] = y_up[va].astype(float)

        fold_name = f"{fold_prefix}_fold{i}.json"
        m_cv.get_booster().save_model(str(resolved_artifacts / fold_name))
        fold_artifacts.append(fold_name)

        mae = float(mean_absolute_error(y_vol[va], mu_va))
        cv_results.append(
            {
                "fold": float(i),
                "mae": mae,
                "rows_train": float(len(tr)),
                "rows_val": float(len(va)),
            }
        )

    oof_mask = np.isfinite(oof_mu) & np.isfinite(oof_y) & np.isfinite(oof_up)
    # Tag-based quantile filenames (kept for legacy compatibility; may be unused).
    q10_fn = q10_fn
    q90_fn = q90_fn
    full_rs = 5142 if region == "us" else 5242
    m_full = xgb.XGBRegressor(**_xgb_regression_params(n_jobs=n_jobs, random_state=full_rs))
    m_full.fit(X_orig, y_vol)
    m_full.get_booster().save_model(str(resolved_artifacts / model_filename))

    oof_df = pooled.loc[oof_mask, ["ticker", "date"]].copy()
    mu_hat = oof_mu[oof_mask]
    y_hat = oof_y[oof_mask]
    up_true = oof_up[oof_mask].astype(int)
    resid = np.abs(y_hat - mu_hat)
    q = float(np.nanquantile(resid, 0.90)) if np.isfinite(resid).any() else 1.0
    sigma_raw = float(q) / 1.281552
    sigma = float(np.clip(sigma_raw, 0.5, 5.0))
    if not np.isfinite(sigma) or sigma <= 0:
        sigma = 1.0
    z = (float(VOLADJ_UP_THRESHOLD) - mu_hat) / float(max(sigma, 1e-9))
    p_raw = np.asarray([1.0 - _norm_cdf(float(v)) for v in z], dtype=float)
    p_raw = np.clip(p_raw, 0.0, 1.0)

    iso = IsotonicRegression(out_of_bounds="clip")
    iso.fit(p_raw, up_true)
    p_cal = np.asarray(iso.predict(p_raw), dtype=float)
    p_cal = np.clip(p_cal, 0.0, 1.0)

    oof_df["xgb_prob_5d"] = p_cal
    oof_df["xgb_mu_5d"] = mu_hat
    oof_df["xgb_sigma_5d"] = float(sigma)
    oof_df["ticker"] = oof_df["ticker"].astype(str).str.strip().str.upper()
    oof_df["date"] = pd.to_datetime(oof_df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    oof_df = oof_df.dropna(subset=["date", "xgb_prob_5d", "xgb_mu_5d"]).copy()
    if oof_df.empty:
        raise ValueError("Unified XGB: OOF predictions are empty after purged CV")
    if not fold_artifacts:
        raise ValueError("Unified XGB: no fold ensemble artifacts were produced")
    oof_df.to_csv(oof_path, index=False, encoding="utf-8")

    iso_filename = f"isotonic_UNIFIED_{resolved_tag}.pkl"
    iso_path = resolved_artifacts / iso_filename
    try:
        from joblib import dump as joblib_dump  # type: ignore
    except Exception:  # pragma: no cover
        joblib_dump = None  # type: ignore
    if joblib_dump is not None:
        joblib_dump(iso, str(iso_path))
    else:
        import pickle

        iso_path.write_bytes(pickle.dumps(iso))

    pos_rate = float(np.mean(up_true))
    prob_vals = p_cal
    meta_path.write_text(
        json.dumps(
            {
                "schema_version": 3,
                "model_type": "voladj_regression",
                "region": region,
                "model_file": model_filename,
                "ensemble_models": fold_artifacts,
                "ensemble_models_q10": fold_artifacts_q10,
                "ensemble_models_q90": fold_artifacts_q90,
                "quantile_models": {},
                "feature_names": cols,
                "horizon_days": int(horizon_days),
                "target_kind": f"voladj_open_to_open_{int(horizon_days)}d_div_atr20_ratio",
                "benchmark_symbol": bench_sym,
                "beta_window_days": None,
                "beta_target_tickers": 0,
                "fallback_target_tickers": [],
                "fallback_target_ticker_count": 0,
                "probability_threshold": float(VOLADJ_UP_THRESHOLD),
                "sigma_conformal": float(sigma),
                "sigma_cap": 5.0,
                "target_scale": 1.0,
                "target_scale_applied": False,
                "quantile_alpha_10": None,
                "quantile_alpha_90": None,
                "dynamic_sigma_floor": None,
                "sigma_source": "conformal_abs_residual_q90_constant_cap",
                "cv_kind": "purged_kfold_time",
                "cv_purge_trading_days": 1,
                "cv_embargo_trading_days": 1,
                "cv_results": cv_results,
                "rows_labeled": int(len(pooled)),
                "positive_class_rate": pos_rate,
                "y_mean": float(np.nanmean(y_hat)),
                "y_std": float(np.nanstd(y_hat)),
                "oof_prob_mean": float(np.nanmean(prob_vals)),
                "oof_prob_min": float(np.nanmin(prob_vals)),
                "oof_prob_max": float(np.nanmax(prob_vals)),
                "oof_file": oof_filename,
                "isotonic_model": iso_filename,
                "jitter_scope": "none",
                "jitter_std": 0.0,
                "xgb_regression_params": _xgb_regression_params(n_jobs=n_jobs, random_state=rng_seed),
                "brf_params": _xgb_brf_params(n_jobs=n_jobs, random_state=rng_seed),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    return UnifiedXgbTrainResult(
        region=region,
        model_path=str(resolved_artifacts / model_filename),
        meta_path=str(meta_path),
        rows_labeled=int(len(pooled)),
        rows_total=int(sum(len(f) for f in frames)),
        feature_count=len(cols),
        y_mean=float(np.nanmean(y_vol)),
        y_std=float(np.nanstd(y_vol)),
    )

```
````

## File: scripts/export_market_universe.py
````python
#!/usr/bin/env python3
"""Build data/markets/{us,kr}/universe.csv from dynamic_universe (legacy) or balanced bands."""
⋮----
REPO_ROOT = Path(__file__).resolve().parents[1]
⋮----
def _prediction_config_n() -> tuple[int, int]
⋮----
from config import N_KR_UNIVERSE, N_US_UNIVERSE  # noqa: E402
⋮----
def _legacy_rows(market: str, du, *, n_target: int) -> list[tuple[str, str]]
⋮----
sm = du.us_by_sector if market == "us" else du.kr_by_sector
rows: list[tuple[str, str]] = []
seen: set[str] = set()
⋮----
t = str(raw).strip().upper()
⋮----
t = re.sub(r"\.(KS|KQ)$", "", t)
⋮----
t = t.zfill(6)
⋮----
t = _normalize_us_ticker(t)
⋮----
def _normalize_cli_asof(raw: str | None) -> str | None
⋮----
"""YAML-style `...` → None (latest); malformed → stderr + exit 2."""
⋮----
s = str(raw).strip()
⋮----
def _ensure_len(rows: list[tuple[str, str]], n_target: int, market: str) -> None
⋮----
def main() -> None
⋮----
parser = argparse.ArgumentParser(description="Export fixed-N universe CSV for US/KR/Both.")
⋮----
args = parser.parse_args()
⋮----
strat = args.strategy
⋮----
strat = "balanced" if args.market == "both" else "legacy"
⋮----
n_us = args.n_us if args.n_us is not None else (args.n if args.n is not None else N_US)
n_kr = args.n_kr if args.n_kr is not None else (args.n if args.n is not None else N_KR)
⋮----
import pandas as pd  # noqa: E402
⋮----
du = build_dynamic_universe(top_n=args.top_n, asof=args.asof)
⋮----
rows = _legacy_rows(mk, du, n_target=nt)
⋮----
out_dir = REPO_ROOT / "data" / "markets" / mk
⋮----
csv_path = out_dir / "universe.csv"
⋮----
actual = pd.Series([s for _, s in rows]).value_counts().reindex(SECTOR_ORDER, fill_value=0)
⋮----
n_target = n_us if args.market == "us" else n_kr
rows = _legacy_rows(args.market, du, n_target=n_target)
⋮----
out_dir = REPO_ROOT / "data" / "markets" / args.market
⋮----
# balanced
⋮----
def run_balanced(market: str, n_target: int) -> None
⋮----
out_dir = REPO_ROOT / "data" / "markets" / market
⋮----
ordered = [counts.get(s, 0) for s in SECTOR_ORDER]
````

## File: scripts/sector_hybrid.py
````python
#!/usr/bin/env python3
"""CLI for US/KR hybrid sector training: data phase (SQLite pipeline) vs model train phase (XGB+PPO).

Examples (repo root):

  python scripts/sector_hybrid.py data --profile expanded
  python scripts/sector_hybrid.py train --profile expanded
  python scripts/sector_hybrid.py all --profile expanded

`train` assumes `state_daily_v2` in the SQLite DB already covers US55/KR55 tickers
(typically after `data` or `all` with the same profile, start/end, db_path).

Env: FRED_API_KEY, FMP_API_KEY as used by backend/ml/data_pipeline.py.
"""
⋮----
REPO_ROOT = Path(__file__).resolve().parents[1]
⋮----
def _bootstrap_path() -> None
⋮----
backend = REPO_ROOT / "backend"
s = str(backend)
⋮----
def _sector_params(ns: argparse.Namespace)
⋮----
def _shared_args(p: argparse.ArgumentParser) -> None
⋮----
def cmd_data(ns: argparse.Namespace) -> int
⋮----
params = _sector_params(ns)
⋮----
r = run_sector_data_phase(params)
⋮----
ok = r.ok_pipeline > 0
⋮----
def cmd_train(ns: argparse.Namespace) -> int
⋮----
tickers = resolve_universe(params.profile)
⋮----
tickers = tickers[: params.max_tickers]
data_total = len(tickers)
⋮----
db = resolve_ml_data_db_path(params.db_path)
⋮----
r = run_sector_model_train_phase(
⋮----
def cmd_all(ns: argparse.Namespace) -> int
⋮----
c1 = cmd_data(ns)
⋮----
def main() -> int
⋮----
parser = argparse.ArgumentParser(description="Hybrid sector ML: data vs train phases")
sub = parser.add_subparsers(dest="command", required=True)
⋮----
p_data = sub.add_parser("data", help="Run per-ticker run_pipeline only (SQLite)")
⋮----
p_train = sub.add_parser("train", help="Unified XGB + backfill + PPO only (DB must exist)")
⋮----
p_all = sub.add_parser("all", help="data then train")
⋮----
ns = parser.parse_args()
````

## File: src/App.tsx
````typescript
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Activity, AlertCircle, Loader2, RefreshCw, Search } from 'lucide-react';
import type { DRLPredictionV2, KronosPrediction, SearchItem, StockData } from './types';
import {
  getAllStockData,
  getDRLPredictionV2,
  getKronosPrediction,
  getKronosPrediction2h10d,
  getKronosPrediction5m1d,
  searchSymbol,
} from './services/api';
import { runAdvancedTechnicalAnalysis } from './services/technicalEngine';
import { formatUiPrice, isKrMarketUi } from './services/krMarket';
import TechnicalTab from './components/TechnicalTab';
import SectorModelStatusPanel from './components/SectorModelStatusPanel';
⋮----
/** Matches backend `sector_train_api` unified train tickers. */
⋮----
function formatSectorTrainingStageLabel(status: {
  stage: string;
  currentIndex: number;
  total: number;
  currentTicker: string;
  unifiedStepsCompleted: number;
  trainUnifiedStepsTotal: number;
}): string
⋮----
type WakeLockSentinelLike = { released: boolean; release: () => Promise<void> };
type WakeLockLike = { request: (type: 'screen') => Promise<WakeLockSentinelLike> };
⋮----
const onClick = (e: MouseEvent) =>
⋮----
const tick = async () =>
⋮----
// noop
⋮----
const onVisibility = () =>
⋮----
// PPO(XGB+PPO) `/api/predict/v2` is the default live path.
// US300/KR300 LightGBM endpoints are intentionally not queried from the UI.
⋮----
onFocus=
````

## File: src/components/ErrorBoundary.tsx
````typescript
import type { ReactNode } from 'react';
import React from 'react';
⋮----
type ErrorBoundaryProps = {
  children: ReactNode;
};
⋮----
type ErrorBoundaryState = {
  hasError: boolean;
  error?: Error;
};
⋮----
export default class ErrorBoundary extends React.Component<ErrorBoundaryProps, ErrorBoundaryState> {
⋮----
static getDerivedStateFromError(error: Error): ErrorBoundaryState
⋮----
componentDidCatch(error: Error, info: React.ErrorInfo)
⋮----
// Keep a console breadcrumb for debugging in devtools.
// eslint-disable-next-line no-console
⋮----
render()
````

## File: src/components/HelpTooltip.tsx
````typescript
import { HelpCircle } from 'lucide-react';
import { useState } from 'react';
⋮----
interface HelpTooltipProps {
  label: string;
  className?: string;
}
⋮----
onMouseEnter=
⋮----
onFocus=
onBlur=
````

## File: src/components/SectorModelStatusPanel.tsx
````typescript
import { useState, useCallback, useEffect } from 'react';
import { Layers, RefreshCw, ChevronDown, ChevronUp, Shield } from 'lucide-react';
import { fetchSectorHybridInventory } from '../data/api';
import type { HybridSectorInventory } from '../types';
⋮----
interface SectorModelStatusPanelProps {
  inventoryRevision: number;
  onRequestRefresh?: () => void;
}
⋮----
type PpoStatus = {
  present: boolean;
  filename: string;
};
⋮----
function ArtifactCard(
⋮----
async function run()
````

## File: src/components/TechnicalTab.tsx
````typescript
import { useMemo, useState } from 'react';
import {
  XAxis, YAxis, Tooltip, ResponsiveContainer, BarChart, Bar, CartesianGrid,
  ComposedChart, Line, Area, ReferenceLine, Cell, RadarChart, PolarGrid,
  PolarAngleAxis, PolarRadiusAxis, Radar, Legend,
} from 'recharts';
import { TrendingUp, TrendingDown, Minus, Activity, Target, Zap, BarChart3, ChevronDown, ChevronUp, Shield } from 'lucide-react';
import type {
  AdvancedTechnicalResult,
  DRLPredictionV2,
  KronosPrediction,
  RLAction,
  StockData,
  TechnicalSignal,
} from '../types';
import { formatUiPrice, isKrMarketUi } from '../services/krMarket';
import { resolvePpoStateVectorLayout } from '../utils/ppoStateVectorLayout';
import HelpTooltip from './HelpTooltip';
⋮----
function SignalBadge(
⋮----
/** API confidence: 0~1 또는 이미 백분율 */
function normalizeDrlConfidence(c: number): number
⋮----
function parseDrlActionToRl(raw: string): RLAction
⋮----
type ChartTab = 'price' | 'macd' | 'rsi' | 'bollinger' | 'volume' | 'kronos5m' | 'kronos' | 'kronosLong';
⋮----
const clampScore = (v: number)
⋮----
/**
 * 직접 factor로 스케일링 — fallback 용도로만 사용
 * (tanh 대신 fat-tail 보존 활성화 함수 적용)
 */
const centeredScale = (v: number, factor: number) =>
⋮----
// tanh 대신: f(z) = z / sqrt(1 + z²)
// 동일한 중심 대칭이지만 극단값 포화가 더 느리다.
// z=1: 0.707 (tanh=0.762), z=3: 0.949 (tanh=0.995)
⋮----
/**
 * 역사적 샘플 분포에 기반한 강건한 스케일링.
 *
 * fat-tail 보존 원칙:
 *   - 기존 tanh는 90퍼센타일 이상을 거의 모두 100 근처로 포화시켜
 *     "약간 과열"과 "역대급 버블"을 구분하지 못한다.
 *   - 개선 공식: score = 50 + sign(z) * 50 * (1 - 1/(1 + |z|*0.6))
 *     이 수식은 단조증가하며 이론상 포화가 없다.
 *     z=1: 60pts 이탈 → score 65 (타이트한 이탈)
 *     z=4: score 83 (유의미한 과열)
 *     z=8: score 91 (심각한 극단)
 *   - 동일 스케일에서 모든 수준을 명확히 구분할 수 있다.
 */
const robustCenteredScale = (value: number, samples: number[], fallbackFactor: number) =>
⋮----
// p95 사용: p90 대비 scale이 더 커져 극단 이벤트 포화가 늦어진다.
⋮----
// fat-tail 활성화: 1 - 1/(1 + |z|*c), c=0.6 → 수렴이 느려 극단값 구분 가능
⋮----
const fmtMetricPct = (v: number | null | undefined, digits = 1)
⋮----
const fmtSignedMetricPct = (v: number | null | undefined, digits = 1) =>
⋮----
/** 5d cumulative log-return y → simple return ≈ exp(y)−1 for display */
function logReturnFiveDToApproxSimplePct(logY: number): string
⋮----
function fmtLogYSigned(v: number, digits = 4): string
⋮----
function getXgbHorizonDays(prediction: DRLPredictionV2 | null | undefined): number
⋮----
function fmtThresholdPct(value: number | null | undefined): string
⋮----
/** 백엔드 `xgb_probability_target_kind` — 이진 로지스틱(5d up) vs 회귀+분포. */
function isXgbBinaryClassification(pred: DRLPredictionV2 | null | undefined): boolean
⋮----
/** 변동성 정규화 타겟(ATR 배수)인지 여부. */
function isVolAdjTarget(pred: DRLPredictionV2 | null | undefined): boolean
⋮----
function fmtThresholdLabelForPrediction(pred: DRLPredictionV2 | null | undefined): string
⋮----
function fmtMuLabelForPrediction(pred: DRLPredictionV2): string
⋮----
/** 이진: P(y=1)가 중립 50% 대비 얼마나 상방인지 0~100 (수익 허들과 단위가 달라 별도 스케일). */
function xgbBinaryBullishExcess(prob: number | undefined): number
⋮----
function describeXgbBinaryLabel(pred: DRLPredictionV2, horizonDays: number): string
⋮----
type ModelFeatureGroup = 'tech' | 'fund' | 'macro' | 'meta' | 'alpha' | 'portfolio';
⋮----
/** Must match `STATE_COLUMNS` in `backend/ml/env_stock_trading.py` (order + length). */
⋮----
/** Default K when API omits `ppo_state_feature_dim`; must match `STATE_COLUMNS` length. */
⋮----
function formatModelInputValue(v: number | undefined): string
⋮----
function featureValueTone(v: number | undefined): string
⋮----
function screeningTier(
  confidencePct: number,
  xgbProbability?: number,
  expectedReturn?: number,
  xgbBinary = false,
)
⋮----
function formatPctValue(v: number | undefined, digits = 1): string
⋮----
function formatSignedPctValue(v: number | null | undefined, digits = 2): string
⋮----
const priorityLabel = (p: 'high' | 'medium' | 'low')
⋮----
/** 개별 신호: RL 줄만 서버 PPO 설명으로 교체 */
⋮----
// 로컬 Q-Learning 보조 (서버 미연결 시에만 의미 있음)
⋮----
// Feature radar data
⋮----
// Disparity chart data
⋮----
// 캔들 데이터 진단
⋮----
// 캔들 날짜 범위
⋮----
const _kstDayKey = (tsMs: number) =>
⋮----
// Use Asia/Seoul to align "거래일" boundaries for KR/KQ.
// Intl formatting returns `YYYY-MM-DD` with the chosen timeZone.
⋮----
const _inferBarsPerTradingDay = (pred: KronosPrediction | null, fallback: number) =>
const _fmtRelT = (deltaSteps: number, stepsPerDay: number) =>
⋮----
// KR trading time is ~6.5h per session; use it instead of 24h to keep labels sensible.
⋮----
const _fanDataFor = (pred: KronosPrediction | null) =>
⋮----
// Promote the last historic candle as the anchor (T) to avoid duplicate x points.
⋮----
// Avoid duplicate point if forecast starts at same label as anchor
⋮----
const _kronosDistributionMetrics = (pred: KronosPrediction | null) =>
⋮----
// IMPORTANT: bars per "day" must be derived from actual trading-session candles,
// not calendar 24h. Otherwise KR/KQ will show wrong T-?D labels.
⋮----
// Mark trading-day boundaries using candle timestamps (date changes).
⋮----
{/* 캔들 데이터 상태 배너 */}
⋮----
{/* 상단 종목 스냅샷 */}
⋮----
{/* 하이브리드 스크리닝 판단 · PPO / XGB */}
⋮----
{/* Screening decision */}
⋮----

⋮----
{/* 스크리닝 구성: PPO confidence / XGB alpha 또는 로컬 Q값 */}
⋮----
{/* 하이브리드 요약 또는 구 로컬 학습 통계 */}
⋮----
{/* US300/KR300 LightGBM panels removed (PPO live path only). */}
⋮----
{/* 모델 입력 피처 맵 */}
⋮----
{/* Rule Checklist */}
⋮----
<span className="text-[10px] text-slate-400">우선도
````

## File: src/core/krMarket.ts
````typescript
import type { CompanyProfile } from '../types';
⋮----
/** 한국 거래소 6자리(또는 .KS/.KQ) 여부 — 미국 등은 Finnhub 경로 */
⋮----
export function isKoreanTicker(symbol: string): boolean
⋮----
export function isKoreanSearchQuery(q: string): boolean
⋮----
export function normalizeKrSymbol(symbol: string): string
⋮----
/**
 * UI에서 원/달러 구분: 한국 상장 티커면 원화, 그 외 달러.
 * (Finnhub 등에서 currency가 KRW가 아닌 경우가 있어 티커를 우선합니다.)
 */
export function isKrMarketUi(symbol: string, profile?: CompanyProfile | null): boolean
⋮----
/** 주가 UI — KR: ₩, US·기타: $ */
export function formatUiPrice(n: number, isKr: boolean): string
````

## File: src/core/modelStore.ts
````typescript
/**
 * Pre-trained Model Store
 *
 * Backend filesystem 기반 모델 영속 계층 + localStorage fallback.
 * 여러 모델을 이름으로 관리하고, 활성(active) 모델을 지정할 수 있다.
 */
⋮----
import type { PretrainedModelData, SectorId, MarketRegion } from '../types';
import { sectorModelName } from './sectorRegistry';
⋮----
// ── helpers ──────────────────────────────────────────────────────
⋮----
function getModelIndex(): string[]
⋮----
function setModelIndex(names: string[]): void
⋮----
// ── CRUD ─────────────────────────────────────────────────────────
⋮----
export async function saveModel(model: PretrainedModelData): Promise<void>
⋮----
// Technical-only build: localStorage only.
⋮----
export async function loadModel(name: string): Promise<PretrainedModelData | null>
⋮----
export async function deleteModel(name: string): Promise<void>
⋮----
export async function listModels(): Promise<string[]>
⋮----
export async function getModelLocations(): Promise<Record<string,
⋮----
export async function listModelsWithMeta(): Promise<Array<
⋮----
// ── Active model ─────────────────────────────────────────────────
⋮----
export function setActiveModel(name: string): void
⋮----
export function clearActiveModel(): void
⋮----
export function getActiveModelName(): string | null
⋮----
export async function getActiveModel(): Promise<PretrainedModelData | null>
⋮----
// ── JSON Export / Import ─────────────────────────────────────────
⋮----
export async function exportModelToJSON(name: string): Promise<string | null>
⋮----
export async function downloadModel(name: string): Promise<void>
⋮----
export async function importModelFromJSON(jsonString: string): Promise<PretrainedModelData | null>
⋮----
export async function importModelFromFile(file: File): Promise<PretrainedModelData | null>
⋮----
// ── Sector-aware model access (legacy tabular/Q-table JSON) ───────
// Deprecated: 섹터 사전학습은 서버 하이브리드(XGB + PPO zip, /api/predict)로 통합됨.
// UI 인벤토리는 GET /api/train/sector-hybrid-inventory 를 사용한다.
⋮----
export async function loadSectorModel(
  _sectorId: SectorId,
  _marketRegion: MarketRegion = 'us',
): Promise<PretrainedModelData | null>
⋮----
export async function hasSectorModel(_sectorId: SectorId, _marketRegion: MarketRegion = 'us'): Promise<boolean>
⋮----
export async function listSectorModels(): Promise<Array<
⋮----
/**
 * @deprecated 브라우저 섹터 JSON 사전학습은 제거됨. 서버 PPO+XGB 사용.
 */
export async function getModelForTicker(
  _ticker: string,
  _finnhubIndustry?: string,
): Promise<PretrainedModelData | null>
⋮----
export async function deleteSectorModel(sectorId: SectorId, marketRegion: MarketRegion = 'us'): Promise<void>
⋮----
export async function deleteAllSectorModels(): Promise<void>
⋮----
// ── Storage size estimate ────────────────────────────────────────
⋮----
export async function estimateStorageUsage(): Promise<
````

## File: src/core/pretrainPipeline.ts
````typescript
/**
 * Pre-training Pipeline
 *
 * 여러 티커의 히스토리컬 캔들 데이터를 순회하며
 *   1) Q-Learning 에이전트를 학습시키고
 *   2) 시그널 가중치를 최적화하여
 * 하나의 "사전학습 모델"로 통합·저장한다.
 *
 * 두 가지 병합 전략:
 *   - sequential: 동일 에이전트를 티커 A → B → C 순서로 계속 학습 (전이학습 방식)
 *   - weighted_average: 각 티커마다 독립 학습 후 Q-테이블을 방문 횟수 가중 평균으로 병합
 */
⋮----
import type {
  StockCandle,
  PretrainConfig,
  PretrainProgress,
  PretrainedModelData,
  QTableState,
  SignalWeightProfile,
  SectorId,
  SectorPretrainConfig,
  SectorPretrainProgress,
  DynamicPriorityProfile,
  MarketContextInput,
  DynamicPriorityOptimizationReport,
  MarketRegion,
  FactorModelTuning,
  FactorRegimeWeights,
  TechnicalMarketRegime,
  DeepQModelState,
} from '../types';
⋮----
import { fetchYahooCandles } from '../data/yahooFinance';
import {
  QLearningAgent,
  trainOnCandles,
  DEFAULT_SIGNAL_WEIGHTS,
  DEFAULT_CONFIG,
  DEFAULT_DYNAMIC_PRIORITY_PROFILE,
  scoreFeaturesForBacktest,
  extractFeatures,
  calcFactorModelScores,
  DEFAULT_FACTOR_MODEL_TUNING,
  normalizeFactorModelTuning,
  normalizeRegimeWeights,
} from './technicalEngine';
import { trainDeepQOnCandles } from './rl/deepQAgent';
import { saveModel } from './modelStore';
import {
  SECTOR_DEFINITIONS,
  getTrainableSectors,
  sectorModelName,
  findSectorForTicker,
} from './sectorRegistry';
⋮----
// ── Default pre-train config ─────────────────────────────────────
⋮----
// ── Progress helper ──────────────────────────────────────────────
⋮----
function makeProgress(
  partial: Partial<PretrainProgress>,
): PretrainProgress
⋮----
// ── Data fetching with retry ─────────────────────────────────────
⋮----
async function fetchCandlesForTicker(
  ticker: string,
  onProgress: (p: PretrainProgress) => void,
  tickerIndex: number,
  totalTickers: number,
): Promise<StockCandle | null>
⋮----
function trimCandlesForTraining(candles: StockCandle): StockCandle
⋮----
// ── Sequential training strategy ─────────────────────────────────
⋮----
async function trainSequential(
  tickerCandles: Map<string, StockCandle>,
  config: PretrainConfig,
  onProgress: (p: PretrainProgress) => void,
): Promise<
⋮----
// Rate limit between API calls
⋮----
// ── Weighted average training strategy ───────────────────────────
⋮----
async function trainWeightedAverage(
  tickerCandles: Map<string, StockCandle>,
  config: PretrainConfig,
  onProgress: (p: PretrainProgress) => void,
): Promise<
⋮----
// Merge all individual states
⋮----
interface WeightOptimizationResult {
  signalWeights: SignalWeightProfile;
  dynamicPriorityProfile: DynamicPriorityProfile;
  report?: DynamicPriorityOptimizationReport;
}
⋮----
function benchmarkTickerForRegion(region: MarketRegion | undefined): string
⋮----
/** 매크로 스냅샷 없이 벤치마크 종가만으로 레짐 프록시 (학습용) */
function technicalRegimeProxyFromBenchmark(closes: number[], idx: number): TechnicalMarketRegime
⋮----
function clampNum(v: number, lo: number, hi: number): number
⋮----
function quantile(sorted: number[], q: number): number
⋮----
interface WalkForwardSplit {
  trainStart: number;
  trainEnd: number;
  testStart: number;
  testEnd: number;
}
⋮----
interface ObjectiveStats {
  objective: number;
  avg: number;
  sharpe: number;
  mdd: number;
  cvar95: number;
  hitRate: number;
  samples: number;
}
⋮----
function buildWalkForwardSplits(
  n: number,
  startIdx: number,
  minTrain = 180,
  testWindow = 70,
  step = 40,
): WalkForwardSplit[]
⋮----
function objectiveFromPnl(
  rawPnlSeries: number[],
  turnoverSeries: number[],
  marketRetSeries: number[],
): ObjectiveStats
⋮----
const slipFee = turnover * 0.0018; // 왕복 18bps baseline
⋮----
// 기대수익 + 샤프 + 적중률 - MDD - 꼬리위험(CVaR) - 과도한 turnover
⋮----
function evaluateFactorModelCandidate(
  tickerCandles: Map<string, StockCandle>,
  tuning: FactorModelTuning,
  benchmark: StockCandle | null,
): ObjectiveStats
⋮----
function mutateRegimeRow(w: FactorRegimeWeights, temp: number): FactorRegimeWeights
⋮----
const jitter = ()
⋮----
function mutateFactorModelTuning(base: FactorModelTuning, temp: number): FactorModelTuning
⋮----
const jitterTh = (v: number, lo: number, hi: number)
⋮----
const sj = ()
⋮----
async function optimizeFactorModelTuning(
  tickerCandles: Map<string, StockCandle>,
  marketRegion: MarketRegion | undefined,
  onProgress: (p: PretrainProgress) => void,
): Promise<
⋮----
function sectorBenchmarkTicker(sectorId: SectorId | null): string
⋮----
function calcMomentum(closes: number[], idx: number, lookback = 20): number
⋮----
function calcRealizedVol(closes: number[], idx: number, lookback = 20): number
⋮----
function buildMarketContextAt(
  idx: number,
  benchmark: StockCandle | null,
  sectorBench: StockCandle | null,
): MarketContextInput
⋮----
function mutateSignalWeights(base: SignalWeightProfile, scale = 0.2): SignalWeightProfile
⋮----
function mutateDynamicProfile(base: DynamicPriorityProfile, scale = 0.2): DynamicPriorityProfile
⋮----
function evaluateCandidate(
  tickerCandles: Map<string, StockCandle>,
  signalWeights: SignalWeightProfile,
  dynamicPriorityProfile: DynamicPriorityProfile,
  benchmark: StockCandle | null,
  sectorBenchmarkMap: Map<string, StockCandle | null>,
): ObjectiveStats
⋮----
// 섹터 상대모멘텀 보정: 같은 방향이면 강화, 반대면 약화
⋮----
async function optimizeSignalWeights(
  tickerCandles: Map<string, StockCandle>,
  currentWeights: SignalWeightProfile,
  sectorId: SectorId | null,
  marketRegion: MarketRegion | undefined,
  onProgress: (p: PretrainProgress) => void,
): Promise<WeightOptimizationResult>
⋮----
// 거시/섹터 벤치마크 확보 (US: SPY, KR: ^KS11)
⋮----
const temperature = 0.25 - (t / trials) * 0.15; // 점진적 탐색 축소
⋮----
// ── Main pipeline entry point ────────────────────────────────────
⋮----
interface PerTickerStat {
  ticker: string;
  winRate: number;
  sharpe: number;
  maxDrawdown: number;
  avgDrawdown: number;
  calmarRatio: number;
  tradesExecuted: number;
  candleCount: number;
}
⋮----
interface TrainTickerOutput {
  state: QTableState;
  stat: PerTickerStat;
  deepQState?: DeepQModelState;
}
⋮----
interface PretrainRuntimeOptions {
  persistModel?: boolean;
}
⋮----
async function trainSingleTicker(
  ticker: string,
  candles: StockCandle,
  config: PretrainConfig,
  existingState?: QTableState,
): Promise<TrainTickerOutput>
⋮----
export async function runPretraining(
  config: PretrainConfig,
  onProgress: (p: PretrainProgress) => void,
  options?: PretrainRuntimeOptions,
): Promise<PretrainedModelData>
⋮----
// Phase 1: Fetch candle data for all tickers
⋮----
// Rate limit between API calls
⋮----
// Phase 2: Train Q-Learning agent(s)
⋮----
// Phase 3: Optimize signal weights (if requested)
⋮----
// Phase 4: Build and save model
⋮----
// ── Incremental training (기존 모델에 티커 추가) ─────────────────
⋮----
export async function addTickersToModel(
  existingModel: PretrainedModelData,
  newTickers: string[],
  onProgress: (p: PretrainProgress) => void,
): Promise<PretrainedModelData>
⋮----
// Train on new tickers, starting from existing Q-table
⋮----
function config_episodes(model: PretrainedModelData): number
⋮----
function delay(ms: number): Promise<void>
⋮----
// ══════════════════════════════════════════════════════════════════
// ── 섹터별 일괄 사전학습 ─────────────────────────────────────────
// ══════════════════════════════════════════════════════════════════
⋮----
function makeSectorProgress(
  partial: Partial<SectorPretrainProgress>,
): SectorPretrainProgress
⋮----
/**
 * 지정된 섹터들을 순회하며 각 섹터별 독립 모델을 학습·저장한다.
 * 각 섹터의 tickers 배열이 비어있으면 해당 섹터는 건너뛴다.
 *
 * @returns 섹터 ID → 완성된 모델 데이터 맵
 */
export async function runSectorPretraining(
  config: SectorPretrainConfig,
  onProgress: (p: SectorPretrainProgress) => void,
  options?: PretrainRuntimeOptions,
): Promise<Map<SectorId, PretrainedModelData>>
⋮----
// 섹터 간 대기 (API rate limit)
⋮----
/**
 * 단일 섹터만 학습/재학습한다.
 */
export async function runSingleSectorPretraining(
  sectorId: SectorId,
  config: Partial<SectorPretrainConfig>,
  onProgress: (p: SectorPretrainProgress) => void,
): Promise<PretrainedModelData>
````

## File: src/core/regimeEngine.ts
````typescript
/**
 * 매크로 레짐 스위칭 엔진 (Macro Regime Switching)
 *
 * 현재 시장이 4가지 레짐 중 어디에 속하는지 확률적으로 추론한다.
 * 단순화된 규칙 기반 분류기: HMM의 실용적 근사 버전.
 *
 * 레짐 정의:
 *   1. GOLDILOCKS  — VIX 낮음(<18), 금리곡선 정상, SPY 상승 = 이상적 매수 환경
 *   2. INFLATION   — VIX 보통(18~25), 금리 상승 압력, 원자재 강세 = 선별적 매수
 *   3. STAGFLATION — 장단기 금리 역전 + VIX 상승(>20) = 경기 침체 경계, 매도 우위
 *   4. PANIC       — VIX 30 초과 = 모든 자산 동조화, 강제 보수화
 *
 * 데이터 소스: VIX(^VIX), T10Y2Y(FRED), SPY 가격 변화율
 */
⋮----
import type { MacroSnapshot } from '../types';
⋮----
export type MarketRegime = 'goldilocks' | 'inflation' | 'stagflation' | 'panic';
⋮----
export interface RegimeResult {
  regime: MarketRegime;
  /** 레짐 한국어 레이블 */
  label: string;
  /** 신뢰도 (0~1): 경계값에 가까울수록 낮음 */
  confidence: number;
  /** 허용 액션 마스크: 이 레짐에서 RL 에이전트가 취할 수 없는 액션 */
  blockedActions: string[];
  /** 레짐 설명 */
  rationale: string;
  /** VIX 수준 (null = 데이터 없음) */
  vix: number | null;
  /** T10Y-2Y 금리차 (null = 데이터 없음) */
  yieldSpread: number | null;
}
⋮----
/** 레짐 한국어 레이블 */
⋮----
/** 신뢰도 (0~1): 경계값에 가까울수록 낮음 */
⋮----
/** 허용 액션 마스크: 이 레짐에서 RL 에이전트가 취할 수 없는 액션 */
⋮----
/** 레짐 설명 */
⋮----
/** VIX 수준 (null = 데이터 없음) */
⋮----
/** T10Y-2Y 금리차 (null = 데이터 없음) */
⋮----
/**
 * MacroSnapshot에서 VIX와 장단기 금리차를 추출하여 레짐을 분류한다.
 *
 * 규칙 우선순위:
 *   1. VIX_Z(252d) > +2.0 → PANIC (dynamic rule, 다른 조건 무시)
 *   2. (T10Y2Y_Slope60d > 0 AND T10Y2Y_60dAgo < 0) → STAGFLATION risk-off (steepening after inversion)
 *   3. VIX_Z(252d) < -1.0 AND T10Y2Y > 0 → GOLDILOCKS
 *   4. otherwise → INFLATION
 */
export function classifyRegime(snapshot: MacroSnapshot | null | undefined): RegimeResult
⋮----
// ── 레짐 1: PANIC ────────────────────────────────────────────────
// Prefer rolling Z-score if available (baseline shifts across macro regimes).
⋮----
// ── 레짐 2: STAGFLATION ─────────────────────────────────────────
⋮----
// ── 레짐 3: GOLDILOCKS ──────────────────────────────────────────
⋮----
// ── 레짐 4: INFLATION (default) ─────────────────────────────────
⋮----
/**
 * 레짐 버킷 (RL 상태 주입용): 0=골디락스, 1=인플레이션, 2=스태그, 3=패닉
 */
export function regimeToBucket(regime: MarketRegime): 0 | 1 | 2 | 3
⋮----
/**
 * 감마 노출(GEX) 프록시: VIX 기반 딜러 포지션 추정
 *
 * VIX > 25 → 딜러 네거티브 감마 가능성 높음 (vol 증폭 구간)
 *   → 지지/저항선의 신뢰도 하락, 변동성 가중치 확대 필요
 * VIX <= 20 → 딜러 포지티브 감마 (vol 억제 구간)
 *   → 기존 지지/저항선 신뢰도 유지
 */
export function calcGexVolatilityMultiplier(vix: number | null): number
⋮----
if (vix > 35) return 2.0;       // 극도 패닉: 모든 기술적 레벨 무력화
if (vix > 25) return 1.5;       // 네거티브 감마 구간: 변동성 증폭
if (vix > 20) return 1.2;       // 경계 구간
return 1.0;                      // 포지티브 감마: 정상
````

## File: src/core/rl/deepQAgent.ts
````typescript
import type {
  DeepQConfig,
  DeepQModelState,
  FeatureVector,
  QTableState,
  RLAction,
  RLTrainingResult,
  StockCandle,
} from '../../types';
import { ACTIONS, extractFeatures, featuresToState } from '../technicalEngine';
import { buildStateVector, flattenStateVector } from './featureEncoder';
import { ReplayBuffer } from './replayBuffer';
⋮----
interface MatrixPair {
  w1: number[][];
  b1: number[];
  w2: number[][];
  b2: number[];
}
⋮----
interface TrainDeepQInput {
  candles: StockCandle;
  episodes: number;
  exogenous?: {
    sentimentScore?: number;
    macroScore?: number;
    llmConfidence?: number;
  };
  config?: Partial<DeepQConfig>;
}
⋮----
interface TrainDeepQOutput {
  qTable: QTableState;
  trainingResult: RLTrainingResult;
  deepQState: DeepQModelState;
}
⋮----
function clamp(v: number, lo: number, hi: number): number
⋮----
function randW(scale = 0.08): number
⋮----
function initModel(inputSize: number, hiddenSize: number, actionCount: number): MatrixPair
⋮----
function cloneModel(m: MatrixPair): MatrixPair
⋮----
function forward(model: MatrixPair, x: number[]):
⋮----
function argmax(v: number[]): number
⋮----
function positionFromAction(action: RLAction): number
⋮----
function trainStep(
  model: MatrixPair,
  targetModel: MatrixPair,
  batch: Array<{
    state: number[];
    actionIndex: number;
    reward: number;
    nextState: number[];
    done: boolean;
  }>,
  cfg: DeepQConfig,
): void
⋮----
// output layer grads
⋮----
// hidden grads (only selected action path)
⋮----
function buildFlatState(
  feat: FeatureVector,
  prevPos: number,
  cfg: DeepQConfig,
  exo?: TrainDeepQInput['exogenous'],
): number[]
⋮----
export function trainDeepQOnCandles(input: TrainDeepQInput): TrainDeepQOutput
````

## File: src/core/rl/featureEncoder.ts
````typescript
import type { FeatureVector, RLStateVector } from '../../types';
⋮----
export interface ExogenousSignalContext {
  sentimentScore?: number;
  macroScore?: number;
  llmConfidence?: number;
  position?: number;
  marketVolatility?: number;
  transactionCostBps?: number;
}
⋮----
function clamp(v: number, lo: number, hi: number): number
⋮----
export function buildStateVector(
  f: FeatureVector,
  exo?: ExogenousSignalContext,
): RLStateVector
⋮----
export function flattenStateVector(v: RLStateVector): number[]
````

## File: src/core/rl/replayBuffer.ts
````typescript
export interface ReplayTransition {
  state: number[];
  actionIndex: number;
  reward: number;
  nextState: number[];
  done: boolean;
  stateKey: string;
}
⋮----
export class ReplayBuffer {
⋮----
constructor(maxSize: number)
⋮----
push(t: ReplayTransition): void
⋮----
sample(batchSize: number): ReplayTransition[]
⋮----
get size(): number
````

## File: src/core/sectorRegistry.ts
````typescript
/**
 * Sector Registry
 *
 * GICS 기반 11개 섹터 정의 + 티커/산업 → 섹터 자동 매핑.
 * 각 섹터의 `tickers` 배열은 사전학습에 사용할 대표 종목 목록이다.
 * 필요에 따라 추가/제거하면 된다.
 *
 * `finnhubIndustries`는 Finnhub CompanyProfile.finnhubIndustry 값을
 * 섹터에 자동 매핑하기 위한 키워드 목록이다.
 */
⋮----
import type { SectorId, SectorDefinition, MarketRegion } from '../types';
⋮----
// ── 섹터 정의 (tickers는 비워두고 나중에 채울 수 있음) ─────────
⋮----
// ── 전체 섹터 목록 ──────────────────────────────────────────────
⋮----
export function getSectorDefinition(sectorId: SectorId): SectorDefinition
⋮----
export function getAllSectors(): SectorDefinition[]
⋮----
// ── 섹터 티커 관리 ──────────────────────────────────────────────
⋮----
export function setSectorTickers(sectorId: SectorId, tickers: string[]): void
⋮----
export function setSectorTickersKr(sectorId: SectorId, tickers: string[]): void
⋮----
export function addTickerToSector(sectorId: SectorId, ticker: string): void
⋮----
export function addTickerToSectorKr(sectorId: SectorId, ticker: string): void
⋮----
export function overrideTickerSector(ticker: string, sectorId: SectorId): void
⋮----
// ── Finnhub 산업명 → 섹터 자동 매핑 ─────────────────────────────
⋮----
export function detectSectorFromIndustry(finnhubIndustry: string): SectorId | null
⋮----
/** US/KR 티커를 동일 키로 비교 (예: 005930 ≡ 005930.KS ≡ 00005930) */
export function tickerLookupKey(symbol: string): string
⋮----
// ── 티커 → 섹터 탐색 (우선순위: 수동 오버라이드 > 등록된 티커 > Finnhub 산업) ──
⋮----
export function findSectorForTicker(
  ticker: string,
  finnhubIndustry?: string,
): SectorId | null
⋮----
// ── 섹터별 모델 이름 컨벤션 ──────────────────────────────────────
⋮----
export function sectorModelName(sectorId: SectorId, marketRegion: MarketRegion = 'us'): string
⋮----
/** 구버전 저장 키 (국가 접두사 없음) — US 섹터 모델만 해당 */
export function legacyUsSectorModelName(sectorId: SectorId): string
⋮----
export function isSectorModelName(modelName: string): boolean
⋮----
export function sectorIdFromModelName(modelName: string): SectorId | null
⋮----
// ── 학습 대상 섹터 필터 (tickers가 비어있지 않은 섹터만) ─────────
⋮----
export function getTrainableSectors(marketRegion: MarketRegion = 'us'): SectorDefinition[]
⋮----
export function getSectorSummary(): Array<
````

## File: src/core/technicalEngine.ts
````typescript
/**
 * RL-Based Technical Analysis Engine
 * 
 * 강화학습(Q-Learning) + 30+ 특성공학 피처 기반 기술적 분석
 * - 5/20/60/120 이평선 + 이격도
 * - MACD, RSI, 볼린저, 스토캐스틱, ATR, OBV, ADX
 * - 캔들패턴 인식 (해머, 도지, 인걸핑 등)
 * - 다이버전스 감지 (RSI/OBV vs Price)
 * - 지지/저항선 자동 탐지
 * - Q-Learning으로 최적 매매 행동 학습
 */
⋮----
import type {
  StockData, StockCandle, TechnicalSignal,
  FeatureVector, RLAction,
  RLTrainingResult, RLDecision, AdvancedTechnicalResult,
  QTableState, SignalWeightProfile, TechnicalRuleCheck,
  DynamicPriorityProfile, MarketContextInput,
  FactorModelScores, TechnicalMarketRegime,
  FactorModelTuning, FactorRegimeWeights,
  PretrainedModelData,
} from '../types';
⋮----
// ======================== MATH UTILS ========================
⋮----
function sma(data: number[], period: number): (number | null)[]
⋮----
function ema(data: number[], period: number): number[]
⋮----
function stdDev(data: number[]): number
⋮----
/**
 * Parkinson volatility estimator (range-based).
 * Returns sigma of log-returns per period (not annualized).
 * sqrt( 1/(4 ln2) * mean( ln(H/L)^2 ) )
 */
function parkinsonSigma(highs: number[], lows: number[]): number
⋮----
function parkinsonStdInPrice(highs: number[], lows: number[], priceLevel: number): number
⋮----
// Approximate price std from return sigma at current level.
⋮----
function linRegSlope(data: number[]): number
⋮----
function clamp(value: number, min: number, max: number): number
⋮----
function clampSigned(value: number, limit = 100): number
⋮----
/**
 * 완만한 포화(smooth saturation)로 [-100,100]에 매핑.
 * 하드 클램프보다 극단값(±100) 도달이 훨씬 어려워져 점수 분해능이 유지된다.
 *
 * y = 100 * x / (|x| + k)
 * - k가 클수록 포화가 느림 (x=k → y=50)
 */
function squashSigned(x: number, k: number): number
⋮----
function signedToPercent(value: number): number
⋮----
function mean(values: number[]): number
⋮----
function percentileRank(values: number[], current: number): number
⋮----
// ======================== FEATURE EXTRACTION ========================
⋮----
function calcRSISeries(closes: number[], period = 14): number[]
⋮----
function calcMACD(closes: number[]):
⋮----
function calcATR(highs: number[], lows: number[], closes: number[], period = 14): number[]
⋮----
function calcOBV(closes: number[], volumes: number[]): number[]
⋮----
function calcCMF(highs: number[], lows: number[], closes: number[], volumes: number[], period = 20): number[]
⋮----
function calcStochastic(highs: number[], lows: number[], closes: number[], period = 14):
⋮----
function calcADX(highs: number[], lows: number[], closes: number[], period = 14): number[]
⋮----
function calcPriceStructureScore(opens: number[], highs: number[], lows: number[], closes: number[]): number
⋮----
const closeLocation = (closes[i] - lows[i]) / range; // 0=저가 부근, 1=고가 부근
⋮----
function findSupportResistance(closes: number[], highs: number[], lows: number[]):
⋮----
// Cluster nearby pivots
⋮----
const threshold = currentPrice * 0.02; // 2% tolerance
⋮----
const clusterPivots = (pts: number[]): number[] =>
⋮----
.filter(c => c.length >= 2) // At least 2 touches
⋮----
function detectDivergence(prices: number[], indicator: number[], lookback = 20): number
⋮----
// Bullish divergence: price falling, indicator rising
⋮----
// Bearish divergence: price rising, indicator falling
⋮----
export function extractFeatures(candles: StockCandle, index: number): FeatureVector | null
⋮----
// 최소 20일 데이터면 부분 피처 추출 가능 (120→20으로 완화)
⋮----
const slice = (arr: number[], len: number)
⋮----
// SMA 이격도
const calcDisp = (period: number) =>
⋮----
// SMA 값들
⋮----
// SMA 크로스
⋮----
// 이평선 배열
⋮----
// MACD
⋮----
// RSI
⋮----
// 볼린저 밴드
⋮----
// Replace close-only stddev with range-based Parkinson estimator (captures intraday amplitude).
⋮----
// 스토캐스틱
⋮----
// ATR
⋮----
// OBV
⋮----
// 거래량
⋮----
// EMA 기반 추세 측정
⋮----
// 모멘텀
⋮----
// 연속형 가격 구조 점수
⋮----
// 52주 위치
⋮----
// ADX
⋮----
// 지지/저항 근접도
⋮----
// ======================== STATE DISCRETIZATION ========================
⋮----
/**
 * Directive 1: Path-Dependent State — unrealized PnL bin
 *   0 = Deep Loss  (< -4%)
 *   1 = Slight Loss (-4% ~ -0.5%)
 *   2 = Flat/Neutral (-0.5% ~ +2%)  ← default when no position
 *   3 = Profit (> +2%)
 */
export function calcUnrealizedPnLBin(currentPrice: number, entryPrice: number, hasPosition: boolean): number
⋮----
if (!hasPosition || entryPrice <= 0) return 2; // neutral
⋮----
if (pnlPct < -0.04) return 0;  // Deep Loss
if (pnlPct < -0.005) return 1; // Slight Loss
if (pnlPct < 0.02) return 2;   // Flat/Neutral
return 3;                       // Profit
⋮----
function featuresToState(f: FeatureVector, unrealizedPnLBin: number = 2): string
⋮----
// ── 상태 공간 설계: 3*3*3*3*3*3*4 = 2,916 states ────────────────
// Directive 4: 7차원으로 확장 (729 → 2,916)
//
// 차원 1 — 추세 (Trend): 이평선 배열
//   0=역배열(하락), 1=혼합(중립), 2=정배열(상승)
⋮----
// 차원 2 — 모멘텀 (Momentum): RSI
//   0=과매도(<35), 1=중립(35~65), 2=과매수(>65)
⋮----
// 차원 3 — 변동성 (Volatility): ATR
//   0=저변동성(<1.5%), 1=보통(1.5~3.5%), 2=고변동성(>3.5%)
⋮----
// 차원 4 — 평균회귀 신호 (Mean Reversion): MACD + 볼린저
//   0=강한 하방, 1=중립, 2=강한 상방
⋮----
// 차원 5 — 구조 압력 (Structure): priceStructure
⋮----
// 차원 6 — 유동성/수급 (Flow): CMF + 거래량
⋮----
// 차원 7 — 미실현 손익 (Unrealized PnL): Disposition Effect 방지
//   0=Deep Loss(<-4%), 1=SlightLoss(-4%~-0.5%), 2=Flat(-0.5%~+2%), 3=Profit(>+2%)
⋮----
// ======================== Q-LEARNING ENGINE ========================
⋮----
interface QLearningConfig {
  learningRate: number;
  discountFactor: number;
  epsilon: number;       // exploration rate
  epsilonDecay: number;
  minEpsilon: number;
  episodes: number;
}
⋮----
epsilon: number;       // exploration rate
⋮----
learningRate: 0.10,       // Q값 진동 억제, 안정적 수렴
discountFactor: 0.90,     // 불확실한 먼 미래 수익 의존도 ↓
epsilon: 0.85,            // Directive 4: 확장된 상태 공간(~2,916) 탐색 강화
epsilonDecay: 0.9992,     // Directive 4: 충분한 탐색 후 점진적 exploit 수렴
minEpsilon: 0.03,         // 최종 정책에서 충분히 exploit
episodes: 500,            // Directive 4: 확장된 Q-Table 수렴을 위해 증가
⋮----
export class QLearningAgent
⋮----
/** 브라우저 메모리 보호를 위한 최대 State 수 (LRU 기준으로 퇴거) */
⋮----
constructor(config: QLearningConfig = DEFAULT_CONFIG)
⋮----
static fromState(state: QTableState, config: QLearningConfig = DEFAULT_CONFIG): QLearningAgent
⋮----
exportState(): QTableState
⋮----
mergeFrom(otherState: QTableState, weight = 1): void
⋮----
getStateCount(): number
⋮----
private getQValues(state: string): Record<RLAction, number>
⋮----
// 용량 초과 시 가장 오래전에 접근된 State(Map 삽입 순서상 첫 번째)를 퇴거
⋮----
// 기존 항목을 Map 끝으로 이동시켜 "최근 접근" 순서를 유지 (LRU 갱신)
⋮----
// 조회 전용: 학습되지 않은 상태는 생성하지 않음 (0-row 오염 방지)
private peekQValues(state: string): Record<RLAction, number> | undefined
⋮----
private featureBasis(f: FeatureVector): number[]
⋮----
private approxQFromFeatures(f: FeatureVector): Record<RLAction, number>
⋮----
private updateApproxWeights(action: RLAction, tdError: number, features: FeatureVector): void
⋮----
private estimateQValuesForUnseenState(stateKey: string, features?: FeatureVector): Record<RLAction, number>
⋮----
// 근접 상태가 거의 없으면 전체 prior(가중 평균) 사용
⋮----
private getHeuristicAction(features: FeatureVector): RLAction
⋮----
private selectAction(state: string, epsilon: number): RLAction
⋮----
private calcReward(
    action: RLAction,
    priceChange: number,
    futureReturn5d: number,
    futureReturn20d: number,
    atrRatio: number,
    adx: number,
    priceStructure: number,
    supportProximity: number,
    resistanceProximity: number,
    currentDrawdown: number,
    momentum20Pct: number,
    maAlignment: number,
    prevPosition: number = 0,
    // ── Systemic Risk Parameters ──────────────────────────────────
    marketCorrelation: number = 0,
    marketVolatility: number = 0.015,
    covariance: number = 0,
    downsideCorrelation: number = 0,
    lowerTailDependence: number = 0,
    marketStressScore: number = 0.5,
    // ── Directive 1: Path-Dependent PnL Bin ───────────────────────
    unrealizedPnLBin: number = 2,  // 0=DeepLoss, 1=SlightLoss, 2=Flat, 3=Profit
): number
⋮----
// ── Systemic Risk Parameters ──────────────────────────────────
⋮----
// ── Directive 1: Path-Dependent PnL Bin ───────────────────────
unrealizedPnLBin: number = 2,  // 0=DeepLoss, 1=SlightLoss, 2=Flat, 3=Profit
⋮----
const applyAsymmetry = (ret: number, pos: number) =>
⋮----
// ── Directive 2: Grinold's Fundamental Law — Swing Horizon Reward Weights ──
// 기존: immediate(100) + 5d(85) + 20d(22) → 노이즈 지배
// 수정: immediate(5%) + 5d(15%) + 20d(80%) → 스윙 드리프트 지배
// 수익 가중치는 grossPnl 합산 시 비율로 조절
const immediateReturn  = applyAsymmetry(priceChange,      position) * 5;   // 5%
const shortTermReturn  = applyAsymmetry(futureReturn5d,   position) * 15;  // 15%
const mediumTermReturn = applyAsymmetry(futureReturn20d,  position) * 80;  // 80% — swing horizon
⋮----
// ── 추세 역행 리스크 (기존 로직 유지) ────────────────────────
⋮----
// ── 시스템 리스크 페널티 ──────────────────────────────────────
⋮----
// ── 추세 정합 보너스 (기존 유지) ─────────────────────────────
⋮----
// ── Directive 3: Almgren-Chriss 2.5x Turnover Suppression ────
// 스윙 에지를 보존하기 위해 거래 마찰을 2.5배 증폭.
// 에이전트는 20일 기대 수익이 마찰을 압도적으로 초과할 때만 진입해야 함.
⋮----
// ── Directive 2: 비대칭 Hold 보너스/페널티 (Disposition Effect 수정) ──
// 손실 중 hold → 스탑로스 강제 학습: 에이전트가 손실을 끊지 않으면 강한 페널티
// 수익 중 hold → 이익 지속 장려: 수익 실현을 너무 급하게 하지 않도록 보너스
⋮----
// Profit 구간: hold하며 수익 유지 → 양의 스칼라 보너스
⋮----
// Deep Loss 구간: hold하며 손실 방치 → 강한 스탑로스 페널티
⋮----
train(
    candles: StockCandle,
    systemicCtx?: import('../types').SystemicContext,
): RLTrainingResult
⋮----
// 시스템 리스크 컨텍스트 (없으면 중립값 사용)
⋮----
// 사전 계산: 매 스텝마다 재계산 방지
⋮----
// 최종 정책 성과 (마지막 EVAL_WINDOW 에피소드만 집계)
⋮----
// Directive 1: entryPrice tracking for path-dependent state
⋮----
// Directive 1: compute unrealized PnL bin from tracked entryPrice
⋮----
// 현재 에피소드 드로다운 계산 (보상 함수에 전달)
⋮----
// ── 드로다운 서킷브레이커: DD 15% 초과 시 강제 hold ──
// ── 레짐 기반 액션 차단: 패닉/스태그 레짐에서 매수 차단 ──
⋮----
// ── Look-Ahead Bias 완전 제거 ────────────────────────────
// 기존: closes[i]를 보고 closes[i]에 진입 → 종가 체결 타임머신 매매
// 수정: closes[i]를 보고 opens[i+1]에 진입 → 다음 날 시가 현실 체결
//
// 진입: opens[i+1] + 슬리피지 + 수수료 (방향별 불리한 방향 적용)
// 청산: closes[i+k] - 슬리피지 - 수수료 (방향별 불리한 방향 적용)
⋮----
if (nextOpen <= 0) continue; // 유효하지 않은 시가 스킵
⋮----
// 매수: 더 비싸게 사고(1+S), 더 싸게 판다(1-S)
⋮----
// 매도/공매도: 더 싸게 팔고(1-S), 더 비싸게 환매한다(1+S)
⋮----
priceChange    = (entry - exit1d)  / entry; // 숏: 진입가 > 청산가면 이익
⋮----
// Hold: 거래 없음, 슬리피지 없음 (시가→종가 시장 수익률만 참고)
⋮----
pnlBin,  // Directive 1: path-dependent PnL bin
⋮----
// Directive 1: compute next-step pnlBin for bootstrapped Q-value
⋮----
// Directive 1: update entryPrice on position changes
⋮----
// flat hold: no open position
⋮----
// 최종 정책 평가 구간 (마지막 EVAL_WINDOW 에피소드)
⋮----
// ── 최종 정책 성과 지표 (마지막 EVAL_WINDOW 에피소드 평균) ──
⋮----
// 에피소드별 MDD 중 최종 정책 구간의 중간값 → 안정적 MDD 지표
⋮----
// 평균 드로다운: 전 구간 평균 (리스크 전반 지표)
⋮----
// 샤프 비율: 최종 정책 구간 수렴 히스토리 기반
⋮----
// 칼마 비율 (Calmar Ratio): 연환산수익 / MDD — 리스크 대비 수익 효율
⋮----
decide(
    features: FeatureVector,
    systemicCtx?: import('../types').SystemicContext,
    unrealizedPnLBin: number = 2,  // Directive 1: caller provides current PnL bin (default=Flat)
): RLDecision
⋮----
unrealizedPnLBin: number = 2,  // Directive 1: caller provides current PnL bin (default=Flat)
⋮----
// 추정치가 비어 있거나 거의 평평하면 휴리스틱으로 미세 편향 부여
⋮----
// ── 횡보 레짐 보수화: ADX<20이면 hold에 Q-boost, 방향성 액션 감쇠 ──
⋮----
// ── 고변동성 레짐: ATR비율 3%+ 시 극단 포지션 억제 ──
⋮----
// ── 레짐 기반 액션 하드 차단 (패닉 레짐: 매수 불가) ──────────
// 시장이 패닉 상태일 때 Q-Table이 차트가 예쁘다고 strong_buy를 제안해도
// 상위 레짐 제약이 이를 강제로 hold로 바꾼다.
⋮----
// GEX 프록시 기반 극단 포지션 추가 억제 (음의 감마 구간)
⋮----
// Best action
⋮----
// Confidence: 방문수 + Q-spread + 학습상태 + 레짐 안정성
⋮----
// 횡보장이면 hold 판단 신뢰도 약간 상향, 방향성 판단은 하향
⋮----
function calcFeatureImportance(f: FeatureVector):
⋮----
const add = (name: string, val: number, goodRange: [number, number]) =>
⋮----
function inferTechnicalRegime(systemicCtx?: import('../types').SystemicContext): TechnicalMarketRegime
⋮----
export function normalizeRegimeWeights(w: FactorRegimeWeights): FactorRegimeWeights
⋮----
function pickRegimeBlend(tuning: FactorModelTuning, regime: TechnicalMarketRegime): FactorRegimeWeights
⋮----
export function normalizeFactorModelTuning(partial?: FactorModelTuning | null): FactorModelTuning
⋮----
export function calcFactorModelScores(
  features: FeatureVector,
  candles: StockCandle,
  index: number,
  regime: TechnicalMarketRegime,
  tuningOrPartial?: FactorModelTuning | null,
): FactorModelScores
⋮----
// Use Parkinson width proxy rather than close-only stddev.
⋮----
// keep as raw; will be squashed later
⋮----
// Soft saturation to avoid easy ±100 hits
⋮----
function calcRuleBasedChecklist(
  features: FeatureVector,
  factors: FactorModelScores,
  rlDecision: RLDecision,
  priceBasis: 'adjusted' | 'unadjusted',
  regime: TechnicalMarketRegime,
  dynamicProfile?: DynamicPriorityProfile,
  factorMasterThresholds?: { buy: number; sell: number },
):
⋮----
function inferMarketContextFromFeatures(features: FeatureVector): MarketContextInput
⋮----
function blendDynamicProfile(
  features: FeatureVector,
  marketContext: MarketContextInput,
  baseProfile?: DynamicPriorityProfile,
): DynamicPriorityProfile
⋮----
// 추세장: 추세/모멘텀 계열 강화
⋮----
// 횡보장: 평균회귀 계열 강화
⋮----
// 고변동성 / 리스크오프: 리스크 관리 규칙 강화
⋮----
// 섹터 상대강도 양호 시 추세 추종 강화
⋮----
// buildPseudoCandles was permanently removed.
// API 장애 또는 데이터 부족 시 난수 기반 가짜 캔들을 생성하는 것은
// 폭락장에서 허위 매수 신호를 유발할 수 있어 실전 운용에 치명적이다.
// 데이터가 없으면 반드시 hold(현금 보유) 상태로 유지해야 한다.
⋮----
// ======================== PRE-TRAINING API ========================
⋮----
export function trainOnCandles(
  candles: StockCandle,
  config?: Partial<QLearningConfig>,
  existingState?: QTableState,
):
⋮----
function mapSignalNameToWeightKey(name: string): keyof SignalWeightProfile | null
⋮----
function applyWeightProfile(signals: TechnicalSignal[], profile: SignalWeightProfile): void
⋮----
function applyDynamicSignalProfile(signals: TechnicalSignal[], profile: DynamicPriorityProfile): void
⋮----
export function scoreFeaturesForBacktest(
  features: FeatureVector,
  signalWeights: SignalWeightProfile,
  dynamicProfile?: DynamicPriorityProfile,
  marketContext?: MarketContextInput,
): number
⋮----
// Avoid double-counting highly correlated indicators by selecting one representative per group.
⋮----
const normalized = weighted / weightSum; // roughly [-1,1]
⋮----
// ======================== MAIN ANALYSIS ========================
⋮----
export interface PretrainedModelOption {
  qTable?: QTableState;
  signalWeights?: SignalWeightProfile;
  dynamicPriorityProfile?: DynamicPriorityProfile;
  marketContext?: MarketContextInput;
  systemicContext?: import('../types').SystemicContext;
  factorModelTuning?: FactorModelTuning;
  /** Legacy saved model / 수동 import 시에만 존재 */
  trainingStats?: PretrainedModelData['trainingStats'];
}
⋮----
/** Legacy saved model / 수동 import 시에만 존재 */
⋮----
export interface TechnicalAnalysisRuntimeOptions {
  // UI 조회 경로에서는 RL 재학습을 끄고(기본),
  // 사전학습된 qTable 기반 추론만 수행해 프리즈를 피한다.
  retrainOnLoad?: boolean;
}
⋮----
// UI 조회 경로에서는 RL 재학습을 끄고(기본),
// 사전학습된 qTable 기반 추론만 수행해 프리즈를 피한다.
⋮----
export function runAdvancedTechnicalAnalysis(
  data: StockData,
  pretrainedModel?: PretrainedModelOption,
  runtimeOptions?: TechnicalAnalysisRuntimeOptions,
): AdvancedTechnicalResult
⋮----
// 실제 캔들 데이터만 허용 — 데이터 부족 시 안전하게 defaultResult 반환
// (hold 포지션 유지). 난수 기반 pseudo-candle은 폭락장에서 허위 신호를
// 생성하므로 완전히 제거되었다.
⋮----
// 최소 데이터 30일이면 부분 분석 가능
⋮----
// ---- 1. Train Q-Learning Agent (사전학습 모델 활용 가능) ----
⋮----
// ---- 2. Extract current features ----
⋮----
// ---- 3. Generate chart data ----
⋮----
// Feature history (last 30 days) — 연속형 가격 구조·지지저항 포함
⋮----
supportProximity: feat.supportProximity,  // 추가: 지지선 거리
resistanceProximity: feat.resistanceProximity, // 추가: 저항선 거리
⋮----
// Support/Resistance
⋮----
// ---- 4. Generate traditional signals with RL-enhanced scoring ----
⋮----
// SMA signals
⋮----
// 이평선 배열
⋮----
// RSI
⋮----
// MACD
⋮----
// 볼린저
⋮----
// 스토캐스틱
⋮----
// ATR / 변동성
⋮----
// OBV
⋮----
// 거래량
⋮----
// ADX
⋮----
// RL 종합 판단
⋮----
// ---- RL + 특성공학 통합 시너지 신호 ----
// 두 분석 모듈이 같은 방향을 가리킬 때 신뢰도를 높이고,
// 반대 방향일 때 경고를 통해 리스크 관리를 돕는 통합 신호
⋮----
// 다이버전스 동의 여부
⋮----
// ---- 5. Apply weight profile & calculate composite score ----
````

## File: src/data/api.ts
````typescript
import type {
  BasicFinancials,
  CompanyProfile,
  DRLPredictionV2,
  KR300Prediction,
  US300Prediction,
  HybridSectorInventory,
  KronosPrediction,
  SearchItem,
  StockData,
  StockQuote,
} from '../types';
import { fetchYahooCandles } from './yahooFinance';
import { isKoreanSearchQuery, isKoreanTicker, normalizeKrSymbol } from '../core/krMarket';
⋮----
// ✅ API Key 하드코딩
⋮----
async function f<T>(endpoint: string, params: Record<string, string>): Promise<T>
⋮----
async function withTimeout<T>(promise: Promise<T>, timeoutMs: number, fallback: T): Promise<T>
⋮----
// ── 기본 API 함수들 ──────────────────────────────────────────────
⋮----
export async function searchSymbol(q: string, _token?: string): Promise<
⋮----
export const getQuote = (symbol: string)
⋮----
export const getProfile = (symbol: string)
⋮----
export const getFinancials = (symbol: string)
⋮----
export async function getUS300Prediction(symbol: string, signal?: AbortSignal): Promise<US300Prediction>
⋮----
/** 한국 고정 유니버스 전용 학습 산물 (`data/markets/kr`, 매크로 `macro_daily_kr.csv`). */
export async function getKR300Prediction(symbol: string, signal?: AbortSignal): Promise<KR300Prediction>
⋮----
export async function getDRLPredictionV2(symbol: string, signal?: AbortSignal): Promise<DRLPredictionV2>
⋮----
export async function getKronosPrediction(symbol: string, signal?: AbortSignal): Promise<KronosPrediction>
⋮----
export async function getKronosPrediction5m1d(symbol: string, signal?: AbortSignal): Promise<KronosPrediction>
⋮----
export async function getKronosPrediction2h10d(symbol: string, signal?: AbortSignal): Promise<KronosPrediction>
⋮----
// ── 전체 데이터 수집 ──────────────────────────────────────────
⋮----
export async function getAllStockData(symbol: string, _token?: string): Promise<StockData>
⋮----
// 기술 분석 전용: 시세/프로필/재무/캔들만 로드
⋮----
// 캔들 결과 최종 로깅
⋮----
export async function fetchSectorHybridInventory(profile: string = 'markets'): Promise<HybridSectorInventory | null>
````

## File: src/data/yahooFinance.ts
````typescript
/**
 * Yahoo Finance Chart API 서비스
 * yfinance가 내부적으로 사용하는 query1.finance.yahoo.com/v8/finance/chart/ 엔드포인트를
 * CORS 프록시를 통해 브라우저에서 직접 호출합니다.
 *
 * 반환 형식: StockCandle (Finnhub과 동일한 인터페이스) → 기존 코드 호환성 100%
 */
⋮----
import type { StockCandle } from '../types';
⋮----
// ── CORS 프록시 목록 (순서대로 시도) ─────────────────────────────
⋮----
function resolveBackendBaseUrl(): string | null
⋮----
// Node/CLI 실행에서는 vite dev proxy가 없으므로 로컬 백엔드를 직접 시도
⋮----
// ── Yahoo Finance Chart URL 빌더 ────────────────────────────────
⋮----
function buildYahooChartUrl(
  symbol: string,
  interval: string = '1d',
  range?: string,
  period1?: number,
  period2?: number,
): string
⋮----
// ── Yahoo 응답 파싱 ─────────────────────────────────────────────
⋮----
interface YahooChartResponse {
  chart: {
    result: Array<{
      meta: {
        currency: string;
        symbol: string;
        exchangeTimezoneName: string;
        regularMarketPrice: number;
        previousClose: number;
        chartPreviousClose: number;
      };
      timestamp: number[];
      indicators: {
        quote: Array<{
          open: (number | null)[];
          high: (number | null)[];
          low: (number | null)[];
          close: (number | null)[];
          volume: (number | null)[];
        }>;
        adjclose?: Array<{
          adjclose: (number | null)[];
        }>;
      };
    }>;
    error: null | { code: string; description: string };
  };
}
⋮----
/**
 * Yahoo Finance 응답 파싱 + 수정주가(Adjusted Price) 역산(Back-adjustment)
 *
 * 핵심 원칙: 수정주가를 쓰지 않은 백테스트는 금융공학에서 사기(Fraud)다.
 *
 * 엔비디아 10:1 액면분할 예시:
 *   - 명목 종가: $1,200 → $120 (-90% 폭락처럼 보임)
 *   - adjclose 역산 후: 과거 $1,200이 이미 $120으로 조정됨 → 연속성 유지
 *
 * 역산 공식:
 *   ratio = adjclose[i] / rawClose[i]
 *   adjOpen  = rawOpen  × ratio
 *   adjHigh  = rawHigh  × ratio
 *   adjLow   = rawLow   × ratio
 *   adjClose = adjclose[i]          ← Yahoo가 직접 제공
 *   adjVol   = rawVol   / ratio     ← 거래대금(Price × Volume) 보존
 */
function parseYahooResponse(raw: YahooChartResponse): StockCandle | null
⋮----
// adjclose 가용 여부 확인
⋮----
// 유효 인덱스 필터링 — adjclose도 있어야 완전한 역산 가능
⋮----
// ── 수정주가 역산 ──────────────────────────────────────────
// ratio: 1보다 작으면 분할/배당락이 발생했음을 의미
⋮----
// 거래대금(Price × Volume)이 보존되도록 거래량을 역방향으로 스케일
⋮----
// adjclose 없으면 명목가 그대로 (fallback)
⋮----
// ── 메인 fetch 함수 (프록시 자동 전환) ─────────────────────────
⋮----
async function fetchWithProxy(yahooUrl: string, symbol: string): Promise<YahooChartResponse | null>
⋮----
// cors.sh는 API key 불필요 (무료)
⋮----
// 가끔 프록시가 HTML을 반환하는 경우 체크
⋮----
async function fetchFromBackendProxy(
  symbol: string,
  interval: '1d' | '1wk' | '1mo',
  rangeParam: '1y' | '2y' | '5y' | '10y' | 'max',
): Promise<StockCandle | null>
⋮----
// ── 공개 API ────────────────────────────────────────────────────
⋮----
/**
 * Yahoo Finance에서 주가 히스토리 데이터를 가져옵니다.
 * 장기 학습을 위해 최대한 긴 일봉 시계열을 우선 확보한다.
 * 시도 순서: 10년 일봉 → 5년 일봉 → 2년 일봉 → 5년 주봉 → range='max' 월봉
 * 반환: StockCandle (Finnhub 호환)
 */
export async function fetchYahooCandles(symbol: string): Promise<StockCandle | null>
⋮----
// 로컬 백엔드가 켜져 있으면 먼저 사용해 프록시 지연을 회피한다.
⋮----
// CLI/Node 환경에서는 CORS 프록시가 거의 의미 없으므로 불필요 지연을 피한다.
⋮----
// 시도 1: 10년치 일봉
⋮----
// 시도 2: range='5y' 일봉
⋮----
// 시도 3: 2년치 일봉 (fallback)
⋮----
// 시도 4: range='5y' 주봉
⋮----
// 시도 5: range='max' 월봉 (최후 수단)
⋮----
function logCandleResult(symbol: string, candle: StockCandle, desc: string): void
⋮----
/**
 * Yahoo Finance에서 종목 기본 정보(meta)도 함께 가져옵니다.
 */
export async function fetchYahooQuoteAndCandles(symbol: string): Promise<
⋮----
/** 스냅샷용: 가벼운 range로 현재가·전일종가만 조회 */
export async function fetchYahooMetaQuick(symbol: string): Promise<
⋮----
/** 일간 종가 시계열 (상관·커플링 계산용) */
export async function fetchYahooDailyCloses(
  symbol: string,
  range: '3mo' | '6mo' | '1y' = '3mo',
): Promise<number[] | null>
````

## File: src/index.css
````css
@layer base {
⋮----
* {
*::-webkit-scrollbar { width: 6px; height: 6px; }
*::-webkit-scrollbar-track { background: transparent; }
*::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }
*::-webkit-scrollbar-thumb:hover { background: #475569; }
⋮----
body {
⋮----
h1, h2, h3, .font-display {
⋮----
.line-clamp-2 {
⋮----
.line-clamp-1 {
⋮----
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-track { background: rgba(30, 41, 59, 0.5); border-radius: 2px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: #475569; border-radius: 2px; }
.custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #64748b; }
⋮----
@layer components {
⋮----
.grain-overlay {
⋮----
.grain-overlay::before {
⋮----
.app-panel {
⋮----
.chip {
⋮----
.recharts-tooltip-wrapper {
.recharts-default-tooltip {
.recharts-tooltip-label {
.recharts-tooltip-item {
````

## File: src/main.tsx
````typescript
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
⋮----
import App from "./App";
import ErrorBoundary from "./components/ErrorBoundary";
````

## File: src/scripts/quickBacktest.ts
````typescript
import { runPretraining, DEFAULT_PRETRAIN_CONFIG } from '../services/pretrainPipeline';
⋮----
type KV = Record<string, string>;
⋮----
function installLocalStorageShim(): void
⋮----
async function main(): Promise<void>
````

## File: src/services/api.ts
````typescript

````

## File: src/services/krMarket.ts
````typescript

````

## File: src/services/pretrainPipeline.ts
````typescript

````

## File: src/services/technicalEngine.ts
````typescript

````

## File: src/services/yahooFinance.ts
````typescript

````

## File: src/types.ts
````typescript
export interface StockQuote {
  c: number;  // current
  d: number;  // change
  dp: number; // percent change
  h: number;  // high
  l: number;  // low
  o: number;  // open
  pc: number; // previous close
  t: number;  // timestamp
}
⋮----
c: number;  // current
d: number;  // change
dp: number; // percent change
h: number;  // high
l: number;  // low
o: number;  // open
pc: number; // previous close
t: number;  // timestamp
⋮----
export interface CompanyProfile {
  country: string;
  currency: string;
  exchange: string;
  finnhubIndustry: string;
  ipo: string;
  logo: string;
  marketCapitalization: number;
  name: string;
  phone: string;
  shareOutstanding: number;
  ticker: string;
  weburl: string;
  /** KR: 네이버 증권 등에서 보강한 기업개요 */
  description?: string;
  /** KR: 네이버 업종코드 기반 거친 섹터(거시 뉴스 감성 가중) */
  krSector?: string;
  /** KR: 네이버 모바일 integration industryCode */
  krIndustryCode?: number;
}
⋮----
/** KR: 네이버 증권 등에서 보강한 기업개요 */
⋮----
/** KR: 네이버 업종코드 기반 거친 섹터(거시 뉴스 감성 가중) */
⋮----
/** KR: 네이버 모바일 integration industryCode */
⋮----
export interface CompanyNews {
  category: string;
  datetime: number;
  headline: string;
  id: number;
  image: string;
  related: string;
  source: string;
  summary: string;
  url: string;
}
⋮----
export interface BasicFinancials {
  metric: Record<string, number | string | null | undefined>;
  metricType: string;
  series: Record<string, any>;
  symbol: string;
}
⋮----
export interface Recommendation {
  buy: number;
  hold: number;
  period: string;
  sell: number;
  strongBuy: number;
  strongSell: number;
  symbol: string;
}
⋮----
export interface StockCandle {
  c: number[];
  h: number[];
  l: number[];
  o: number[];
  s: string;
  t: number[];
  v: number[];
  adjusted?: boolean;
  adjustmentBasis?: 'adjclose' | 'raw_close';
}
⋮----
export interface SearchItem {
  description: string;
  displaySymbol: string;
  symbol: string;
  type: string;
}
⋮----
export interface TechnicalSignal {
  name: string;
  type: 'bullish' | 'bearish' | 'neutral';
  description: string;
  value: string;
  weight: number;
}
⋮----
export interface AnalysisResult {
  technicalScore: number;
  fundamentalScore: number;
  sentimentScore: number;
  overallScore: number;
  signals: TechnicalSignal[];
  recommendation: string;
  riskLevel: string;
  archetype?: StockArchetypeResult;
}
⋮----
export interface ProcessedNews extends CompanyNews {
  relevanceScore: number;
  sentiment: 'positive' | 'negative' | 'neutral';
  sentimentScore: number;
  categories: string[];
}
⋮----
/** 휴리스틱 기업 유형 — 지표 가중치·Gemini 프롬프트 분기에 사용 */
export type StockArchetypeId =
  | 'earnings_quality'
  | 'growth_expectation'
  | 'cyclical'
  | 'asset_value'
  | 'speculative_small'
  | 'balanced';
⋮----
export interface StockArchetypeResult {
  id: StockArchetypeId;
  labelKo: string;
  /** 0~1, 낮을수록 균형 가중과 혼합 */
  confidence: number;
  rationale: string;
  weights: { tech: number; fund: number; sentiment: number; analyst: number };
  blendNote: string;
}
⋮----
/** 0~1, 낮을수록 균형 가중과 혼합 */
⋮----
export interface LLMPrediction {
  summary: string;
  priceTarget: { low: number; mid: number; high: number; timeframe: string };
  riskFactors: string[];
  catalysts: string[];
  recommendation: string;
  confidence: number;
  detailedAnalysis: string;
  tradingStrategy: string;
  keyMetrics: { label: string; value: string; assessment: string }[];
  componentScores?: {
    technical: number;
    fundamental: number;
    news: number;
    analyst: number;
    macro: number;
    overall: number;
  };
  factorAttribution?: {
    driver: string;
    score: number;
    contribution: number;
    rationale: string;
  }[];
  /** 규칙 기반 추정, 틀릴 수 있음 */
  archetype?: StockArchetypeResult;
}
⋮----
/** 규칙 기반 추정, 틀릴 수 있음 */
⋮----
export interface DRLActionProbabilities {
  sell?: number;
  hold?: number;
  buy?: number;
  [key: string]: number | undefined;
}
⋮----
export interface DRLPredictionV2 {
  ticker: string;
  /** Discrete PPO action index (0=sell, 1=hold, 2=buy) */
  action_index: number;
  action: string;
  action_probabilities: DRLActionProbabilities;
  /** Chosen action probability (0.0 ~ 1.0). */
  confidence: number;
  /** XGBoost: P(target >= threshold) (0.0 ~ 1.0). target/threshold의 의미는 메타 필드로 확인 */
  xgb_probability?: number;
  /**
   * 백엔드: 확률 해석 방식. 예) `Pr(y=1)_binary_5d`(이진), `p(target>=threshold)`(회귀+N(μ,σ)).
   * 이진일 때 `xgb_return_10d`는 호환용으로 확률과 동일할 수 있어 표시에 사용하지 않는다.
   */
  xgb_probability_target_kind?: string;
  /** XGBoost: 확률 임계값(회귀: R 기준, 이진 라벨: 누적수익률 허들 등 메타와 함께 해석) */
  xgb_probability_threshold?: number;
  /** XGBoost: 모델 학습/예측 horizon(거래일) */
  xgb_horizon_days?: number | null;
  /** XGBoost: target 의미(예: beta_adjusted_excess_return_5d) */
  xgb_target_kind?: string | null;
  /** XGBoost: 벤치마크 심볼(예: SPY, ^KS11) */
  xgb_benchmark_symbol?: string | null;
  /**
   * XGBoost 회귀: 모델 horizon 후 기대값 μ.
   * - 기존(레거시): 절대 수익률(예: 0.04 = +4%)
   * - 신규(vol-adj): ATR 정규화 타겟의 기대값(예: +1.50 = +1.5×ATR)
   */
  xgb_return_10d?: number;
  /** XGBoost calibration: OOF residual 표준편차 */
  xgb_sigma?: number | null;
  /** XGBoost calibration: OOF residual 분산 */
  xgb_variance?: number | null;
  /** XGBoost 회귀: 모델 horizon 후 하위 10% (옵션) */
  xgb_return_p10?: number | null;
  /** XGBoost 회귀: 모델 horizon 후 하위 25% (옵션) */
  xgb_return_p25?: number | null;
  /** XGBoost 회귀: 모델 horizon 후 상위 75% (옵션) */
  xgb_return_p75?: number | null;
  /** XGBoost 회귀: 모델 horizon 후 상위 90% (옵션) */
  xgb_return_p90?: number | null;
  /** XGBoost 설명(간단): top features by gain (가중치는 상위3 합=1로 정규화) */
  xgb_feature_importance?: Array<{ feature_name: string; weight: number }>;
  state_vector: number[];
  asof_date: string;
  /** shift(1) anti-lookahead 기준으로 실제 예측 피처가 참조하는 마지막 날짜 */
  feature_cutoff_date?: string;
  /** 백엔드: 섹터 유니버스 기준 US55 vs KR55 PPO */
  ppo_market?: 'us' | 'kr' | '';
  ppo_model_filename?: string;
  /** Flattened PPO observation length (N×K or legacy K). */
  ppo_observation_dim?: number | null;
  /** Per-frame STATE_COLUMNS length K. */
  ppo_state_feature_dim?: number | null;
  /** Frame stack depth N (1 = legacy). */
  ppo_stack_depth?: number | null;
}
⋮----
/** Discrete PPO action index (0=sell, 1=hold, 2=buy) */
⋮----
/** Chosen action probability (0.0 ~ 1.0). */
⋮----
/** XGBoost: P(target >= threshold) (0.0 ~ 1.0). target/threshold의 의미는 메타 필드로 확인 */
⋮----
/**
   * 백엔드: 확률 해석 방식. 예) `Pr(y=1)_binary_5d`(이진), `p(target>=threshold)`(회귀+N(μ,σ)).
   * 이진일 때 `xgb_return_10d`는 호환용으로 확률과 동일할 수 있어 표시에 사용하지 않는다.
   */
⋮----
/** XGBoost: 확률 임계값(회귀: R 기준, 이진 라벨: 누적수익률 허들 등 메타와 함께 해석) */
⋮----
/** XGBoost: 모델 학습/예측 horizon(거래일) */
⋮----
/** XGBoost: target 의미(예: beta_adjusted_excess_return_5d) */
⋮----
/** XGBoost: 벤치마크 심볼(예: SPY, ^KS11) */
⋮----
/**
   * XGBoost 회귀: 모델 horizon 후 기대값 μ.
   * - 기존(레거시): 절대 수익률(예: 0.04 = +4%)
   * - 신규(vol-adj): ATR 정규화 타겟의 기대값(예: +1.50 = +1.5×ATR)
   */
⋮----
/** XGBoost calibration: OOF residual 표준편차 */
⋮----
/** XGBoost calibration: OOF residual 분산 */
⋮----
/** XGBoost 회귀: 모델 horizon 후 하위 10% (옵션) */
⋮----
/** XGBoost 회귀: 모델 horizon 후 하위 25% (옵션) */
⋮----
/** XGBoost 회귀: 모델 horizon 후 상위 75% (옵션) */
⋮----
/** XGBoost 회귀: 모델 horizon 후 상위 90% (옵션) */
⋮----
/** XGBoost 설명(간단): top features by gain (가중치는 상위3 합=1로 정규화) */
⋮----
/** shift(1) anti-lookahead 기준으로 실제 예측 피처가 참조하는 마지막 날짜 */
⋮----
/** 백엔드: 섹터 유니버스 기준 US55 vs KR55 PPO */
⋮----
/** Flattened PPO observation length (N×K or legacy K). */
⋮----
/** Per-frame STATE_COLUMNS length K. */
⋮----
/** Frame stack depth N (1 = legacy). */
⋮----
/** US300 LightGBM + regime + CQR (`GET /api/predict/us300`) */
export interface US300Prediction {
  ticker: string;
  as_of_date: string;
  horizon_days: number;
  /** 5d cumulative log-return (label scale y) */
  pred_return_5d: number;
  pred_interval_80: { lower: number; upper: number };
  p_up: number;
  confidence: number;
  diagnostics: {
    ood_score: number;
    used_cs_stats_date?: string | null;
    missing_data_warning?: string | null;
    macro_regime: {
      vix_high: boolean;
      dxy_strong: boolean;
      curve_inverted: boolean;
      extreme_fear: boolean;
      extreme_greed: boolean;
    };
  };
}
⋮----
/** 5d cumulative log-return (label scale y) */
⋮----
/** KR300 — 응답 스키마 동일, 한국 전용 매크로·아티팩트 (`GET /api/predict/kr300`) */
export type KR300Prediction = US300Prediction;
⋮----
/** 종목 1회 로드 시 Gemini 에이전트 파이프라인(최대 5회 호출) 결과 */
export type GeminiAgentId = 'news' | 'data' | 'open' | 'synthesis' | 'report';
⋮----
/** Gemini 1-call JSON: 기사별 이 종목에 대한 영향 추정 */
export interface GeminiNewsImpactArticleRow {
  idx: number;
  headlineTilt: 'positive' | 'negative' | 'neutral';
  stockImpact: 'positive' | 'negative' | 'neutral';
  relevance: 'high' | 'medium' | 'low';
  magnitude: number;
  rationale: string;
}
⋮----
export interface GeminiNewsStockImpactResult {
  model: string;
  overallStockNewsTone: 'positive' | 'negative' | 'neutral';
  overallConfidence: number;
  summaryForStock: string;
  articles: GeminiNewsImpactArticleRow[];
}
⋮----
export interface GeminiStockInsight {
  model: string;
  callsUsed: number;
  startedAt: number;
  completedAt: number;
  /** 종합·리포트 프롬프트에 반영된 아키타입 */
  archetype?: StockArchetypeResult;
  /** 뉴스 헤드라인·요약·시장뉴스 통합 분석 */
  newsIntegrated: string;
  /** 시세·재무 지표·애널리스트 컨센서스 요약 */
  dataAndAnalystSummary: string;
  /** 반례·가정 검증·시나리오 등 열린 사고 */
  openThinking: string;
  /** 인풋 + 앞선 에이전트 산출 기반 종합 판단 */
  synthesis: string;
  /** 최종 마크다운 리포트 */
  finalReport: string;
}
⋮----
/** 종합·리포트 프롬프트에 반영된 아키타입 */
⋮----
/** 뉴스 헤드라인·요약·시장뉴스 통합 분석 */
⋮----
/** 시세·재무 지표·애널리스트 컨센서스 요약 */
⋮----
/** 반례·가정 검증·시나리오 등 열린 사고 */
⋮----
/** 인풋 + 앞선 에이전트 산출 기반 종합 판단 */
⋮----
/** 최종 마크다운 리포트 */
⋮----
// ============== 다계층 뉴스 인텔리전스 ==============
⋮----
export type NewsLayer =
  | 'company'       // 해당 회사 직접 이슈
  | 'industry'      // 해당 업계 이슈
  | 'adjacent'      // 관련 업계 이슈
  | 'national'      // 국가 이슈 (정책, 규제, 경제)
  | 'international'; // 국제 이슈 (글로벌 경제, 지정학)
⋮----
| 'company'       // 해당 회사 직접 이슈
| 'industry'      // 해당 업계 이슈
| 'adjacent'      // 관련 업계 이슈
| 'national'      // 국가 이슈 (정책, 규제, 경제)
| 'international'; // 국제 이슈 (글로벌 경제, 지정학)
⋮----
export interface DeepNewsArticle extends ProcessedNews {
  layer: NewsLayer;
  layerLabel: string;
  impactScore: number;       // 주가 영향도 0-100
  sectorProximityScore: number; // 섹터 근접도 0-100
  sensitivityScore: number; // 민감도(가격 반응 가능성) 0-100
  freshnessScore: number; // 최신성 0-100
  qualityScore: number; // 종합 정보 품질 0-100
  deepContent: string | null; // Jina Reader로 파싱된 마크다운 본문
  deepContentLoading: boolean;
  deepContentError: string | null;
  keyInsights: string[];      // 핵심 인사이트 추출
  relatedTickers: string[];   // 관련 종목
  urgency: 'breaking' | 'high' | 'medium' | 'low';
}
⋮----
impactScore: number;       // 주가 영향도 0-100
sectorProximityScore: number; // 섹터 근접도 0-100
sensitivityScore: number; // 민감도(가격 반응 가능성) 0-100
freshnessScore: number; // 최신성 0-100
qualityScore: number; // 종합 정보 품질 0-100
deepContent: string | null; // Jina Reader로 파싱된 마크다운 본문
⋮----
keyInsights: string[];      // 핵심 인사이트 추출
relatedTickers: string[];   // 관련 종목
⋮----
export interface NewsIntelligence {
  layers: Record<NewsLayer, DeepNewsArticle[]>;
  totalArticles: number;
  overallSentiment: number; // -1 to 1
  layerSummaries: Record<NewsLayer, string>;
  impactAssessment: string;
  qualityContext: {
    sectorTheme: string;
    stockTraits: string[];
    qualityWeighting: { proximity: number; sensitivity: number; freshness: number };
  };
  loading: boolean;
}
⋮----
overallSentiment: number; // -1 to 1
⋮----
export interface NewsBacktestBucket {
  label: string;
  minQuality: number;
  maxQuality: number;
  sampleSize: number;
  avgReturn1d: number;
  avgReturn3d: number;
  avgReturn5d: number;
  directionalHitRate: number; // sentiment direction hit rate
}
⋮----
directionalHitRate: number; // sentiment direction hit rate
⋮----
export interface NewsBacktestReport {
  evaluatedArticles: number;
  skippedArticles: number;
  overall: {
    avgReturn1d: number;
    avgReturn3d: number;
    avgReturn5d: number;
    directionalHitRate: number;
  };
  buckets: NewsBacktestBucket[];
}
⋮----
// ============== 강화학습 기술적 분석 ==============
⋮----
export interface FeatureVector {
  // 이평선 이격도
  disparity5: number;
  disparity20: number;
  disparity60: number;
  disparity120: number;
  // 이평선 크로스
  sma5_20_cross: number;   // 1=골든, -1=데드, 0=중립
  sma20_60_cross: number;
  sma60_120_cross: number;
  // 이평선 배열
  maAlignment: number;     // 정배열(1), 역배열(-1), 혼합(0)
  // MACD
  macdHistogram: number;
  macdSlope: number;       // 히스토그램 기울기
  macdCross: number;       // 1=골든, -1=데드
  // RSI
  rsi: number;
  rsiSlope: number;
  rsiDivergence: number;   // 1=상승 다이버전스, -1=하락 다이버전스
  // 볼린저
  bollingerPctB: number;
  bollingerWidth: number;
  // 스토캐스틱
  stochK: number;
  stochD: number;
  stochCross: number;
  // ATR / 변동성
  atr: number;
  atrRatio: number;        // ATR / 현재가
  // OBV
  obvSlope: number;
  obvDivergence: number;
  // 거래량
  volumeRatio: number;     // 최근5일 / 20일 평균
  volumeSpike: number;     // 급증 여부
  // 가격 모멘텀
  momentum5: number;
  momentum20: number;
  momentum60: number;
  // 가격 구조
  priceStructure: number;  // 양수=반등 압력, 음수=분배/상단 압력
  // 52주 위치
  yearPosition: number;
  // 추세 강도
  adx: number;
  // 지지/저항 근접도
  supportProximity: number;
  resistanceProximity: number;
  // 팩터 모델 입력
  emaSpread20_60: number;  // (EMA20-EMA60)/price * 100
  emaSlope120: number;     // 최근 20일 EMA120 기울기(%/day)
  roc20: number;           // 20일 Rate of Change (%)
  cmf20: number;           // Chaikin Money Flow
  logVolumeRatio: number;  // ln(최근5일/20일 평균 거래량)
}
⋮----
// 이평선 이격도
⋮----
// 이평선 크로스
sma5_20_cross: number;   // 1=골든, -1=데드, 0=중립
⋮----
// 이평선 배열
maAlignment: number;     // 정배열(1), 역배열(-1), 혼합(0)
// MACD
⋮----
macdSlope: number;       // 히스토그램 기울기
macdCross: number;       // 1=골든, -1=데드
// RSI
⋮----
rsiDivergence: number;   // 1=상승 다이버전스, -1=하락 다이버전스
// 볼린저
⋮----
// 스토캐스틱
⋮----
// ATR / 변동성
⋮----
atrRatio: number;        // ATR / 현재가
// OBV
⋮----
// 거래량
volumeRatio: number;     // 최근5일 / 20일 평균
volumeSpike: number;     // 급증 여부
// 가격 모멘텀
⋮----
// 가격 구조
priceStructure: number;  // 양수=반등 압력, 음수=분배/상단 압력
// 52주 위치
⋮----
// 추세 강도
⋮----
// 지지/저항 근접도
⋮----
// 팩터 모델 입력
emaSpread20_60: number;  // (EMA20-EMA60)/price * 100
emaSlope120: number;     // 최근 20일 EMA120 기울기(%/day)
roc20: number;           // 20일 Rate of Change (%)
cmf20: number;           // Chaikin Money Flow
logVolumeRatio: number;  // ln(최근5일/20일 평균 거래량)
⋮----
export type RLAction = 'strong_buy' | 'buy' | 'hold' | 'sell' | 'strong_sell';
⋮----
export interface RLState {
  features: FeatureVector;
  discreteState: string;  // 이산화된 상태 키
}
⋮----
discreteState: string;  // 이산화된 상태 키
⋮----
export interface QTableEntry {
  state: string;
  actions: Record<RLAction, number>;  // Q-values
  visitCount: number;
}
⋮----
actions: Record<RLAction, number>;  // Q-values
⋮----
export interface RLTrainingResult {
  totalEpisodes: number;
  totalReward: number;
  avgReward: number;
  winRate: number;
  sharpeRatio: number;
  maxDrawdown: number;
  avgDrawdown: number;       // 전 에피소드 평균 MDD (리스크 전반 지표)
  calmarRatio: number;       // 수익/MDD (리스크 대비 수익 효율)
  tradesExecuted: number;
  convergenceHistory: number[];
}
⋮----
avgDrawdown: number;       // 전 에피소드 평균 MDD (리스크 전반 지표)
calmarRatio: number;       // 수익/MDD (리스크 대비 수익 효율)
⋮----
export interface RLDecision {
  action: RLAction;
  confidence: number;
  qValues: Record<RLAction, number>;
  stateKey: string;
  featureImportance: { feature: string; value: number; impact: string }[];
}
⋮----
export type RulePriority = 'high' | 'medium' | 'low';
⋮----
export interface TechnicalRuleCheck {
  id: string;
  category: 'trend' | 'momentum' | 'volume' | 'structure' | 'risk' | 'volatility';
  title: string;
  description: string;
  priority: RulePriority;
  weight: number;           // base weight
  effectiveWeight?: number; // 동적 우선도 적용 후 weight
  satisfied: boolean;
}
⋮----
weight: number;           // base weight
effectiveWeight?: number; // 동적 우선도 적용 후 weight
⋮----
export type TechnicalMarketRegime = 'goldilocks' | 'inflation' | 'stagflation' | 'panic' | 'unknown';
⋮----
export interface FactorModelScores {
  trend: number;          // -100 ~ +100
  momentum: number;      // -100 ~ +100
  volatility: number;    // 0 ~ 100
  volume: number;        // -100 ~ +100
  meanReversion: number; // -100 ~ +100
  master: number;        // 0 ~ 100
}
⋮----
trend: number;          // -100 ~ +100
momentum: number;      // -100 ~ +100
volatility: number;    // 0 ~ 100
volume: number;        // -100 ~ +100
meanReversion: number; // -100 ~ +100
master: number;        // 0 ~ 100
⋮----
/** 레짐별 마스터 스코어 가중치 (합 ≈ 1, volatility 항은 0~100 스케일 그대로 가중) */
export interface FactorRegimeWeights {
  trend: number;
  momentum: number;
  volatility: number;
  volume: number;
  meanReversion: number;
}
⋮----
/**
 * 섹터 사전학습에서 최적화하는 5팩터 블렌딩·임계값.
 * - goldilocks / inflation / unknown: 매크로 레짐 매핑과 동일 이름
 * - riskOff: stagflation + panic 을 학습 시 하나의 행으로 묶어 탐색 (런타임은 여전히 분리 레짐)
 */
export interface FactorModelTuning {
  goldilocks: FactorRegimeWeights;
  riskOff: FactorRegimeWeights;
  inflation: FactorRegimeWeights;
  unknown: FactorRegimeWeights;
  masterBuyThreshold: number;
  masterSellThreshold: number;
  /** raw 팩터 스케일 (1 = 엔진 기본) — 과최적화 방지를 위해 학습에서 약하게만 변형 */
  scales?: Partial<FactorRegimeWeights>;
}
⋮----
/** raw 팩터 스케일 (1 = 엔진 기본) — 과최적화 방지를 위해 학습에서 약하게만 변형 */
⋮----
export type MarketTrend = 'bullish' | 'neutral' | 'bearish';
export type MarketVolatilityRegime = 'low' | 'normal' | 'high';
export type RiskSentiment = 'risk_on' | 'neutral' | 'risk_off';
⋮----
export interface MarketContextInput {
  marketTrend: MarketTrend;
  marketVolatility: MarketVolatilityRegime;
  riskSentiment: RiskSentiment;
  benchmarkMomentum20: number;
  sectorMomentum20: number;
  sectorRelativeStrength: number; // sector - benchmark momentum
}
⋮----
sectorRelativeStrength: number; // sector - benchmark momentum
⋮----
export interface DynamicPriorityProfile {
  // 우선도 계수
  priorityMultiplier: {
    high: number;
    medium: number;
    low: number;
  };
  // 시그널 가중치 계수 (name->weight key에 곱해짐)
  signalKeyMultiplier: Partial<Record<keyof SignalWeightProfile, number>>;
}
⋮----
// 우선도 계수
⋮----
// 시그널 가중치 계수 (name->weight key에 곱해짐)
⋮----
export interface DynamicPriorityOptimizationReport {
  trials: number;
  bestScore: number;
  avgScore: number;
  bestProfileSummary: string;
}
⋮----
export interface AdvancedTechnicalResult {
  // 기존 호환
  signals: TechnicalSignal[];
  score: number;
  // 강화학습 결과
  rlDecision: RLDecision;
  rlTraining: RLTrainingResult;
  isPretrained?: boolean;
  // 상세 피처
  features: FeatureVector;
  factorScores: FactorModelScores;
  featureHistory: { date: string; features: Partial<FeatureVector>; price: number }[];
  // 차트 데이터
  smaData: { date: string; price: number; sma5: number | null; sma20: number | null; sma60: number | null; sma120: number | null }[];
  macdData: { date: string; macd: number; signal: number; histogram: number }[];
  rsiData: { date: string; rsi: number }[];
  bollingerData: { date: string; upper: number; middle: number; lower: number; price: number }[];
  volumeProfile: { date: string; volume: number; avgVolume: number; ratio: number }[];
  // 지지/저항
  supportLevels: number[];
  resistanceLevels: number[];
  // 규칙 기반 체크리스트
  ruleChecklist: TechnicalRuleCheck[];
  ruleScore: number; // 가중치 기반 규칙 충족 점수(0~100)
  marketContext?: MarketContextInput;
  marketRegime?: TechnicalMarketRegime;
  priceBasis?: 'adjusted' | 'unadjusted';
  /** 런타임에 실제 적용된 팩터 튜닝(저장 모델 병합 + 정규화) */
  factorTuning?: FactorModelTuning;
}
⋮----
// 기존 호환
⋮----
// 강화학습 결과
⋮----
// 상세 피처
⋮----
// 차트 데이터
⋮----
// 지지/저항
⋮----
// 규칙 기반 체크리스트
⋮----
ruleScore: number; // 가중치 기반 규칙 충족 점수(0~100)
⋮----
/** 런타임에 실제 적용된 팩터 튜닝(저장 모델 병합 + 정규화) */
⋮----
export interface StockData {
  quote: StockQuote | null;
  profile: CompanyProfile | null;
  financials: BasicFinancials | null;
  news: CompanyNews[];
  marketNews: CompanyNews[];  // 마켓 전체 뉴스
  recommendations: Recommendation[];
  candles: StockCandle | null;
  peers: string[];
  loading: boolean;
  error: string | null;
}
⋮----
marketNews: CompanyNews[];  // 마켓 전체 뉴스
⋮----
// ============== 거시경제(매크로) 스냅샷 ==============
⋮----
export interface MacroQuoteRow {
  id: string;
  label: string;
  /** Yahoo Finance 심볼 (표시용) */
  yahooSymbol: string;
  price: number;
  changePct: number | null;
  currency?: string;
}
⋮----
/** Yahoo Finance 심볼 (표시용) */
⋮----
export interface MacroFredRow {
  seriesId: string;
  label: string;
  value: number | null;
  date: string | null;
  unit?: string;
}
⋮----
/** 한국은행 ECOS (백엔드 프록시) */
export interface MacroEcosRow {
  statCode: string;
  label: string;
  value: number | null;
  /** ECOS 월별: YYYYMM */
  time: string | null;
  unit?: string;
}
⋮----
/** ECOS 월별: YYYYMM */
⋮----
/** 앱이 수집한 거시 지표(실시간 위젯 + 선택적 FRED·ECOS) */
export interface MacroSnapshot {
  fetchedAt: number;
  quotes: MacroQuoteRow[];
  fred: MacroFredRow[];
  fredError: string | null;
  ecos: MacroEcosRow[];
  ecosError: string | null;
  /** Derived macro features computed client-side for regime logic (optional). */
  derived?: {
    vixZ252?: number | null;
    vixMean252?: number | null;
    vixStd252?: number | null;
    t10y2y60dAgo?: number | null;
    t10y2ySlope60d?: number | null;
  };
  /** 비트코인 vs 나스닥 일간 수익률 피어슨 상관 (최근 공통 구간) */
  btcNasdaqCorrelation: number | null;
  btcNasdaqSampleSize: number | null;
  /** 한 줄 해석 (밸류에이션 분모·달러·원자재 맥락) */
  headline: string;
}
⋮----
/** Derived macro features computed client-side for regime logic (optional). */
⋮----
/** 비트코인 vs 나스닥 일간 수익률 피어슨 상관 (최근 공통 구간) */
⋮----
/** 한 줄 해석 (밸류에이션 분모·달러·원자재 맥락) */
⋮----
// ============== 시스템 리스크 컨텍스트 (Systemic Risk Context) ==============
⋮----
/**
 * RL 에이전트와 펀더멘털 분석에 주입되는 시장 리스크 맥락.
 * - correlationBucket: 0=탈동조, 1=중립, 2=강동조 (SPY 60일 롤링 상관)
 * - regimeBucket: 0=골디락스, 1=인플레이션, 2=스태그, 3=패닉
 * - marketVolatility: 벤치마크 일간 수익률 표준편차 (공분산 페널티용)
 * - covariance: Cov(R_stock, R_market) (λ·Cov 보상 삭감용)
 * - altmanZ: 파산 예측 지수 (null = 데이터 부족)
 * - vix: 공포지수 실수값 (null = 데이터 없음)
 * - gexMultiplier: 감마 노출 프록시 배율 (1.0 ~ 2.0)
 * - blockedActions: 패닉/스태그 레짐에서 RL이 취할 수 없는 액션
 */
export interface SystemicContext {
  correlationBucket: 0 | 1 | 2;
  regimeBucket: 0 | 1 | 2 | 3;
  marketVolatility: number;
  covariance: number;
  correlation60d?: number;
  correlation120d?: number;
  downsideCorrelation?: number;
  lowerTailDependence?: number;
  marketStressScore?: number;
  sectorRelativeStrength?: number;
  /** (현재 P/E / 섹터 장기중앙 P/E) - 1, 예: +0.2 = 20% 고평가 프록시 */
  sectorValuationGap?: number;
  /** 왕복 거래비용 (bps), ex: 35 => 0.35% */
  roundTripCostBps?: number;
  altmanZ: number | null;
  vix: number | null;
  gexMultiplier: number;
  blockedActions: string[];
  regimeLabel: string;
}
⋮----
/** (현재 P/E / 섹터 장기중앙 P/E) - 1, 예: +0.2 = 20% 고평가 프록시 */
⋮----
/** 왕복 거래비용 (bps), ex: 35 => 0.35% */
⋮----
// ============== 사전학습 (Pre-training) ==============
⋮----
export interface QTableState {
  entries: Array<{
    state: string;
    qValues: Record<RLAction, number>;
    visitCount: number;
  }>;
}
⋮----
export interface RLStateVector {
  technical: number[];
  sentiment: number[];
  macro: number[];
  position: number[];
  cost: number[];
}
⋮----
export interface DeepQConfig {
  hiddenSize: number;
  batchSize: number;
  replaySize: number;
  warmupSteps: number;
  gamma: number;
  learningRate: number;
  targetUpdateInterval: number;
  epsilonStart: number;
  epsilonEnd: number;
  epsilonDecay: number;
  transactionCostBps: number;
}
⋮----
export interface DeepQModelState {
  inputSize: number;
  hiddenSize: number;
  actionCount: number;
  w1: number[][];
  b1: number[];
  w2: number[][];
  b2: number[];
  featureSpec: string[];
}
⋮----
export interface SignalWeightProfile {
  sma_5_20: number;
  sma_20_60: number;
  sma_60_120: number;
  maAlignment: number;
  rsi: number;
  macd: number;
  bollinger: number;
  stochastic: number;
  atr: number;
  obv: number;
  volume: number;
  adx: number;
  momentum5: number;
  momentum20: number;
  candlePattern: number; // legacy bucket, now used for price-structure signals
  rlDecision: number;
  rlSynergy: number;
}
⋮----
candlePattern: number; // legacy bucket, now used for price-structure signals
⋮----
export interface PretrainedModelData {
  version: string;
  createdAt: string;
  updatedAt: string;
  modelName: string;
  sectorId: SectorId | null;
  marketRegion: MarketRegion;
  tickers: string[];
  trainingStats: {
    totalEpisodes: number;
    totalTickers: number;
    avgWinRate: number;
    avgSharpe: number;
    avgMaxDrawdown: number;
    avgAvgDrawdown: number;
    avgCalmarRatio: number;
    avgTradesExecuted: number;
    perTickerStats: Array<{
      ticker: string;
      winRate: number;
      sharpe: number;
      maxDrawdown: number;
      avgDrawdown: number;
      calmarRatio: number;
      tradesExecuted: number;
      candleCount: number;
    }>;
  };
  qTable: QTableState;
  signalWeights: SignalWeightProfile;
  dynamicPriorityProfile?: DynamicPriorityProfile;
  optimizationReport?: DynamicPriorityOptimizationReport;
  /** 5팩터 레짐 가중·마스터 임계값 (섹터 학습 시 최적화) */
  factorModelTuning?: FactorModelTuning;
  factorOptimizationReport?: DynamicPriorityOptimizationReport;
  rlConfig: {
    learningRate: number;
    discountFactor: number;
    epsilon: number;
    epsilonDecay: number;
    minEpsilon: number;
    episodes: number;
  };
  mergeStrategy: 'sequential' | 'weighted_average';
  engine?: 'tabular' | 'deep_q';
  deepQState?: DeepQModelState;
}
⋮----
/** 5팩터 레짐 가중·마스터 임계값 (섹터 학습 시 최적화) */
⋮----
export interface PretrainProgress {
  phase: 'idle' | 'fetching' | 'training' | 'merging' | 'optimizing' | 'saving' | 'complete' | 'error';
  currentTicker: string;
  tickerIndex: number;
  totalTickers: number;
  tickerProgress: number;
  overallProgress: number;
  message: string;
  error?: string;
}
⋮----
export interface PretrainConfig {
  tickers: string[];
  episodes: number;
  learningRate: number;
  discountFactor: number;
  epsilon: number;
  epsilonDecay: number;
  minEpsilon: number;
  mergeStrategy: 'sequential' | 'weighted_average';
  optimizeWeights: boolean;
  modelName: string;
  sectorId?: SectorId;
  marketRegion?: MarketRegion;
  engine?: 'tabular' | 'deep_q';
  deepQConfig?: Partial<DeepQConfig>;
  exogenousByTicker?: Record<string, {
    sentimentScore?: number;
    macroScore?: number;
    llmConfidence?: number;
  }>;
  allowLlmDuringTraining?: boolean;
}
⋮----
// ============== 섹터 관리 (Sector Management) ==============
⋮----
export type MarketRegion = 'us' | 'kr';
⋮----
export type SectorId =
  | 'technology'
  | 'healthcare'
  | 'financials'
  | 'consumer_discretionary'
  | 'consumer_staples'
  | 'energy'
  | 'industrials'
  | 'materials'
  | 'real_estate'
  | 'communication'
  | 'utilities';
⋮----
export interface SectorDefinition {
  id: SectorId;
  name: string;
  nameKo: string;
  color: string;
  description: string;
  tickers: string[];      // US 기본 티커
  tickersKr: string[];    // KR 티커
  finnhubIndustries: string[];
}
⋮----
tickers: string[];      // US 기본 티커
tickersKr: string[];    // KR 티커
⋮----
/** GET /api/train/sector-hybrid-inventory — XGB per representative; unified PPO (sector110) when present */
export interface HybridLegStatus {
  ticker: string;
  ppo: boolean;
  xgb: boolean;
}
⋮----
export interface HybridSectorInventoryRow {
  sector_id: string;
  us: HybridLegStatus;
  kr: HybridLegStatus;
}
⋮----
export interface HybridSectorInventory {
  profile: string;
  artifact_dir: string;
  us55_ppo_present: boolean;
  kr55_ppo_present: boolean;
  us55_ppo_filename: string;
  kr55_ppo_filename: string;
  us55_xgb_present?: boolean;
  kr55_xgb_present?: boolean;
  us55_xgb_filename?: string;
  kr55_xgb_filename?: string;
  sectors: HybridSectorInventoryRow[];
}
⋮----
export interface SectorPretrainConfig {
  sectors: SectorId[];
  marketRegion: MarketRegion;
  episodes: number;
  learningRate: number;
  discountFactor: number;
  epsilon: number;
  epsilonDecay: number;
  minEpsilon: number;
  mergeStrategy: 'sequential' | 'weighted_average';
  optimizeWeights: boolean;
  engine?: 'tabular' | 'deep_q';
  deepQConfig?: Partial<DeepQConfig>;
  allowLlmDuringTraining?: boolean;
}
⋮----
export interface SectorPretrainProgress extends PretrainProgress {
  currentSector: string;
  sectorIndex: number;
  totalSectors: number;
}
⋮----
// ============== 애널리스트 리포트 분석 (Analyst Report Intelligence) ==============
⋮----
export interface AnalystRecord {
  id: string;
  name: string;
  firm: string;
  /** 최근 리포트 발행일 */
  lastReportDate: string;
  /** 현재 투자의견 */
  rating: 'Strong Buy' | 'Buy' | 'Hold' | 'Sell' | 'Strong Sell';
  /** 이전 투자의견 (변곡점 감지용) */
  previousRating: 'Strong Buy' | 'Buy' | 'Hold' | 'Sell' | 'Strong Sell' | null;
  /** 목표가 */
  targetPrice: number;
  /** 이전 목표가 */
  previousTargetPrice: number | null;
  /** 목표가 변경일 */
  targetRevisionDate: string | null;
}
⋮----
/** 최근 리포트 발행일 */
⋮----
/** 현재 투자의견 */
⋮----
/** 이전 투자의견 (변곡점 감지용) */
⋮----
/** 목표가 */
⋮----
/** 이전 목표가 */
⋮----
/** 목표가 변경일 */
⋮----
export interface AnalystScorecard {
  analystId: string;
  name: string;
  firm: string;
  /** 목표가 ±10% 이내 진입 비율 */
  hitRate: number;
  /** 컨센서스 대비 초과 수익률 */
  returnOverConsensus: number;
  /** 뒷북 성향 (일수, 양수=후행) */
  priceLagDays: number;
  /** 총 리포트 수 */
  totalReports: number;
  /** 최근 12M 적중 수 */
  recentHits: number;
  /** 종합 신뢰도 0~100 */
  credibilityScore: number;
}
⋮----
/** 목표가 ±10% 이내 진입 비율 */
⋮----
/** 컨센서스 대비 초과 수익률 */
⋮----
/** 뒷북 성향 (일수, 양수=후행) */
⋮----
/** 총 리포트 수 */
⋮----
/** 최근 12M 적중 수 */
⋮----
/** 종합 신뢰도 0~100 */
⋮----
export interface ConsensusVariancePoint {
  analystId: string;
  name: string;
  firm: string;
  targetPrice: number;
  /** σ 단위 괴리 */
  sigmaDeviation: number;
  /** 독창성 점수 (|σ| 기반) */
  outlierScore: number;
  /** 정보 가치 등급 */
  informationValue: 'low' | 'medium' | 'high' | 'contrarian';
}
⋮----
/** σ 단위 괴리 */
⋮----
/** 독창성 점수 (|σ| 기반) */
⋮----
/** 정보 가치 등급 */
⋮----
export interface RatingPivot {
  analystId: string;
  name: string;
  firm: string;
  fromRating: string;
  toRating: string;
  date: string;
  /** 상향/하향 */
  direction: 'upgrade' | 'downgrade';
  /** 최근 3개월 이내 여부 */
  isRecent: boolean;
}
⋮----
/** 상향/하향 */
⋮----
/** 최근 3개월 이내 여부 */
⋮----
export type NLPSentimentTier = 'caution' | 'neutral' | 'conviction';
⋮----
export interface NLPKeywordHit {
  keyword: string;
  tier: NLPSentimentTier;
  weight: number;
  interpretation: string;
}
⋮----
export interface NLPLexiconEntry {
  domain: 'analyst' | 'news';
  language: 'ko' | 'en';
  category: 'positive' | 'negative';
  phrase: string;
  weight: number;
  notes?: string;
}
⋮----
export interface NLPReportSentiment {
  analystId: string;
  name: string;
  firm: string;
  /** 표면 의견 */
  surfaceRating: string;
  /** NLP 추론 의견 */
  inferredSentiment: NLPSentimentTier;
  /** 표면 vs 추론 불일치 여부 */
  isMismatch: boolean;
  /** 감지된 키워드 */
  keywordsDetected: NLPKeywordHit[];
  /** 텍스트 감성 점수 -1 ~ +1 */
  sentimentScore: number;
}
⋮----
/** 표면 의견 */
⋮----
/** NLP 추론 의견 */
⋮----
/** 표면 vs 추론 불일치 여부 */
⋮----
/** 감지된 키워드 */
⋮----
/** 텍스트 감성 점수 -1 ~ +1 */
⋮----
export interface HaircutResult {
  currentPrice: number;
  rawTargetPrice: number;
  /** 해당 섹터/애널리스트 낙관 편향 계수 K */
  biasCoefficient: number;
  /** 보정된 목표가 */
  adjustedTarget: number;
  /** 보정된 기대수익률 */
  adjustedUpside: number;
  /** 원래 제시된 기대수익률 */
  rawUpside: number;
}
⋮----
/** 해당 섹터/애널리스트 낙관 편향 계수 K */
⋮----
/** 보정된 목표가 */
⋮----
/** 보정된 기대수익률 */
⋮----
/** 원래 제시된 기대수익률 */
⋮----
export interface ReportSimilarityCheck {
  analystId: string;
  name: string;
  firm: string;
  /** 직전 리포트 대비 유사도 0~1 */
  similarity: number;
  /** 목표가 변경폭 */
  targetPriceChangePct: number;
  /** 경고 등급 */
  warningLevel: 'safe' | 'suspicious' | 'copycat';
  /** 판단 근거 */
  reason: string;
}
⋮----
/** 직전 리포트 대비 유사도 0~1 */
⋮----
/** 목표가 변경폭 */
⋮----
/** 경고 등급 */
⋮----
/** 판단 근거 */
⋮----
export interface SentimentHeatmapCell {
  period: string;
  analystId: string;
  name: string;
  /** -1 (극도 비관) ~ +1 (극도 낙관) */
  sentiment: number;
  rating: string;
}
⋮----
/** -1 (극도 비관) ~ +1 (극도 낙관) */
⋮----
export interface RiskRewardRatio {
  currentPrice: number;
  consensusTarget: number;
  adjustedTarget: number;
  historicalDownside: number;
  /** 상승 여력 % */
  upside: number;
  /** 과거 최대 하락 % */
  downside: number;
  /** 손익비 (upside / downside) */
  ratio: number;
  /** 등급 */
  grade: 'excellent' | 'good' | 'fair' | 'poor';
}
⋮----
/** 상승 여력 % */
⋮----
/** 과거 최대 하락 % */
⋮----
/** 손익비 (upside / downside) */
⋮----
/** 등급 */
⋮----
export interface AnalystDashboardData {
  scorecards: AnalystScorecard[];
  variance: {
    consensusMean: number;
    consensusMedian: number;
    standardDeviation: number;
    points: ConsensusVariancePoint[];
  };
  pivots: RatingPivot[];
  nlpSentiments: NLPReportSentiment[];
  haircut: HaircutResult;
  similarityChecks: ReportSimilarityCheck[];
  heatmap: SentimentHeatmapCell[];
  riskReward: RiskRewardRatio;
  /** 마이크로 vs 매크로 근거 비율 */
  logicBreakdown: { micro: number; macro: number };
  /** 전체 애널리스트 수 */
  totalAnalysts: number;
  /** 강력 매수 ~ 강력 매도 분포 */
  ratingDistribution: Record<string, number>;
}
⋮----
/** 마이크로 vs 매크로 근거 비율 */
⋮----
/** 전체 애널리스트 수 */
⋮----
/** 강력 매수 ~ 강력 매도 분포 */
⋮----
// ============== Kronos (Time-Series Foundation Model) ==============
⋮----
export interface KronosFanChart {
  p10: number[];
  p25: number[];
  p50: number[];
  p75: number[];
  p90: number[];
}
⋮----
export interface KronosMetrics {
  /** Deprecated: older builds exposed random placeholder alignment values. */
  token_typicality?: number;
  is_extreme_event?: boolean;
  market_language_alignment?: number;
  /** P90-P10 final forecast width divided by the latest observed close. */
  fan_uncertainty?: number | null;
  /** Share of sampled final paths above the latest observed close. */
  upside_sample_ratio?: number | null;
  /** Final P50 return vs the latest observed close. */
  median_expected_return?: number | null;
  /** Final P10 return vs the latest observed close. */
  prediction_band_p10_return?: number | null;
  /** Final P90 return vs the latest observed close. */
  prediction_band_p90_return?: number | null;
  /** 백엔드가 실모델 실패 후 mock(랜덤워크)로 대체했는지 */
  is_mock?: boolean;
  /** mock fallback 사유(실모델 에러 메시지) */
  error_message?: string | null;
}
⋮----
/** Deprecated: older builds exposed random placeholder alignment values. */
⋮----
/** P90-P10 final forecast width divided by the latest observed close. */
⋮----
/** Share of sampled final paths above the latest observed close. */
⋮----
/** Final P50 return vs the latest observed close. */
⋮----
/** Final P10 return vs the latest observed close. */
⋮----
/** Final P90 return vs the latest observed close. */
⋮----
/** 백엔드가 실모델 실패 후 mock(랜덤워크)로 대체했는지 */
⋮----
/** mock fallback 사유(실모델 에러 메시지) */
⋮----
export interface KronosPrediction {
  ticker: string;
  asof_date: string;
  prediction_length: number;
  fan_chart: KronosFanChart;
  metrics: KronosMetrics;
  history: { ts: string; close: number }[];
  forecast_timestamps: string[];
}
````

## File: src/utils/cn.ts
````typescript
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
⋮----
export function cn(...inputs: ClassValue[])
````

## File: src/utils/ppoStateVectorLayout.ts
````typescript
/**
 * Map flattened PPO state_vector (K or N×K) to the latest frame slice for UI rows.
 * When the API sends ppo_* meta, prefer it when it matches vector length; else heuristic.
 */
⋮----
export type PpoStateVectorMeta = {
  ppo_observation_dim?: number | null;
  ppo_state_feature_dim?: number | null;
  ppo_stack_depth?: number | null;
};
⋮----
export type PpoStateVectorLayout = {
  latestFrame: (number | undefined)[];
  stackDepth: number;
  totalDims: number;
  featureDim: number;
};
⋮----
function heuristicLayout(vector: number[], k: number): PpoStateVectorLayout
⋮----
function positiveInt(v: unknown): number | null
⋮----
/**
 * @param fallbackFeatureDim UI row count / default K when API omits ppo_state_feature_dim (must match STATE_COLUMNS).
 */
export function resolvePpoStateVectorLayout(
  vector: number[],
  meta: PpoStateVectorMeta | null | undefined,
  fallbackFeatureDim: number,
): PpoStateVectorLayout
````

## File: src/vite-env.d.ts
````typescript
/// <reference types="vite/client" />
⋮----
interface ImportMetaEnv {
  readonly BACKEND_BASE_URL?: string;
}
⋮----
interface ImportMeta {
  readonly env: ImportMetaEnv;
}
````

## File: src/workers/sectorTrainingWorker.ts
````typescript
import type {
  MarketRegion,
  PretrainedModelData,
  SectorPretrainConfig,
  SectorPretrainProgress,
} from '../types';
import {
  DEFAULT_SECTOR_PRETRAIN_CONFIG,
  runSectorPretraining,
} from '../services/pretrainPipeline';
⋮----
type StartMessage = {
  type: 'start';
  regions: MarketRegion[];
  config?: Partial<SectorPretrainConfig>;
};
⋮----
type ProgressMessage = {
  type: 'progress';
  region: MarketRegion;
  progress: SectorPretrainProgress;
};
⋮----
type DoneMessage = {
  type: 'done';
  totalSaved: number;
  models: PretrainedModelData[];
};
⋮----
type ErrorMessage = {
  type: 'error';
  message: string;
};
⋮----
type IncomingMessage = StartMessage;
type OutgoingMessage = ProgressMessage | DoneMessage | ErrorMessage;
⋮----
function toUrlString(input: RequestInfo | URL): string
⋮----
function installLlmFetchGuard(allowLlmDuringTraining: boolean): (() => void)
````

## File: start.bat
````batch
@echo off
setlocal EnableExtensions
cd /d "%~dp0"

REM Window 1: Backend API (http://127.0.0.1:8765)
REM Title must be quoted; use ASCII-only to avoid CMD encoding issues.
REM IMPORTANT: pin backend to Python 3.10.11 (avoid Python 3.14 reload/spawn issues)
REM Use an explicit absolute path so it works even if USERPROFILE differs.
set "PY310=C:\Users\sjw52\.pyenv\pyenv-win\versions\3.10.11\python.exe"
if not exist "%PY310%" (
  echo [ERROR] Python 3.10.11 not found at "%PY310%"
  echo         Install it ^(pyenv-win^) or update PY310 in start.bat.
  pause
  goto :EOF
)

REM Install backend deps (3.10.11) then launch backend in a new window
pushd "%~dp0backend"
"%PY310%" -m pip install -r requirements.txt
if errorlevel 1 (
  echo [ERROR] Backend dependency install failed.
  popd
  pause
  goto :EOF
)
popd

REM Launch backend in a separate window (keep it open on crash).
REM NOTE: keep quoting minimal; complex quoting can break cmd path parsing.
start "StockLens-Backend" cmd.exe /k "cd /d ""%~dp0backend"" && ""%PY310%"" -m uvicorn main:app --host 127.0.0.1 --port 8765 --reload"

timeout /t 2 /nobreak >nul

REM Window 2: This console runs Vite; browser opens after server is up
powershell -NoProfile -Command "Start-Process 'http://localhost:5173/'" >nul 2>&1
call npm run dev

pause
endlocal
````

## File: tsconfig.json
````json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "types": ["node"],

    /* Bundler mode */
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",

    /* Path mapping */
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    },

    /* Linting */
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src", "vite.config.ts"]
}
````

## File: vite.config.ts
````typescript
import path from "path";
import { fileURLToPath } from "url";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";
⋮----
// https://vite.dev/config/
⋮----
// vite-plugin-singlefile adjusts build output for a one-file dist bundle.
// Applying it during `vite dev` can break the dev server; keep it build-only.
````
