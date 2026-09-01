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

// ======================== MATH UTILS ========================

function sma(data: number[], period: number): (number | null)[] {
  const result: (number | null)[] = [];
  for (let i = 0; i < data.length; i++) {
    if (i < period - 1) { result.push(null); continue; }
    let sum = 0;
    for (let j = 0; j < period; j++) sum += data[i - j];
    result.push(sum / period);
  }
  return result;
}

function ema(data: number[], period: number): number[] {
  const k = 2 / (period + 1);
  const result: number[] = [data[0]];
  for (let i = 1; i < data.length; i++) {
    result.push(data[i] * k + result[i - 1] * (1 - k));
  }
  return result;
}

function stdDev(data: number[]): number {
  const mean = data.reduce((a, b) => a + b, 0) / data.length;
  const variance = data.reduce((sum, val) => sum + (val - mean) ** 2, 0) / data.length;
  return Math.sqrt(variance);
}

/**
 * Parkinson volatility estimator (range-based).
 * Returns sigma of log-returns per period (not annualized).
 * sqrt( 1/(4 ln2) * mean( ln(H/L)^2 ) )
 */
function parkinsonSigma(highs: number[], lows: number[]): number {
  const n = Math.min(highs.length, lows.length);
  if (n < 2) return 0;
  let sum = 0;
  let k = 0;
  for (let i = 0; i < n; i++) {
    const h = highs[i];
    const l = lows[i];
    if (!Number.isFinite(h) || !Number.isFinite(l) || h <= 0 || l <= 0 || h < l) continue;
    const x = Math.log(h / l);
    sum += x * x;
    k++;
  }
  if (k < 2) return 0;
  const den = 4 * Math.log(2);
  const v = (sum / k) / den;
  return v > 0 ? Math.sqrt(v) : 0;
}

function parkinsonStdInPrice(highs: number[], lows: number[], priceLevel: number): number {
  const sigma = parkinsonSigma(highs, lows);
  if (!Number.isFinite(priceLevel) || priceLevel <= 0) return 0;
  // Approximate price std from return sigma at current level.
  return sigma * priceLevel;
}

function linRegSlope(data: number[]): number {
  const n = data.length;
  if (n < 2) return 0;
  let sumX = 0, sumY = 0, sumXY = 0, sumX2 = 0;
  for (let i = 0; i < n; i++) {
    sumX += i; sumY += data[i]; sumXY += i * data[i]; sumX2 += i * i;
  }
  const denom = n * sumX2 - sumX * sumX;
  if (denom === 0) return 0;
  return (n * sumXY - sumX * sumY) / denom;
}

function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

function clampSigned(value: number, limit = 100): number {
  return clamp(value, -limit, limit);
}

/**
 * 완만한 포화(smooth saturation)로 [-100,100]에 매핑.
 * 하드 클램프보다 극단값(±100) 도달이 훨씬 어려워져 점수 분해능이 유지된다.
 *
 * y = 100 * x / (|x| + k)
 * - k가 클수록 포화가 느림 (x=k → y=50)
 */
function squashSigned(x: number, k: number): number {
  const denom = Math.abs(x) + Math.max(1e-6, k);
  return (100 * x) / denom;
}

function signedToPercent(value: number): number {
  return clamp((value + 100) / 2, 0, 100);
}

function mean(values: number[]): number {
  return values.length ? values.reduce((a, b) => a + b, 0) / values.length : 0;
}

function percentileRank(values: number[], current: number): number {
  if (!values.length) return 0.5;
  const sorted = [...values].sort((a, b) => a - b);
  const leCount = sorted.filter(v => v <= current).length;
  return leCount / sorted.length;
}

// ======================== FEATURE EXTRACTION ========================

function calcRSISeries(closes: number[], period = 14): number[] {
  const rsiSeries: number[] = [];
  if (closes.length < period + 1) return closes.map(() => 50);

  let avgGain = 0, avgLoss = 0;
  for (let i = 1; i <= period; i++) {
    const diff = closes[i] - closes[i - 1];
    if (diff > 0) avgGain += diff; else avgLoss -= diff;
  }
  avgGain /= period;
  avgLoss /= period;

  for (let i = 0; i < period; i++) rsiSeries.push(50);

  const rs = avgLoss === 0 ? 100 : avgGain / avgLoss;
  rsiSeries.push(100 - 100 / (1 + rs));

  for (let i = period + 1; i < closes.length; i++) {
    const diff = closes[i] - closes[i - 1];
    const gain = diff > 0 ? diff : 0;
    const loss = diff < 0 ? -diff : 0;
    avgGain = (avgGain * (period - 1) + gain) / period;
    avgLoss = (avgLoss * (period - 1) + loss) / period;
    const rsi = avgLoss === 0 ? 100 : 100 - 100 / (1 + avgGain / avgLoss);
    rsiSeries.push(rsi);
  }
  return rsiSeries;
}

function calcMACD(closes: number[]): { macd: number[]; signal: number[]; histogram: number[] } {
  const ema12 = ema(closes, 12);
  const ema26 = ema(closes, 26);
  const macdLine = ema12.map((v, i) => v - ema26[i]);
  const signalLine = ema(macdLine, 9);
  const histogram = macdLine.map((v, i) => v - signalLine[i]);
  return { macd: macdLine, signal: signalLine, histogram };
}

function calcATR(highs: number[], lows: number[], closes: number[], period = 14): number[] {
  const tr: number[] = [highs[0] - lows[0]];
  for (let i = 1; i < closes.length; i++) {
    tr.push(Math.max(
      highs[i] - lows[i],
      Math.abs(highs[i] - closes[i - 1]),
      Math.abs(lows[i] - closes[i - 1])
    ));
  }
  const atrSeries: number[] = [];
  let atrVal = tr.slice(0, period).reduce((a, b) => a + b, 0) / period;
  for (let i = 0; i < period; i++) atrSeries.push(atrVal);
  for (let i = period; i < tr.length; i++) {
    atrVal = (atrVal * (period - 1) + tr[i]) / period;
    atrSeries.push(atrVal);
  }
  return atrSeries;
}

function calcOBV(closes: number[], volumes: number[]): number[] {
  const obv: number[] = [0];
  for (let i = 1; i < closes.length; i++) {
    if (closes[i] > closes[i - 1]) obv.push(obv[i - 1] + volumes[i]);
    else if (closes[i] < closes[i - 1]) obv.push(obv[i - 1] - volumes[i]);
    else obv.push(obv[i - 1]);
  }
  return obv;
}

function calcCMF(highs: number[], lows: number[], closes: number[], volumes: number[], period = 20): number[] {
  const mfv: number[] = [];
  for (let i = 0; i < closes.length; i++) {
    const range = highs[i] - lows[i];
    const mfm = range === 0 ? 0 : ((closes[i] - lows[i]) - (highs[i] - closes[i])) / range;
    mfv.push(mfm * volumes[i]);
  }

  const cmf: number[] = [];
  for (let i = 0; i < closes.length; i++) {
    const start = Math.max(0, i - period + 1);
    const flow = mfv.slice(start, i + 1).reduce((a, b) => a + b, 0);
    const vol = volumes.slice(start, i + 1).reduce((a, b) => a + b, 0);
    cmf.push(vol === 0 ? 0 : flow / vol);
  }
  return cmf;
}

function calcStochastic(highs: number[], lows: number[], closes: number[], period = 14): { k: number[]; d: number[] } {
  const kSeries: number[] = [];
  for (let i = 0; i < closes.length; i++) {
    if (i < period - 1) { kSeries.push(50); continue; }
    const hSlice = highs.slice(i - period + 1, i + 1);
    const lSlice = lows.slice(i - period + 1, i + 1);
    const hh = Math.max(...hSlice);
    const ll = Math.min(...lSlice);
    kSeries.push(hh === ll ? 50 : ((closes[i] - ll) / (hh - ll)) * 100);
  }
  const dSeries = sma(kSeries as number[], 3).map(v => v ?? 50);
  return { k: kSeries, d: dSeries };
}

function calcADX(highs: number[], lows: number[], closes: number[], period = 14): number[] {
  const n = closes.length;
  if (n < period * 2) return closes.map(() => 25);

  const plusDM: number[] = [0];
  const minusDM: number[] = [0];
  const tr: number[] = [highs[0] - lows[0]];

  for (let i = 1; i < n; i++) {
    const upMove = highs[i] - highs[i - 1];
    const downMove = lows[i - 1] - lows[i];
    plusDM.push(upMove > downMove && upMove > 0 ? upMove : 0);
    minusDM.push(downMove > upMove && downMove > 0 ? downMove : 0);
    tr.push(Math.max(highs[i] - lows[i], Math.abs(highs[i] - closes[i - 1]), Math.abs(lows[i] - closes[i - 1])));
  }

  const smoothTR = ema(tr, period);
  const smoothPDM = ema(plusDM, period);
  const smoothMDM = ema(minusDM, period);

  const dx: number[] = [];
  for (let i = 0; i < n; i++) {
    const pdi = smoothTR[i] !== 0 ? (smoothPDM[i] / smoothTR[i]) * 100 : 0;
    const mdi = smoothTR[i] !== 0 ? (smoothMDM[i] / smoothTR[i]) * 100 : 0;
    const sum = pdi + mdi;
    dx.push(sum !== 0 ? (Math.abs(pdi - mdi) / sum) * 100 : 0);
  }

  return ema(dx, period);
}

function calcPriceStructureScore(opens: number[], highs: number[], lows: number[], closes: number[]): number {
  const n = closes.length;
  if (n < 3) return 0;

  const i = n - 1;
  const body = closes[i] - opens[i];
  const bodySize = Math.abs(body);
  const range = Math.max(1e-6, highs[i] - lows[i]);
  const upperShadow = highs[i] - Math.max(opens[i], closes[i]);
  const lowerShadow = Math.min(opens[i], closes[i]) - lows[i];
  const closeLocation = (closes[i] - lows[i]) / range; // 0=저가 부근, 1=고가 부근
  const shortTrend = linRegSlope(closes.slice(Math.max(0, n - 6), i));

  const bullishReversal =
    (lowerShadow / range) * 80 +
    closeLocation * 35 +
    (body > 0 ? 12 : -6) +
    (shortTrend < 0 ? Math.min(28, Math.abs(shortTrend) * 140) : -8);

  const bearishReversal =
    (upperShadow / range) * 80 +
    (1 - closeLocation) * 35 +
    (body < 0 ? 12 : -6) +
    (shortTrend > 0 ? Math.min(28, Math.abs(shortTrend) * 140) : -8);

  const indecisionPenalty = bodySize / range < 0.12 ? 12 : 0;
  return clampSigned(bullishReversal - bearishReversal - Math.sign(bullishReversal - bearishReversal) * indecisionPenalty);
}

function findSupportResistance(closes: number[], highs: number[], lows: number[]): { supports: number[]; resistances: number[] } {
  const n = closes.length;
  const pivots: { price: number; type: 'high' | 'low' }[] = [];
  const lookback = 5;

  for (let i = lookback; i < n - lookback; i++) {
    const leftHighs = highs.slice(i - lookback, i);
    const rightHighs = highs.slice(i + 1, i + lookback + 1);
    if (highs[i] >= Math.max(...leftHighs) && highs[i] >= Math.max(...rightHighs)) {
      pivots.push({ price: highs[i], type: 'high' });
    }
    const leftLows = lows.slice(i - lookback, i);
    const rightLows = lows.slice(i + 1, i + lookback + 1);
    if (lows[i] <= Math.min(...leftLows) && lows[i] <= Math.min(...rightLows)) {
      pivots.push({ price: lows[i], type: 'low' });
    }
  }

  // Cluster nearby pivots
  const currentPrice = closes[n - 1];
  const threshold = currentPrice * 0.02; // 2% tolerance

  const clusterPivots = (pts: number[]): number[] => {
    if (pts.length === 0) return [];
    pts.sort((a, b) => a - b);
    const clusters: number[][] = [[pts[0]]];
    for (let i = 1; i < pts.length; i++) {
      if (pts[i] - pts[i - 1] < threshold) {
        clusters[clusters.length - 1].push(pts[i]);
      } else {
        clusters.push([pts[i]]);
      }
    }
    return clusters
      .filter(c => c.length >= 2) // At least 2 touches
      .map(c => c.reduce((a, b) => a + b, 0) / c.length);
  };

  const supports = clusterPivots(pivots.filter(p => p.type === 'low').map(p => p.price))
    .filter(p => p < currentPrice)
    .sort((a, b) => b - a)
    .slice(0, 5);

  const resistances = clusterPivots(pivots.filter(p => p.type === 'high').map(p => p.price))
    .filter(p => p > currentPrice)
    .sort((a, b) => a - b)
    .slice(0, 5);

  return { supports, resistances };
}

function detectDivergence(prices: number[], indicator: number[], lookback = 20): number {
  const n = prices.length;
  if (n < lookback) return 0;

  const pSlice = prices.slice(-lookback);
  const iSlice = indicator.slice(-lookback);
  const pSlope = linRegSlope(pSlice);
  const iSlope = linRegSlope(iSlice);

  // Bullish divergence: price falling, indicator rising
  if (pSlope < 0 && iSlope > 0) return 1;
  // Bearish divergence: price rising, indicator falling
  if (pSlope > 0 && iSlope < 0) return -1;
  return 0;
}

