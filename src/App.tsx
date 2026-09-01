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

const POPULAR = ['AAPL', 'MSFT', 'NVDA', '005930', '000660', 'TSLA', 'META', 'JPM', 'TSM', 'BABA', 'NFLX', 'AMD'];
const FINNHUB_API_KEY = 'd6vticpr01qiiutd37dgd6vticpr01qiiutd37e0';

/** Matches backend `sector_train_api` unified train tickers. */
const UNIFIED_TRAIN_TICKER_LABELS: Record<string, string> = {
  UNIFIED_US55_XGB: 'US55 통합 XGB',
  UNIFIED_US55_XGB_BACKFILL: 'US55 확률 백필',
  UNIFIED_KR55_XGB: 'KR55 통합 XGB',
  UNIFIED_KR55_XGB_BACKFILL: 'KR55 확률 백필',
  UNIFIED_US55: 'US55 PPO',
  UNIFIED_KR55: 'KR55 PPO',
};

function formatSectorTrainingStageLabel(status: {
  stage: string;
  currentIndex: number;
  total: number;
  currentTicker: string;
  unifiedStepsCompleted: number;
  trainUnifiedStepsTotal: number;
}): string {
  const st = (status.stage || '').toLowerCase();
  if (st === 'init') return '준비 중';
  if (st === 'pipeline') {
    const t = Math.max(status.total, 1);
    return `단계 1/2 · 파이프라인 (${status.currentIndex}/${t} 티커 · state_daily_v2)`;
  }
  if (st === 'train') {
    const tick = status.currentTicker || '';
    const sub = UNIFIED_TRAIN_TICKER_LABELS[tick] ?? tick;
    const u = Math.max(status.trainUnifiedStepsTotal, 1);
    const c = Math.min(Math.max(status.unifiedStepsCompleted, 0), u);
    return `단계 2/2 · 통합 학습 ${c}/${u} — ${sub}`;
  }
  if (st === 'done') return '완료';
  return status.stage || '…';
}

type WakeLockSentinelLike = { released: boolean; release: () => Promise<void> };
type WakeLockLike = { request: (type: 'screen') => Promise<WakeLockSentinelLike> };

