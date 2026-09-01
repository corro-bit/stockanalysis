/**
 * Yahoo Finance Chart API 서비스
 * yfinance가 내부적으로 사용하는 query1.finance.yahoo.com/v8/finance/chart/ 엔드포인트를
 * CORS 프록시를 통해 브라우저에서 직접 호출합니다.
 *
 * 반환 형식: StockCandle (Finnhub과 동일한 인터페이스) → 기존 코드 호환성 100%
 */

import type { StockCandle } from '../types';

// ── CORS 프록시 목록 (순서대로 시도) ─────────────────────────────

const CORS_PROXIES = [
  (url: string) => `https://api.allorigins.win/raw?url=${encodeURIComponent(url)}`,
  (url: string) => `https://corsproxy.io/?${encodeURIComponent(url)}`,
  (url: string) => `https://proxy.cors.sh/${url}`,
  (url: string) => `https://cors.x2u.in/${url}`,
  (url: string) => `https://thingproxy.freeboard.io/fetch/${url}`,
];
const CANDLE_CACHE_TTL_MS = 10 * 60 * 1000;
const FAILED_CACHE_TTL_MS = 30 * 1000;
const candleCache = new Map<string, { ts: number; data: StockCandle | null }>();
const IS_NODE_RUNTIME =
  typeof process !== 'undefined' &&
  typeof (process as { versions?: { node?: string } }).versions?.node === 'string';

function resolveBackendBaseUrl(): string | null {
  const envUrl =
    typeof process !== 'undefined' && process.env?.BACKEND_BASE_URL
      ? process.env.BACKEND_BASE_URL
      : typeof import.meta !== 'undefined' && (import.meta as any).env?.VITE_BACKEND_BASE_URL
        ? (import.meta as any).env.VITE_BACKEND_BASE_URL
        : null;

  if (envUrl && typeof envUrl === 'string' && envUrl.trim()) {
    return envUrl.replace(/\/+$/, '');
  }

  // Node/CLI 실행에서는 vite dev proxy가 없으므로 로컬 백엔드를 직접 시도
  if (IS_NODE_RUNTIME) {
    return 'http://127.0.0.1:8765';
  }

  return null;
}

// ── Yahoo Finance Chart URL 빌더 ────────────────────────────────

