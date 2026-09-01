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

// ✅ API Key 하드코딩
const API_KEY = 'd6vticpr01qiiutd37dgd6vticpr01qiiutd37e0';
const BASE = 'https://finnhub.io/api/v1';

async function f<T>(endpoint: string, params: Record<string, string>): Promise<T> {
  const sp = new URLSearchParams({ ...params, token: API_KEY });
  const url = `${BASE}${endpoint}?${sp}`;
  console.log(`[Finnhub] → ${endpoint}`, params);
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10000);
  const res = await fetch(url, { signal: controller.signal });
  clearTimeout(timeout);
  if (!res.ok) throw new Error(`Finnhub API ${res.status}: ${res.statusText}`);
  const json = await res.json();
  console.log(`[Finnhub] ← ${endpoint}`, typeof json === 'object' ? Object.keys(json) : json);
  return json;
}

async function withTimeout<T>(promise: Promise<T>, timeoutMs: number, fallback: T): Promise<T> {
  let timer: ReturnType<typeof setTimeout> | null = null;
  try {
    const timeoutPromise = new Promise<T>((resolve) => {
      timer = setTimeout(() => resolve(fallback), timeoutMs);
    });
    return await Promise.race([promise, timeoutPromise]);
  } finally {
    if (timer) clearTimeout(timer);
  }
}

// ── 기본 API 함수들 ──────────────────────────────────────────────

export async function searchSymbol(q: string, _token?: string): Promise<{ count: number; result: SearchItem[] }> {
  const qTrim = q.trim();
  if (isKoreanSearchQuery(qTrim)) {
    const url = `/api/kr/search?q=${encodeURIComponent(qTrim)}`;
    const res = await fetch(url);
    if (!res.ok) throw new Error(`한국 종목 검색 실패 (${res.status})`);
    return res.json();
  }
  return f<{ count: number; result: SearchItem[] }>('/search', { q: qTrim });
}

export const getQuote = (symbol: string) =>
  f<StockQuote>('/quote', { symbol });

export const getProfile = (symbol: string) =>
  f<CompanyProfile>('/stock/profile2', { symbol });

export const getFinancials = (symbol: string) =>
  f<BasicFinancials>('/stock/metric', { symbol, metric: 'all' });

export async function getUS300Prediction(symbol: string, signal?: AbortSignal): Promise<US300Prediction> {
  const normalized = symbol.trim().toUpperCase();
  const res = await fetch(`/api/predict/us300?ticker=${encodeURIComponent(normalized)}`, { signal });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(body || `US300 API ${res.status}`);
  }
  return (await res.json()) as US300Prediction;
}

/** 한국 고정 유니버스 전용 학습 산물 (`data/markets/kr`, 매크로 `macro_daily_kr.csv`). */
export async function getKR300Prediction(symbol: string, signal?: AbortSignal): Promise<KR300Prediction> {
  const normalized = normalizeKrSymbol(symbol);
  const res = await fetch(`/api/predict/kr300?ticker=${encodeURIComponent(normalized)}`, { signal });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(body || `KR300 API ${res.status}`);
  }
  return (await res.json()) as KR300Prediction;
}

export async function getDRLPredictionV2(symbol: string, signal?: AbortSignal): Promise<DRLPredictionV2> {
  const normalized = isKoreanTicker(symbol) ? normalizeKrSymbol(symbol) : symbol.trim().toUpperCase();
  const res = await fetch(`/api/predict/v2/${encodeURIComponent(normalized)}`, { signal });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(body || `DRL v2 API ${res.status}`);
  }
  return res.json() as Promise<DRLPredictionV2>;
}

export async function getKronosPrediction(symbol: string, signal?: AbortSignal): Promise<KronosPrediction> {
  const normalized = isKoreanTicker(symbol) ? normalizeKrSymbol(symbol) : symbol.trim().toUpperCase();
  const res = await fetch(`/api/predict/kronos/${encodeURIComponent(normalized)}`, { signal });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(body || `Kronos API ${res.status}`);
  }
  return res.json() as Promise<KronosPrediction>;
}