export function extractFeatures(candles: StockCandle, index: number): FeatureVector | null {
  const { c: closes, h: highs, l: lows, o: opens, v: volumes } = candles;
  // 최소 20일 데이터면 부분 피처 추출 가능 (120→20으로 완화)
  if (index < 19 || index >= closes.length) return null;

  const price = closes[index];
  const slice = (arr: number[], len: number) => arr.slice(Math.max(0, index - len + 1), index + 1);

  // SMA 이격도
  const calcDisp = (period: number) => {
    const s = slice(closes, period);
    const avg = s.reduce((a, b) => a + b, 0) / s.length;
    return ((price - avg) / avg) * 100;
  };

  const disparity5 = calcDisp(5);
  const disparity20 = calcDisp(20);
  const disparity60 = calcDisp(60);
  const disparity120 = calcDisp(120);

  // SMA 값들
  const sma5Val = slice(closes, 5).reduce((a, b) => a + b, 0) / 5;
  const sma20Val = slice(closes, 20).reduce((a, b) => a + b, 0) / 20;
  const sma60Val = slice(closes, 60).reduce((a, b) => a + b, 0) / 60;
  const sma120Val = slice(closes, 120).reduce((a, b) => a + b, 0) / 120;

  // SMA 크로스
  const prevSma5 = slice(closes.slice(0, index), 5).reduce((a, b) => a + b, 0) / 5;
  const prevSma20 = slice(closes.slice(0, index), 20).reduce((a, b) => a + b, 0) / 20;
  const sma5_20_cross = (sma5Val > sma20Val && prevSma5 <= prevSma20) ? 1 : (sma5Val < sma20Val && prevSma5 >= prevSma20) ? -1 : 0;
  const sma20_60_cross = sma20Val > sma60Val ? 1 : sma20Val < sma60Val ? -1 : 0;
  const sma60_120_cross = sma60Val > sma120Val ? 1 : sma60Val < sma120Val ? -1 : 0;

  // 이평선 배열
  const maAlignment = (sma5Val > sma20Val && sma20Val > sma60Val && sma60Val > sma120Val) ? 1
    : (sma5Val < sma20Val && sma20Val < sma60Val && sma60Val < sma120Val) ? -1 : 0;

  // MACD
  const macdData = calcMACD(closes.slice(0, index + 1));
  const macdHist = macdData.histogram;
  const macdHistogram = macdHist[macdHist.length - 1] || 0;
  const macdSlope = macdHist.length >= 3 ? linRegSlope(macdHist.slice(-5)) : 0;
  const macdCross = (macdHist.length >= 2 && macdHist[macdHist.length - 1] > 0 && macdHist[macdHist.length - 2] <= 0) ? 1
    : (macdHist.length >= 2 && macdHist[macdHist.length - 1] < 0 && macdHist[macdHist.length - 2] >= 0) ? -1 : 0;

  // RSI
  const rsiSeries = calcRSISeries(closes.slice(0, index + 1));
  const rsi = rsiSeries[rsiSeries.length - 1];
  const rsiSlope = rsiSeries.length >= 5 ? linRegSlope(rsiSeries.slice(-5)) : 0;
  const rsiDivergence = detectDivergence(closes.slice(Math.max(0, index - 20), index + 1), rsiSeries.slice(-21));

  // 볼린저 밴드
  const bbSlice = slice(closes, 20);
  const bbMean = bbSlice.reduce((a, b) => a + b, 0) / bbSlice.length;
  // Replace close-only stddev with range-based Parkinson estimator (captures intraday amplitude).
  const bbHighs = slice(highs, 20);
  const bbLows = slice(lows, 20);
  const bbStd = parkinsonStdInPrice(bbHighs, bbLows, bbMean);
  const bbUpper = bbMean + 2 * bbStd;
  const bbLower = bbMean - 2 * bbStd;
  const bollingerPctB = bbStd !== 0 ? (price - bbLower) / (bbUpper - bbLower) : 0.5;
  const bollingerWidth = bbMean !== 0 ? (bbUpper - bbLower) / bbMean : 0;

  // 스토캐스틱
  const stochData = calcStochastic(
    highs.slice(Math.max(0, index - 20), index + 1),
    lows.slice(Math.max(0, index - 20), index + 1),
    closes.slice(Math.max(0, index - 20), index + 1)
  );
  const stochK = stochData.k[stochData.k.length - 1];
  const stochD = stochData.d[stochData.d.length - 1];
  const stochCross = (stochK > stochD && stochK < 20) ? 1 : (stochK < stochD && stochK > 80) ? -1 : 0;

  // ATR
  const atrSeries = calcATR(highs.slice(0, index + 1), lows.slice(0, index + 1), closes.slice(0, index + 1));
  const atr = atrSeries[atrSeries.length - 1];
  const atrRatio = price !== 0 ? atr / price : 0;

  // OBV
  const obvSeries = calcOBV(closes.slice(0, index + 1), volumes.slice(0, index + 1));
  const obvSlope = obvSeries.length >= 10 ? linRegSlope(obvSeries.slice(-10)) / (Math.abs(obvSeries[obvSeries.length - 1]) + 1) : 0;
  const obvDivergence = detectDivergence(closes.slice(Math.max(0, index - 20), index + 1), obvSeries.slice(-21));

  // 거래량
  const vol5 = slice(volumes, 5).reduce((a, b) => a + b, 0) / 5;
  const vol20 = slice(volumes, 20).reduce((a, b) => a + b, 0) / 20;
  const volumeRatio = vol20 !== 0 ? vol5 / vol20 : 1;
  const volumeSpike = volumes[index] > vol20 * 2 ? 1 : 0;
  const logVolumeRatio = Math.log(Math.max(volumeRatio, 1e-6));

  // EMA 기반 추세 측정
  const closeSlice = closes.slice(0, index + 1);
  const ema20Series = ema(closeSlice, 20);
  const ema60Series = ema(closeSlice, 60);
  const ema120Series = ema(closeSlice, 120);
  const ema20Val = ema20Series[ema20Series.length - 1];
  const ema60Val = ema60Series[ema60Series.length - 1];
  const emaSpread20_60 = price !== 0 ? ((ema20Val - ema60Val) / price) * 100 : 0;
  const ema120Tail = ema120Series.slice(-20);
  const ema120SlopeRaw = ema120Tail.length >= 5 ? linRegSlope(ema120Tail) : 0;
  const emaSlope120 = price !== 0 ? (ema120SlopeRaw / price) * 100 : 0;

  // 모멘텀
  const momentum5 = index >= 5 ? ((price - closes[index - 5]) / closes[index - 5]) * 100 : 0;
  const momentum20 = index >= 20 ? ((price - closes[index - 20]) / closes[index - 20]) * 100 : 0;
  const momentum60 = index >= 60 ? ((price - closes[index - 60]) / closes[index - 60]) * 100 : 0;
  const roc20 = momentum20;

  // 연속형 가격 구조 점수
  const priceStructure = calcPriceStructureScore(
    opens.slice(Math.max(0, index - 5), index + 1),
    highs.slice(Math.max(0, index - 5), index + 1),
    lows.slice(Math.max(0, index - 5), index + 1),
    closes.slice(Math.max(0, index - 5), index + 1),
  );

  // 52주 위치
  const yearSlice = closes.slice(Math.max(0, index - 252), index + 1);
  const yearHigh = Math.max(...yearSlice);
  const yearLow = Math.min(...yearSlice);
  const yearPosition = yearHigh !== yearLow ? (price - yearLow) / (yearHigh - yearLow) : 0.5;

  // ADX
  const adxSeries = calcADX(highs.slice(0, index + 1), lows.slice(0, index + 1), closes.slice(0, index + 1));
  const adx = adxSeries[adxSeries.length - 1];
  const cmfSeries = calcCMF(
    highs.slice(0, index + 1),
    lows.slice(0, index + 1),
    closes.slice(0, index + 1),
    volumes.slice(0, index + 1),
  );
  const cmf20 = cmfSeries[cmfSeries.length - 1] ?? 0;

  // 지지/저항 근접도
  const { supports, resistances } = findSupportResistance(
    closes.slice(Math.max(0, index - 100), index + 1),
    highs.slice(Math.max(0, index - 100), index + 1),
    lows.slice(Math.max(0, index - 100), index + 1)
  );
  const nearestSupport = supports[0] || price * 0.95;
  const nearestResistance = resistances[0] || price * 1.05;
  const supportProximity = price !== 0 ? (price - nearestSupport) / price : 0;
  const resistanceProximity = price !== 0 ? (nearestResistance - price) / price : 0;

  return {
    disparity5, disparity20, disparity60, disparity120,
    sma5_20_cross, sma20_60_cross, sma60_120_cross, maAlignment,
    macdHistogram, macdSlope, macdCross,
    rsi, rsiSlope, rsiDivergence,
    bollingerPctB, bollingerWidth,
    stochK, stochD, stochCross,
    atr, atrRatio,
    obvSlope, obvDivergence,
    volumeRatio, volumeSpike,
    momentum5, momentum20, momentum60,
    priceStructure, yearPosition, adx,
    supportProximity, resistanceProximity,
    emaSpread20_60, emaSlope120, roc20, cmf20, logVolumeRatio,
  };
}

// ======================== STATE DISCRETIZATION ========================

/**
 * Directive 1: Path-Dependent State — unrealized PnL bin
 *   0 = Deep Loss  (< -4%)
 *   1 = Slight Loss (-4% ~ -0.5%)
 *   2 = Flat/Neutral (-0.5% ~ +2%)  ← default when no position
 *   3 = Profit (> +2%)
 */
export function calcUnrealizedPnLBin(currentPrice: number, entryPrice: number, hasPosition: boolean): number {
  if (!hasPosition || entryPrice <= 0) return 2; // neutral
  const pnlPct = (currentPrice - entryPrice) / entryPrice;
  if (pnlPct < -0.04) return 0;  // Deep Loss
  if (pnlPct < -0.005) return 1; // Slight Loss
  if (pnlPct < 0.02) return 2;   // Flat/Neutral
  return 3;                       // Profit
}

function featuresToState(f: FeatureVector, unrealizedPnLBin: number = 2): string {
  // ── 상태 공간 설계: 3*3*3*3*3*3*4 = 2,916 states ────────────────
  // Directive 4: 7차원으로 확장 (729 → 2,916)
  //
  // 차원 1 — 추세 (Trend): 이평선 배열
  //   0=역배열(하락), 1=혼합(중립), 2=정배열(상승)
  const trend = f.maAlignment + 1;

  // 차원 2 — 모멘텀 (Momentum): RSI
  //   0=과매도(<35), 1=중립(35~65), 2=과매수(>65)
  const momentum = f.rsi < 35 ? 0 : f.rsi > 65 ? 2 : 1;

  // 차원 3 — 변동성 (Volatility): ATR
  //   0=저변동성(<1.5%), 1=보통(1.5~3.5%), 2=고변동성(>3.5%)
  const atrPct = f.atrRatio * 100;
  const volatility = atrPct < 1.5 ? 0 : atrPct > 3.5 ? 2 : 1;

  // 차원 4 — 평균회귀 신호 (Mean Reversion): MACD + 볼린저
  //   0=강한 하방, 1=중립, 2=강한 상방
  const macdDir = f.macdHistogram > 0 ? 1 : -1;
  const bbDir = f.bollingerPctB < 0.25 ? 1 : f.bollingerPctB > 0.75 ? -1 : 0;
  const meanRevSignal = macdDir + bbDir;
  const meanRev = meanRevSignal <= -1 ? 0 : meanRevSignal >= 1 ? 2 : 1;

  // 차원 5 — 구조 압력 (Structure): priceStructure
  const structure = f.priceStructure <= -10 ? 0 : f.priceStructure >= 10 ? 2 : 1;

  // 차원 6 — 유동성/수급 (Flow): CMF + 거래량
  const flowSignal =
    (f.cmf20 > 0.08 ? 1 : f.cmf20 < -0.08 ? -1 : 0) +
    (f.volumeRatio > 1.25 ? 1 : f.volumeRatio < 0.85 ? -1 : 0);
  const flow = flowSignal <= -1 ? 0 : flowSignal >= 1 ? 2 : 1;

  // 차원 7 — 미실현 손익 (Unrealized PnL): Disposition Effect 방지
  //   0=Deep Loss(<-4%), 1=SlightLoss(-4%~-0.5%), 2=Flat(-0.5%~+2%), 3=Profit(>+2%)
  const pnlBin = unrealizedPnLBin;

  return `${trend}-${momentum}-${volatility}-${meanRev}-${structure}-${flow}-${pnlBin}`;
}

// ======================== Q-LEARNING ENGINE ========================

const ACTIONS: RLAction[] = ['strong_buy', 'buy', 'hold', 'sell', 'strong_sell'];

interface QLearningConfig {
  learningRate: number;
  discountFactor: number;
  epsilon: number;       // exploration rate
  epsilonDecay: number;
  minEpsilon: number;
  episodes: number;
}

const DEFAULT_CONFIG: QLearningConfig = {
  learningRate: 0.10,       // Q값 진동 억제, 안정적 수렴
  discountFactor: 0.90,     // 불확실한 먼 미래 수익 의존도 ↓
  epsilon: 0.85,            // Directive 4: 확장된 상태 공간(~2,916) 탐색 강화
  epsilonDecay: 0.9992,     // Directive 4: 충분한 탐색 후 점진적 exploit 수렴
  minEpsilon: 0.03,         // 최종 정책에서 충분히 exploit
  episodes: 500,            // Directive 4: 확장된 Q-Table 수렴을 위해 증가
};

export class QLearningAgent {
  /** 브라우저 메모리 보호를 위한 최대 State 수 (LRU 기준으로 퇴거) */
  private static readonly MAX_STATES = 10000;

  private qTable: Map<string, Record<RLAction, number>> = new Map();
  private config: QLearningConfig;
  private visitCount: Map<string, number> = new Map();
  private approxWeights: Record<RLAction, number[]> = {
    strong_buy: [], buy: [], hold: [], sell: [], strong_sell: [],
  };

  constructor(config: QLearningConfig = DEFAULT_CONFIG) {
    this.config = { ...config };
    for (const a of ACTIONS) this.approxWeights[a] = new Array(9).fill(0);
  }

  static fromState(state: QTableState, config: QLearningConfig = DEFAULT_CONFIG): QLearningAgent {
    const agent = new QLearningAgent(config);
    for (const entry of state.entries) {
      agent.qTable.set(entry.state, { ...entry.qValues });
      agent.visitCount.set(entry.state, entry.visitCount);
    }
    return agent;
  }

  exportState(): QTableState {
    return {
      entries: Array.from(this.qTable.entries()).map(([state, qValues]) => ({
        state,
        qValues: { ...qValues },
        visitCount: this.visitCount.get(state) || 0,
      })),
    };
  }

  mergeFrom(otherState: QTableState, weight = 1): void {
    for (const entry of otherState.entries) {
      const existing = this.qTable.get(entry.state);
      const existingVisits = this.visitCount.get(entry.state) || 0;
      const otherVisits = entry.visitCount;

      if (existing) {
        const totalVisits = existingVisits + otherVisits * weight;
        if (totalVisits === 0) continue;
        const w1 = existingVisits / totalVisits;
        const w2 = (otherVisits * weight) / totalVisits;
        for (const a of ACTIONS) {
          existing[a] = existing[a] * w1 + entry.qValues[a] * w2;
        }
        this.visitCount.set(entry.state, Math.round(totalVisits));
      } else {
        this.qTable.set(entry.state, { ...entry.qValues });
        this.visitCount.set(entry.state, Math.round(otherVisits * weight));
      }
    }
  }

  getStateCount(): number {
    return this.qTable.size;
  }