export default function App() {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<SearchItem[]>([]);
  const [showSearch, setShowSearch] = useState(false);
  const [searchLoading, setSearchLoading] = useState(false);

  const [selectedSymbol, setSelectedSymbol] = useState('');
  const [stockData, setStockData] = useState<StockData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [sectorTrainingRunning, setSectorTrainingRunning] = useState(false);
  const [sectorTrainingMessage, setSectorTrainingMessage] = useState<string>('');
  const [sectorInventoryRevision, setSectorInventoryRevision] = useState(0);
  const [sectorTrainingJobId, setSectorTrainingJobId] = useState<string | null>(null);
  const [sectorTrainProfile, setSectorTrainProfile] = useState<'markets' | 'sector110' | 'expanded' | 'expanded-us' | 'expanded-kr'>('markets');
  const [sectorTrainPhases, setSectorTrainPhases] = useState<'all' | 'data_only' | 'train_only'>('all');
  const [sectorTrainingPoll, setSectorTrainingPoll] = useState<{
    progressPct: number;
    stage: string;
    currentTicker: string;
    currentIndex: number;
    total: number;
    message: string;
    unifiedStepsCompleted: number;
    trainUnifiedStepsTotal: number;
  } | null>(null);

  const [drlPrediction, setDrlPrediction] = useState<DRLPredictionV2 | null>(null);
  const [drlLoading, setDrlLoading] = useState(false);
  const [drlError, setDrlError] = useState<string | null>(null);
  const [kronosPrediction, setKronosPredictionState] = useState<KronosPrediction | null>(null);
  const [kronosLoading, setKronosLoading] = useState(false);
  const [kronos5mPrediction, setKronos5mPrediction] = useState<KronosPrediction | null>(null);
  const [kronos5mLoading, setKronos5mLoading] = useState(false);
  const [kronosLongPrediction, setKronosLongPrediction] = useState<KronosPrediction | null>(null);
  const [kronosLongLoading, setKronosLongLoading] = useState(false);

  const searchRef = useRef<HTMLDivElement>(null);
  const searchTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const loadRequestId = useRef(0);
  const analysisRef = useRef<HTMLDivElement>(null);
  const lastAutoScrolledSymbol = useRef<string>('');
  const wakeLockRef = useRef<WakeLockSentinelLike | null>(null);
  const wakeLockWarnedRef = useRef(false);

  const technicalResult = useMemo(() => {
    if (!stockData?.quote) return null;
    return runAdvancedTechnicalAnalysis(stockData, undefined, { retrainOnLoad: false });
  }, [stockData]);

  useEffect(() => {
    if (loading) return;
    if (!selectedSymbol) return;
    if (!stockData || !technicalResult) return;
    if (lastAutoScrolledSymbol.current === selectedSymbol) return;
    lastAutoScrolledSymbol.current = selectedSymbol;
    requestAnimationFrame(() => {
      analysisRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }, [loading, selectedSymbol, stockData, technicalResult]);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (searchRef.current && !searchRef.current.contains(e.target as Node)) {
        setShowSearch(false);
      }
    };
    document.addEventListener('mousedown', onClick);
    return () => document.removeEventListener('mousedown', onClick);
  }, []);

  useEffect(() => {
    if (!sectorTrainingRunning || !sectorTrainingJobId) return;
    let cancelled = false;
    const tick = async () => {
      try {
        const res = await fetch(`/api/train/sector-universe/status/${encodeURIComponent(sectorTrainingJobId)}`);
        if (!res.ok) throw new Error(`status ${res.status}`);
        const js = await res.json() as {
          done: boolean;
          ok: boolean;
          current_index: number;
          total: number;
          current_ticker: string;
          stage: string;
          message: string;
          errors: string[];
          fail_pipeline?: number;
          progress_pct?: number;
          unified_steps_completed?: number;
          train_unified_steps_total?: number;
        };
        if (cancelled) return;
        if (!js.done) {
          setSectorTrainingPoll({
            progressPct: typeof js.progress_pct === 'number' ? js.progress_pct : 0,
            stage: js.stage ?? '',
            currentTicker: js.current_ticker ?? '',
            currentIndex: js.current_index ?? 0,
            total: js.total ?? 0,
            message: js.message ?? '',
            unifiedStepsCompleted: js.unified_steps_completed ?? 0,
            trainUnifiedStepsTotal: js.train_unified_steps_total ?? 6,
          });
        }
        if (js.done) {
          setSectorTrainingPoll(null);
          setSectorTrainingRunning(false);
          setSectorTrainingJobId(null);
          setSectorInventoryRevision((n) => n + 1);
          const pipelineFail = typeof js.fail_pipeline === 'number' ? js.fail_pipeline : 0;
          const errTail =
            js.errors && js.errors.length > 3
              ? `${js.errors.slice(0, 3).join(' · ')} 외 ${js.errors.length - 3}건`
              : (js.errors ?? []).join(' · ');
          setSectorTrainingMessage(
            js.ok
              ? `US·KR 하이브리드 섹터 학습 완료${pipelineFail > 0 ? ` (파이프라인 스킵 ${pipelineFail}건${errTail ? ` — ${errTail}` : ''})` : ''}${js.message ? ` — ${js.message}` : ''}`
              : `US·KR 하이브리드 섹터 학습 실패 (통합 학습 단계): ${js.errors?.[0] ?? js.message ?? '알 수 없는 오류'}`,
          );
        }
      } catch (e) {
        if (cancelled) return;
        setSectorTrainingMessage(`섹터 학습 상태 조회 실패: ${e instanceof Error ? e.message : String(e)}`);
      }
    };
    const id = window.setInterval(() => void tick(), 2000);
    void tick();
    return () => {
      cancelled = true;
      window.clearInterval(id);
    };
  }, [sectorTrainingRunning, sectorTrainingJobId]);

  const acquireWakeLock = useCallback(async (): Promise<boolean> => {
    try {
      if (typeof navigator === 'undefined' || !('wakeLock' in navigator)) {
        return false;
      }
      if (wakeLockRef.current && !wakeLockRef.current.released) return true;
      const wakeLock = (navigator as unknown as { wakeLock: WakeLockLike }).wakeLock;
      wakeLockRef.current = await wakeLock.request('screen');
      return true;
    } catch {
      return false;
    }
  }, []);

  const releaseWakeLock = useCallback(async () => {
    if (!wakeLockRef.current) return;
    try {
      await wakeLockRef.current.release();
    } catch {
      // noop
    } finally {
      wakeLockRef.current = null;
    }
  }, []);

  useEffect(() => {
    if (!sectorTrainingRunning) {
      void releaseWakeLock();
      wakeLockWarnedRef.current = false;
      return;
    }
    let cancelled = false;
    void (async () => {
      const ok = await acquireWakeLock();
      if (!ok && !cancelled && !wakeLockWarnedRef.current) {
        wakeLockWarnedRef.current = true;
        setSectorTrainingMessage((prev) =>
          prev
            ? `${prev} · 화면 절전 방지 잠금 미적용(브라우저/권한/OS 설정 확인)`
            : '학습 중: 화면 절전 방지 잠금 미적용(브라우저/권한/OS 설정 확인)',
        );
      }
    })();
    const onVisibility = () => {
      if (document.visibilityState === 'visible') {
        void acquireWakeLock();
      }
    };
    document.addEventListener('visibilitychange', onVisibility);
    return () => {
      cancelled = true;
      document.removeEventListener('visibilitychange', onVisibility);
      void releaseWakeLock();
    };
  }, [sectorTrainingRunning, acquireWakeLock, releaseWakeLock]);

  const runSearch = useCallback(async (query: string) => {
    const q = query.trim();
    if (!q) {
      setSearchResults([]);
      setShowSearch(false);
      return;
    }
    setSearchLoading(true);
    try {
      const res = await searchSymbol(q, FINNHUB_API_KEY);
      setSearchResults((res.result ?? []).slice(0, 12));
      setShowSearch(true);
    } catch {
      setSearchResults([]);
      setShowSearch(true);
    } finally {
      setSearchLoading(false);
    }
  }, []);

  const onSearchInput = useCallback((value: string) => {
    setSearchQuery(value);
    if (searchTimer.current) clearTimeout(searchTimer.current);
    searchTimer.current = setTimeout(() => {
      void runSearch(value);
    }, 220);
  }, [runSearch]);

  const resetPredictions = useCallback(() => {
    setDrlPrediction(null);
    setDrlError(null);
    setKronosPredictionState(null);
    setKronos5mPrediction(null);
    setKronosLongPrediction(null);
  }, []);

  const loadSymbol = useCallback(async (symbol: string) => {
    const normalized = symbol.trim().toUpperCase();
    if (!normalized) return;
    const requestId = ++loadRequestId.current;
    setSelectedSymbol(normalized);
    setSearchQuery(normalized);
    setShowSearch(false);
    setLoading(true);
    setError(null);
    resetPredictions();
    try {
      const data = await getAllStockData(normalized, FINNHUB_API_KEY);
      if (requestId !== loadRequestId.current) return;
      if (data.error || !data.quote || !data.profile) {
        throw new Error(data.error || '종목 데이터를 불러오지 못했습니다.');
      }
      setStockData(data);
    } catch (e) {
      if (requestId !== loadRequestId.current) return;
      setStockData(null);
      setError(e instanceof Error ? e.message : '종목 로드 실패');
    } finally {
      if (requestId === loadRequestId.current) {
        setLoading(false);
      }
    }
  }, [resetPredictions]);

  useEffect(() => {
    if (!selectedSymbol) return;
    let cancelled = false;
    const controller = new AbortController();
    setDrlLoading(true);
    setDrlError(null);
    void getDRLPredictionV2(selectedSymbol, controller.signal)
      .then((pred) => {
        if (!cancelled) setDrlPrediction(pred);
      })
      .catch((e) => {
        if (e instanceof DOMException && e.name === 'AbortError') return;
        if (!cancelled) {
          setDrlPrediction(null);
          setDrlError(e instanceof Error ? e.message : 'DRL 예측 실패');
        }
      })
      .finally(() => {
        if (!cancelled) setDrlLoading(false);
      });
    return () => {
      cancelled = true;
      controller.abort();
    };
  }, [selectedSymbol]);

  // PPO(XGB+PPO) `/api/predict/v2` is the default live path.
  // US300/KR300 LightGBM endpoints are intentionally not queried from the UI.

  useEffect(() => {
    if (!selectedSymbol) return;
    let cancelled = false;
    const controller = new AbortController();
    setKronosLoading(true);
    void getKronosPrediction(selectedSymbol, controller.signal)
      .then((pred) => {
        if (!cancelled) setKronosPredictionState(pred);
      })
      .catch((e) => {
        if (e instanceof DOMException && e.name === 'AbortError') return;
        if (!cancelled) setKronosPredictionState(null);
      })
      .finally(() => {
        if (!cancelled) setKronosLoading(false);
      });
    return () => {
      cancelled = true;
      controller.abort();
    };
  }, [selectedSymbol]);

  useEffect(() => {
    if (!selectedSymbol) return;
    let cancelled = false;
    const controller = new AbortController();
    setKronos5mLoading(true);
    void getKronosPrediction5m1d(selectedSymbol, controller.signal)
      .then((pred) => {
        if (!cancelled) setKronos5mPrediction(pred);
      })
      .catch((e) => {
        if (e instanceof DOMException && e.name === 'AbortError') return;
        if (!cancelled) setKronos5mPrediction(null);
      })
      .finally(() => {
        if (!cancelled) setKronos5mLoading(false);
      });
    return () => {
      cancelled = true;
      controller.abort();
    };
  }, [selectedSymbol]);

  useEffect(() => {
    if (!selectedSymbol) return;
    let cancelled = false;
    const controller = new AbortController();
    setKronosLongLoading(true);
    void getKronosPrediction2h10d(selectedSymbol, controller.signal)
      .then((pred) => {
        if (!cancelled) setKronosLongPrediction(pred);
      })
      .catch((e) => {
        if (e instanceof DOMException && e.name === 'AbortError') return;
        if (!cancelled) setKronosLongPrediction(null);
      })
      .finally(() => {
        if (!cancelled) setKronosLongLoading(false);
      });
    return () => {
      cancelled = true;
      controller.abort();
    };
  }, [selectedSymbol]);

  const onStartSectorTraining = useCallback(async () => {
    if (sectorTrainingRunning) return;
    setSectorTrainingRunning(true);
    setSectorTrainingPoll(null);
    setSectorTrainingMessage('US·KR 하이브리드 섹터 학습 요청 중…');
    try {
      const res = await fetch('/api/train/sector-universe/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ profile: sectorTrainProfile, phases: sectorTrainPhases }),
      });
      if (!res.ok) {
        const body = await res.text();
        throw new Error(body || `status ${res.status}`);
      }
      const js = await res.json() as { job_id: string; message: string };
      setSectorTrainingJobId(js.job_id);
      setSectorTrainingMessage(js.message || `학습 시작: ${js.job_id}`);
    } catch (e) {
      setSectorTrainingRunning(false);
      setSectorTrainingMessage(`섹터 학습 시작 실패: ${e instanceof Error ? e.message : String(e)}`);
    }
  }, [sectorTrainingRunning, sectorTrainPhases, sectorTrainProfile]);

  const headerPrice = stockData?.quote?.c ?? null;
  const isKrUi = isKrMarketUi(stockData?.profile?.ticker ?? selectedSymbol, stockData?.profile);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800/80 bg-slate-950/80 backdrop-blur">
        <div className="mx-auto max-w-7xl px-4 py-4 flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h1 className="text-xl font-bold flex items-center gap-2">
              <Activity className="text-cyan-400" size={20} />
              Technical Analysis Console
            </h1>
            <p className="text-xs text-slate-400">Kronos + XGB/PPO 기반 기술적 분석 전용 화면</p>
          </div>
          <div className="flex items-center gap-3 text-sm">
            <div className="hidden lg:flex items-center gap-2">
              <div className="flex flex-col gap-1">
                <label htmlFor="sectorTrainProfile" className="text-[11px] text-slate-500">
                  유니버스
                </label>
                <select
                  id="sectorTrainProfile"
                  value={sectorTrainProfile}
                  onChange={(e) => setSectorTrainProfile(e.target.value as typeof sectorTrainProfile)}
                  disabled={sectorTrainingRunning}
                  className="h-9 rounded-lg border border-slate-700/70 bg-slate-950/40 px-2 text-xs text-slate-200 outline-none focus:border-cyan-700/60 disabled:opacity-60"
                  aria-label="섹터 학습 유니버스 프로필"
                >
                  <option value="markets">markets (US300+KR300=600)</option>
                  <option value="sector110">sector110 (110)</option>
                  <option value="expanded">expanded (동적/대형)</option>
                  <option value="expanded-us">expanded-us</option>
                  <option value="expanded-kr">expanded-kr</option>
                </select>
              </div>
              <div className="flex flex-col gap-1">
                <label htmlFor="sectorTrainPhases" className="text-[11px] text-slate-500">
                  실행
                </label>
                <select
                  id="sectorTrainPhases"
                  value={sectorTrainPhases}
                  onChange={(e) => setSectorTrainPhases(e.target.value as typeof sectorTrainPhases)}
                  disabled={sectorTrainingRunning}
                  className="h-9 rounded-lg border border-slate-700/70 bg-slate-950/40 px-2 text-xs text-slate-200 outline-none focus:border-cyan-700/60 disabled:opacity-60"
                  aria-label="섹터 학습 실행 단계"
                >
                  <option value="all">데이터+학습</option>
                  <option value="data_only">데이터만</option>
                  <option value="train_only">학습만</option>
                </select>
              </div>
            </div>
            <button
              type="button"
              onClick={() => void onStartSectorTraining()}
              disabled={sectorTrainingRunning}
              className="inline-flex items-center gap-2 rounded-lg border border-cyan-700/50 bg-cyan-700/20 px-3 py-2 text-cyan-200 hover:bg-cyan-700/30 disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {sectorTrainingRunning ? <Loader2 size={14} className="animate-spin" /> : <RefreshCw size={14} />}
              US·KR 섹터 학습
            </button>
            {headerPrice != null && (
              <span className="font-mono text-cyan-300">{formatUiPrice(headerPrice, isKrUi)}</span>
            )}
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6 space-y-4">
        <SectorModelStatusPanel
          inventoryRevision={sectorInventoryRevision}
          onRequestRefresh={() => setSectorInventoryRevision((n) => n + 1)}
        />

        {sectorTrainingRunning && sectorTrainingPoll ? (
          <div
            className="rounded-xl border border-cyan-900/40 bg-slate-900/60 px-4 py-3 space-y-2"
            role="status"
            aria-live="polite"
            aria-label="섹터 학습 진행 상태"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
              <span className="font-medium text-slate-200 leading-snug">
                {formatSectorTrainingStageLabel(sectorTrainingPoll)}
              </span>
              <span className="font-mono tabular-nums text-cyan-300/95 shrink-0">
                {Math.round(Math.min(100, Math.max(0, sectorTrainingPoll.progressPct)))}%
              </span>
            </div>
            <div className="h-2 rounded-full bg-slate-800 overflow-hidden" aria-hidden>
              <div
                className="h-full rounded-full bg-gradient-to-r from-cyan-700 to-cyan-500 transition-[width] duration-500 ease-out"
                style={{
                  width: `${Math.min(100, Math.max(0, sectorTrainingPoll.progressPct))}%`,
                }}
              />
            </div>
            <p className="text-[11px] text-slate-500 leading-relaxed">
              <span className="uppercase tracking-wide text-slate-600">{sectorTrainingPoll.stage}</span>
              {sectorTrainingPoll.currentTicker ? (
                <>
                  {' · '}
                  <span className="font-mono text-slate-400">{sectorTrainingPoll.currentTicker}</span>
                </>
              ) : null}
              <span className="text-slate-500"> — {sectorTrainingPoll.message}</span>
            </p>
          </div>
        ) : null}
        {sectorTrainingMessage && !(sectorTrainingRunning && sectorTrainingPoll) ? (
          <div className="rounded-xl border border-slate-700/60 bg-slate-900/50 px-4 py-3 text-sm text-slate-300">
            {sectorTrainingMessage}
          </div>
        ) : null}

        <section className="rounded-2xl border border-slate-800 bg-slate-900/40 p-4">
          <div className="relative" ref={searchRef}>
            <div className="flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-950/60 px-3 py-2">
              <Search size={16} className="text-slate-400" />
              <input
                value={searchQuery}
                onChange={(e) => onSearchInput(e.target.value)}
                onFocus={() => setShowSearch(searchResults.length > 0)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') {
                    void loadSymbol(searchQuery);
                  }
                }}
                placeholder="티커 또는 종목명 검색 (예: AAPL, 005930)"
                className="w-full bg-transparent outline-none text-sm"
              />
              {searchLoading && <Loader2 size={15} className="animate-spin text-slate-500" />}
            </div>
            {showSearch && searchResults.length > 0 && (
              <div className="absolute z-20 mt-2 w-full overflow-hidden rounded-xl border border-slate-700 bg-slate-950 shadow-xl">
                {searchResults.map((item) => (
                  <button
                    key={`${item.symbol}-${item.description}`}
                    type="button"
                    onClick={() => void loadSymbol(item.symbol)}
                    className="w-full px-3 py-2 text-left hover:bg-slate-800/70 border-b border-slate-800 last:border-b-0"
                  >
                    <div className="text-sm text-slate-100">{item.symbol}</div>
                    <div className="text-xs text-slate-400 truncate">{item.description}</div>
                  </button>
                ))}
              </div>
            )}
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            {POPULAR.map((symbol) => (
              <button
                key={symbol}
                type="button"
                onClick={() => void loadSymbol(symbol)}
                className="rounded-lg border border-slate-700/70 px-2.5 py-1.5 text-xs text-slate-300 hover:border-cyan-600/50 hover:text-cyan-200"
              >
                {symbol}
              </button>
            ))}
          </div>
        </section>

        {loading && (
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-8 text-center text-slate-300">
            <Loader2 className="mx-auto mb-2 animate-spin text-cyan-400" />
            기술 분석 데이터를 불러오는 중입니다...
          </div>
        )}

        {error && (
          <div className="rounded-xl border border-rose-800/60 bg-rose-950/30 p-4 text-rose-200 text-sm flex items-start gap-2">
            <AlertCircle size={16} className="mt-0.5 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {!loading && stockData && technicalResult && (
          <div ref={analysisRef}>
            <TechnicalTab
              data={stockData}
              result={technicalResult}
              drlPrediction={drlPrediction}
              drlLoading={drlLoading}
              drlError={drlError}
              kronosPrediction={kronosPrediction}
              kronos5mPrediction={kronos5mPrediction}
              kronosLongPrediction={kronosLongPrediction}
              kronosLoading={kronosLoading}
              kronos5mLoading={kronos5mLoading}
              kronosLongLoading={kronosLongLoading}
            />
          </div>
        )}
      </main>
    </div>
  );
}
