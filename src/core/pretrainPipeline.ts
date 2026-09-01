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

// ── Default pre-train config ─────────────────────────────────────

export const DEFAULT_PRETRAIN_CONFIG: PretrainConfig = {
  tickers: [],
  episodes: 80,
  learningRate: DEFAULT_CONFIG.learningRate,
  discountFactor: DEFAULT_CONFIG.discountFactor,
  epsilon: DEFAULT_CONFIG.epsilon,
  epsilonDecay: DEFAULT_CONFIG.epsilonDecay,
  minEpsilon: DEFAULT_CONFIG.minEpsilon,
  mergeStrategy: 'sequential',
  optimizeWeights: true,
  modelName: 'default',
  marketRegion: 'us',
  engine: 'tabular',
  allowLlmDuringTraining: false,
};

const MAX_TRAINING_CANDLES = 900;
const MAX_SECTOR_TICKERS_PER_MODEL = 8;

// ── Progress helper ──────────────────────────────────────────────

function makeProgress(
  partial: Partial<PretrainProgress>,
): PretrainProgress {
  return {
    phase: 'idle',
    currentTicker: '',
    tickerIndex: 0,
    totalTickers: 0,
    tickerProgress: 0,
    overallProgress: 0,
    message: '',
    ...partial,
  };
}

// ── Data fetching with retry ─────────────────────────────────────

async function fetchCandlesForTicker(
  ticker: string,
  onProgress: (p: PretrainProgress) => void,
  tickerIndex: number,
  totalTickers: number,
): Promise<StockCandle | null> {
  onProgress(makeProgress({
    phase: 'fetching',
    currentTicker: ticker,
    tickerIndex,
    totalTickers,
    tickerProgress: 0,
    overallProgress: Math.round((tickerIndex / totalTickers) * 100),
    message: `${ticker} 캔들 데이터 수집 중...`,
  }));

  try {
    const candles = await fetchYahooCandles(ticker);

    if (!candles || candles.c.length < 30) {
      console.warn(`[Pretrain] ${ticker}: 캔들 데이터 부족 (${candles?.c.length ?? 0}개)`);
      return null;
    }

    const trimmed = trimCandlesForTraining(candles);
    console.log(
      `[Pretrain] ${ticker}: ${candles.c.length}개 수집 / 학습 입력 ${trimmed.c.length}개`,
    );
    return trimmed;
  } catch (e) {
    console.error(`[Pretrain] ${ticker} 데이터 수집 실패:`, e);
    return null;
  }
}

function trimCandlesForTraining(candles: StockCandle): StockCandle {
  const n = candles.c.length;
  if (n <= MAX_TRAINING_CANDLES) return candles;
  const from = n - MAX_TRAINING_CANDLES;
  return {
    ...candles,
    t: candles.t.slice(from),
    o: candles.o.slice(from),
    h: candles.h.slice(from),
    l: candles.l.slice(from),
    c: candles.c.slice(from),
    v: candles.v.slice(from),
  };
}

// ── Sequential training strategy ─────────────────────────────────

async function trainSequential(
  tickerCandles: Map<string, StockCandle>,
  config: PretrainConfig,
  onProgress: (p: PretrainProgress) => void,
): Promise<{ state: QTableState; perTickerStats: PerTickerStat[]; deepQState?: DeepQModelState }> {
  const tickers = Array.from(tickerCandles.keys());
  let currentState: QTableState | undefined;
  const perTickerStats: PerTickerStat[] = [];
  let latestDeepQState: DeepQModelState | undefined;

  for (let i = 0; i < tickers.length; i++) {
    const ticker = tickers[i];
    const candles = tickerCandles.get(ticker)!;

    onProgress(makeProgress({
      phase: 'training',
      currentTicker: ticker,
      tickerIndex: i,
      totalTickers: tickers.length,
      tickerProgress: 0,
      overallProgress: Math.round(((i + 0.5) / tickers.length) * 100),
      message: `${ticker} 학습 중 (${i + 1}/${tickers.length})... [sequential]`,
    }));

    const trained = await trainSingleTicker(ticker, candles, config, currentState);
    currentState = trained.state;
    perTickerStats.push(trained.stat);
    if (trained.deepQState) latestDeepQState = trained.deepQState;

    // Rate limit between API calls
    await delay(300);
  }

  return { state: currentState!, perTickerStats, deepQState: latestDeepQState };
}

// ── Weighted average training strategy ───────────────────────────

async function trainWeightedAverage(
  tickerCandles: Map<string, StockCandle>,
  config: PretrainConfig,
  onProgress: (p: PretrainProgress) => void,
): Promise<{ state: QTableState; perTickerStats: PerTickerStat[]; deepQState?: DeepQModelState }> {
  const tickers = Array.from(tickerCandles.keys());
  const individualStates: Array<{ state: QTableState; weight: number }> = [];
  const perTickerStats: PerTickerStat[] = [];
  let latestDeepQState: DeepQModelState | undefined;

  for (let i = 0; i < tickers.length; i++) {
    const ticker = tickers[i];
    const candles = tickerCandles.get(ticker)!;

    onProgress(makeProgress({
      phase: 'training',
      currentTicker: ticker,
      tickerIndex: i,
      totalTickers: tickers.length,
      tickerProgress: 0,
      overallProgress: Math.round(((i + 0.5) / tickers.length) * 100),
      message: `${ticker} 독립 학습 중 (${i + 1}/${tickers.length})... [weighted_average]`,
    }));

    const trained = await trainSingleTicker(ticker, candles, config);
    individualStates.push({ state: trained.state, weight: candles.c.length });
    perTickerStats.push(trained.stat);
    if (trained.deepQState) latestDeepQState = trained.deepQState;
  }

  // Merge all individual states
  onProgress(makeProgress({
    phase: 'merging',
    currentTicker: '',
    tickerIndex: tickers.length,
    totalTickers: tickers.length,
    overallProgress: 90,
    message: `${tickers.length}개 에이전트 Q-테이블 병합 중...`,
  }));

  const totalWeight = individualStates.reduce((sum, s) => sum + s.weight, 0);
  const baseAgent = QLearningAgent.fromState(individualStates[0].state);

  for (let i = 1; i < individualStates.length; i++) {
    const relativeWeight = individualStates[i].weight / totalWeight * individualStates.length;
    baseAgent.mergeFrom(individualStates[i].state, relativeWeight);
  }

  return { state: baseAgent.exportState(), perTickerStats, deepQState: latestDeepQState };
}