  private getQValues(state: string): Record<RLAction, number> {
    if (!this.qTable.has(state)) {
      // 용량 초과 시 가장 오래전에 접근된 State(Map 삽입 순서상 첫 번째)를 퇴거
      if (this.qTable.size >= QLearningAgent.MAX_STATES) {
        const oldestKey = this.qTable.keys().next().value!;
        this.qTable.delete(oldestKey);
        this.visitCount.delete(oldestKey);
      }
      this.qTable.set(state, {
        strong_buy: 0, buy: 0, hold: 0, sell: 0, strong_sell: 0,
      });
    } else {
      // 기존 항목을 Map 끝으로 이동시켜 "최근 접근" 순서를 유지 (LRU 갱신)
      const val = this.qTable.get(state)!;
      this.qTable.delete(state);
      this.qTable.set(state, val);
    }
    return this.qTable.get(state)!;
  }

  // 조회 전용: 학습되지 않은 상태는 생성하지 않음 (0-row 오염 방지)
  private peekQValues(state: string): Record<RLAction, number> | undefined {
    return this.qTable.get(state);
  }

  private featureBasis(f: FeatureVector): number[] {
    const rsiNorm = (f.rsi - 50) / 50;
    const atrNorm = Math.min(2, f.atrRatio / 0.03);
    const momNorm = Math.max(-1, Math.min(1, f.momentum20 / 10));
    const structureNorm = Math.max(-1, Math.min(1, f.priceStructure / 25));
    const flowNorm = Math.max(-1, Math.min(1, f.cmf20 * 3 + (f.volumeRatio - 1) * 0.8));
    return [1, f.maAlignment, rsiNorm, Math.tanh(f.macdHistogram), atrNorm, momNorm, structureNorm, flowNorm, Math.tanh(f.emaSpread20_60 / 2)];
  }

  private approxQFromFeatures(f: FeatureVector): Record<RLAction, number> {
    const x = this.featureBasis(f);
    const out: Record<RLAction, number> = { strong_buy: 0, buy: 0, hold: 0, sell: 0, strong_sell: 0 };
    for (const a of ACTIONS) {
      const w = this.approxWeights[a];
      let s = 0;
      for (let i = 0; i < x.length; i++) s += (w[i] || 0) * x[i];
      out[a] = s;
    }
    return out;
  }

  private updateApproxWeights(action: RLAction, tdError: number, features: FeatureVector): void {
    const x = this.featureBasis(features);
    const w = this.approxWeights[action];
    const eta = this.config.learningRate * 0.06;
    for (let i = 0; i < x.length; i++) {
      w[i] += eta * tdError * x[i];
      w[i] = Math.max(-8, Math.min(8, w[i]));
    }
  }

  private estimateQValuesForUnseenState(stateKey: string, features?: FeatureVector): Record<RLAction, number> {
    const estimated: Record<RLAction, number> = {
      strong_buy: 0, buy: 0, hold: 0, sell: 0, strong_sell: 0
    };
    const weightSum: Record<RLAction, number> = {
      strong_buy: 0, buy: 0, hold: 0, sell: 0, strong_sell: 0
    };

    const targetParts = stateKey.split('-');
    const entries = Array.from(this.qTable.entries());

    for (const [knownState, q] of entries) {
      const knownParts = knownState.split('-');
      if (knownParts.length !== targetParts.length) continue;
      const matches = knownParts.reduce((acc, p, i) => acc + (p === targetParts[i] ? 1 : 0), 0);
      const similarity = matches / targetParts.length;
      if (similarity < 0.55) continue;

      const visits = this.visitCount.get(knownState) || 1;
      const w = similarity * Math.log1p(visits);
      for (const a of ACTIONS) {
        estimated[a] += q[a] * w;
        weightSum[a] += w;
      }
    }

    // 근접 상태가 거의 없으면 전체 prior(가중 평균) 사용
    if (Object.values(weightSum).every(v => v === 0)) {
      for (const [knownState, q] of entries) {
        const visits = this.visitCount.get(knownState) || 1;
        const w = Math.log1p(visits);
        for (const a of ACTIONS) {
          estimated[a] += q[a] * w;
          weightSum[a] += w;
        }
      }
    }

    for (const a of ACTIONS) {
      if (weightSum[a] > 0) estimated[a] /= weightSum[a];
    }
    if (features) {
      const approx = this.approxQFromFeatures(features);
      for (const a of ACTIONS) {
        estimated[a] = estimated[a] * 0.7 + approx[a] * 0.3;
      }
    }
    return estimated;
  }

  private getHeuristicAction(features: FeatureVector): RLAction {
    let score = 0;
    score += features.maAlignment * 1.2;
    score += features.macdHistogram > 0 ? 0.7 : -0.7;
    score += features.rsi < 30 ? 0.8 : features.rsi > 70 ? -0.8 : 0;
    score += features.momentum5 > 0 ? 0.5 : -0.5;
    score += features.priceStructure > 15 ? 0.6 : features.priceStructure < -15 ? -0.6 : 0;
    score += features.rsiDivergence * 0.4;
    score += features.obvDivergence * 0.3;
    if (features.supportProximity < 0.03) score += 0.3;
    if (features.resistanceProximity < 0.03) score -= 0.3;

    if (score >= 2.2) return 'strong_buy';
    if (score >= 0.8) return 'buy';
    if (score <= -2.2) return 'strong_sell';
    if (score <= -0.8) return 'sell';
    return 'hold';
  }