export async function getKronosPrediction5m1d(symbol: string, signal?: AbortSignal): Promise<KronosPrediction> {
  const normalized = isKoreanTicker(symbol) ? normalizeKrSymbol(symbol) : symbol.trim().toUpperCase();
  const res = await fetch(`/api/predict/kronos_5m_1d/${encodeURIComponent(normalized)}`, { signal });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(body || `Kronos(5m,1d) API ${res.status}`);
  }
  return res.json() as Promise<KronosPrediction>;
}

export async function getKronosPrediction2h10d(symbol: string, signal?: AbortSignal): Promise<KronosPrediction> {
  const normalized = isKoreanTicker(symbol) ? normalizeKrSymbol(symbol) : symbol.trim().toUpperCase();
  const res = await fetch(`/api/predict/kronos_2h_10d/${encodeURIComponent(normalized)}`, { signal });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(body || `Kronos(2h,10d) API ${res.status}`);
  }
  return res.json() as Promise<KronosPrediction>;
}

// ── 전체 데이터 수집 ──────────────────────────────────────────

export async function getAllStockData(symbol: string, _token?: string): Promise<StockData> {
  const sym = symbol.trim();
  if (isKoreanTicker(sym)) {
    const code = normalizeKrSymbol(sym);
    try {
      const res = await fetch(`/api/kr/stock/${encodeURIComponent(code)}`);
      if (!res.ok) {
        const errText = await res.text();
        throw new Error(errText || `한국 종목 API ${res.status}`);
      }
      const data = (await res.json()) as StockData;
      console.log(`[Data] 🇰🇷 ${code}: 국내 백엔드 로드`);
      return data;
    } catch (error) {
      console.error(`[Data] ❌ ${code}: 한국 데이터 로드 실패 →`, error);
      return {
        quote: null,
        profile: null,
        financials: null,
        news: [],
        marketNews: [],
        recommendations: [],
        candles: null,
        peers: [],
        loading: false,
        error: error instanceof Error ? error.message : '한국 종목 데이터 오류',
      };
    }
  }

  try {
    // 기술 분석 전용: 시세/프로필/재무/캔들만 로드
    const [quote, profile, financials] = await Promise.all([
      getQuote(symbol),
      getProfile(symbol),
      getFinancials(symbol),
    ]);
    const candles = await withTimeout(fetchYahooCandles(symbol), 18000, null);

    // 캔들 결과 최종 로깅
    if (candles) {
      console.log(`[Data] ✅ ${symbol}: 캔들 ${candles.c.length}개 로드 완료 (${new Date(candles.t[0] * 1000).toLocaleDateString()} ~ ${new Date(candles.t[candles.t.length - 1] * 1000).toLocaleDateString()})`);
    } else {
      console.warn(`[Data] ⚠️ ${symbol}: 캔들 없음 — pseudo-candle fallback 예정`);
    }

    const raw: StockData = {
      quote,
      profile,
      financials,
      news: [],
      marketNews: [],
      recommendations: [],
      candles,
      peers: [],
      loading: false,
      error: null,
    };
    return raw;
  } catch (error) {
    console.error(`[Data] ❌ ${symbol}: 전체 데이터 로드 실패 →`, error);
    return {
      quote: null,
      profile: null,
      financials: null,
      news: [],
      marketNews: [],
      recommendations: [],
      candles: null,
      peers: [],
      loading: false,
      error: error instanceof Error ? error.message : '알 수 없는 오류',
    };
  }
}

export async function fetchSectorHybridInventory(profile: string = 'markets'): Promise<HybridSectorInventory | null> {
  try {
    const q = encodeURIComponent((profile || 'markets').trim().toLowerCase());
    const res = await fetch(`/api/train/sector-hybrid-inventory?profile=${q}`);
    if (!res.ok) return null;
    return (await res.json()) as HybridSectorInventory;
  } catch {
    return null;
  }
}