interface WeightOptimizationResult {
  signalWeights: SignalWeightProfile;
  dynamicPriorityProfile: DynamicPriorityProfile;
  report?: DynamicPriorityOptimizationReport;
}

function benchmarkTickerForRegion(region: MarketRegion | undefined): string {
  return region === 'kr' ? '^KS11' : 'SPY';
}

/** 매크로 스냅샷 없이 벤치마크 종가만으로 레짐 프록시 (학습용) */
function technicalRegimeProxyFromBenchmark(closes: number[], idx: number): TechnicalMarketRegime {
  if (idx < 30 || closes.length < 30) return 'unknown';
  const mom = calcMomentum(closes, idx, 20);
  const vol = calcRealizedVol(closes, idx, 20);
  if (vol > 0.038 || (mom < -3.5 && vol > 0.03)) return 'panic';
  if (mom < -0.8 && vol > 0.024) return 'stagflation';
  if (mom > 0.45 && vol < 0.019) return 'goldilocks';
  return 'inflation';
}

function clampNum(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

function quantile(sorted: number[], q: number): number {
  if (sorted.length === 0) return 0;
  const idx = Math.max(0, Math.min(sorted.length - 1, Math.floor((sorted.length - 1) * q)));
  return sorted[idx];
}

interface WalkForwardSplit {
  trainStart: number;
  trainEnd: number;
  testStart: number;
  testEnd: number;
}

interface ObjectiveStats {
  objective: number;
  avg: number;
  sharpe: number;
  mdd: number;
  cvar95: number;
  hitRate: number;
  samples: number;
}

function buildWalkForwardSplits(
  n: number,
  startIdx: number,
  minTrain = 180,
  testWindow = 70,
  step = 40,
): WalkForwardSplit[] {
  const splits: WalkForwardSplit[] = [];
  const usable = Math.max(0, n - 6 - startIdx);
  if (usable < 80) return splits;

  const effTrain = Math.min(minTrain, Math.max(80, Math.floor(usable * 0.6)));
  const effTest = Math.min(testWindow, Math.max(25, Math.floor((usable - effTrain) * 0.7)));
  const effStep = Math.max(12, Math.min(step, Math.floor(effTest * 0.7)));

  let trainStart = startIdx;
  let trainEnd = trainStart + effTrain;
  while (trainEnd + effTest < n - 6) {
    splits.push({
      trainStart,
      trainEnd,
      testStart: trainEnd,
      testEnd: trainEnd + effTest,
    });
    trainStart += effStep;
    trainEnd += effStep;
  }
  if (splits.length === 0 && startIdx + 90 < n - 6) {
    const testStart = Math.max(startIdx + 60, n - 6 - 35);
    splits.push({
      trainStart: startIdx,
      trainEnd: testStart,
      testStart,
      testEnd: n - 6,
    });
  }
  return splits;
}

function objectiveFromPnl(
  rawPnlSeries: number[],
  turnoverSeries: number[],
  marketRetSeries: number[],
): ObjectiveStats {
  if (rawPnlSeries.length < 50) {
    return { objective: -1e9, avg: 0, sharpe: 0, mdd: 1, cvar95: -1, hitRate: 0, samples: rawPnlSeries.length };
  }

  const netPnlSeries: number[] = [];
  for (let i = 0; i < rawPnlSeries.length; i++) {
    const turnover = turnoverSeries[i] ?? 0;
    const marketRet = marketRetSeries[i] ?? 0;
    const slipFee = turnover * 0.0018; // 왕복 18bps baseline
    const stressFee = turnover * Math.max(0, -marketRet) * 0.7;
    netPnlSeries.push(rawPnlSeries[i] - slipFee - stressFee);
  }

  const avg = netPnlSeries.reduce((a, b) => a + b, 0) / netPnlSeries.length;
  const variance = netPnlSeries.reduce((s, r) => s + (r - avg) ** 2, 0) / netPnlSeries.length;
  const std = Math.sqrt(variance);
  const sharpe = std > 1e-8 ? avg / std : 0;

  let equity = 1;
  let peak = 1;
  let mdd = 0;
  for (const r of netPnlSeries) {
    equity *= (1 + r);
    peak = Math.max(peak, equity);
    mdd = Math.max(mdd, (peak - equity) / peak);
  }

  const sorted = [...netPnlSeries].sort((a, b) => a - b);
  const var95 = quantile(sorted, 0.05);
  const leftTail = sorted.filter((r) => r <= var95);
  const cvar95 = leftTail.length > 0
    ? leftTail.reduce((a, b) => a + b, 0) / leftTail.length
    : var95;
  const hitRate = netPnlSeries.filter((r) => r > 0).length / netPnlSeries.length;
  const avgTurnover = turnoverSeries.reduce((a, b) => a + b, 0) / turnoverSeries.length;

  // 기대수익 + 샤프 + 적중률 - MDD - 꼬리위험(CVaR) - 과도한 turnover
  const objective = avg * 250 + sharpe * 0.9 + hitRate * 0.25 - mdd * 1.35 - Math.abs(cvar95) * 4.0 - avgTurnover * 0.08;
  return {
    objective,
    avg,
    sharpe,
    mdd,
    cvar95,
    hitRate,
    samples: rawPnlSeries.length,
  };
}

function evaluateFactorModelCandidate(
  tickerCandles: Map<string, StockCandle>,
  tuning: FactorModelTuning,
  benchmark: StockCandle | null,
): ObjectiveStats {
  const bm = benchmark?.c ?? [];
  const pnlSeries: number[] = [];
  const turnoverSeries: number[] = [];
  const marketRetSeries: number[] = [];
  const norm = normalizeFactorModelTuning(tuning);
  const buyT = norm.masterBuyThreshold;
  const sellT = norm.masterSellThreshold;

  for (const [, candles] of tickerCandles.entries()) {
    const closes = candles.c;
    if (closes.length < 170) continue;
    const splits = buildWalkForwardSplits(closes.length, 140);
    for (const split of splits) {
      let prevPosition = 0;
      for (let i = Math.max(140, split.testStart); i < Math.min(split.testEnd, closes.length - 6); i++) {
        const feat = extractFeatures(candles, i);
        if (!feat) continue;
        const bIdx = Math.min(i, Math.max(0, bm.length - 1));
        const regime = bm.length >= 40 ? technicalRegimeProxyFromBenchmark(bm, bIdx) : 'unknown';
        const factors = calcFactorModelScores(feat, candles, i, regime, norm);
        const future5d = (closes[i + 5] - closes[i]) / closes[i];
        const position = factors.master >= buyT ? 1 : factors.master <= sellT ? -1 : 0;
        const benchFuture5d = bm.length > i + 5 && bm[i] > 0 ? (bm[i + 5] - bm[i]) / bm[i] : 0;
        pnlSeries.push(position * future5d);
        turnoverSeries.push(Math.abs(position - prevPosition));
        marketRetSeries.push(benchFuture5d);
        prevPosition = position;
      }
    }
  }

  return objectiveFromPnl(pnlSeries, turnoverSeries, marketRetSeries);
}

function mutateRegimeRow(w: FactorRegimeWeights, temp: number): FactorRegimeWeights {
  const jitter = () => 1 + (Math.random() * 2 - 1) * temp;
  return normalizeRegimeWeights({
    trend: Math.max(0.02, w.trend * jitter()),
    momentum: Math.max(0.02, w.momentum * jitter()),
    volatility: Math.max(0.02, w.volatility * jitter()),
    volume: Math.max(0.02, w.volume * jitter()),
    meanReversion: Math.max(0.02, w.meanReversion * jitter()),
  });
}

function mutateFactorModelTuning(base: FactorModelTuning, temp: number): FactorModelTuning {
  const jitterTh = (v: number, lo: number, hi: number) =>
    clampNum(v + (Math.random() * 2 - 1) * temp * 5, lo, hi);
  let buy = jitterTh(base.masterBuyThreshold, 66, 84);
  let sell = jitterTh(base.masterSellThreshold, 16, 38);
  if (buy - sell < 24) {
    const mid = (buy + sell) / 2;
    buy = clampNum(mid + 15, 68, 86);
    sell = clampNum(mid - 15, 14, 36);
  }

  let scales = base.scales;
  if (Math.random() < 0.4) {
    const sj = () => clampNum(1 + (Math.random() * 2 - 1) * temp * 1.1, 0.82, 1.18);
    scales = {
      trend: sj(),
      momentum: sj(),
      volatility: sj(),
      volume: sj(),
      meanReversion: sj(),
    };
  }

  return {
    goldilocks: mutateRegimeRow(base.goldilocks, temp),
    riskOff: mutateRegimeRow(base.riskOff, temp),
    inflation: mutateRegimeRow(base.inflation, temp),
    unknown: mutateRegimeRow(base.unknown, temp),
    masterBuyThreshold: buy,
    masterSellThreshold: sell,
    scales,
  };
}

async function optimizeFactorModelTuning(
  tickerCandles: Map<string, StockCandle>,
  marketRegion: MarketRegion | undefined,
  onProgress: (p: PretrainProgress) => void,
): Promise<{ tuning: FactorModelTuning; report?: DynamicPriorityOptimizationReport }> {
  onProgress(makeProgress({
    phase: 'optimizing',
    overallProgress: 96,
    message: '5팩터 레짐 가중·임계값 최적화 중...',
  }));

  const benchTicker = benchmarkTickerForRegion(marketRegion);
  const benchmark = await fetchYahooCandles(benchTicker).catch(() => null);

  let best = normalizeFactorModelTuning(DEFAULT_FACTOR_MODEL_TUNING);
  const baseStats = evaluateFactorModelCandidate(tickerCandles, best, benchmark);
  let bestStats = baseStats;
  let bestObj = baseStats.objective;
  let objSum = bestObj;
  const trials = 48;

  for (let t = 0; t < trials; t++) {
    const temperature = 0.28 - (t / trials) * 0.18;
    const candidate = mutateFactorModelTuning(best, Math.max(0.07, temperature));
    const stats = evaluateFactorModelCandidate(tickerCandles, candidate, benchmark);
    const obj = stats.objective;
    objSum += obj;
    if (obj > bestObj) {
      bestObj = obj;
      bestStats = stats;
      best = normalizeFactorModelTuning(candidate);
    }
  }

  const report: DynamicPriorityOptimizationReport = {
    trials,
    bestScore: bestObj,
    avgScore: objSum / (trials + 1),
    bestProfileSummary: `WF bench=${benchTicker} buy>${best.masterBuyThreshold.toFixed(0)} sell<${best.masterSellThreshold.toFixed(0)} | obj Δ ${(bestObj - baseStats.objective).toFixed(3)} | sharpe ${bestStats.sharpe.toFixed(2)} mdd ${(bestStats.mdd * 100).toFixed(1)}% cvar ${(bestStats.cvar95 * 100).toFixed(2)}% n=${bestStats.samples}`,
  };

  return { tuning: best, report };
}

function sectorBenchmarkTicker(sectorId: SectorId | null): string {
  const map: Record<SectorId, string> = {
    technology: 'XLK',
    healthcare: 'XLV',
    financials: 'XLF',
    consumer_discretionary: 'XLY',
    consumer_staples: 'XLP',
    energy: 'XLE',
    industrials: 'XLI',
    materials: 'XLB',
    real_estate: 'XLRE',
    communication: 'XLC',
    utilities: 'XLU',
  };
  return sectorId ? map[sectorId] : 'SPY';
}

function calcMomentum(closes: number[], idx: number, lookback = 20): number {
  if (idx < lookback || closes[idx - lookback] === 0) return 0;
  return ((closes[idx] - closes[idx - lookback]) / closes[idx - lookback]) * 100;
}

function calcRealizedVol(closes: number[], idx: number, lookback = 20): number {
  if (idx < lookback + 1) return 0;
  const rets: number[] = [];
  for (let i = idx - lookback + 1; i <= idx; i++) {
    if (closes[i - 1] === 0) continue;
    rets.push((closes[i] - closes[i - 1]) / closes[i - 1]);
  }
  if (rets.length === 0) return 0;
  const mean = rets.reduce((a, b) => a + b, 0) / rets.length;
  const variance = rets.reduce((s, r) => s + (r - mean) ** 2, 0) / rets.length;
  return Math.sqrt(variance);
}

function buildMarketContextAt(
  idx: number,
  benchmark: StockCandle | null,
  sectorBench: StockCandle | null,
): MarketContextInput {
  const bm = benchmark?.c ?? [];
  const sm = sectorBench?.c ?? [];
  const bIdx = Math.min(idx, Math.max(0, bm.length - 1));
  const sIdx = Math.min(idx, Math.max(0, sm.length - 1));
  const benchmarkMomentum20 = bm.length > 0 ? calcMomentum(bm, bIdx, 20) : 0;
  const sectorMomentum20 = sm.length > 0 ? calcMomentum(sm, sIdx, 20) : benchmarkMomentum20;
  const vol = bm.length > 0 ? calcRealizedVol(bm, bIdx, 20) : 0.015;
  const marketTrend: MarketContextInput['marketTrend'] = benchmarkMomentum20 > 1.5 ? 'bullish' : benchmarkMomentum20 < -1.5 ? 'bearish' : 'neutral';
  const marketVolatility: MarketContextInput['marketVolatility'] = vol > 0.03 ? 'high' : vol < 0.012 ? 'low' : 'normal';
  const riskSentiment: MarketContextInput['riskSentiment'] =
    marketTrend === 'bearish' && marketVolatility === 'high'
      ? 'risk_off'
      : marketTrend === 'bullish' && marketVolatility !== 'high'
        ? 'risk_on'
        : 'neutral';

  return {
    marketTrend,
    marketVolatility,
    riskSentiment,
    benchmarkMomentum20,
    sectorMomentum20,
    sectorRelativeStrength: sectorMomentum20 - benchmarkMomentum20,
  };
}

function mutateSignalWeights(base: SignalWeightProfile, scale = 0.2): SignalWeightProfile {
  const out = { ...base };
  (Object.keys(out) as Array<keyof SignalWeightProfile>).forEach((k) => {
    const noise = 1 + (Math.random() * 2 - 1) * scale;
    out[k] = Math.max(1, Math.round(out[k] * noise * 10) / 10);
  });
  return out;
}

function mutateDynamicProfile(base: DynamicPriorityProfile, scale = 0.2): DynamicPriorityProfile {
  const jitter = (v: number) => Math.max(0.6, Math.min(1.6, v * (1 + (Math.random() * 2 - 1) * scale)));
  const signalKeyMultiplier: DynamicPriorityProfile['signalKeyMultiplier'] = {};
  const keys: Array<keyof SignalWeightProfile> = [
    'sma_5_20', 'sma_20_60', 'sma_60_120', 'maAlignment', 'rsi', 'macd', 'bollinger', 'stochastic',
    'atr', 'obv', 'volume', 'adx', 'candlePattern', 'rlDecision', 'rlSynergy',
  ];
  for (const k of keys) {
    const baseVal = base.signalKeyMultiplier[k] ?? 1;
    signalKeyMultiplier[k] = jitter(baseVal);
  }
  return {
    priorityMultiplier: {
      high: jitter(base.priorityMultiplier.high),
      medium: jitter(base.priorityMultiplier.medium),
      low: jitter(base.priorityMultiplier.low),
    },
    signalKeyMultiplier,
  };
}

function evaluateCandidate(
  tickerCandles: Map<string, StockCandle>,
  signalWeights: SignalWeightProfile,
  dynamicPriorityProfile: DynamicPriorityProfile,
  benchmark: StockCandle | null,
  sectorBenchmarkMap: Map<string, StockCandle | null>,
): ObjectiveStats {
  const pnlSeries: number[] = [];
  const turnoverSeries: number[] = [];
  const marketRetSeries: number[] = [];
  const bm = benchmark?.c ?? [];

  for (const [ticker, candles] of tickerCandles.entries()) {
    const closes = candles.c;
    if (closes.length < 170) continue;
    const sectorBench = sectorBenchmarkMap.get(ticker) ?? null;
    const sm = sectorBench?.c ?? [];

    const splits = buildWalkForwardSplits(closes.length, 140);
    for (const split of splits) {
      let prevPosition = 0;
      for (let i = Math.max(140, split.testStart); i < Math.min(split.testEnd, closes.length - 6); i++) {
        const feat = extractFeatures(candles, i);
        if (!feat) continue;
        const ctx = buildMarketContextAt(i, benchmark, sectorBench);
        const score = scoreFeaturesForBacktest(feat, signalWeights, dynamicPriorityProfile, ctx);
        const future5d = (closes[i + 5] - closes[i]) / closes[i];
        const benchFuture5d = bm.length > i + 5 && bm[i] > 0 ? (bm[i + 5] - bm[i]) / bm[i] : 0;
        const sectorFuture5d = sm.length > i + 5 && sm[i] > 0 ? (sm[i + 5] - sm[i]) / sm[i] : benchFuture5d;
        const rsFuture = sectorFuture5d - benchFuture5d;

        let buyT = 62;
        let sellT = 38;
        if (ctx.sectorRelativeStrength > 2) buyT -= 2;
        if (ctx.sectorRelativeStrength < -2) buyT += 2;
        if (ctx.marketVolatility === 'high') {
          buyT += 2;
          sellT -= 2;
        }
        const position = score >= buyT ? 1 : score <= sellT ? -1 : 0;

        // 섹터 상대모멘텀 보정: 같은 방향이면 강화, 반대면 약화
        const rsAdj = position !== 0 ? Math.max(-0.003, Math.min(0.003, position * rsFuture * 0.25)) : 0;
        const stepPnl = position * future5d + rsAdj;
        pnlSeries.push(stepPnl);
        turnoverSeries.push(Math.abs(position - prevPosition));
        marketRetSeries.push(benchFuture5d);
        prevPosition = position;
      }
    }
  }

  return objectiveFromPnl(pnlSeries, turnoverSeries, marketRetSeries);
}

async function optimizeSignalWeights(
  tickerCandles: Map<string, StockCandle>,
  currentWeights: SignalWeightProfile,
  sectorId: SectorId | null,
  marketRegion: MarketRegion | undefined,
  onProgress: (p: PretrainProgress) => void,
): Promise<WeightOptimizationResult> {
  onProgress(makeProgress({
    phase: 'optimizing',
    overallProgress: 95,
    message: '시그널 가중치 최적화 중...',
  }));

  // 거시/섹터 벤치마크 확보 (US: SPY, KR: ^KS11)
  const benchmark = await fetchYahooCandles(benchmarkTickerForRegion(marketRegion)).catch(() => null);
  const sectorBenchTicker = sectorBenchmarkTicker(sectorId);
  const sharedSectorBench = await fetchYahooCandles(sectorBenchTicker).catch(() => null);
  const sectorBenchmarkMap = new Map<string, StockCandle | null>();
  for (const t of tickerCandles.keys()) {
    const detectedSector = findSectorForTicker(t) ?? sectorId;
    if (!detectedSector) {
      sectorBenchmarkMap.set(t, sharedSectorBench);
      continue;
    }
    const etfTicker = sectorBenchmarkTicker(detectedSector);
    if (etfTicker === sectorBenchTicker) {
      sectorBenchmarkMap.set(t, sharedSectorBench);
    } else {
      const etf = await fetchYahooCandles(etfTicker).catch(() => null);
      sectorBenchmarkMap.set(t, etf);
    }
  }

  const trials = 60;
  let bestWeights = { ...currentWeights };
  let bestProfile: DynamicPriorityProfile = {
    priorityMultiplier: { ...DEFAULT_DYNAMIC_PRIORITY_PROFILE.priorityMultiplier },
    signalKeyMultiplier: { ...DEFAULT_DYNAMIC_PRIORITY_PROFILE.signalKeyMultiplier },
  };
  const baseStats = evaluateCandidate(tickerCandles, bestWeights, bestProfile, benchmark, sectorBenchmarkMap);
  let bestStats = baseStats;
  let bestObj = baseStats.objective;
  let objSum = bestObj;

  for (let t = 0; t < trials; t++) {
    const temperature = 0.25 - (t / trials) * 0.15; // 점진적 탐색 축소
    const candidateWeights = mutateSignalWeights(bestWeights, Math.max(0.08, temperature));
    const candidateProfile = mutateDynamicProfile(bestProfile, Math.max(0.08, temperature));
    const stats = evaluateCandidate(tickerCandles, candidateWeights, candidateProfile, benchmark, sectorBenchmarkMap);
    const obj = stats.objective;
    objSum += obj;
    if (obj > bestObj) {
      bestObj = obj;
      bestStats = stats;
      bestWeights = candidateWeights;
      bestProfile = candidateProfile;
    }
  }

  const report: DynamicPriorityOptimizationReport = {
    trials,
    bestScore: bestObj,
    avgScore: objSum / (trials + 1),
    bestProfileSummary: `WF priority(h:${bestProfile.priorityMultiplier.high.toFixed(2)},m:${bestProfile.priorityMultiplier.medium.toFixed(2)},l:${bestProfile.priorityMultiplier.low.toFixed(2)}) | obj Δ ${(bestObj - baseStats.objective).toFixed(3)} | sharpe ${bestStats.sharpe.toFixed(2)} mdd ${(bestStats.mdd * 100).toFixed(1)}% cvar ${(bestStats.cvar95 * 100).toFixed(2)}% n=${bestStats.samples}`,
  };

  return {
    signalWeights: bestWeights,
    dynamicPriorityProfile: bestProfile,
    report,
  };
}

// ── Main pipeline entry point ────────────────────────────────────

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

interface TrainTickerOutput {
  state: QTableState;
  stat: PerTickerStat;
  deepQState?: DeepQModelState;
}

interface PretrainRuntimeOptions {
  persistModel?: boolean;
}

async function trainSingleTicker(
  ticker: string,
  candles: StockCandle,
  config: PretrainConfig,
  existingState?: QTableState,
): Promise<TrainTickerOutput> {
  if ((config.engine ?? 'tabular') === 'deep_q') {
    const exo = config.exogenousByTicker?.[ticker];
    const deep = trainDeepQOnCandles({
      candles,
      episodes: config.episodes,
      exogenous: exo,
      config: config.deepQConfig,
    });
    return {
      state: deep.qTable,
      stat: {
        ticker,
        winRate: deep.trainingResult.winRate,
        sharpe: deep.trainingResult.sharpeRatio,
        maxDrawdown: deep.trainingResult.maxDrawdown,
        avgDrawdown: deep.trainingResult.avgDrawdown,
        calmarRatio: deep.trainingResult.calmarRatio,
        tradesExecuted: deep.trainingResult.tradesExecuted,
        candleCount: candles.c.length,
      },
      deepQState: deep.deepQState,
    };
  }

  const { state, trainingResult } = trainOnCandles(
    candles,
    {
      learningRate: config.learningRate,
      discountFactor: config.discountFactor,
      epsilon: config.epsilon,
      epsilonDecay: config.epsilonDecay,
      minEpsilon: config.minEpsilon,
      episodes: config.episodes,
    },
    existingState,
  );
  return {
    state,
    stat: {
      ticker,
      winRate: trainingResult.winRate,
      sharpe: trainingResult.sharpeRatio,
      maxDrawdown: trainingResult.maxDrawdown,
      avgDrawdown: trainingResult.avgDrawdown,
      calmarRatio: trainingResult.calmarRatio,
      tradesExecuted: trainingResult.tradesExecuted,
      candleCount: candles.c.length,
    },
  };
}

export async function runPretraining(
  config: PretrainConfig,
  onProgress: (p: PretrainProgress) => void,
  options?: PretrainRuntimeOptions,
): Promise<PretrainedModelData> {
  const { tickers, mergeStrategy, optimizeWeights, modelName } = config;

  if (tickers.length === 0) {
    throw new Error('학습할 티커가 없습니다.');
  }

  console.log(`[Pretrain] ════════ 사전학습 시작 ════════`);
  console.log(`[Pretrain] 티커: ${tickers.join(', ')}`);
  console.log(`[Pretrain] 전략: ${mergeStrategy}, 에피소드: ${config.episodes}`);

  // Phase 1: Fetch candle data for all tickers
  const tickerCandles = new Map<string, StockCandle>();
  const failedTickers: string[] = [];

  for (let i = 0; i < tickers.length; i++) {
    const ticker = tickers[i];
    const candles = await fetchCandlesForTicker(ticker, onProgress, i, tickers.length);

    if (candles) {
      tickerCandles.set(ticker, candles);
    } else {
      failedTickers.push(ticker);
    }

    // Rate limit between API calls
    if (i < tickers.length - 1) await delay(500);
  }

  if (tickerCandles.size === 0) {
    throw new Error('모든 티커의 데이터 수집에 실패했습니다.');
  }

  if (failedTickers.length > 0) {
    console.warn(`[Pretrain] 데이터 수집 실패 티커: ${failedTickers.join(', ')}`);
  }

  // Phase 2: Train Q-Learning agent(s)
  let state: QTableState;
  let perTickerStats: PerTickerStat[];
  let deepQState: DeepQModelState | undefined;

  if (mergeStrategy === 'sequential') {
    ({ state, perTickerStats, deepQState } = await trainSequential(tickerCandles, config, onProgress));
  } else {
    ({ state, perTickerStats, deepQState } = await trainWeightedAverage(tickerCandles, config, onProgress));
  }

  // Phase 3: Optimize signal weights (if requested)
  const optimized = optimizeWeights
    ? await optimizeSignalWeights(
        tickerCandles,
        { ...DEFAULT_SIGNAL_WEIGHTS },
        config.sectorId ?? null,
        config.marketRegion,
        onProgress,
      )
    : {
        signalWeights: { ...DEFAULT_SIGNAL_WEIGHTS },
        dynamicPriorityProfile: { ...DEFAULT_DYNAMIC_PRIORITY_PROFILE },
        report: undefined,
      };

  const factorOptimized = optimizeWeights
    ? await optimizeFactorModelTuning(tickerCandles, config.marketRegion, onProgress)
    : null;

  // Phase 4: Build and save model
  onProgress(makeProgress({
    phase: 'saving',
    overallProgress: 98,
    message: '모델 저장 중...',
  }));

  const avgWinRate = perTickerStats.reduce((s, t) => s + t.winRate, 0) / perTickerStats.length;
  const avgSharpe = perTickerStats.reduce((s, t) => s + t.sharpe, 0) / perTickerStats.length;
  const avgMaxDrawdown = perTickerStats.reduce((s, t) => s + t.maxDrawdown, 0) / perTickerStats.length;
  const avgAvgDrawdown = perTickerStats.reduce((s, t) => s + t.avgDrawdown, 0) / perTickerStats.length;
  const avgCalmarRatio = perTickerStats.reduce((s, t) => s + t.calmarRatio, 0) / perTickerStats.length;
  const avgTradesExecuted = perTickerStats.reduce((s, t) => s + t.tradesExecuted, 0) / perTickerStats.length;

  const now = new Date().toISOString();
  const model: PretrainedModelData = {
    version: '1.0.0',
    createdAt: now,
    updatedAt: now,
    modelName,
    sectorId: config.sectorId ?? null,
    marketRegion: config.marketRegion ?? 'us',
    tickers: Array.from(tickerCandles.keys()),
    trainingStats: {
      totalEpisodes: config.episodes * tickerCandles.size,
      totalTickers: tickerCandles.size,
      avgWinRate,
      avgSharpe,
      avgMaxDrawdown,
      avgAvgDrawdown,
      avgCalmarRatio,
      avgTradesExecuted,
      perTickerStats,
    },
    qTable: state,
    signalWeights: optimized.signalWeights,
    dynamicPriorityProfile: optimized.dynamicPriorityProfile,
    optimizationReport: optimizeWeights ? optimized.report : undefined,
    factorModelTuning: factorOptimized?.tuning,
    factorOptimizationReport: factorOptimized?.report,
    rlConfig: {
      learningRate: config.learningRate,
      discountFactor: config.discountFactor,
      epsilon: config.epsilon,
      epsilonDecay: config.epsilonDecay,
      minEpsilon: config.minEpsilon,
      episodes: config.episodes,
    },
    mergeStrategy,
    engine: config.engine ?? 'tabular',
    deepQState,
  };

  if (options?.persistModel !== false) {
    await saveModel(model);
  }

  onProgress(makeProgress({
    phase: 'complete',
    overallProgress: 100,
    message: `사전학습 완료! ${tickerCandles.size}개 티커, Q-테이블 상태 ${state.entries.length}개`,
  }));

  console.log(`[Pretrain] ════════ 사전학습 완료 ════════`);
  console.log(`[Pretrain] 학습 티커: ${Array.from(tickerCandles.keys()).join(', ')}`);
  console.log(`[Pretrain] Q-테이블 상태 수: ${state.entries.length}`);
  console.log(`[Pretrain] 평균 승률: ${avgWinRate.toFixed(1)}%`);
  console.log(`[Pretrain] 평균 샤프: ${avgSharpe.toFixed(2)}`);

  return model;
}

// ── Incremental training (기존 모델에 티커 추가) ─────────────────

export async function addTickersToModel(
  existingModel: PretrainedModelData,
  newTickers: string[],
  onProgress: (p: PretrainProgress) => void,
): Promise<PretrainedModelData> {
  const tickerCandles = new Map<string, StockCandle>();

  for (let i = 0; i < newTickers.length; i++) {
    const ticker = newTickers[i];
    if (existingModel.tickers.includes(ticker)) {
      console.log(`[Pretrain] ${ticker}: 이미 학습된 티커 — 건너뜀`);
      continue;
    }

    const candles = await fetchCandlesForTicker(ticker, onProgress, i, newTickers.length);
    if (candles) tickerCandles.set(ticker, candles);
    if (i < newTickers.length - 1) await delay(500);
  }

  if (tickerCandles.size === 0) {
    throw new Error('추가할 유효한 티커가 없습니다.');
  }

  // Train on new tickers, starting from existing Q-table
  let currentState = existingModel.qTable;
  const perTickerStats = [...existingModel.trainingStats.perTickerStats];
  const tickers = Array.from(tickerCandles.keys());

  for (let i = 0; i < tickers.length; i++) {
    const ticker = tickers[i];
    const candles = tickerCandles.get(ticker)!;

    onProgress(makeProgress({
      phase: 'training',
      currentTicker: ticker,
      tickerIndex: i,
      totalTickers: tickers.length,
      overallProgress: Math.round(((i + 0.5) / tickers.length) * 100),
      message: `${ticker} 추가 학습 중 (${i + 1}/${tickers.length})...`,
    }));

    const { state, trainingResult } = trainOnCandles(
      candles,
      existingModel.rlConfig,
      currentState,
    );

    currentState = state;
    perTickerStats.push({
      ticker,
      winRate: trainingResult.winRate,
      sharpe: trainingResult.sharpeRatio,
      maxDrawdown: trainingResult.maxDrawdown,
      candleCount: candles.c.length,
    });
  }

  const allTickers = [...existingModel.tickers, ...tickers];
  const avgWinRate = perTickerStats.reduce((s, t) => s + t.winRate, 0) / perTickerStats.length;
  const avgSharpe = perTickerStats.reduce((s, t) => s + t.sharpe, 0) / perTickerStats.length;
  const avgMaxDrawdown = perTickerStats.reduce((s, t) => s + t.maxDrawdown, 0) / perTickerStats.length;

  const updatedModel: PretrainedModelData = {
    ...existingModel,
    updatedAt: new Date().toISOString(),
    tickers: allTickers,
    trainingStats: {
      totalEpisodes: existingModel.trainingStats.totalEpisodes + config_episodes(existingModel) * tickers.length,
      totalTickers: allTickers.length,
      avgWinRate,
      avgSharpe,
      avgMaxDrawdown,
      perTickerStats,
    },
    qTable: currentState,
  };

  await saveModel(updatedModel);

  onProgress(makeProgress({
    phase: 'complete',
    overallProgress: 100,
    message: `${tickers.length}개 티커 추가 완료! 총 ${allTickers.length}개 티커`,
  }));

  return updatedModel;
}

function config_episodes(model: PretrainedModelData): number {
  return model.rlConfig.episodes;
}

function delay(ms: number): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, ms));
}