  private selectAction(state: string, epsilon: number): RLAction {
    if (Math.random() < epsilon) {
      return ACTIONS[Math.floor(Math.random() * ACTIONS.length)];
    }
    const qValues = this.getQValues(state);
    let bestAction = ACTIONS[0];
    let bestValue = -Infinity;
    for (const action of ACTIONS) {
      if (qValues[action] > bestValue) {
        bestValue = qValues[action];
        bestAction = action;
      }
    }
    return bestAction;
  }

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
  ): number {
    const rawPositions: Record<RLAction, number> = {
      strong_buy: 1.0, buy: 0.5, hold: 0.0, sell: -0.5, strong_sell: -1.0
    };

    const targetDailyVol = 0.015;
    const volScale = atrRatio > 0.001 ? Math.min(1.0, targetDailyVol / atrRatio) : 1.0;
    const position = rawPositions[action] * volScale;

    const applyAsymmetry = (ret: number, pos: number) => {
      const pnl = pos * ret;
      return pnl >= 0 ? pnl : pnl * 2.0;
    };

    // ── Directive 2: Grinold's Fundamental Law — Swing Horizon Reward Weights ──
    // 기존: immediate(100) + 5d(85) + 20d(22) → 노이즈 지배
    // 수정: immediate(5%) + 5d(15%) + 20d(80%) → 스윙 드리프트 지배
    // 수익 가중치는 grossPnl 합산 시 비율로 조절
    const immediateReturn  = applyAsymmetry(priceChange,      position) * 5;   // 5%
    const shortTermReturn  = applyAsymmetry(futureReturn5d,   position) * 15;  // 15%
    const mediumTermReturn = applyAsymmetry(futureReturn20d,  position) * 80;  // 80% — swing horizon

    const mom = momentum20Pct / 100;
    const trendUp   = Math.max(0, mom);
    const trendDown = Math.max(0, -mom);
    const nearSupport    = supportProximity    < 0.03;
    const nearResistance = resistanceProximity < 0.03;

    // ── 추세 역행 리스크 (기존 로직 유지) ────────────────────────
    let longTrendRisk = 0;
    if (position > 0) {
      const baseKnife    = trendDown * (1.15 + (maAlignment < 0 ? 0.55 : 0));
      const supportRelief = nearSupport ? 0.62 : 0;
      longTrendRisk = Math.abs(position) * (baseKnife * (1 - supportRelief) + (trendUp > 0 ? trendUp * 0.12 : 0));
    }
    let shortTrendRisk = 0;
    if (position < 0) {
      const baseFade  = trendUp * (1.1 + (maAlignment > 0 ? 0.5 : 0));
      const resRelief = nearResistance ? 0.58 : 0;
      shortTrendRisk = Math.abs(position) * (baseFade * (1 - resRelief) + (trendDown > 0 ? trendDown * 0.1 : 0));
    }
    const volRisk       = Math.abs(position) * atrRatio * 18;
    const trendRiskUnits = longTrendRisk + shortTrendRisk + 0.006;

    // ── 시스템 리스크 페널티 ──────────────────────────────────────
    let systemicRiskPenalty = 0;
    const RISK_AVERSION_LAMBDA = 500;
    if (position > 0 && marketCorrelation > 0.5 && marketVolatility > 0.02) {
      systemicRiskPenalty = position * marketCorrelation * marketVolatility * RISK_AVERSION_LAMBDA;
    } else if (position < 0 && marketCorrelation < -0.5 && marketVolatility > 0.02) {
      systemicRiskPenalty = Math.abs(position) * Math.abs(marketCorrelation) * marketVolatility * 300;
    }
    const covPenalty = position > 0 && covariance > 0
      ? position * Math.min(covariance * 8000, 3.0)
      : 0;
    const tailPenalty = position > 0
      ? Math.abs(position) * Math.max(0, downsideCorrelation) * Math.max(0, lowerTailDependence) * Math.max(0, marketStressScore) * 1.8
      : 0;

    const riskDenom = volRisk + trendRiskUnits * 110 + systemicRiskPenalty;
    const grossPnl  = immediateReturn + shortTermReturn + mediumTermReturn;
    const riskAdjustedCore = grossPnl / (riskDenom + 0.04) * 14 - covPenalty;

    // ── 추세 정합 보너스 (기존 유지) ─────────────────────────────
    let timingBonus = 0;
    if (position > 0) {
      if (mom < -0.012 && futureReturn5d > 0) {
        const need = nearSupport ? 0.008 : 0.028;
        if (futureReturn5d >= need) timingBonus += Math.min(42, (futureReturn5d - need) * 220 * (nearSupport ? 1 : 0.35));
      } else if (mom > 0.008 && futureReturn5d > 0) {
        timingBonus += Math.min(28, futureReturn5d * 90);
      }
    }
    if (position < 0) {
      if (mom > 0.012 && futureReturn5d < 0) {
        const need = nearResistance ? -0.006 : -0.022;
        if (futureReturn5d <= need) timingBonus += Math.min(48, Math.abs(futureReturn5d - need) * 200 * (nearResistance ? 1 : 0.38));
      } else if (mom < -0.008 && futureReturn5d < 0) {
        timingBonus += Math.min(32, Math.abs(futureReturn5d) * 95);
      }
    }

    const ddPenalty = currentDrawdown > 0.10
      ? Math.abs(position) * currentDrawdown * 8
      : 0;

    const sidewaysBonus = adx < 20
      ? (action === 'hold' ? 0.35 : -Math.abs(position) * 0.4)
      : 0;

    // ── Directive 3: Almgren-Chriss 2.5x Turnover Suppression ────
    // 스윙 에지를 보존하기 위해 거래 마찰을 2.5배 증폭.
    // 에이전트는 20일 기대 수익이 마찰을 압도적으로 초과할 때만 진입해야 함.
    const turnover = Math.abs(position - prevPosition);
    const txCost   = Math.abs(position) * 0.02 + turnover * (0.04 + marketVolatility * 6) * 2.5;

    const structureBonus = (Math.abs(priceStructure) >= 10 && position !== 0)
      ? (Math.sign(priceStructure) === Math.sign(position)
        ? Math.min(0.45, Math.abs(priceStructure) / 180)
        : -Math.min(0.3, Math.abs(priceStructure) / 260))
      : 0;

    const supportBonus    = (nearSupport && position > 0)    ? 0.22 : 0;
    const resistanceBonus = (nearResistance && position < 0) ? 0.22 : 0;

    // ── Directive 2: 비대칭 Hold 보너스/페널티 (Disposition Effect 수정) ──
    // 손실 중 hold → 스탑로스 강제 학습: 에이전트가 손실을 끊지 않으면 강한 페널티
    // 수익 중 hold → 이익 지속 장려: 수익 실현을 너무 급하게 하지 않도록 보너스
    let holdBias = 0;
    if (action === 'hold') {
      if (unrealizedPnLBin === 3) {
        // Profit 구간: hold하며 수익 유지 → 양의 스칼라 보너스
        holdBias = +1.2;
      } else if (unrealizedPnLBin === 0) {
        // Deep Loss 구간: hold하며 손실 방치 → 강한 스탑로스 페널티
        holdBias = -2.5;
      }
    }

    return riskAdjustedCore + timingBonus - ddPenalty - txCost - tailPenalty
      + sidewaysBonus + structureBonus + supportBonus + resistanceBonus + holdBias;
  }

  train(
    candles: StockCandle,
    systemicCtx?: import('../types').SystemicContext,
  ): RLTrainingResult {
    const { c: closes, o: opens } = candles;
    const n = closes.length;
    const startIdx = 120;
    const convergenceHistory: number[] = [];
    const episodeMDDs: number[] = [];

    // 시스템 리스크 컨텍스트 (없으면 중립값 사용)
    const mktCorr = systemicCtx?.covariance != null
      ? Math.min(1, Math.abs(systemicCtx.correlationBucket === 2 ? 0.8 : systemicCtx.correlationBucket === 0 ? 0.1 : 0.45))
      : 0;
    const mktVol = systemicCtx?.marketVolatility ?? 0.015;
    const cov = systemicCtx?.covariance ?? 0;
    const downCorr = systemicCtx?.downsideCorrelation ?? mktCorr;
    const tailDep = systemicCtx?.lowerTailDependence ?? 0;
    const stress = systemicCtx?.marketStressScore ?? 0.5;
    const roundTripCost = (systemicCtx?.roundTripCostBps ?? 35) / 10000;

    let totalReward = 0;
    let epsilon = this.config.epsilon;

    // 사전 계산: 매 스텝마다 재계산 방지
    const atrSeries = calcATR(candles.h, candles.l, closes);
    const adxSeries = calcADX(candles.h, candles.l, closes);

    // 최종 정책 성과 (마지막 EVAL_WINDOW 에피소드만 집계)
    const EVAL_WINDOW = 15;
    const evalWins: number[] = [];
    const evalTrades: number[] = [];
    const evalReturns: number[] = [];

    for (let ep = 0; ep < this.config.episodes; ep++) {
      let episodeReward = 0;
      let portfolioValue = 1;
      let epPeak = 1;
      let epMaxDD = 0;
      let epWins = 0;
      let epTrades = 0;
      let prevPosition = 0;
      let dsrMean = 0;
      let dsrVar = 1e-6;
      let dsrPrevSharpe = 0;
      // Directive 1: entryPrice tracking for path-dependent state
      let entryPrice = 0;
      let hasPosition = false;

      for (let i = startIdx; i < n - 21; i++) {
        const features = extractFeatures(candles, i);
        if (!features) continue;

        // Directive 1: compute unrealized PnL bin from tracked entryPrice
        const currentClose = closes[i];
        const pnlBin = calcUnrealizedPnLBin(currentClose, entryPrice, hasPosition);
        const state = featuresToState(features, pnlBin);
        const atrRatio = atrSeries[i] / closes[i];
        const adx = adxSeries[i];

        // 현재 에피소드 드로다운 계산 (보상 함수에 전달)
        const currentDD = epPeak > 0 ? (epPeak - portfolioValue) / epPeak : 0;

        // ── 드로다운 서킷브레이커: DD 15% 초과 시 강제 hold ──
        // ── 레짐 기반 액션 차단: 패닉/스태그 레짐에서 매수 차단 ──
        let action: RLAction;
        if (currentDD > 0.15) {
          action = 'hold';
        } else {
          const candidate = this.selectAction(state, epsilon);
          const blocked = systemicCtx?.blockedActions ?? [];
          action = blocked.includes(candidate) ? 'hold' : candidate;
        }

        // ── Look-Ahead Bias 완전 제거 ────────────────────────────
        // 기존: closes[i]를 보고 closes[i]에 진입 → 종가 체결 타임머신 매매
        // 수정: closes[i]를 보고 opens[i+1]에 진입 → 다음 날 시가 현실 체결
        //
        // 진입: opens[i+1] + 슬리피지 + 수수료 (방향별 불리한 방향 적용)
        // 청산: closes[i+k] - 슬리피지 - 수수료 (방향별 불리한 방향 적용)
        const spreadProxy = Math.abs(opens[i + 1] - closes[i]) / Math.max(1e-6, closes[i]);
        const SLIP = Math.max(0.0008, Math.min(0.006, 0.0008 + atrRatio * 0.08 + spreadProxy * 0.35));
        const FEE  = roundTripCost * 0.5;
        const S    = SLIP + FEE;

        const nextOpen = opens[i + 1];
        if (nextOpen <= 0) continue; // 유효하지 않은 시가 스킵

        let priceChange: number;
        let futureReturn5d: number;
        let futureReturn20d: number;

        const isBuy  = action === 'buy' || action === 'strong_buy';
        const isSell = action === 'sell' || action === 'strong_sell';

        if (isBuy) {
          // 매수: 더 비싸게 사고(1+S), 더 싸게 판다(1-S)
          const entry = nextOpen * (1 + S);
          const exit1d  = closes[i + 1] * (1 - S);
          const exit5d  = i + 5  < n ? closes[i + 5]  * (1 - S) : exit1d;
          const exit20d = i + 20 < n ? closes[i + 20] * (1 - S) : exit5d;
          priceChange    = (exit1d  - entry) / entry;
          futureReturn5d  = (exit5d  - entry) / entry;
          futureReturn20d = (exit20d - entry) / entry;
        } else if (isSell) {
          // 매도/공매도: 더 싸게 팔고(1-S), 더 비싸게 환매한다(1+S)
          const entry = nextOpen * (1 - S);
          const exit1d  = closes[i + 1] * (1 + S);
          const exit5d  = i + 5  < n ? closes[i + 5]  * (1 + S) : exit1d;
          const exit20d = i + 20 < n ? closes[i + 20] * (1 + S) : exit5d;
          priceChange    = (entry - exit1d)  / entry; // 숏: 진입가 > 청산가면 이익
          futureReturn5d  = (entry - exit5d)  / entry;
          futureReturn20d = (entry - exit20d) / entry;
        } else {
          // Hold: 거래 없음, 슬리피지 없음 (시가→종가 시장 수익률만 참고)
          priceChange    = (closes[i + 1] - nextOpen) / nextOpen;
          futureReturn5d  = i + 5  < n ? (closes[i + 5]  - nextOpen) / nextOpen : 0;
          futureReturn20d = i + 20 < n ? (closes[i + 20] - nextOpen) / nextOpen : 0;
        }

        const targetVol = 0.015;
        const volScale = atrRatio > 0.001 ? Math.min(1.0, targetVol / atrRatio) : 1.0;
        const rawPos: Record<RLAction, number> = { strong_buy: 1, buy: 0.5, hold: 0, sell: -0.5, strong_sell: -1 };
        const scaledPos = rawPos[action] * volScale;
        const tradeTurnover = Math.abs(scaledPos - prevPosition);
        const turnoverCost = tradeTurnover * (roundTripCost + Math.max(0, mktVol - 0.01) * 0.6);
        const pnlStep = Math.abs(scaledPos) * priceChange - turnoverCost;
        const safePnlStep = Math.max(-0.95, Math.min(3, pnlStep));
        const logRet = Math.log1p(safePnlStep);
        const dsrEta = 0.04;
        const nextMean = (1 - dsrEta) * dsrMean + dsrEta * logRet;
        const nextVar = (1 - dsrEta) * dsrVar + dsrEta * (logRet - dsrMean) ** 2;
        const nextSharpe = nextMean / (Math.sqrt(Math.max(1e-8, nextVar)));
        const dsrReward = (nextSharpe - dsrPrevSharpe) * 35;
        const pureReward = logRet * 120 + dsrReward;

        const shapedReward = this.calcReward(
          action, priceChange, futureReturn5d, futureReturn20d,
          atrRatio, adx,
          features.priceStructure,
          features.supportProximity,
          features.resistanceProximity,
          currentDD,
          features.momentum20,
          features.maAlignment,
          prevPosition,
          mktCorr,
          mktVol,
          cov,
          downCorr,
          tailDep,
          stress,
          pnlBin,  // Directive 1: path-dependent PnL bin
        );
        const reward = pureReward * 0.72 + shapedReward * 0.28;
        dsrMean = nextMean;
        dsrVar = nextVar;
        dsrPrevSharpe = nextSharpe;

        const nextFeatures = extractFeatures(candles, i + 1);
        // Directive 1: compute next-step pnlBin for bootstrapped Q-value
        const nextClose = i + 1 < n ? closes[i + 1] : currentClose;
        const nextPnlBin = calcUnrealizedPnLBin(nextClose, entryPrice, hasPosition);
        const nextState = nextFeatures ? featuresToState(nextFeatures, nextPnlBin) : state;

        const qValues = this.getQValues(state);
        const nextQValues = this.getQValues(nextState);
        const maxNextQ = Math.max(...Object.values(nextQValues));

        const tdError = reward + this.config.discountFactor * maxNextQ - qValues[action];
        qValues[action] = qValues[action] + this.config.learningRate * tdError;
        this.updateApproxWeights(action, tdError, features);

        this.visitCount.set(state, (this.visitCount.get(state) || 0) + 1);
        episodeReward += reward;

        portfolioValue *= (1 + safePnlStep);
        prevPosition = scaledPos;

        // Directive 1: update entryPrice on position changes
        if (isBuy) {
          entryPrice  = nextOpen * (1 + SLIP + roundTripCost * 0.5);
          hasPosition = true;
        } else if (isSell) {
          entryPrice  = nextOpen * (1 - SLIP - roundTripCost * 0.5);
          hasPosition = true;
        } else if (action === 'hold' && Math.abs(scaledPos) < 0.01) {
          // flat hold: no open position
          entryPrice  = 0;
          hasPosition = false;
        }

        if (action !== 'hold') {
          epTrades++;
          if (safePnlStep > 0) epWins++;
        }

        epPeak = Math.max(epPeak, portfolioValue);
        const dd = (epPeak - portfolioValue) / epPeak;
        epMaxDD = Math.max(epMaxDD, dd);

        epsilon = Math.max(this.config.minEpsilon, epsilon * this.config.epsilonDecay);

      }

      totalReward += episodeReward;
      convergenceHistory.push(episodeReward);
      episodeMDDs.push(epMaxDD);

      // 최종 정책 평가 구간 (마지막 EVAL_WINDOW 에피소드)
      if (ep >= this.config.episodes - EVAL_WINDOW) {
        evalWins.push(epWins);
        evalTrades.push(epTrades);
        evalReturns.push(portfolioValue - 1);
      }

    }

    const totalEpisodes = this.config.episodes;

    // ── 최종 정책 성과 지표 (마지막 EVAL_WINDOW 에피소드 평균) ──
    const totalEvalWins = evalWins.reduce((a, b) => a + b, 0);
    const totalEvalTrades = evalTrades.reduce((a, b) => a + b, 0);
    const winRate = totalEvalTrades > 0 ? (totalEvalWins / totalEvalTrades) * 100 : 50;

    // 에피소드별 MDD 중 최종 정책 구간의 중간값 → 안정적 MDD 지표
    const evalMDDs = episodeMDDs.slice(-EVAL_WINDOW).sort((a, b) => a - b);
    const medianMDD = evalMDDs[Math.floor(evalMDDs.length / 2)];
    const maxDrawdown = medianMDD * 100;

    // 평균 드로다운: 전 구간 평균 (리스크 전반 지표)
    const avgDrawdown = (episodeMDDs.reduce((a, b) => a + b, 0) / episodeMDDs.length) * 100;

    // 샤프 비율: 최종 정책 구간 수렴 히스토리 기반
    const evalHistory = convergenceHistory.slice(-EVAL_WINDOW);
    const avgRew = evalHistory.reduce((a, b) => a + b, 0) / evalHistory.length;
    const stdRew = stdDev(evalHistory);
    const sharpeRatio = stdRew !== 0 ? avgRew / stdRew : 0;

    // 칼마 비율 (Calmar Ratio): 연환산수익 / MDD — 리스크 대비 수익 효율
    const avgEvalReturn = evalReturns.reduce((a, b) => a + b, 0) / evalReturns.length;
    const calmarRatio = medianMDD > 0.001 ? avgEvalReturn / medianMDD : 0;

    return {
      totalEpisodes,
      totalReward,
      avgReward: totalReward / totalEpisodes,
      winRate,
      sharpeRatio,
      maxDrawdown,
      avgDrawdown,
      calmarRatio,
      tradesExecuted: totalEvalTrades,
      convergenceHistory,
    };
  }

  decide(
    features: FeatureVector,
    systemicCtx?: import('../types').SystemicContext,
    unrealizedPnLBin: number = 2,  // Directive 1: caller provides current PnL bin (default=Flat)
  ): RLDecision {
    const stateKey = featuresToState(features, unrealizedPnLBin);
    const knownQ = this.peekQValues(stateKey);
    const stateVisits = this.visitCount.get(stateKey) || 0;

    let qValues: Record<RLAction, number> = knownQ
      ? { ...knownQ }
      : this.estimateQValuesForUnseenState(stateKey, features);

    // 추정치가 비어 있거나 거의 평평하면 휴리스틱으로 미세 편향 부여
    const spreadBefore = Math.max(...Object.values(qValues)) - Math.min(...Object.values(qValues));
    if (spreadBefore < 1e-6) {
      const heuristic = this.getHeuristicAction(features);
      const bumps: Record<RLAction, number> = {
        strong_buy: 0, buy: 0, hold: 0, sell: 0, strong_sell: 0
      };
      if (heuristic === 'strong_buy') { bumps.strong_buy = 0.25; bumps.buy = 0.12; }
      else if (heuristic === 'buy') { bumps.buy = 0.2; bumps.strong_buy = 0.08; }
      else if (heuristic === 'strong_sell') { bumps.strong_sell = 0.25; bumps.sell = 0.12; }
      else if (heuristic === 'sell') { bumps.sell = 0.2; bumps.strong_sell = 0.08; }
      else { bumps.hold = 0.12; }
      for (const a of ACTIONS) qValues[a] += bumps[a];
    }

    // ── 횡보 레짐 보수화: ADX<20이면 hold에 Q-boost, 방향성 액션 감쇠 ──
    if (features.adx < 20) {
      const holdBoost = 0.15;
      const directionDamp = 0.7;
      const holdQ = qValues.hold;
      for (const a of ACTIONS) {
        if (a === 'hold') {
          qValues[a] = Math.max(qValues[a], holdQ + holdBoost);
        } else {
          qValues[a] *= directionDamp;
        }
      }
    }

    // ── 고변동성 레짐: ATR비율 3%+ 시 극단 포지션 억제 ──
    if (features.atrRatio > 0.03) {
      qValues.strong_buy *= 0.5;
      qValues.strong_sell *= 0.5;
    }

    // ── 레짐 기반 액션 하드 차단 (패닉 레짐: 매수 불가) ──────────
    // 시장이 패닉 상태일 때 Q-Table이 차트가 예쁘다고 strong_buy를 제안해도
    // 상위 레짐 제약이 이를 강제로 hold로 바꾼다.
    const blockedByRegime = systemicCtx?.blockedActions ?? [];
    if (blockedByRegime.length > 0) {
      for (const blocked of blockedByRegime) {
        qValues[blocked as RLAction] = Math.min(qValues['hold'] - 0.5, -10);
      }
    }

    // GEX 프록시 기반 극단 포지션 추가 억제 (음의 감마 구간)
    const gexMul = systemicCtx?.gexMultiplier ?? 1.0;
    if (gexMul > 1.2) {
      qValues.strong_buy = qValues.strong_buy / gexMul;
      qValues.strong_sell = qValues.strong_sell / gexMul;
    }

    const stress = systemicCtx?.marketStressScore ?? 0;
    const tailDep = systemicCtx?.lowerTailDependence ?? 0;
    if (stress > 0.65 || tailDep > 0.28) {
      qValues.strong_buy *= 0.55;
      qValues.buy *= 0.82;
      qValues.hold += 0.15;
    }

    const sectorRS = systemicCtx?.sectorRelativeStrength ?? 0;
    if (sectorRS > 2.5) {
      qValues.buy *= 1.08;
      qValues.strong_buy *= 1.05;
    } else if (sectorRS < -2.5) {
      qValues.buy *= 0.85;
      qValues.strong_buy *= 0.7;
      qValues.hold += 0.1;
    }

    const sectorValGap = systemicCtx?.sectorValuationGap;
    if (sectorValGap != null && Number.isFinite(sectorValGap)) {
      if (sectorValGap > 0.2) {
        qValues.buy *= 0.88;
        qValues.strong_buy *= 0.72;
      } else if (sectorValGap < -0.15) {
        qValues.buy *= 1.05;
      }
    }

    // Best action
    let bestAction: RLAction = 'hold';
    let bestValue = -Infinity;
    for (const action of ACTIONS) {
      if (qValues[action] > bestValue) {
        bestValue = qValues[action];
        bestAction = action;
      }
    }

    // Confidence: 방문수 + Q-spread + 학습상태 + 레짐 안정성
    const values = Object.values(qValues);
    const maxQ = Math.max(...values);
    const minQ = Math.min(...values);
    const spread = maxQ - minQ;
    const visitConf = Math.min(1, stateVisits / 50);
    const spreadConf = Math.min(1, spread / 5);
    const knownStateConf = knownQ ? 1 : 0.55;
    // 횡보장이면 hold 판단 신뢰도 약간 상향, 방향성 판단은 하향
    const regimeConf = features.adx < 20
      ? (bestAction === 'hold' ? 0.8 : 0.3)
      : 0.6;
    const confidence = Math.min(95, Math.max(20,
      (visitConf * 0.25 + spreadConf * 0.35 + knownStateConf * 0.15 + regimeConf * 0.25) * 100
    ));

    const featureImportance = calcFeatureImportance(features);

    return {
      action: bestAction,
      confidence,
      qValues: { ...qValues },
      stateKey,
      featureImportance,
    };
  }
}

