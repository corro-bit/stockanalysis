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