// ══════════════════════════════════════════════════════════════════
// ── 섹터별 일괄 사전학습 ─────────────────────────────────────────
// ══════════════════════════════════════════════════════════════════

function makeSectorProgress(
  partial: Partial<SectorPretrainProgress>,
): SectorPretrainProgress {
  return {
    phase: 'idle',
    currentTicker: '',
    tickerIndex: 0,
    totalTickers: 0,
    tickerProgress: 0,
    overallProgress: 0,
    message: '',
    currentSector: '',
    sectorIndex: 0,
    totalSectors: 0,
    ...partial,
  };
}

export const DEFAULT_SECTOR_PRETRAIN_CONFIG: SectorPretrainConfig = {
  sectors: [],
  marketRegion: 'us',
  episodes: 80,
  learningRate: DEFAULT_CONFIG.learningRate,
  discountFactor: DEFAULT_CONFIG.discountFactor,
  epsilon: DEFAULT_CONFIG.epsilon,
  epsilonDecay: DEFAULT_CONFIG.epsilonDecay,
  minEpsilon: DEFAULT_CONFIG.minEpsilon,
  mergeStrategy: 'sequential',
  optimizeWeights: true,
  engine: 'tabular',
  allowLlmDuringTraining: false,
};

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
): Promise<Map<SectorId, PretrainedModelData>> {
  const marketRegion = config.marketRegion ?? 'us';
  const targetSectors = config.sectors.length > 0
    ? config.sectors
        .map(id => SECTOR_DEFINITIONS[id])
        .filter(def => (marketRegion === 'kr' ? def.tickersKr.length : def.tickers.length) > 0)
    : getTrainableSectors(marketRegion);

  if (targetSectors.length === 0) {
    throw new Error('학습할 섹터가 없습니다. 먼저 setSectorTickers()로 섹터 티커를 등록하세요.');
  }

  console.log(`[SectorPretrain] ════════ 섹터별 사전학습 시작 ════════`);
  console.log(`[SectorPretrain] 대상 섹터: ${targetSectors.map(s => s.nameKo).join(', ')}`);

  const results = new Map<SectorId, PretrainedModelData>();

  for (let si = 0; si < targetSectors.length; si++) {
    const sector = targetSectors[si];
    const sectorTickers = (marketRegion === 'kr' ? sector.tickersKr : sector.tickers)
      .slice(0, MAX_SECTOR_TICKERS_PER_MODEL);
    const modelName = sectorModelName(sector.id, marketRegion);

    console.log(`\n[SectorPretrain] ──── ${sector.nameKo} (${sector.id}) ────`);
    console.log(`[SectorPretrain] 시장: ${marketRegion.toUpperCase()} / 티커: ${sectorTickers.join(', ')}`);

    onProgress(makeSectorProgress({
      phase: 'fetching',
      currentSector: sector.nameKo,
      sectorIndex: si,
      totalSectors: targetSectors.length,
      overallProgress: Math.round((si / targetSectors.length) * 100),
      message: `[${sector.nameKo}] 섹터 학습 시작 (${si + 1}/${targetSectors.length})`,
    }));

    try {
      const sectorConfig: PretrainConfig = {
        tickers: sectorTickers,
        episodes: config.episodes,
        learningRate: config.learningRate,
        discountFactor: config.discountFactor,
        epsilon: config.epsilon,
        epsilonDecay: config.epsilonDecay,
        minEpsilon: config.minEpsilon,
        mergeStrategy: config.mergeStrategy,
        optimizeWeights: config.optimizeWeights,
        engine: config.engine ?? 'tabular',
        deepQConfig: config.deepQConfig,
        allowLlmDuringTraining: config.allowLlmDuringTraining ?? false,
        modelName,
        sectorId: sector.id,
        marketRegion,
      };

      const model = await runPretraining(sectorConfig, (innerProgress) => {
        const sectorBase = (si / targetSectors.length) * 100;
        const sectorRange = (1 / targetSectors.length) * 100;
        const overall = sectorBase + (innerProgress.overallProgress / 100) * sectorRange;

        onProgress(makeSectorProgress({
          ...innerProgress,
          currentSector: sector.nameKo,
          sectorIndex: si,
          totalSectors: targetSectors.length,
          overallProgress: Math.round(overall),
          message: `[${sector.nameKo}] ${innerProgress.message}`,
        }));
      }, options);

      results.set(sector.id, model);

      console.log(`[SectorPretrain] ✅ ${sector.nameKo} 완료 — Q상태 ${model.qTable.entries.length}개, 승률 ${model.trainingStats.avgWinRate.toFixed(1)}%`);
    } catch (e) {
      console.error(`[SectorPretrain] ❌ ${sector.nameKo} 실패:`, e);
      onProgress(makeSectorProgress({
        phase: 'error',
        currentSector: sector.nameKo,
        sectorIndex: si,
        totalSectors: targetSectors.length,
        message: `[${sector.nameKo}] 학습 실패: ${e instanceof Error ? e.message : String(e)}`,
        error: e instanceof Error ? e.message : String(e),
      }));
    }

    // 섹터 간 대기 (API rate limit)
    if (si < targetSectors.length - 1) await delay(1000);
  }

  onProgress(makeSectorProgress({
    phase: 'complete',
    sectorIndex: targetSectors.length,
    totalSectors: targetSectors.length,
    overallProgress: 100,
    message: `전체 섹터 학습 완료! ${results.size}/${targetSectors.length}개 섹터 성공`,
  }));

  console.log(`\n[SectorPretrain] ════════ 전체 섹터 학습 완료 ════════`);
  console.log(`[SectorPretrain] 성공: ${results.size}/${targetSectors.length}개 섹터`);

  return results;
}

/**
 * 단일 섹터만 학습/재학습한다.
 */
export async function runSingleSectorPretraining(
  sectorId: SectorId,
  config: Partial<SectorPretrainConfig>,
  onProgress: (p: SectorPretrainProgress) => void,
): Promise<PretrainedModelData> {
  const sector = SECTOR_DEFINITIONS[sectorId];
  if (!sector) throw new Error(`알 수 없는 섹터: ${sectorId}`);
  if (sector.tickers.length === 0) throw new Error(`${sector.nameKo} 섹터에 등록된 티커가 없습니다.`);

  const fullConfig: SectorPretrainConfig = {
    ...DEFAULT_SECTOR_PRETRAIN_CONFIG,
    ...config,
    sectors: [sectorId],
  };

  const results = await runSectorPretraining(fullConfig, onProgress);
  const model = results.get(sectorId);
  if (!model) throw new Error(`${sector.nameKo} 섹터 학습에 실패했습니다.`);
  return model;
}