function calcFeatureImportance(f: FeatureVector): { feature: string; value: number; impact: string }[] {
  const items: { feature: string; value: number; impact: string; absImpact: number }[] = [];

  const add = (name: string, val: number, goodRange: [number, number]) => {
    let impact: string;
    if (val > goodRange[1]) impact = '강세'; 
    else if (val < goodRange[0]) impact = '약세';
    else impact = '중립';
    items.push({ feature: name, value: val, impact, absImpact: Math.abs(val) });
  };

  add('5일 이격도', f.disparity5, [-2, 2]);
  add('20일 이격도', f.disparity20, [-5, 5]);
  add('60일 이격도', f.disparity60, [-10, 10]);
  add('120일 이격도', f.disparity120, [-15, 15]);
  add('이평선 배열', f.maAlignment, [-0.5, 0.5]);
  add('MACD 히스토그램', f.macdHistogram, [-0.5, 0.5]);
  add('MACD 기울기', f.macdSlope, [-0.1, 0.1]);
  add('RSI', f.rsi, [30, 70]);
  add('RSI 기울기', f.rsiSlope, [-2, 2]);
  add('RSI 다이버전스', f.rsiDivergence, [-0.5, 0.5]);
  add('볼린저 %B', f.bollingerPctB, [0.2, 0.8]);
  add('밴드폭', f.bollingerWidth, [0.02, 0.1]);
  add('스토캐스틱 K', f.stochK, [20, 80]);
  add('스토캐스틱 D', f.stochD, [20, 80]);
  add('ATR 비율', f.atrRatio, [0.01, 0.03]);
  add('OBV 기울기', f.obvSlope, [-0.01, 0.01]);
  add('OBV 다이버전스', f.obvDivergence, [-0.5, 0.5]);
  add('거래량 비율', f.volumeRatio, [0.7, 1.3]);
  add('5일 모멘텀', f.momentum5, [-3, 3]);
  add('20일 모멘텀', f.momentum20, [-10, 10]);
  add('60일 모멘텀', f.momentum60, [-15, 15]);
  add('가격 구조', f.priceStructure, [-20, 20]);
  add('52주 위치', f.yearPosition, [0.2, 0.8]);
  add('ADX', f.adx, [20, 40]);
  add('지지선 거리', f.supportProximity, [0.01, 0.05]);
  add('저항선 거리', f.resistanceProximity, [0.01, 0.05]);
  add('EMA20-60 스프레드', f.emaSpread20_60, [-2, 2]);
  add('EMA120 기울기', f.emaSlope120, [-0.08, 0.08]);
  add('CMF(20)', f.cmf20, [-0.1, 0.1]);

  return items
    .sort((a, b) => b.absImpact - a.absImpact)
    .map(({ feature, value, impact }) => ({ feature, value: Math.round(value * 100) / 100, impact }));
}

function inferTechnicalRegime(systemicCtx?: import('../types').SystemicContext): TechnicalMarketRegime {
  switch (systemicCtx?.regimeBucket) {
    case 0: return 'goldilocks';
    case 1: return 'inflation';
    case 2: return 'stagflation';
    case 3: return 'panic';
    default: return 'unknown';
  }
}

export function normalizeRegimeWeights(w: FactorRegimeWeights): FactorRegimeWeights {
  const sum = w.trend + w.momentum + w.volatility + w.volume + w.meanReversion;
  if (sum <= 1e-6) {
    return { trend: 0.2, momentum: 0.2, volatility: 0.2, volume: 0.2, meanReversion: 0.2 };
  }
  return {
    trend: w.trend / sum,
    momentum: w.momentum / sum,
    volatility: w.volatility / sum,
    volume: w.volume / sum,
    meanReversion: w.meanReversion / sum,
  };
}

function pickRegimeBlend(tuning: FactorModelTuning, regime: TechnicalMarketRegime): FactorRegimeWeights {
  switch (regime) {
    case 'goldilocks':
      return tuning.goldilocks;
    case 'inflation':
      return tuning.inflation;
    case 'stagflation':
    case 'panic':
      return tuning.riskOff;
    default:
      return tuning.unknown;
  }
}

export const DEFAULT_FACTOR_MODEL_TUNING: FactorModelTuning = {
  goldilocks: normalizeRegimeWeights({ trend: 0.4, momentum: 0.4, volatility: 0, volume: 0.05, meanReversion: 0.15 }),
  riskOff: normalizeRegimeWeights({ trend: 0.5, momentum: 0, volatility: 0, volume: 0.2, meanReversion: 0.3 }),
  inflation: normalizeRegimeWeights({ trend: 0, momentum: 0.3, volatility: 0.0, volume: 0.0, meanReversion: 0.7 }),
  unknown: normalizeRegimeWeights({ trend: 0.3, momentum: 0.2, volatility: 0.15, volume: 0.2, meanReversion: 0.15 }),
  masterBuyThreshold: 75,
  masterSellThreshold: 25,
};

export function normalizeFactorModelTuning(partial?: FactorModelTuning | null): FactorModelTuning {
  const b = DEFAULT_FACTOR_MODEL_TUNING;
  if (!partial) return b;
  let buy = partial.masterBuyThreshold ?? b.masterBuyThreshold;
  let sell = partial.masterSellThreshold ?? b.masterSellThreshold;
  buy = clamp(buy, 62, 88);
  sell = clamp(sell, 12, 42);
  if (buy - sell < 22) {
    const mid = (buy + sell) / 2;
    buy = clamp(mid + 14, 62, 88);
    sell = clamp(mid - 14, 12, 42);
  }
  return {
    goldilocks: normalizeRegimeWeights({ ...b.goldilocks, ...partial.goldilocks }),
    riskOff: normalizeRegimeWeights({ ...b.riskOff, ...partial.riskOff }),
    inflation: normalizeRegimeWeights({ ...b.inflation, ...partial.inflation }),
    unknown: normalizeRegimeWeights({ ...b.unknown, ...partial.unknown }),
    masterBuyThreshold: buy,
    masterSellThreshold: sell,
    scales: partial.scales ? { ...partial.scales } : undefined,
  };
}

export function calcFactorModelScores(
  features: FeatureVector,
  candles: StockCandle,
  index: number,
  regime: TechnicalMarketRegime,
  tuningOrPartial?: FactorModelTuning | null,
): FactorModelScores {
  const tuning = normalizeFactorModelTuning(tuningOrPartial ?? undefined);
  const sc = tuning.scales;

  const widthHistory: number[] = [];
  const start = Math.max(19, index - 119);
  for (let i = start; i <= index; i++) {
    const window = candles.c.slice(i - 19, i + 1);
    const mid = mean(window);
    // Use Parkinson width proxy rather than close-only stddev.
    const hWin = candles.h.slice(i - 19, i + 1);
    const lWin = candles.l.slice(i - 19, i + 1);
    const sd = parkinsonStdInPrice(hWin, lWin, mid);
    const width = mid !== 0 ? (sd * 4) / mid : 0;
    widthHistory.push(width);
  }
  const widthRank = percentileRank(widthHistory, features.bollingerWidth);
  const prevWidth = widthHistory.length >= 2 ? widthHistory[widthHistory.length - 2] : features.bollingerWidth;

  const trendDirection = Math.sign(features.emaSpread20_60 || features.emaSlope120 || features.maAlignment);
  const trendRaw =
    features.emaSlope120 * 950
    + features.emaSpread20_60 * 18
    + features.maAlignment * 18
    + trendDirection * Math.max(0, features.adx - 18) * 1.8;

  let momentumBase =
    (features.rsi - 50) * 2.1
    + (features.stochK - 50) * 0.6
    + features.roc20 * 3.2
    + features.rsiSlope * 12
    + features.macdSlope * 900;
  if (features.rsi > 75) momentumBase -= (features.rsi - 75) * 2.5;
  if (features.rsi < 25) momentumBase += (25 - features.rsi) * 2.5;
  if (features.stochK > 85) momentumBase -= (features.stochK - 85) * 0.8;
  if (features.stochK < 15) momentumBase += (15 - features.stochK) * 0.8;
  const momentumRaw = momentumBase;

  const squeezeScore = clamp(((0.2 - widthRank) / 0.2) * 100, 0, 100);
  const expansion = prevWidth > 0 && features.bollingerWidth > prevWidth * 1.08;
  const breakout = features.bollingerPctB > 1 || features.bollingerPctB < 0;
  const expansionScore = expansion && breakout ? 80 : 0;
  const widePenalty = clamp((widthRank - 0.85) * 220, 0, 65);
  const volatilityRaw = clamp(Math.max(squeezeScore, expansionScore) - widePenalty, 0, 100);

  const priceDirection = Math.sign(features.roc20 || features.momentum5 || features.emaSpread20_60 || features.obvSlope);
  let volumeRaw =
    (features.logVolumeRatio * 48 + features.obvSlope * 9000 + features.cmf20 * 90)
    * (priceDirection === 0 ? 1 : priceDirection);
  if (features.roc20 > 0 && features.volumeRatio < 1) volumeRaw -= 22;
  if (features.roc20 < 0 && features.volumeRatio < 1) volumeRaw += 18;
  if (features.roc20 > 0 && features.cmf20 < 0) volumeRaw -= 18;
  if (features.roc20 < 0 && features.cmf20 > 0) volumeRaw += 18;
  // keep as raw; will be squashed later

  const oversoldScore =
    Math.max(0, (-features.disparity20 - 3) * 12)
    + Math.max(0, -features.bollingerPctB * 110)
    + Math.max(0, features.priceStructure * 0.45);
  const overboughtScore =
    Math.max(0, (features.disparity20 - 3) * 12)
    + Math.max(0, (features.bollingerPctB - 1) * 110)
    + Math.max(0, -features.priceStructure * 0.45);
  const meanReversionRaw = (oversoldScore - overboughtScore);

  // Soft saturation to avoid easy ±100 hits
  const trend = clampSigned(squashSigned(trendRaw * (sc?.trend ?? 1), 70));
  const momentum = clampSigned(squashSigned(momentumRaw * (sc?.momentum ?? 1), 75));
  const volatility = clamp(volatilityRaw * (sc?.volatility ?? 1), 0, 100);
  const volume = clampSigned(squashSigned(volumeRaw * (sc?.volume ?? 1), 80));
  const meanReversion = clampSigned(squashSigned(meanReversionRaw * (sc?.meanReversion ?? 1), 85));

  const rw = pickRegimeBlend(tuning, regime);
  const master =
    signedToPercent(trend) * rw.trend
    + signedToPercent(momentum) * rw.momentum
    + volatility * rw.volatility
    + signedToPercent(volume) * rw.volume
    + signedToPercent(meanReversion) * rw.meanReversion;

  return {
    trend: Math.round(trend * 10) / 10,
    momentum: Math.round(momentum * 10) / 10,
    volatility: Math.round(volatility * 10) / 10,
    volume: Math.round(volume * 10) / 10,
    meanReversion: Math.round(meanReversion * 10) / 10,
    master: Math.round(clamp(master, 0, 100) * 10) / 10,
  };
}