function buildYahooChartUrl(
  symbol: string,
  interval: string = '1d',
  range?: string,
  period1?: number,
  period2?: number,
): string {
  const base = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(symbol)}`;
  const params = new URLSearchParams({
    interval,
    includePrePost: 'false',
    events: 'div,split',
  });

  if (range) {
    params.set('range', range);
  } else if (period1 && period2) {
    params.set('period1', String(period1));
    params.set('period2', String(period2));
  }

  return `${base}?${params}`;
}

// ── Yahoo 응답 파싱 ─────────────────────────────────────────────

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
function parseYahooResponse(raw: YahooChartResponse): StockCandle | null {
  if (raw.chart.error) {
    console.warn(`[Yahoo] API 에러:`, raw.chart.error.description);
    return null;
  }

  const result = raw.chart.result?.[0];
  if (!result || !result.timestamp || result.timestamp.length === 0) {
    console.warn(`[Yahoo] 결과 데이터 없음`);
    return null;
  }

  const timestamps = result.timestamp;
  const quote = result.indicators.quote[0];
  const adjclose = result.indicators.adjclose?.[0]?.adjclose;

  if (!quote) {
    console.warn(`[Yahoo] quote 데이터 없음`);
    return null;
  }

  // adjclose 가용 여부 확인
  const hasAdj = Array.isArray(adjclose) && adjclose.length === timestamps.length;
  if (!hasAdj) {
    console.warn(`[Yahoo] adjclose 없음 — 명목 종가 사용 (액면분할/배당락 미보정 주의)`);
  }

  // 유효 인덱스 필터링 — adjclose도 있어야 완전한 역산 가능
  const validIndices: number[] = [];
  for (let i = 0; i < timestamps.length; i++) {
    const closeOk = quote.close[i] != null && quote.close[i]! > 0;
    const openOk  = quote.open[i]  != null;
    const highOk  = quote.high[i]  != null;
    const lowOk   = quote.low[i]   != null;
    const adjOk   = !hasAdj || adjclose![i] != null;
    if (closeOk && openOk && highOk && lowOk && adjOk) {
      validIndices.push(i);
    }
  }

  if (validIndices.length === 0) {
    console.warn(`[Yahoo] 유효한 가격 데이터 없음`);
    return null;
  }

  const adjO: number[] = [];
  const adjH: number[] = [];
  const adjL: number[] = [];
  const adjC: number[] = [];
  const adjV: number[] = [];

  for (const i of validIndices) {
    const rawClose = quote.close[i]!;

    if (hasAdj && adjclose![i] != null) {
      // ── 수정주가 역산 ──────────────────────────────────────────
      // ratio: 1보다 작으면 분할/배당락이 발생했음을 의미
      const ratio = rawClose > 0 ? adjclose![i]! / rawClose : 1;

      adjO.push(quote.open[i]!  * ratio);
      adjH.push(quote.high[i]!  * ratio);
      adjL.push(quote.low[i]!   * ratio);
      adjC.push(adjclose![i]!);
      // 거래대금(Price × Volume)이 보존되도록 거래량을 역방향으로 스케일
      adjV.push(ratio > 0 ? Math.round((quote.volume[i] ?? 0) / ratio) : (quote.volume[i] ?? 0));
    } else {
      // adjclose 없으면 명목가 그대로 (fallback)
      adjO.push(quote.open[i]!);
      adjH.push(quote.high[i]!);
      adjL.push(quote.low[i]!);
      adjC.push(rawClose);
      adjV.push(quote.volume[i] ?? 0);
    }
  }

  return {
    t: validIndices.map(i => timestamps[i]),
    o: adjO,
    h: adjH,
    l: adjL,
    c: adjC,
    v: adjV,
    s: 'ok',
    adjusted: hasAdj,
    adjustmentBasis: hasAdj ? 'adjclose' : 'raw_close',
  };
}

// ── 메인 fetch 함수 (프록시 자동 전환) ─────────────────────────

async function fetchWithProxy(yahooUrl: string, symbol: string): Promise<YahooChartResponse | null> {
  for (let i = 0; i < CORS_PROXIES.length; i++) {
    const proxyFn = CORS_PROXIES[i];
    const proxiedUrl = proxyFn(yahooUrl);
    const proxyName = ['allorigins', 'corsproxy.io', 'cors.sh', 'cors.x2u', 'thingproxy'][i];

    try {
      console.log(`[Yahoo] ${symbol}: 프록시 ${proxyName} 시도 중...`);

      const controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), 5000);

      const headers: Record<string, string> = {
        'Accept': 'application/json',
      };

      // cors.sh는 API key 불필요 (무료)
      if (proxyName === 'cors.sh') {
        headers['x-cors-api-key'] = 'temp_free';
      }

      const res = await fetch(proxiedUrl, {
        signal: controller.signal,
        headers,
      });

      clearTimeout(timeout);

      if (!res.ok) {
        console.warn(`[Yahoo] ${symbol}: ${proxyName} → HTTP ${res.status}`);
        continue;
      }

      const text = await res.text();

      // 가끔 프록시가 HTML을 반환하는 경우 체크
      if (text.startsWith('<') || text.startsWith('<!')) {
        console.warn(`[Yahoo] ${symbol}: ${proxyName} → HTML 반환 (프록시 에러 페이지)`);
        continue;
      }

      const data = JSON.parse(text) as YahooChartResponse;

      if (data.chart && data.chart.result) {
        console.log(`[Yahoo] ✅ ${symbol}: ${proxyName} 성공`);
        return data;
      }

      console.warn(`[Yahoo] ${symbol}: ${proxyName} → 유효하지 않은 응답 구조`);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : String(err);
      if (msg.includes('abort')) {
        console.warn(`[Yahoo] ${symbol}: ${proxyName} → 타임아웃`);
      } else {
        console.warn(`[Yahoo] ${symbol}: ${proxyName} → ${msg}`);
      }
    }
  }

  return null;
}

async function fetchFromBackendProxy(
  symbol: string,
  interval: '1d' | '1wk' | '1mo',
  rangeParam: '1y' | '2y' | '5y' | '10y' | 'max',
): Promise<StockCandle | null> {
  try {
    const base = resolveBackendBaseUrl();
    const path = `/api/yahoo/candles?symbol=${encodeURIComponent(symbol)}&interval=${interval}&range_param=${rangeParam}`;
    const url = base ? `${base}${path}` : path;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 12000);
    const res = await fetch(url, { signal: controller.signal });
    clearTimeout(timeout);
    if (!res.ok) return null;
    const data = await res.json() as StockCandle;
    if (!data || !Array.isArray(data.c) || data.c.length === 0) return null;
    return data;
  } catch {
    return null;
  }
}

// ── 공개 API ────────────────────────────────────────────────────

/**
 * Yahoo Finance에서 주가 히스토리 데이터를 가져옵니다.
 * 장기 학습을 위해 최대한 긴 일봉 시계열을 우선 확보한다.
 * 시도 순서: 10년 일봉 → 5년 일봉 → 2년 일봉 → 5년 주봉 → range='max' 월봉
 * 반환: StockCandle (Finnhub 호환)
 */
export async function fetchYahooCandles(symbol: string): Promise<StockCandle | null> {
  const sym = symbol.trim().toUpperCase();
  const nowMs = Date.now();
  const cacheHit = candleCache.get(sym);
  if (cacheHit) {
    const ttl = cacheHit.data ? CANDLE_CACHE_TTL_MS : FAILED_CACHE_TTL_MS;
    if (nowMs - cacheHit.ts < ttl) {
      return cacheHit.data;
    }
  }

  console.log(`\n[Yahoo] ════════ ${sym} 캔들 데이터 수집 시작 ════════`);

  // 로컬 백엔드가 켜져 있으면 먼저 사용해 프록시 지연을 회피한다.
  const backendTry = await fetchFromBackendProxy(sym, '1d', '10y')
    ?? await fetchFromBackendProxy(sym, '1d', '5y')
    ?? await fetchFromBackendProxy(sym, '1d', '2y')
    ?? await fetchFromBackendProxy(sym, '1wk', '5y')
    ?? await fetchFromBackendProxy(sym, '1mo', 'max');
  if (backendTry) {
    console.log(`[Yahoo] ✅ ${sym}: 백엔드 우선 경로 성공 (${backendTry.c.length} bars)`);
    candleCache.set(sym, { ts: nowMs, data: backendTry });
    return backendTry;
  }
  if (IS_NODE_RUNTIME) {
    // CLI/Node 환경에서는 CORS 프록시가 거의 의미 없으므로 불필요 지연을 피한다.
    candleCache.set(sym, { ts: nowMs, data: null });
    return null;
  }

  const now = Math.floor(Date.now() / 1000);

  // 시도 1: 10년치 일봉
  const tenYearsAgo = now - 10 * 365 * 24 * 3600;
  const url1 = buildYahooChartUrl(sym, '1d', undefined, tenYearsAgo, now);
  console.log(`[Yahoo] ${sym}: 시도 1 — 10년 일봉 (period1=${tenYearsAgo}, period2=${now})`);

  const resp1 = await fetchWithProxy(url1, sym);
  if (resp1) {
    const candle = parseYahooResponse(resp1);
    if (candle && candle.c.length > 0) {
      logCandleResult(sym, candle, '10년 일봉');
      candleCache.set(sym, { ts: nowMs, data: candle });
      return candle;
    }
  }

  // 시도 2: range='5y' 일봉
  const url2 = buildYahooChartUrl(sym, '1d', '5y');
  console.log(`[Yahoo] ${sym}: 시도 2 — range=5y 일봉`);

  const resp2 = await fetchWithProxy(url2, sym);
  if (resp2) {
    const candle = parseYahooResponse(resp2);
    if (candle && candle.c.length > 0) {
      logCandleResult(sym, candle, '5년 일봉');
      candleCache.set(sym, { ts: nowMs, data: candle });
      return candle;
    }
  }

  // 시도 3: 2년치 일봉 (fallback)
  const twoYearsAgo = now - 2 * 365 * 24 * 3600;
  const url3 = buildYahooChartUrl(sym, '1d', undefined, twoYearsAgo, now);
  console.log(`[Yahoo] ${sym}: 시도 3 — 2년 일봉 (period1=${twoYearsAgo}, period2=${now})`);

  const resp3 = await fetchWithProxy(url3, sym);
  if (resp3) {
    const candle = parseYahooResponse(resp3);
    if (candle && candle.c.length > 0) {
      logCandleResult(sym, candle, '2년 일봉');
      candleCache.set(sym, { ts: nowMs, data: candle });
      return candle;
    }
  }

  // 시도 4: range='5y' 주봉
  const url4 = buildYahooChartUrl(sym, '1wk', '5y');
  console.log(`[Yahoo] ${sym}: 시도 4 — range=5y 주봉`);

  const resp4 = await fetchWithProxy(url4, sym);
  if (resp4) {
    const candle = parseYahooResponse(resp4);
    if (candle && candle.c.length > 0) {
      logCandleResult(sym, candle, '5년 주봉');
      candleCache.set(sym, { ts: nowMs, data: candle });
      return candle;
    }
  }

  // 시도 5: range='max' 월봉 (최후 수단)
  const url5 = buildYahooChartUrl(sym, '1mo', 'max');
  console.log(`[Yahoo] ${sym}: 시도 5 — range=max 월봉`);

  const resp5 = await fetchWithProxy(url5, sym);
  if (resp5) {
    const candle = parseYahooResponse(resp5);
    if (candle && candle.c.length > 0) {
      logCandleResult(sym, candle, '전체 월봉');
      candleCache.set(sym, { ts: nowMs, data: candle });
      return candle;
    }
  }

  console.error(`[Yahoo] ❌ ${sym}: 모든 캔들 요청 실패`);
  const backendFallback = await fetchFromBackendProxy(sym, '1d', '10y')
    ?? await fetchFromBackendProxy(sym, '1d', '5y')
    ?? await fetchFromBackendProxy(sym, '1d', '2y')
    ?? await fetchFromBackendProxy(sym, '1wk', '5y')
    ?? await fetchFromBackendProxy(sym, '1mo', 'max');
  if (backendFallback) {
    console.log(`[Yahoo] ✅ ${sym}: 백엔드 캔들 폴백 성공 (${backendFallback.c.length} bars)`);
    candleCache.set(sym, { ts: nowMs, data: backendFallback });
    return backendFallback;
  }
  candleCache.set(sym, { ts: nowMs, data: null });
  return null;
}

function logCandleResult(symbol: string, candle: StockCandle, desc: string): void {
  const firstDate = new Date(candle.t[0] * 1000).toLocaleDateString('ko-KR');
  const lastDate = new Date(candle.t[candle.t.length - 1] * 1000).toLocaleDateString('ko-KR');
  console.log(`[Yahoo] ✅ ${symbol}: ${desc} — ${candle.c.length}개 캔들 (${firstDate} ~ ${lastDate})`);
  console.log(`[Yahoo]   최종 종가: $${candle.c[candle.c.length - 1]?.toFixed(2)}`);
  console.log(`[Yahoo]   최고가: $${Math.max(...candle.h).toFixed(2)}, 최저가: $${Math.min(...candle.l).toFixed(2)}`);
}

/**
 * Yahoo Finance에서 종목 기본 정보(meta)도 함께 가져옵니다.
 */
export async function fetchYahooQuoteAndCandles(symbol: string): Promise<{
  candle: StockCandle | null;
  meta: {
    currency: string;
    regularMarketPrice: number;
    previousClose: number;
  } | null;
}> {
  const now = Math.floor(Date.now() / 1000);
  const twoYearsAgo = now - 2 * 365 * 24 * 3600;
  const url = buildYahooChartUrl(symbol, '1d', undefined, twoYearsAgo, now);

  const resp = await fetchWithProxy(url, symbol);
  if (!resp || !resp.chart.result?.[0]) {
    return { candle: null, meta: null };
  }

  const result = resp.chart.result[0];
  const candle = parseYahooResponse(resp);
  const meta = {
    currency: result.meta.currency,
    regularMarketPrice: result.meta.regularMarketPrice,
    previousClose: result.meta.previousClose,
  };

  return { candle, meta };
}

/** 스냅샷용: 가벼운 range로 현재가·전일종가만 조회 */
export async function fetchYahooMetaQuick(symbol: string): Promise<{
  price: number;
  previousClose: number;
  currency: string;
} | null> {
  const url = buildYahooChartUrl(symbol, '1d', '5d');
  const resp = await fetchWithProxy(url, symbol);
  if (!resp?.chart.result?.[0]?.meta) return null;
  const m = resp.chart.result[0].meta;
  return {
    price: m.regularMarketPrice,
    previousClose: m.previousClose ?? m.chartPreviousClose,
    currency: m.currency,
  };
}

/** 일간 종가 시계열 (상관·커플링 계산용) */
export async function fetchYahooDailyCloses(
  symbol: string,
  range: '3mo' | '6mo' | '1y' = '3mo',
): Promise<number[] | null> {
  const url = buildYahooChartUrl(symbol, '1d', range);
  const resp = await fetchWithProxy(url, symbol);
  if (!resp) return null;
  const candle = parseYahooResponse(resp);
  return candle && candle.c.length > 0 ? candle.c : null;
}
