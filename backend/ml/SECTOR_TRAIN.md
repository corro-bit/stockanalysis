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