function calcRuleBasedChecklist(
  features: FeatureVector,
  factors: FactorModelScores,
  rlDecision: RLDecision,
  priceBasis: 'adjusted' | 'unadjusted',
  regime: TechnicalMarketRegime,
  dynamicProfile?: DynamicPriorityProfile,
  factorMasterThresholds?: { buy: number; sell: number },
): { checklist: TechnicalRuleCheck[]; score: number } {
  const buyTh = factorMasterThresholds?.buy ?? 75;
  const sellTh = factorMasterThresholds?.sell ?? 25;
  const isBullishRl = rlDecision.action === 'strong_buy' || rlDecision.action === 'buy';
  const isBearishRl = rlDecision.action === 'strong_sell' || rlDecision.action === 'sell';
  const masterBullish = factors.master > buyTh;
  const masterBearish = factors.master < sellTh;

  const checklist: TechnicalRuleCheck[] = [
    {
      id: 'price_basis_adjusted',
      category: 'risk',
      title: '수정주가 기준',
      description: '배당·분할 반영 수정주가가 확보되어야 기술적 계산 왜곡을 피할 수 있음',
      priority: 'high',
      weight: 18,
      satisfied: priceBasis === 'adjusted',
    },
    {
      id: 'regime_weight_fit',
      category: 'trend',
      title: '레짐-팩터 정합성',
      description: '현재 시장 레짐에서 우선시해야 할 팩터가 실제로 우위인지 확인',
      priority: 'high',
      weight: 12,
      satisfied:
        regime === 'goldilocks' ? factors.trend > 15 && factors.momentum > 10 :
        regime === 'inflation' ? Math.abs(factors.meanReversion) >= 20 || factors.volatility >= 35 :
        regime === 'stagflation' || regime === 'panic' ? factors.trend < -10 || factors.meanReversion > 10 :
        Math.abs(factors.trend) >= 15,
    },
    {
      id: 'trend_state_strength',
      category: 'trend',
      title: '추세 상태 측정',
      description: 'EMA120 기울기, EMA20-60 스프레드, ADX가 같은 방향을 가리키는지 점검',
      priority: 'high',
      weight: 11,
      satisfied: Math.abs(factors.trend) >= 25,
    },
    {
      id: 'momentum_state',
      category: 'momentum',
      title: '모멘텀 상태 측정',
      description: 'RSI·스토캐스틱·ROC가 극단값 과신 없이 같은 방향의 가속도를 보이는지 확인',
      priority: 'medium',
      weight: 9,
      satisfied: Math.abs(factors.momentum) >= 15 && !(features.rsi > 82 || features.rsi < 18),
    },
    {
      id: 'continuous_structure',
      category: 'structure',
      title: '연속형 가격 구조',
      description: '패턴 이름 대신 꼬리·몸통·종가 위치를 연속 점수로 측정해 반등/분배 압력을 평가',
      priority: 'medium',
      weight: 8,
      satisfied: Math.abs(features.priceStructure) >= 18,
    },
    {
      id: 'volume_conviction',
      category: 'volume',
      title: '거래량 확신도',
      description: '로그 거래량 비율, OBV, CMF가 가격 움직임을 뒷받침하는지 확인',
      priority: 'high',
      weight: 10,
      satisfied: Math.abs(factors.volume) >= 18 || features.volumeRatio >= 1.2,
    },
    {
      id: 'volatility_setup',
      category: 'volatility',
      title: '변동성 셋업',
      description: '스퀴즈 또는 초기 확장 구간인지 확인하고 이미 과도하게 벌어진 변동성은 경계',
      priority: 'medium',
      weight: 8,
      satisfied: factors.volatility >= 30 && features.atrRatio < 0.05,
    },
    {
      id: 'mean_reversion_context',
      category: 'momentum',
      title: '평균회귀 맥락',
      description: '과매도/과매수 신호는 레짐에 따라 다르게 해석하고, 추세장 역행 남용을 피함',
      priority: 'medium',
      weight: 8,
      satisfied:
        regime === 'inflation' ? Math.abs(factors.meanReversion) >= 25 :
        regime === 'stagflation' || regime === 'panic' ? factors.meanReversion >= 12 :
        true,
    },
    {
      id: 'support_resistance_asymmetry',
      category: 'risk',
      title: '손익 비대칭',
      description: '지지/저항 근접도를 이용해 추세 추종 또는 반등 시도의 손익비가 맞는지 점검',
      priority: 'medium',
      weight: 7,
      satisfied: features.supportProximity < 0.03 || features.resistanceProximity < 0.03,
    },
    {
      id: 'rl_factor_alignment',
      category: 'risk',
      title: 'RL-팩터 방향 일치',
      description: 'RL 판단이 마스터 스코어의 방향과 크게 충돌하지 않는지 확인',
      priority: 'high',
      weight: 13,
      satisfied:
        (masterBullish && isBullishRl) ||
        (masterBearish && isBearishRl) ||
        (!masterBullish && !masterBearish && rlDecision.action === 'hold'),
    },
    {
      id: 'risk_guard',
      category: 'risk',
      title: '리스크 가드',
      description: '비정상 고변동성 또는 비수정주가 구간에서는 강한 방향성 결론을 제한',
      priority: 'high',
      weight: 12,
      satisfied: features.atrRatio < 0.05 && !(priceBasis === 'unadjusted' && (masterBullish || masterBearish)),
    },
  ];

  const priorityMultiplier = dynamicProfile?.priorityMultiplier ?? DEFAULT_DYNAMIC_PRIORITY_PROFILE.priorityMultiplier;
  const withEffective = checklist.map(rule => {
    const pm = priorityMultiplier[rule.priority] ?? 1;
    const effectiveWeight = rule.weight * pm;
    return { ...rule, effectiveWeight };
  });

  const totalWeight = withEffective.reduce((sum, r) => sum + (r.effectiveWeight ?? r.weight), 0);
  const passedWeight = withEffective.reduce((sum, r) => sum + (r.satisfied ? (r.effectiveWeight ?? r.weight) : 0), 0);
  const score = totalWeight > 0 ? (passedWeight / totalWeight) * 100 : 50;

  return { checklist: withEffective, score };
}

function inferMarketContextFromFeatures(features: FeatureVector): MarketContextInput {
  const marketTrend = features.maAlignment === 1 ? 'bullish' : features.maAlignment === -1 ? 'bearish' : 'neutral';
  const marketVolatility = features.atrRatio > 0.03 ? 'high' : features.atrRatio < 0.015 ? 'low' : 'normal';
  const riskSentiment = marketTrend === 'bearish' && marketVolatility === 'high'
    ? 'risk_off'
    : marketTrend === 'bullish' && marketVolatility !== 'high'
      ? 'risk_on'
      : 'neutral';

  return {
    marketTrend,
    marketVolatility,
    riskSentiment,
    benchmarkMomentum20: features.momentum20,
    sectorMomentum20: features.momentum20,
    sectorRelativeStrength: 0,
  };
}

function blendDynamicProfile(
  features: FeatureVector,
  marketContext: MarketContextInput,
  baseProfile?: DynamicPriorityProfile,
): DynamicPriorityProfile {
  const profile: DynamicPriorityProfile = {
    priorityMultiplier: { ...(baseProfile?.priorityMultiplier ?? DEFAULT_DYNAMIC_PRIORITY_PROFILE.priorityMultiplier) },
    signalKeyMultiplier: { ...(baseProfile?.signalKeyMultiplier ?? DEFAULT_DYNAMIC_PRIORITY_PROFILE.signalKeyMultiplier) },
  };

  // 추세장: 추세/모멘텀 계열 강화
  if (features.adx >= 25 || marketContext.marketTrend !== 'neutral') {
    profile.signalKeyMultiplier.maAlignment = (profile.signalKeyMultiplier.maAlignment ?? 1) * 1.15;
    profile.signalKeyMultiplier.macd = (profile.signalKeyMultiplier.macd ?? 1) * 1.15;
    profile.signalKeyMultiplier.adx = (profile.signalKeyMultiplier.adx ?? 1) * 1.1;
    profile.signalKeyMultiplier.rsi = (profile.signalKeyMultiplier.rsi ?? 1) * 0.95;
  }

  // 횡보장: 평균회귀 계열 강화
  if (features.adx < 20) {
    profile.signalKeyMultiplier.rsi = (profile.signalKeyMultiplier.rsi ?? 1) * 1.2;
    profile.signalKeyMultiplier.bollinger = (profile.signalKeyMultiplier.bollinger ?? 1) * 1.2;
    profile.signalKeyMultiplier.macd = (profile.signalKeyMultiplier.macd ?? 1) * 0.9;
  }

  // 고변동성 / 리스크오프: 리스크 관리 규칙 강화
  if (features.atrRatio > 0.03 || marketContext.riskSentiment === 'risk_off') {
    profile.priorityMultiplier.high *= 1.1;
    profile.signalKeyMultiplier.atr = (profile.signalKeyMultiplier.atr ?? 1) * 1.25;
    profile.signalKeyMultiplier.rlDecision = (profile.signalKeyMultiplier.rlDecision ?? 1) * 0.95;
  }

  // 섹터 상대강도 양호 시 추세 추종 강화
  if (marketContext.sectorRelativeStrength > 2) {
    profile.signalKeyMultiplier.maAlignment = (profile.signalKeyMultiplier.maAlignment ?? 1) * 1.1;
    profile.signalKeyMultiplier.volume = (profile.signalKeyMultiplier.volume ?? 1) * 1.1;
  } else if (marketContext.sectorRelativeStrength < -2) {
    profile.signalKeyMultiplier.atr = (profile.signalKeyMultiplier.atr ?? 1) * 1.1;
    profile.signalKeyMultiplier.rlSynergy = (profile.signalKeyMultiplier.rlSynergy ?? 1) * 0.9;
  }

  return profile;
}

// buildPseudoCandles was permanently removed.
// API 장애 또는 데이터 부족 시 난수 기반 가짜 캔들을 생성하는 것은
// 폭락장에서 허위 매수 신호를 유발할 수 있어 실전 운용에 치명적이다.
// 데이터가 없으면 반드시 hold(현금 보유) 상태로 유지해야 한다.

// ======================== PRE-TRAINING API ========================

export { ACTIONS, DEFAULT_CONFIG };
export type { QLearningConfig };

export const DEFAULT_SIGNAL_WEIGHTS: SignalWeightProfile = {
  sma_5_20: 3,
  sma_20_60: 16,
  sma_60_120: 15,
  maAlignment: 15,
  rsi: 12,
  macd: 12,
  bollinger: 15,
  stochastic: 8,
  atr: 5,
  obv: 8,
  volume: 5,
  adx: 5,
  momentum5: 3,
  momentum20: 15,
  candlePattern: 5,
  rlDecision: 20,
  rlSynergy: 8,
};

export const DEFAULT_DYNAMIC_PRIORITY_PROFILE: DynamicPriorityProfile = {
  priorityMultiplier: {
    high: 1.15,
    medium: 1.0,
    low: 0.9,
  },
  signalKeyMultiplier: {},
};

export function trainOnCandles(
  candles: StockCandle,
  config?: Partial<QLearningConfig>,
  existingState?: QTableState,
): { state: QTableState; trainingResult: RLTrainingResult } {
  const agentConfig = { ...DEFAULT_CONFIG, ...config };
  const agent = existingState
    ? QLearningAgent.fromState(existingState, agentConfig)
    : new QLearningAgent(agentConfig);
  const trainingResult = agent.train(candles);
  return { state: agent.exportState(), trainingResult };
}

function mapSignalNameToWeightKey(name: string): keyof SignalWeightProfile | null {
  if (name.includes('SMA 5/20')) return 'sma_5_20';
  if (name.includes('SMA 20/60')) return 'sma_20_60';
  if (name.includes('SMA 60/120')) return 'sma_60_120';
  if (name.includes('이평선 배열')) return 'maAlignment';
  if (name.includes('RSI')) return 'rsi';
  if (name.includes('MACD')) return 'macd';
  if (name.includes('볼린저')) return 'bollinger';
  if (name.includes('스토캐스틱')) return 'stochastic';
  if (name.includes('ATR')) return 'atr';
  if (name.includes('OBV')) return 'obv';
  if (name.includes('거래량')) return 'volume';
  if (name.includes('ADX')) return 'adx';
  if (name.includes('가격 구조')) return 'candlePattern';
  if (name.includes('RL 강화학습')) return 'rlDecision';
  if (name.includes('RL + 특성공학')) return 'rlSynergy';
  return null;
}

function applyWeightProfile(signals: TechnicalSignal[], profile: SignalWeightProfile): void {
  for (const signal of signals) {
    const key = mapSignalNameToWeightKey(signal.name);
    if (key && key in profile) {
      signal.weight = profile[key];
    }
  }
}

function applyDynamicSignalProfile(signals: TechnicalSignal[], profile: DynamicPriorityProfile): void {
  for (const signal of signals) {
    const key = mapSignalNameToWeightKey(signal.name);
    if (!key) continue;
    const m = profile.signalKeyMultiplier[key] ?? 1;
    signal.weight = Math.max(1, Math.round(signal.weight * m * 10) / 10);
  }
}

export { featuresToState };
export function scoreFeaturesForBacktest(
  features: FeatureVector,
  signalWeights: SignalWeightProfile,
  dynamicProfile?: DynamicPriorityProfile,
  marketContext?: MarketContextInput,
): number {
  const ctx = marketContext ?? inferMarketContextFromFeatures(features);
  const blended = blendDynamicProfile(features, ctx, dynamicProfile);

  // Avoid double-counting highly correlated indicators by selecting one representative per group.
  const trendVote = features.maAlignment;

  const momentumCandidates: Array<{ key: keyof SignalWeightProfile; v: number; strength: number }> = [
    { key: 'rsi', v: features.rsi < 30 ? 1 : features.rsi > 70 ? -1 : features.rsi > 50 ? 0.4 : -0.4, strength: Math.abs(features.rsi - 50) / 50 },
    { key: 'macd', v: features.macdHistogram > 0 ? 1 : -1, strength: Math.abs(features.macdHistogram) },
    { key: 'momentum20', v: clamp(features.momentum20 / 20, -1, 1), strength: Math.abs(features.momentum20) / 20 },
  ].sort((a, b) => b.strength - a.strength);
  const momentumPick = momentumCandidates[0] ?? { key: 'momentum20' as const, v: 0, strength: 0 };

  const meanRevCandidates: Array<{ key: keyof SignalWeightProfile; v: number; strength: number }> = [
    { key: 'bollinger', v: features.bollingerPctB < 0.2 ? 0.8 : features.bollingerPctB > 0.8 ? -0.8 : 0, strength: Math.abs(features.bollingerPctB - 0.5) },
    { key: 'stochastic', v: features.stochK < 20 ? 0.6 : features.stochK > 80 ? -0.6 : 0, strength: Math.abs(features.stochK - 50) / 50 },
  ].sort((a, b) => b.strength - a.strength);
  const meanRevPick = meanRevCandidates[0] ?? { key: 'bollinger' as const, v: 0, strength: 0 };

  const flowCandidates: Array<{ key: keyof SignalWeightProfile; v: number; strength: number }> = [
    { key: 'volume', v: features.volumeRatio > 1.2 ? 0.6 : features.volumeRatio < 0.8 ? -0.3 : 0, strength: Math.abs(features.volumeRatio - 1) },
    { key: 'obv', v: features.obvSlope > 0 ? 0.5 : -0.5, strength: Math.abs(features.obvSlope) },
  ].sort((a, b) => b.strength - a.strength);
  const flowPick = flowCandidates[0] ?? { key: 'volume' as const, v: 0, strength: 0 };

  const votes: Array<{ key: keyof SignalWeightProfile; v: number }> = [
    { key: 'maAlignment', v: trendVote },
    { key: momentumPick.key, v: momentumPick.v },
    { key: meanRevPick.key, v: meanRevPick.v },
    { key: 'atr', v: features.atrRatio > 0.04 ? -0.8 : features.atrRatio < 0.015 ? 0.3 : 0 },
    { key: flowPick.key, v: flowPick.v },
    { key: 'adx', v: features.adx > 25 ? 0.5 : 0 },
    { key: 'candlePattern', v: clamp(features.priceStructure / 100, -1, 1) },
    { key: 'rlDecision', v: features.momentum20 > 0 ? 0.3 : -0.3 },
    { key: 'rlSynergy', v: (features.rsiDivergence + features.obvDivergence) / 2 },
    { key: 'sma_5_20', v: features.sma5_20_cross },
    { key: 'sma_20_60', v: features.sma20_60_cross * 0.8 },
    { key: 'sma_60_120', v: features.sma60_120_cross * 0.8 },
    { key: 'momentum5', v: clamp(features.momentum5 / 10, -1, 1) },
  ];

  let weighted = 0;
  let weightSum = 0;
  for (const vote of votes) {
    const baseW = signalWeights[vote.key] ?? 0;
    const mul = blended.signalKeyMultiplier[vote.key] ?? 1;
    const w = baseW * mul;
    weighted += vote.v * w;
    weightSum += w;
  }

  if (weightSum <= 0) return 50;
  const normalized = weighted / weightSum; // roughly [-1,1]
  return Math.max(0, Math.min(100, 50 + normalized * 40));
}

// ======================== MAIN ANALYSIS ========================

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

export interface TechnicalAnalysisRuntimeOptions {
  // UI 조회 경로에서는 RL 재학습을 끄고(기본),
  // 사전학습된 qTable 기반 추론만 수행해 프리즈를 피한다.
  retrainOnLoad?: boolean;
}

export function runAdvancedTechnicalAnalysis(
  data: StockData,
  pretrainedModel?: PretrainedModelOption,
  runtimeOptions?: TechnicalAnalysisRuntimeOptions,
): AdvancedTechnicalResult {
  const defaultResult: AdvancedTechnicalResult = {
    signals: [], score: 50,
    rlDecision: { action: 'hold', confidence: 0, qValues: { strong_buy: 0, buy: 0, hold: 0, sell: 0, strong_sell: 0 }, stateKey: '', featureImportance: [] },
    rlTraining: { totalEpisodes: 0, totalReward: 0, avgReward: 0, winRate: 50, sharpeRatio: 0, maxDrawdown: 0, avgDrawdown: 0, calmarRatio: 0, tradesExecuted: 0, convergenceHistory: [] },
    features: {} as FeatureVector,
    factorScores: { trend: 0, momentum: 0, volatility: 50, volume: 0, meanReversion: 0, master: 50 },
    featureHistory: [],
    smaData: [], macdData: [], rsiData: [], bollingerData: [], volumeProfile: [],
    supportLevels: [], resistanceLevels: [],
    ruleChecklist: [], ruleScore: 50,
    marketContext: undefined,
    marketRegime: 'unknown',
    priceBasis: 'unadjusted',
    factorTuning: DEFAULT_FACTOR_MODEL_TUNING,
  };

  if (!data.quote) return defaultResult;

  // 실제 캔들 데이터만 허용 — 데이터 부족 시 안전하게 defaultResult 반환
  // (hold 포지션 유지). 난수 기반 pseudo-candle은 폭락장에서 허위 신호를
  // 생성하므로 완전히 제거되었다.
  const candles = data.candles;
  if (!candles || candles.c.length < 30) {
    console.warn('[TechnicalEngine] 캔들 데이터 부족 — 분석 중단, hold 유지.');
    return defaultResult;
  }

  const { c: closes, h: highs, l: lows, o: _opens, v: volumes, t: timestamps } = candles;
  const n = closes.length;

  // 최소 데이터 30일이면 부분 분석 가능
  if (n < 30) return defaultResult;

  // ---- 1. Train Q-Learning Agent (사전학습 모델 활용 가능) ----
  const systemicCtx = pretrainedModel?.systemicContext;
  const agent = pretrainedModel?.qTable
    ? QLearningAgent.fromState(pretrainedModel.qTable)
    : new QLearningAgent();
  const shouldRetrain = runtimeOptions?.retrainOnLoad === true;
  const trainingResult: RLTrainingResult = shouldRetrain
    ? agent.train(candles, systemicCtx)
    : (pretrainedModel?.trainingStats
        ? {
            totalEpisodes: pretrainedModel.trainingStats.totalEpisodes,
            totalReward: 0,
            avgReward: 0,
            winRate: pretrainedModel.trainingStats.avgWinRate,
            sharpeRatio: pretrainedModel.trainingStats.avgSharpe,
            maxDrawdown: pretrainedModel.trainingStats.avgMaxDrawdown,
            avgDrawdown:
              pretrainedModel.trainingStats.avgAvgDrawdown ?? pretrainedModel.trainingStats.avgMaxDrawdown,
            calmarRatio: pretrainedModel.trainingStats.avgCalmarRatio ?? 0,
            tradesExecuted: pretrainedModel.trainingStats.avgTradesExecuted ?? 0,
            convergenceHistory: [],
          }
        : {
            totalEpisodes: 0,
            totalReward: 0,
            avgReward: 0,
            winRate: 50,
            sharpeRatio: 0,
            maxDrawdown: 0,
            avgDrawdown: 0,
            calmarRatio: 0,
            tradesExecuted: 0,
            convergenceHistory: [],
          });

  // ---- 2. Extract current features ----
  const currentFeatures = extractFeatures(candles, n - 1)!;
  const rlDecision = agent.decide(currentFeatures, systemicCtx);

  // ---- 3. Generate chart data ----
  const sma5Series = sma(closes, 5);
  const sma20Series = sma(closes, 20);
  const sma60Series = sma(closes, 60);
  const sma120Series = sma(closes, 120);

  const smaData = timestamps.map((t, i) => ({
    date: new Date(t * 1000).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' }),
    price: closes[i],
    sma5: sma5Series[i],
    sma20: sma20Series[i],
    sma60: sma60Series[i],
    sma120: sma120Series[i],
  }));

  const macdResult = calcMACD(closes);
  const macdData = timestamps.slice(26).map((t, i) => ({
    date: new Date(t * 1000).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' }),
    macd: macdResult.macd[i + 26],
    signal: macdResult.signal[i + 26] || 0,
    histogram: macdResult.histogram[i + 26],
  }));

  const rsiSeries = calcRSISeries(closes);
  const rsiData = timestamps.map((t, i) => ({
    date: new Date(t * 1000).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' }),
    rsi: rsiSeries[i],
  }));

  const bollingerData = timestamps.map((t, i) => {
    if (i < 19) return { date: new Date(t * 1000).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' }), upper: closes[i], middle: closes[i], lower: closes[i], price: closes[i] };
    const s = closes.slice(i - 19, i + 1);
    const mean = s.reduce((a, b) => a + b, 0) / 20;
    const sd = stdDev(s);
    return {
      date: new Date(t * 1000).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' }),
      upper: mean + 2 * sd,
      middle: mean,
      lower: mean - 2 * sd,
      price: closes[i],
    };
  });

  const vol20Avg = volumes.map((_, i) => {
    if (i < 19) return volumes[i];
    return volumes.slice(i - 19, i + 1).reduce((a, b) => a + b, 0) / 20;
  });
  const volumeProfile = timestamps.slice(-60).map((t, ii) => {
    const i = n - 60 + ii;
    return {
      date: new Date(t * 1000).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' }),
      volume: volumes[i],
      avgVolume: vol20Avg[i],
      ratio: vol20Avg[i] !== 0 ? volumes[i] / vol20Avg[i] : 1,
    };
  });

  // Feature history (last 30 days) — 연속형 가격 구조·지지저항 포함
  const featureHistory = [];
  for (let i = Math.max(120, n - 30); i < n; i++) {
    const feat = extractFeatures(candles, i);
    if (feat) {
      featureHistory.push({
        date: new Date(timestamps[i] * 1000).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' }),
        features: {
          disparity5: feat.disparity5,
          disparity20: feat.disparity20,
          momentum20: feat.momentum20,
          rsi: feat.rsi,
          macdHistogram: feat.macdHistogram,
          volumeRatio: feat.volumeRatio,
          priceStructure: feat.priceStructure,
          supportProximity: feat.supportProximity,  // 추가: 지지선 거리
          resistanceProximity: feat.resistanceProximity, // 추가: 저항선 거리
        },
        price: closes[i],
      });
    }
  }

  // Support/Resistance
  const { supports, resistances } = findSupportResistance(closes, highs, lows);

  const marketContext = pretrainedModel?.marketContext
    ? {
        ...pretrainedModel.marketContext,
        sectorRelativeStrength: systemicCtx?.sectorRelativeStrength ?? pretrainedModel.marketContext.sectorRelativeStrength,
      }
    : {
        ...inferMarketContextFromFeatures(currentFeatures),
        sectorRelativeStrength: systemicCtx?.sectorRelativeStrength ?? 0,
      };
  const dynamicPriorityProfile = blendDynamicProfile(currentFeatures, marketContext, pretrainedModel?.dynamicPriorityProfile);
  const marketRegime = inferTechnicalRegime(systemicCtx);
  const priceBasis: 'adjusted' | 'unadjusted' = candles.adjusted === false ? 'unadjusted' : 'adjusted';
  const effectiveFactorTuning = normalizeFactorModelTuning(pretrainedModel?.factorModelTuning ?? undefined);
  const factorScores = calcFactorModelScores(currentFeatures, candles, n - 1, marketRegime, effectiveFactorTuning);
  if (priceBasis === 'unadjusted') {
    factorScores.master = Math.round((50 + (factorScores.master - 50) * 0.35) * 10) / 10;
  }

  // ---- 4. Generate traditional signals with RL-enhanced scoring ----
  const signals: TechnicalSignal[] = [];
  const volumeConfirmed = currentFeatures.volumeRatio >= 1.2 || currentFeatures.volumeSpike === 1;

  signals.push({
    name: '데이터 기준',
    type: priceBasis === 'adjusted' ? 'bullish' : 'bearish',
    description: priceBasis === 'adjusted'
      ? '모든 계산은 배당·분할 반영 수정주가를 기준으로 수행됨'
      : '수정주가 부재로 명목주가 fallback 사용 중 — 분할·배당락 구간에서 해석 신뢰도 낮음',
    value: priceBasis === 'adjusted' ? 'Adjusted price basis' : 'Raw close fallback',
    weight: 16,
  });

  signals.push({
    name: '팩터 마스터 스코어',
    type: factorScores.master > effectiveFactorTuning.masterBuyThreshold ? 'bullish' : factorScores.master < effectiveFactorTuning.masterSellThreshold ? 'bearish' : 'neutral',
    description: `레짐 ${marketRegime} · 학습 튜닝 ${pretrainedModel?.factorModelTuning ? '적용' : '기본값'} | 추세 ${factorScores.trend.toFixed(1)}, 모멘텀 ${factorScores.momentum.toFixed(1)}, 변동성 ${factorScores.volatility.toFixed(1)}, 거래량 ${factorScores.volume.toFixed(1)}, 평균회귀 ${factorScores.meanReversion.toFixed(1)}`,
    value: `Master: ${factorScores.master.toFixed(1)} / 100 (매수>${effectiveFactorTuning.masterBuyThreshold.toFixed(0)}, 매도<${effectiveFactorTuning.masterSellThreshold.toFixed(0)})`,
    weight: 18,
  });

  if (systemicCtx) {
    const tail = systemicCtx.lowerTailDependence ?? 0;
    const stress = systemicCtx.marketStressScore ?? 0;
    const sectorGap = systemicCtx.sectorValuationGap;
    const sectorRs = systemicCtx.sectorRelativeStrength ?? 0;
    signals.push({
      name: '시스템 리스크·상대가치',
      type: (tail > 0.3 && stress > 0.6) || (sectorGap != null && sectorGap > 0.25)
        ? 'bearish'
        : (sectorRs > 2 && (sectorGap == null || sectorGap < 0.15))
          ? 'bullish'
          : 'neutral',
      description: `하방꼬리의존 ${tail.toFixed(2)}, 스트레스 ${stress.toFixed(2)}, 섹터 상대강도 ${sectorRs.toFixed(1)}%p${sectorGap != null ? `, 섹터대비 밸류 갭 ${(sectorGap * 100).toFixed(1)}%` : ''}`,
      value: `Tail ${tail.toFixed(2)} / Stress ${stress.toFixed(2)}`,
      weight: 12,
    });
  }

  // SMA signals
  const curSma5 = sma5Series[n - 1];
  const curSma20 = sma20Series[n - 1];
  const curSma60 = sma60Series[n - 1];
  const curSma120 = sma120Series[n - 1];

  if (curSma5 !== null && curSma20 !== null) {
    signals.push({
      name: 'SMA 5/20 크로스',
      type: curSma5 > curSma20 ? 'bullish' : 'bearish',
      description: currentFeatures.sma5_20_cross !== 0
        ? (currentFeatures.sma5_20_cross > 0
          ? `5일선 상향 돌파(골든크로스)${volumeConfirmed ? ' + 거래량 확인' : ' (거래량 확인 필요)'}`
          : `5일선 하향 이탈(데드크로스)${volumeConfirmed ? ' + 거래량 확인' : ' (거래량 확인 필요)'}`)
        : (curSma5 > curSma20 ? '5일선이 20일선 위에서 유지 중 (상승 우위)' : '5일선이 20일선 아래에서 유지 중 (하락 우위)'),
      value: `SMA5: ${curSma5.toFixed(2)} / SMA20: ${curSma20.toFixed(2)} | 이격도: ${currentFeatures.disparity5.toFixed(1)}%`,
      weight: 10,
    });
  }

  if (curSma20 !== null && curSma60 !== null) {
    signals.push({
      name: 'SMA 20/60 크로스',
      type: curSma20 > curSma60 ? 'bullish' : 'bearish',
      description: curSma20 > curSma60 ? '중기 상승 추세 확인' : '중기 하락 추세 경고',
      value: `SMA20: ${curSma20.toFixed(2)} / SMA60: ${curSma60.toFixed(2)} | 이격도: ${currentFeatures.disparity20.toFixed(1)}%`,
      weight: 12,
    });
  }

  if (curSma60 !== null && curSma120 !== null) {
    signals.push({
      name: 'SMA 60/120 크로스',
      type: curSma60 > curSma120 ? 'bullish' : 'bearish',
      description: curSma60 > curSma120 ? '장기 상승 추세 확인' : '장기 하락 추세 경고',
      value: `SMA60: ${curSma60.toFixed(2)} / SMA120: ${curSma120.toFixed(2)} | 이격도60: ${currentFeatures.disparity60.toFixed(1)}%`,
      weight: 15,
    });
  }

  // 이평선 배열
  signals.push({
    name: '이평선 배열',
    type: currentFeatures.maAlignment === 1 ? 'bullish' : currentFeatures.maAlignment === -1 ? 'bearish' : 'neutral',
    description: currentFeatures.maAlignment === 1 ? '정배열 (5>20>60>120) — 강한 상승 추세' : currentFeatures.maAlignment === -1 ? '역배열 (5<20<60<120) — 강한 하락 추세' : '혼합 배열 — 추세 전환 중',
    value: `5: ${curSma5?.toFixed(1) || '-'} | 20: ${curSma20?.toFixed(1) || '-'} | 60: ${curSma60?.toFixed(1) || '-'} | 120: ${curSma120?.toFixed(1) || '-'}`,
    weight: 15,
  });

  // RSI
  const prevRsi = rsiSeries[rsiSeries.length - 2] ?? currentFeatures.rsi;
  const rsiExitingOverbought = prevRsi >= 70 && currentFeatures.rsi < 70;
  const rsiExitingOversold = prevRsi <= 30 && currentFeatures.rsi > 30;
  let rsiType: 'bullish' | 'bearish' | 'neutral' = 'neutral';
  if (rsiExitingOverbought || (currentFeatures.rsi > 70 && (currentFeatures.rsiSlope < 0 || currentFeatures.rsiDivergence < 0))) rsiType = 'bearish';
  else if (rsiExitingOversold || (currentFeatures.rsi < 30 && (currentFeatures.rsiSlope > 0 || currentFeatures.rsiDivergence > 0))) rsiType = 'bullish';
  else if (currentFeatures.rsi > 50 && currentFeatures.rsiSlope > 0) rsiType = 'bullish';
  else if (currentFeatures.rsi < 50 && currentFeatures.rsiSlope < 0) rsiType = 'bearish';

  signals.push({
    name: 'RSI (14)',
    type: rsiType,
    description: `RSI ${currentFeatures.rsi.toFixed(1)} | 기울기: ${currentFeatures.rsiSlope > 0 ? '상승' : '하락'} | ${currentFeatures.rsiDivergence !== 0 ? (currentFeatures.rsiDivergence > 0 ? '상승 다이버전스' : '하락 다이버전스') : '다이버전스 없음'} | 단독 예언도구가 아니라 현재 모멘텀 상태 측정값`,
    value: `RSI: ${currentFeatures.rsi.toFixed(1)} | Slope: ${currentFeatures.rsiSlope.toFixed(2)}`,
    weight: 12,
  });

  // MACD
  signals.push({
    name: 'MACD',
    type: currentFeatures.macdHistogram > 0 ? 'bullish' : 'bearish',
    description: `히스토그램: ${currentFeatures.macdHistogram > 0 ? '양' : '음'} | 기울기: ${currentFeatures.macdSlope > 0 ? '↑ 확대' : '↓ 축소'} ${currentFeatures.macdCross !== 0 ? (currentFeatures.macdCross > 0 ? '| 🔥 골든크로스!' : '| ⚠️ 데드크로스!') : ''}`,
    value: `Histogram: ${currentFeatures.macdHistogram.toFixed(3)} | Slope: ${currentFeatures.macdSlope.toFixed(4)}`,
    weight: 12,
  });

  // 볼린저
  const upperBandWalk = currentFeatures.maAlignment === 1 && currentFeatures.bollingerPctB >= 0.8 && currentFeatures.momentum20 > 0;
  const lowerBandWalk = currentFeatures.maAlignment === -1 && currentFeatures.bollingerPctB <= 0.2 && currentFeatures.momentum20 < 0;
  const bollingerType: 'bullish' | 'bearish' | 'neutral' = upperBandWalk
    ? 'bullish'
    : lowerBandWalk
      ? 'bearish'
      : currentFeatures.bollingerPctB > 0.9
        ? 'bearish'
        : currentFeatures.bollingerPctB < 0.1
          ? 'bullish'
          : 'neutral';

  signals.push({
    name: '볼린저 밴드',
    type: bollingerType,
    description: `%B: ${(currentFeatures.bollingerPctB * 100).toFixed(1)}% | 밴드폭: ${(currentFeatures.bollingerWidth * 100).toFixed(2)}% ${upperBandWalk ? '| 상단 밴드워크(추세 지속)' : lowerBandWalk ? '| 하단 밴드워크(하락 추세 지속)' : ''}${currentFeatures.bollingerWidth < 0.03 ? '| 스퀴즈 구간' : ''}`,
    value: `%B: ${(currentFeatures.bollingerPctB * 100).toFixed(1)}% | Width: ${(currentFeatures.bollingerWidth * 100).toFixed(2)}%`,
    weight: 8,
  });

  // 스토캐스틱
  signals.push({
    name: '스토캐스틱',
    type: currentFeatures.stochCross > 0 ? 'bullish' : currentFeatures.stochCross < 0 ? 'bearish' : (currentFeatures.stochK > 80 ? 'bearish' : currentFeatures.stochK < 20 ? 'bullish' : 'neutral'),
    description: `K: ${currentFeatures.stochK.toFixed(1)} | D: ${currentFeatures.stochD.toFixed(1)} ${currentFeatures.stochCross > 0 ? '| 🔥 과매도 골든크로스!' : currentFeatures.stochCross < 0 ? '| ⚠️ 과매수 데드크로스!' : ''}`,
    value: `K: ${currentFeatures.stochK.toFixed(1)} | D: ${currentFeatures.stochD.toFixed(1)}`,
    weight: 8,
  });

  // ATR / 변동성
  signals.push({
    name: 'ATR 변동성',
    type: currentFeatures.atrRatio > 0.04 ? 'bearish' : currentFeatures.atrRatio < 0.015 ? 'bullish' : 'neutral',
    description: `ATR: ${currentFeatures.atr.toFixed(2)} (가격 대비 ${(currentFeatures.atrRatio * 100).toFixed(2)}%) ${currentFeatures.atrRatio > 0.04 ? '— 고변동성 주의' : currentFeatures.atrRatio < 0.015 ? '— 저변동성 안정' : ''}`,
    value: `ATR: ${currentFeatures.atr.toFixed(2)} | Ratio: ${(currentFeatures.atrRatio * 100).toFixed(2)}%`,
    weight: 5,
  });

  // OBV
  signals.push({
    name: 'OBV 추세',
    type: currentFeatures.obvSlope > 0.001 ? 'bullish' : currentFeatures.obvSlope < -0.001 ? 'bearish' : 'neutral',
    description: `OBV 기울기: ${currentFeatures.obvSlope > 0 ? '↑ 상승' : '↓ 하락'} ${currentFeatures.obvDivergence !== 0 ? (currentFeatures.obvDivergence > 0 ? '| 🔥 거래량 상승 다이버전스!' : '| ⚠️ 거래량 하락 다이버전스!') : ''}`,
    value: `Slope: ${currentFeatures.obvSlope.toFixed(4)} | Divergence: ${currentFeatures.obvDivergence}`,
    weight: 8,
  });

  // 거래량
  signals.push({
    name: '거래량 분석',
    type: currentFeatures.volumeRatio > 1.5 ? 'bullish' : currentFeatures.volumeRatio < 0.5 ? 'bearish' : 'neutral',
    description: `5일 평균 / 20일 평균: ${(currentFeatures.volumeRatio * 100).toFixed(0)}% | CMF20: ${currentFeatures.cmf20.toFixed(3)} ${currentFeatures.volumeSpike ? '| 거래량 급증' : ''}`,
    value: `Ratio: ${currentFeatures.volumeRatio.toFixed(2)} | LogRatio: ${currentFeatures.logVolumeRatio.toFixed(2)} | CMF20: ${currentFeatures.cmf20.toFixed(3)}`,
    weight: 5,
  });

  // ADX
  signals.push({
    name: 'ADX 추세 강도',
    type: currentFeatures.adx > 25 ? (currentFeatures.momentum20 > 0 ? 'bullish' : 'bearish') : 'neutral',
    description: `ADX: ${currentFeatures.adx.toFixed(1)} ${currentFeatures.adx > 40 ? '— 매우 강한 추세' : currentFeatures.adx > 25 ? '— 추세 존재' : '— 추세 약함/횡보'}`,
    value: `ADX: ${currentFeatures.adx.toFixed(1)}`,
    weight: 5,
  });

  signals.push({
    name: '가격 구조 압력',
    type: currentFeatures.priceStructure > 15 ? 'bullish' : currentFeatures.priceStructure < -15 ? 'bearish' : 'neutral',
    description: `꼬리 길이·몸통·종가 위치를 연속 점수화한 상태 측정값 | ${currentFeatures.priceStructure > 15 ? '하단 흡수/반등 압력' : currentFeatures.priceStructure < -15 ? '상단 분배/매도 압력' : '뚜렷한 구조 우위 없음'}`,
    value: `Structure: ${currentFeatures.priceStructure.toFixed(1)} / 100`,
    weight: 5,
  });

  // RL 종합 판단
  const actionLabels: Record<RLAction, string> = {
    strong_buy: '적극 매수', buy: '매수', hold: '보유', sell: '매도', strong_sell: '적극 매도'
  };
  const actionTypes: Record<RLAction, 'bullish' | 'bearish' | 'neutral'> = {
    strong_buy: 'bullish', buy: 'bullish', hold: 'neutral', sell: 'bearish', strong_sell: 'bearish'
  };

  signals.push({
    name: `🤖 RL 강화학습 판단`,
    type: actionTypes[rlDecision.action],
    description: `Q-Learning 에이전트 판단: ${actionLabels[rlDecision.action]} (신뢰도: ${rlDecision.confidence.toFixed(0)}%) | 승률: ${trainingResult.winRate.toFixed(1)}% | 샤프: ${trainingResult.sharpeRatio.toFixed(2)} | MDD: ${trainingResult.maxDrawdown.toFixed(1)}% | 칼마: ${trainingResult.calmarRatio.toFixed(2)}`,
    value: `Action: ${actionLabels[rlDecision.action]} | Confidence: ${rlDecision.confidence.toFixed(0)}%`,
    weight: 20,
  });

  // ---- RL + 특성공학 통합 시너지 신호 ----
  // 두 분석 모듈이 같은 방향을 가리킬 때 신뢰도를 높이고,
  // 반대 방향일 때 경고를 통해 리스크 관리를 돕는 통합 신호
  {
    const rlIsBullish = ['strong_buy', 'buy'].includes(rlDecision.action);
    const rlIsBearish = ['strong_sell', 'sell'].includes(rlDecision.action);

    const nearSupport = currentFeatures.supportProximity < 0.03;
    const nearResistance = currentFeatures.resistanceProximity < 0.03;
    const strongTrend = factorScores.trend > 25;
    const strongMeanReversion = factorScores.meanReversion > 25;
    const bearishTrend = factorScores.trend < -25;
    const bearishMeanReversion = factorScores.meanReversion < -25;
    const structureBullish = currentFeatures.priceStructure > 15;
    const structureBearish = currentFeatures.priceStructure < -15;

    // 다이버전스 동의 여부
    const divergenceAgreesUp = currentFeatures.rsiDivergence > 0 || currentFeatures.obvDivergence > 0;
    const divergenceAgreesDown = currentFeatures.rsiDivergence < 0 || currentFeatures.obvDivergence < 0;

    let synergyType: 'bullish' | 'bearish' | 'neutral' = 'neutral';
    let synergyDesc = '';
    let synergyWeight = 6;

    const upReasons: string[] = [];
    const downReasons: string[] = [];

    if (rlIsBullish && (strongTrend || strongMeanReversion)) upReasons.push('RL·팩터모델 상승 일치');
    if (rlIsBullish && structureBullish) upReasons.push('가격 구조 반등 압력');
    if (rlIsBullish && nearSupport) upReasons.push('지지선 근접');
    if (rlIsBullish && divergenceAgreesUp) upReasons.push('다이버전스 상승 확인');
    if (rlIsBearish && (bearishTrend || bearishMeanReversion)) downReasons.push('RL·팩터모델 하락 일치');
    if (rlIsBearish && structureBearish) downReasons.push('가격 구조 상단 압력');
    if (rlIsBearish && nearResistance) downReasons.push('저항선 근접');
    if (rlIsBearish && divergenceAgreesDown) downReasons.push('다이버전스 하락 확인');

    if (upReasons.length >= 2) {
      synergyType = 'bullish';
      synergyDesc = `✅ 다중 시너지 — ${upReasons.join(' + ')} (신호 신뢰도 ↑)`;
      synergyWeight = 12;
    } else if (upReasons.length === 1) {
      synergyType = 'bullish';
      synergyDesc = `✅ ${upReasons[0]} — 단일 시너지 확인`;
      synergyWeight = 8;
    } else if (downReasons.length >= 2) {
      synergyType = 'bearish';
      synergyDesc = `⚠️ 다중 하락 시너지 — ${downReasons.join(' + ')} (하락 신호 신뢰도 ↑)`;
      synergyWeight = 12;
    } else if (downReasons.length === 1) {
      synergyType = 'bearish';
      synergyDesc = `⚠️ ${downReasons[0]} — 단일 하락 시너지 확인`;
      synergyWeight = 8;
    } else if ((rlIsBullish && structureBearish) || (rlIsBearish && structureBullish)) {
      synergyType = 'neutral';
      synergyDesc = `🔀 RL(${actionLabels[rlDecision.action]})과 가격 구조/팩터 방향 불일치 — 추가 확인 필요`;
      synergyWeight = 4;
    } else {
      synergyDesc = 'RL과 특성공학 신호가 명확한 방향 미제시 — 관망';
      synergyWeight = 3;
    }

    signals.push({
      name: '🔗 RL + 특성공학 통합 신호',
      type: synergyType,
      description: synergyDesc,
      value: `Trend ${factorScores.trend.toFixed(1)} | MeanRev ${factorScores.meanReversion.toFixed(1)} | 지지근접 ${nearSupport ? 'Y' : 'N'} | 저항근접 ${nearResistance ? 'Y' : 'N'} | 구조 ${currentFeatures.priceStructure.toFixed(1)}`,
      weight: synergyWeight,
    });
  }

  // ---- 5. Apply weight profile & calculate composite score ----
  if (pretrainedModel?.signalWeights) {
    applyWeightProfile(signals, pretrainedModel.signalWeights);
  }
  applyDynamicSignalProfile(signals, dynamicPriorityProfile);

  let totalWeight = 0, weightedScore = 0;
  for (const s of signals) {
    totalWeight += s.weight;
    const signalScore = s.type === 'bullish' ? 80 : s.type === 'bearish' ? 20 : 50;
    weightedScore += signalScore * s.weight;
  }
  const technicalScore = totalWeight > 0 ? weightedScore / totalWeight : 50;
  const { checklist: ruleChecklist, score: ruleScore } = calcRuleBasedChecklist(
    currentFeatures,
    factorScores,
    rlDecision,
    priceBasis,
    marketRegime,
    dynamicPriorityProfile,
    { buy: effectiveFactorTuning.masterBuyThreshold, sell: effectiveFactorTuning.masterSellThreshold },
  );
  const rlActionScore: Record<RLAction, number> = {
    strong_buy: 90, buy: 75, hold: 50, sell: 25, strong_sell: 10,
  };
  let score = factorScores.master * 0.7 + technicalScore * 0.15 + ruleScore * 0.15;
  score = score * 0.9 + rlActionScore[rlDecision.action] * 0.1;
  if (priceBasis === 'unadjusted') {
    score = 50 + (score - 50) * 0.35;
  }

  return {
    signals, score,
    rlDecision, rlTraining: trainingResult,
    isPretrained: !shouldRetrain && !!pretrainedModel?.trainingStats,
    features: currentFeatures, factorScores, featureHistory,
    smaData, macdData, rsiData, bollingerData, volumeProfile,
    supportLevels: supports, resistanceLevels: resistances,
    ruleChecklist, ruleScore,
    marketContext,
    marketRegime,
    priceBasis,
    factorTuning: effectiveFactorTuning,
  };
}
