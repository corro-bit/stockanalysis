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

function SignalBadge({ signal }: { signal: TechnicalSignal }) {
  const colors = {
    bullish: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-400',
    bearish: 'border-rose-500/40 bg-rose-500/10 text-rose-400',
    neutral: 'border-slate-500/40 bg-slate-500/10 text-slate-400',
  };
  const icons = {
    bullish: <TrendingUp size={14} />,
    bearish: <TrendingDown size={14} />,
    neutral: <Minus size={14} />,
  };

  return (
    <div className={`rounded-xl border p-4 ${colors[signal.type]}`}>
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2 font-semibold text-sm">{icons[signal.type]} {signal.name}</div>
        <span className="text-xs opacity-70">가중치: {signal.weight}%</span>
      </div>
      <p className="text-xs opacity-80 mb-1">{signal.description}</p>
      <p className="text-xs font-mono opacity-60">{signal.value}</p>
    </div>
  );
}

const ACTION_LABELS: Record<RLAction, string> = {
  strong_buy: '적극 매수', buy: '매수', hold: '보유', sell: '매도', strong_sell: '적극 매도'
};
const ACTION_COLORS: Record<RLAction, string> = {
  strong_buy: 'text-emerald-400', buy: 'text-green-400', hold: 'text-amber-400', sell: 'text-orange-400', strong_sell: 'text-rose-400'
};
/** API confidence: 0~1 또는 이미 백분율 */
function normalizeDrlConfidence(c: number): number {
  if (!Number.isFinite(c)) return 0;
  if (c >= 0 && c <= 1) return c * 100;
  return Math.min(100, Math.max(0, c));
}

function parseDrlActionToRl(raw: string): RLAction {
  const n = raw.trim().toLowerCase().replace(/[\s-]+/g, '_');
  if (['buy', 'hold', 'sell'].includes(n)) return n as RLAction;
  return 'hold';
}

type ChartTab = 'price' | 'macd' | 'rsi' | 'bollinger' | 'volume' | 'kronos5m' | 'kronos' | 'kronosLong';

const clampScore = (v: number) => Math.max(0, Math.min(100, v));

/**
 * 직접 factor로 스케일링 — fallback 용도로만 사용
 * (tanh 대신 fat-tail 보존 활성화 함수 적용)
 */
const centeredScale = (v: number, factor: number) => {
  const z = v * factor;
  // tanh 대신: f(z) = z / sqrt(1 + z²)
  // 동일한 중심 대칭이지만 극단값 포화가 더 느리다.
  // z=1: 0.707 (tanh=0.762), z=3: 0.949 (tanh=0.995)
  const activation = z / Math.sqrt(1 + z * z);
  return clampScore(50 + activation * 50);
};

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
const robustCenteredScale = (value: number, samples: number[], fallbackFactor: number) => {
  const finite = samples.filter(Number.isFinite);
  if (finite.length < 8) return centeredScale(value, fallbackFactor);

  const absValues = finite.map(Math.abs).sort((a, b) => a - b);
  // p95 사용: p90 대비 scale이 더 커져 극단 이벤트 포화가 늦어진다.
  const p95 = absValues[Math.floor((absValues.length - 1) * 0.95)] ?? 0;
  const scale = Math.max(p95, 1e-6);

  const z = value / scale;
  const sign = z >= 0 ? 1 : -1;
  const absZ = Math.abs(z);
  // fat-tail 활성화: 1 - 1/(1 + |z|*c), c=0.6 → 수렴이 느려 극단값 구분 가능
  const activation = 1 - 1 / (1 + absZ * 0.6);
  return clampScore(50 + sign * activation * 50);
};

const RADAR_HELP: Record<string, string> = {
  이격도: '20일 이격도를 중심으로 가격 과열/침체 수준을 0~100으로 정규화한 값입니다. 50은 중립, 높을수록 과열 구간에 가깝습니다.',
  MACD: 'MACD 히스토그램을 비선형 스케일로 정규화한 값입니다. 50은 중립, 높을수록 상방 모멘텀이 강합니다.',
  RSI: 'RSI(0~100) 그대로 반영합니다. 일반적으로 70 이상 과매수, 30 이하 과매도로 해석합니다.',
  볼린저: '볼린저 %B(0~1)를 0~100으로 변환한 값입니다. 50은 중앙 밴드 부근입니다.',
  스토캐스틱: 'Stochastic %K(0~100) 값을 사용합니다. 단기 과열/침체 강도를 보여줍니다.',
  모멘텀: '20일 가격 모멘텀을 정규화한 값입니다. 50은 중립, 높을수록 상승 탄력이 큽니다.',
  거래량: '최근 5일/20일 평균 거래량 비율을 정규화한 값입니다. 높을수록 거래 에너지가 강합니다.',
  ADX: 'ADX(추세 강도, 0~100) 값입니다. 보통 25 이상이면 추세가 존재한다고 봅니다.',
};

const fmtMetricPct = (v: number | null | undefined, digits = 1) =>
  typeof v === 'number' && Number.isFinite(v) ? `${(v * 100).toFixed(digits)}%` : '—';

const fmtSignedMetricPct = (v: number | null | undefined, digits = 1) => {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '—';
  const sign = v > 0 ? '+' : v < 0 ? '-' : '';
  return `${sign}${Math.abs(v * 100).toFixed(digits)}%`;
};

/** 5d cumulative log-return y → simple return ≈ exp(y)−1 for display */
function logReturnFiveDToApproxSimplePct(logY: number): string {
  if (!Number.isFinite(logY)) return '—';
  const clipped = Math.max(-8, Math.min(8, logY));
  const simple = Math.exp(clipped) - 1;
  const sign = simple > 0 ? '+' : simple < 0 ? '-' : '';
  return `${sign}${(Math.abs(simple) * 100).toFixed(2)}%`;
}

function fmtLogYSigned(v: number, digits = 4): string {
  if (!Number.isFinite(v)) return '—';
  const sign = v > 0 ? '+' : v < 0 ? '-' : '';
  return `${sign}${Math.abs(v).toFixed(digits)}`;
}

function getXgbHorizonDays(prediction: DRLPredictionV2 | null | undefined): number {
  const explicit = prediction?.xgb_horizon_days;
  if (typeof explicit === 'number' && Number.isFinite(explicit) && explicit > 0) {
    return Math.trunc(explicit);
  }
  const match = prediction?.xgb_target_kind?.match(/(?:^|_)(\d+)d(?:_|$)/i);
  const parsed = match ? Number(match[1]) : NaN;
  return Number.isFinite(parsed) && parsed > 0 ? Math.trunc(parsed) : 5;
}

function fmtThresholdPct(value: number | null | undefined): string {
  const threshold = typeof value === 'number' && Number.isFinite(value) ? value : 0.02;
  const pct = threshold * 100;
  const digits = Math.abs(pct) < 0.1 ? 2 : Math.abs(pct) < 1 ? 1 : Number.isInteger(pct) ? 0 : 1;
  return `${pct.toFixed(digits)}%`;
}

/** 백엔드 `xgb_probability_target_kind` — 이진 로지스틱(5d up) vs 회귀+분포. */
function isXgbBinaryClassification(pred: DRLPredictionV2 | null | undefined): boolean {
  const k = pred?.xgb_probability_target_kind ?? '';
  return /binary|Pr\(y=1\)/i.test(k);
}

/** 변동성 정규화 타겟(ATR 배수)인지 여부. */
function isVolAdjTarget(pred: DRLPredictionV2 | null | undefined): boolean {
  const k = pred?.xgb_target_kind ?? '';
  return /voladj|atr/i.test(k);
}

function fmtThresholdLabelForPrediction(pred: DRLPredictionV2 | null | undefined): string {
  const v = pred?.xgb_probability_threshold;
  const threshold = typeof v === 'number' && Number.isFinite(v) ? v : 0.02;
  if (isVolAdjTarget(pred)) return `${threshold.toFixed(2)}×ATR`;
  return fmtThresholdPct(threshold);
}

function fmtMuLabelForPrediction(pred: DRLPredictionV2): string {
  const v = pred.xgb_return_10d;
  if (isVolAdjTarget(pred)) {
    if (!Number.isFinite(v)) return '—';
    const sign = v > 0 ? '+' : v < 0 ? '-' : '';
    return `${sign}${Math.abs(v).toFixed(2)}×ATR`;
  }
  return formatPctValue(v);
}

/** 이진: P(y=1)가 중립 50% 대비 얼마나 상방인지 0~100 (수익 허들과 단위가 달라 별도 스케일). */
function xgbBinaryBullishExcess(prob: number | undefined): number {
  const p = typeof prob === 'number' && Number.isFinite(prob) ? prob : 0.5;
  return Math.max(0, Math.min(100, (p - 0.5) * 200));
}

function describeXgbBinaryLabel(pred: DRLPredictionV2, horizonDays: number): string {
  const hurdle = fmtThresholdPct(pred.xgb_probability_threshold);
  return `${horizonDays}거래일 누적 수익률 > ${hurdle} 인 경우(학습 라벨)에 대한 예측 확률 — 이진 분류`;
}

type ModelFeatureGroup = 'tech' | 'fund' | 'macro' | 'meta' | 'alpha' | 'portfolio';

/** Must match `STATE_COLUMNS` in `backend/ml/env_stock_trading.py` (order + length). */
const MODEL_STATE_FEATURES: Array<{
  key: string;
  label: string;
  group: ModelFeatureGroup;
  help: string;
}> = [
  { key: 'tech_rsi', label: 'RSI', group: 'tech', help: '상대강도지수. 과열/침체 모멘텀을 [-1,1]로 정규화한 입력입니다.' },
  { key: 'tech_macd_hist', label: 'MACD Hist', group: 'tech', help: 'MACD 히스토그램. 추세 전환 강도를 나타냅니다.' },
  { key: 'tech_bollinger_pctb', label: 'Bollinger %B', group: 'tech', help: '볼린저 밴드 내 가격 위치입니다.' },
  { key: 'tech_atr_ratio', label: 'ATR Ratio', group: 'tech', help: '가격 대비 변동성 크기입니다.' },
  { key: 'tech_sma_gap_5_20', label: 'SMA 5/20', group: 'tech', help: '5일-20일 평균선 이격입니다.' },
  { key: 'tech_sma_gap_20_60', label: 'SMA 20/60', group: 'tech', help: '20일-60일 평균선 이격입니다.' },
  { key: 'tech_sma_gap_60_120', label: 'SMA 60/120', group: 'tech', help: '60일-120일 평균선 이격입니다.' },
  { key: 'tech_momentum_5', label: 'Momentum 5D', group: 'tech', help: '5거래일 가격 모멘텀입니다.' },
  { key: 'tech_momentum_20', label: 'Momentum 20D', group: 'tech', help: '20거래일 가격 모멘텀입니다.' },
  { key: 'tech_volume_z', label: 'Volume Z', group: 'tech', help: '거래량 이상치/수급 에너지입니다.' },
  { key: 'tech_vol_ratio_5_20', label: 'Vol 5/20', group: 'tech', help: '단기/중기 거래량 비율(로그·비선형 스케일)입니다.' },
  { key: 'tech_buy_pressure_5', label: 'Buy Pressure 5D', group: 'tech', help: '5일 부호 거래량 기반 매수 압력 근사입니다.' },
  { key: 'tech_cmf_10', label: 'CMF 10D', group: 'tech', help: '10일 차이킨 머니 플로우(거래량 가중)입니다.' },
  { key: 'fund_pe_z', label: 'P/E Z', group: 'fund', help: 'P/E의 시계열 z-score 입력입니다.' },
  { key: 'fund_pb_z', label: 'P/B Z', group: 'fund', help: 'P/B의 시계열 z-score 입력입니다.' },
  { key: 'fund_roe_z', label: 'ROE Z', group: 'fund', help: 'ROE의 시계열 z-score 입력입니다.' },
  { key: 'fund_debt_to_equity_z', label: 'Debt/Eq Z', group: 'fund', help: '부채비율의 시계열 z-score 입력입니다.' },
  { key: 'fund_altman_z_z', label: 'Altman Z', group: 'fund', help: '재무 안정성 지표의 정규화 입력입니다.' },
  { key: 'macro_vix_scaled', label: 'VIX', group: 'macro', help: '시장 공포/변동성 레짐 입력입니다.' },
  { key: 'macro_t10y2y_z', label: '10Y-2Y', group: 'macro', help: '장단기 금리차 z-score 입력입니다.' },
  { key: 'macro_dxy_ret_scaled', label: 'DXY Ret', group: 'macro', help: '달러 인덱스 변화율 입력입니다.' },
  { key: 'macro_fed_rate_scaled', label: 'Fed Rate', group: 'macro', help: '정책금리 수준 입력입니다.' },
  { key: 'abs_momentum_20', label: 'Abs Momentum 20D', group: 'meta', help: '절대수익률 기반 20거래일 모멘텀(수익률)을 [-1,1]로 스케일한 입력입니다.' },
  { key: 'abs_vol_20', label: 'Abs Vol 20D', group: 'meta', help: '절대수익률 기반 20거래일 변동성(일수익률 표준편차)을 [-1,1]로 스케일한 입력입니다.' },
  { key: 'xgb_prob_5d', label: 'XGB Prob', group: 'alpha', help: 'XGB가 산출한 horizon 기준 P(target ≥ threshold)을 [-1,1] 입력으로 변환한 값입니다.' },
  { key: 'portfolio_position', label: 'Position', group: 'portfolio', help: 'Bandit 구조에서는 호환용 placeholder입니다.' },
  { key: 'portfolio_balance_ratio', label: 'Balance', group: 'portfolio', help: 'Bandit 구조에서는 호환용 placeholder입니다.' },
];

/** Default K when API omits `ppo_state_feature_dim`; must match `STATE_COLUMNS` length. */
const MODEL_STATE_FEATURE_DIM = MODEL_STATE_FEATURES.length;

const FEATURE_GROUP_META: Record<ModelFeatureGroup, {
  title: string;
  tone: string;
  dot: string;
  description: string;
}> = {
  tech: {
    title: '기술 지표',
    tone: 'border-sky-500/30 bg-sky-500/10',
    dot: 'bg-sky-400',
    description: '가격·추세·거래량 기반 PPO/XGB 핵심 입력',
  },
  fund: {
    title: '재무 지표',
    tone: 'border-emerald-500/30 bg-emerald-500/10',
    dot: 'bg-emerald-400',
    description: '가치·수익성·안정성의 point-in-time z-score',
  },
  macro: {
    title: '매크로',
    tone: 'border-amber-500/30 bg-amber-500/10',
    dot: 'bg-amber-400',
    description: 'VIX·금리·달러 레짐 필터',
  },
  meta: {
    title: '상대/시장 메타',
    tone: 'border-violet-500/30 bg-violet-500/10',
    dot: 'bg-violet-400',
    description: '벤치마크 대비 상대강도와 베타',
  },
  alpha: {
    title: 'XGB 알파',
    tone: 'border-cyan-500/30 bg-cyan-500/10',
    dot: 'bg-cyan-400',
    description: 'PPO가 보정하는 1차 방향성 확률',
  },
  portfolio: {
    title: '포트폴리오 placeholder',
    tone: 'border-slate-600/40 bg-slate-900/50',
    dot: 'bg-slate-500',
    description: '현재 bandit 구조의 호환용 입력',
  },
};

function formatModelInputValue(v: number | undefined): string {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '—';
  return v >= 0 ? `+${v.toFixed(3)}` : v.toFixed(3);
}

function featureValueTone(v: number | undefined): string {
  if (typeof v !== 'number' || !Number.isFinite(v)) return 'text-slate-500';
  if (v >= 0.25) return 'text-emerald-300';
  if (v <= -0.25) return 'text-rose-300';
  return 'text-slate-200';
}

function screeningTier(
  confidencePct: number,
  xgbProbability?: number,
  expectedReturn?: number,
  xgbBinary = false,
) {
  const xgbPct = typeof xgbProbability === 'number' && Number.isFinite(xgbProbability) ? xgbProbability * 100 : 50;
  if (xgbBinary) {
    if (confidencePct >= 70 && xgbPct >= 60) {
      return {
        label: '우선 검토 후보',
        tone: 'text-emerald-300',
        border: 'border-emerald-500/35 bg-emerald-500/10',
        note: 'PPO 확신도와 XGB 5일 상승(이진) 확률이 함께 우호적입니다.',
      };
    }
    if (confidencePct >= 50 && xgbPct >= 50) {
      return {
        label: '관찰 후보',
        tone: 'text-amber-300',
        border: 'border-amber-500/35 bg-amber-500/10',
        note: '상승 라벨을 다소 지지하나 PPO·확률이 강한 편은 아닙니다.',
      };
    }
    return {
      label: '후순위/제외 후보',
      tone: 'text-rose-300',
      border: 'border-rose-500/35 bg-rose-500/10',
      note: '이진 상승 확률 또는 PPO 확신도가 낮은 편입니다.',
    };
  }
  const expPct = typeof expectedReturn === 'number' && Number.isFinite(expectedReturn) ? expectedReturn * 100 : 0;
  if (confidencePct >= 70 && xgbPct >= 60 && expPct > 1) {
    return {
      label: '우선 검토 후보',
      tone: 'text-emerald-300',
      border: 'border-emerald-500/35 bg-emerald-500/10',
      note: 'PPO 확신도와 XGB 알파가 함께 우호적입니다.',
    };
  }
  if (confidencePct >= 50 && xgbPct >= 50) {
    return {
      label: '관찰 후보',
      tone: 'text-amber-300',
      border: 'border-amber-500/35 bg-amber-500/10',
      note: '상승 가능성은 있으나 확신도나 기대수익이 충분히 강하지 않습니다.',
    };
  }
  return {
    label: '후순위/제외 후보',
    tone: 'text-rose-300',
    border: 'border-rose-500/35 bg-rose-500/10',
    note: '현재 입력값 기준으로 스크리닝 우선순위가 낮습니다.',
  };
}

function formatPctValue(v: number | undefined, digits = 1): string {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '—';
  return `${(v * 100).toFixed(digits)}%`;
}

function formatSignedPctValue(v: number | null | undefined, digits = 2): string {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '—';
  const sign = v > 0 ? '+' : v < 0 ? '-' : '';
  return `${sign}${Math.abs(v).toFixed(digits)}%`;
}

export default function TechnicalTab({
  data,
  result,
  drlPrediction = null,
  drlLoading = false,
  drlError = null,
  kronosPrediction = null,
  kronos5mPrediction = null,
  kronosLongPrediction = null,
  kronosLoading = false,
  kronos5mLoading = false,
  kronosLongLoading = false,
}: {
  data: StockData;
  result: AdvancedTechnicalResult;
  drlPrediction?: DRLPredictionV2 | null;
  drlLoading?: boolean;
  drlError?: string | null;
  kronosPrediction?: KronosPrediction | null;
  kronos5mPrediction?: KronosPrediction | null;
  kronosLongPrediction?: KronosPrediction | null;
  kronosLoading?: boolean;
  kronos5mLoading?: boolean;
  kronosLongLoading?: boolean;
}) {
  const [chartTab, setChartTab] = useState<ChartTab>('price');
  const [showAllSignals, setShowAllSignals] = useState(false);
  const [showFeatures, setShowFeatures] = useState(false);

  const { signals, rlDecision, rlTraining, isPretrained, features, factorScores, factorTuning, featureHistory, smaData, macdData, rsiData, bollingerData, volumeProfile, supportLevels, resistanceLevels, ruleChecklist, ruleScore, marketContext, marketRegime, priceBasis } = result;
  const buyTh = factorTuning?.masterBuyThreshold ?? 75;
  const sellTh = factorTuning?.masterSellThreshold ?? 25;

  const isKrUi = isKrMarketUi(data.profile?.ticker ?? '', data.profile);
  const quote = data.quote;
  const currentPrice = typeof quote?.c === 'number' && Number.isFinite(quote.c) ? quote.c : null;
  const previousClose = typeof quote?.pc === 'number' && Number.isFinite(quote.pc) ? quote.pc : null;
  const priceChange = typeof quote?.d === 'number' && Number.isFinite(quote.d)
    ? quote.d
    : currentPrice != null && previousClose != null
      ? currentPrice - previousClose
      : null;
  const priceChangePct = typeof quote?.dp === 'number' && Number.isFinite(quote.dp)
    ? quote.dp
    : priceChange != null && previousClose && previousClose !== 0
      ? (priceChange / previousClose) * 100
      : null;
  const companyName = data.profile?.name?.trim() || data.profile?.ticker || '종목명 없음';
  const displayTicker = data.profile?.ticker || '';
  const priceMoveTone = priceChangePct == null || priceChangePct === 0
    ? 'text-slate-300'
    : priceChangePct > 0
      ? 'text-emerald-300'
      : 'text-rose-300';
  const priceMoveBadge = priceChangePct == null || priceChangePct === 0
    ? 'border-slate-600/50 bg-slate-800/60'
    : priceChangePct > 0
      ? 'border-emerald-500/30 bg-emerald-500/10'
      : 'border-rose-500/30 bg-rose-500/10';
  const signedPriceChange = priceChange == null
    ? '—'
    : `${priceChange > 0 ? '+' : priceChange < 0 ? '-' : ''}${formatUiPrice(Math.abs(priceChange), isKrUi)}`;

  const ruleSatisfiedCount = ruleChecklist.filter(r => r.satisfied).length;
  const priorityLabel = (p: 'high' | 'medium' | 'low') => p === 'high' ? '높음' : p === 'medium' ? '중간' : '낮음';
  const regimeLabel = marketRegime === 'goldilocks'
    ? '골디락스'
    : marketRegime === 'inflation'
      ? '인플레이션'
      : marketRegime === 'stagflation'
        ? '스태그플레이션'
        : marketRegime === 'panic'
          ? '패닉'
          : '미확인';

  const hasPpo = Boolean(drlPrediction);
  const xgbHorizonDays = getXgbHorizonDays(drlPrediction);
  const xgbHorizonLabel = `${xgbHorizonDays}거래일`;
  const xgbShortHorizonLabel = `${xgbHorizonDays}D`;
  const xgbThresholdLabel = fmtThresholdLabelForPrediction(drlPrediction);
  const xgbBinary = useMemo(() => isXgbBinaryClassification(drlPrediction), [drlPrediction]);
  const ppoRegionLabel =
    drlPrediction?.ppo_market === 'us'
      ? 'US55 PPO'
      : drlPrediction?.ppo_market === 'kr'
        ? 'KR55 PPO'
        : '';
  const displayRlAction = hasPpo && drlPrediction ? parseDrlActionToRl(drlPrediction.action) : rlDecision.action;
  const displayConfidence = hasPpo && drlPrediction ? normalizeDrlConfidence(drlPrediction.confidence) : rlDecision.confidence;
  const investmentTier = screeningTier(
    displayConfidence,
    drlPrediction?.xgb_probability,
    xgbBinary ? undefined : drlPrediction?.xgb_return_10d,
    xgbBinary,
  );
  const expectedReturnToneValue = xgbBinary ? 0 : (drlPrediction?.xgb_return_10d ?? 0);

  const stateVectorLayout = useMemo(() => {
    const vector = drlPrediction?.state_vector ?? [];
    const meta =
      drlPrediction != null
        ? {
            ppo_observation_dim: drlPrediction.ppo_observation_dim,
            ppo_state_feature_dim: drlPrediction.ppo_state_feature_dim,
            ppo_stack_depth: drlPrediction.ppo_stack_depth,
          }
        : undefined;
    return resolvePpoStateVectorLayout(vector, meta, MODEL_STATE_FEATURE_DIM);
  }, [
    drlPrediction?.state_vector,
    drlPrediction?.ppo_observation_dim,
    drlPrediction?.ppo_state_feature_dim,
    drlPrediction?.ppo_stack_depth,
  ]);

  const modelFeatureRows = useMemo(() => {
    const { latestFrame } = stateVectorLayout;
    return MODEL_STATE_FEATURES.map((meta, index) => ({
      ...meta,
      index,
      value:
        typeof latestFrame[index] === 'number' && Number.isFinite(latestFrame[index])
          ? (latestFrame[index] as number)
          : undefined,
    }));
  }, [stateVectorLayout]);

  const visibleModelFeatureGroups = useMemo(() => {
    const rowsByGroup = new Map<ModelFeatureGroup, typeof modelFeatureRows>();
    for (const row of modelFeatureRows) {
      if (!rowsByGroup.has(row.group)) rowsByGroup.set(row.group, []);
      rowsByGroup.get(row.group)!.push(row);
    }
    return (['tech', 'macro', 'fund', 'meta', 'alpha'] as ModelFeatureGroup[]).map((group) => ({
      group,
      meta: FEATURE_GROUP_META[group],
      rows: rowsByGroup.get(group) ?? [],
    }));
  }, [modelFeatureRows]);

  const screeningScoreData = useMemo(() => {
    if (!drlPrediction) return [];
    const confidencePct = normalizeDrlConfidence(drlPrediction.confidence);
    const xgbPct = Math.max(0, Math.min(100, (drlPrediction.xgb_probability ?? 0.5) * 100));
    if (isXgbBinaryClassification(drlPrediction)) {
      const bullishPct = xgbBinaryBullishExcess(drlPrediction.xgb_probability);
      return [
        { label: 'PPO 확신도', pct: confidencePct, fill: '#22c55e' },
        {
          label: `XGB P(상승>${xgbThresholdLabel})`,
          pct: xgbPct,
          fill: '#06b6d4',
        },
        { label: '확률·중립 대비 상방', pct: bullishPct, fill: '#f59e0b' },
      ];
    }
    const expectedPct = Math.max(0, Math.min(100, ((drlPrediction.xgb_return_10d ?? 0) + 0.10) / 0.20 * 100));
    return [
      { label: 'PPO 확신도', pct: confidencePct, fill: '#22c55e' },
      { label: `XGB P(target≥${xgbThresholdLabel})`, pct: xgbPct, fill: '#06b6d4' },
      { label: `${xgbShortHorizonLabel} 기대수익`, pct: expectedPct, fill: '#f59e0b' },
    ];
  }, [drlPrediction, xgbShortHorizonLabel, xgbThresholdLabel]);

  /** 개별 신호: RL 줄만 서버 PPO 설명으로 교체 */
  const displaySignals = useMemo(() => {
    if (!drlPrediction) return signals;
    const xgbPct = ((drlPrediction.xgb_probability ?? 0.5) * 100).toFixed(1);
    const xgbLabel = isXgbBinaryClassification(drlPrediction)
      ? `XGB ${xgbHorizonLabel} 상승 라벨(누적수익>${xgbThresholdLabel}) 예측 확률`
      : `XGB ${xgbHorizonLabel} 목표수익률 ≥ ${xgbThresholdLabel} 확률`;
    const conf = normalizeDrlConfidence(drlPrediction.confidence).toFixed(0);
    const actKo = ACTION_LABELS[parseDrlActionToRl(drlPrediction.action)];
    return signals.map((s) => {
      if (!s.name.includes('RL 강화학습')) return s;
      return {
        ...s,
        name: '🤖 하이브리드 정책 (PPO+XGB)',
        description:
          `서버 Stable-Baselines3 PPO: ${actKo} (신뢰도 ${conf}%) · ${xgbLabel}: ${xgbPct}% · 기준 ${drlPrediction.asof_date}`,
        value: `정책=${drlPrediction.action} · confidence=${conf}%`,
      };
    });
  }, [signals, drlPrediction, xgbHorizonLabel, xgbThresholdLabel]);

  // 로컬 Q-Learning 보조 (서버 미연결 시에만 의미 있음)
  const qValueData = Object.entries(rlDecision.qValues).map(([action, value]) => ({
    action: ACTION_LABELS[action as RLAction],
    value,
    fill: action === rlDecision.action ? '#10b981' : '#475569',
  }));

  const macdHistory = featureHistory
    .map((h) => h.features.macdHistogram)
    .filter((v): v is number => typeof v === 'number' && Number.isFinite(v));
  const momentumHistory = featureHistory
    .map((h) => h.features.momentum20)
    .filter((v): v is number => typeof v === 'number' && Number.isFinite(v));
  const volumeHistory = featureHistory
    .map((h) => (h.features.volumeRatio !== undefined ? h.features.volumeRatio - 1 : undefined))
    .filter((v): v is number => typeof v === 'number' && Number.isFinite(v));

  const factorCardData = [
    { label: '추세', value: factorScores.trend, type: factorScores.trend > 20 ? 'bullish' : factorScores.trend < -20 ? 'bearish' : 'neutral' },
    { label: '모멘텀', value: factorScores.momentum, type: factorScores.momentum > 20 ? 'bullish' : factorScores.momentum < -20 ? 'bearish' : 'neutral' },
    { label: '변동성', value: factorScores.volatility, type: factorScores.volatility >= 65 ? 'bullish' : factorScores.volatility < 25 ? 'bearish' : 'neutral' },
    { label: '거래량/수급', value: factorScores.volume, type: factorScores.volume > 20 ? 'bullish' : factorScores.volume < -20 ? 'bearish' : 'neutral' },
    { label: '평균회귀', value: factorScores.meanReversion, type: factorScores.meanReversion > 20 ? 'bullish' : factorScores.meanReversion < -20 ? 'bearish' : 'neutral' },
  ] as const;

  // Feature radar data
  const radarData = [
    { subject: '이격도', A: centeredScale(features.disparity20, 0.12), raw: `${features.disparity20.toFixed(2)}%` },
    { subject: 'MACD', A: robustCenteredScale(features.macdHistogram, macdHistory, 8), raw: features.macdHistogram.toFixed(4) },
    { subject: 'RSI', A: clampScore(features.rsi), raw: features.rsi.toFixed(2) },
    { subject: '볼린저', A: clampScore(features.bollingerPctB * 100), raw: `${(features.bollingerPctB * 100).toFixed(2)}%` },
    { subject: '스토캐스틱', A: clampScore(features.stochK), raw: features.stochK.toFixed(2) },
    { subject: '모멘텀', A: robustCenteredScale(features.momentum20, momentumHistory, 0.05), raw: `${features.momentum20.toFixed(2)}%` },
    { subject: '거래량', A: robustCenteredScale(features.volumeRatio - 1, volumeHistory, 1), raw: `${features.volumeRatio.toFixed(2)}x` },
    { subject: 'ADX', A: clampScore(features.adx), raw: features.adx.toFixed(2) },
  ];

  // Disparity chart data
  const disparityData = [
    { name: '5일', value: features.disparity5, fill: features.disparity5 > 0 ? '#10b981' : '#ef4444' },
    { name: '20일', value: features.disparity20, fill: features.disparity20 > 0 ? '#10b981' : '#ef4444' },
    { name: '60일', value: features.disparity60, fill: features.disparity60 > 0 ? '#10b981' : '#ef4444' },
    { name: '120일', value: features.disparity120, fill: features.disparity120 > 0 ? '#10b981' : '#ef4444' },
  ];

  // 캔들 데이터 진단
  const candleCount = data.candles?.c?.length ?? 0;
  const hasRealCandles = candleCount >= 30;
  const hasAnyData = result.smaData.length > 0;

  // 캔들 날짜 범위
  const candleDateRange = hasRealCandles && data.candles?.t
    ? `${new Date(data.candles.t[0] * 1000).toLocaleDateString('ko-KR')} ~ ${new Date(data.candles.t[data.candles.t.length - 1] * 1000).toLocaleDateString('ko-KR')}`
    : null;

  const chartTabs: { key: ChartTab; label: string; icon: string }[] = [
    { key: 'price', label: '이평선', icon: '📈' },
    { key: 'kronos5m', label: 'Kronos 5m (T-3D→T→T+1D)', icon: '🔭' },
    { key: 'kronos', label: 'Kronos 15m (T-5D→T→T+3D)', icon: '🌌' },
    { key: 'kronosLong', label: 'Kronos 1D (63D입력→T+20D)', icon: '🪐' },
    { key: 'macd', label: 'MACD', icon: '📊' },
    { key: 'rsi', label: 'RSI', icon: '📉' },
    { key: 'bollinger', label: '볼린저', icon: '🔔' },
    { key: 'volume', label: '거래량', icon: '📦' },
  ];

  const _kstDayKey = (tsMs: number) => {
    // Use Asia/Seoul to align "거래일" boundaries for KR/KQ.
    // Intl formatting returns `YYYY-MM-DD` with the chosen timeZone.
    return new Intl.DateTimeFormat('en-CA', {
      timeZone: 'Asia/Seoul',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    }).format(new Date(tsMs));
  };

  const _inferBarsPerTradingDay = (pred: KronosPrediction | null, fallback: number) => {
    if (!pred?.history?.length) return fallback;
    const counts = new Map<string, number>();
    for (const p of pred.history) {
      const tsMs = new Date(p.ts).getTime();
      if (!Number.isFinite(tsMs)) continue;
      const key = _kstDayKey(tsMs);
      counts.set(key, (counts.get(key) ?? 0) + 1);
    }
    const arr = [...counts.values()].filter((n) => Number.isFinite(n) && n > 0).sort((a, b) => a - b);
    if (arr.length < 3) return fallback;
    const mid = Math.floor(arr.length / 2);
    const median = arr.length % 2 === 0 ? Math.round((arr[mid - 1] + arr[mid]) / 2) : arr[mid];
    return Math.max(1, median);
  };
  const _fmtRelT = (deltaSteps: number, stepsPerDay: number) => {
    if (!Number.isFinite(deltaSteps)) return '—';
    if (deltaSteps === 0) return 'T';
    const sign = deltaSteps > 0 ? '+' : '-';
    const abs = Math.abs(deltaSteps);
    const days = Math.floor(abs / stepsPerDay);
    const rem = abs % stepsPerDay;
    // KR trading time is ~6.5h per session; use it instead of 24h to keep labels sensible.
    const tradingHoursPerDay = 6.5;
    const hoursPerStep = tradingHoursPerDay / stepsPerDay;
    const hours = Math.round(rem * hoursPerStep);
    if (days > 0 && hours > 0) return `T${sign}${days}D ${hours}h`;
    if (days > 0) return `T${sign}${days}D`;
    return `T${sign}${hours}h`;
  };

  const _fanDataFor = (pred: KronosPrediction | null) => {
    if (!pred) return [];
    const hist = (pred.history ?? []).map((p) => ({
      ts: new Date(p.ts).getTime(),
      x: 0,
      close: p.close,
      p10: null as number | null,
      p25: null as number | null,
      p50: null as number | null,
      p75: null as number | null,
      p90: null as number | null,
      range: null as [number, number] | null,
      rangeInner: null as [number, number] | null,
      phase: 'history' as const,
    }));
    for (let i = 0; i < hist.length; i++) hist[i].x = i;

    // Promote the last historic candle as the anchor (T) to avoid duplicate x points.
    if (hist.length) {
      const last = hist[hist.length - 1];
      const lc = last.close;
      last.p10 = lc;
      last.p25 = lc;
      last.p50 = lc;
      last.p75 = lc;
      last.p90 = lc;
      last.range = [lc, lc];
      last.rangeInner = [lc, lc];
      last.phase = 'anchor';
    }

    const ts = pred.forecast_timestamps ?? [];
    const forecast = pred.fan_chart.p50.map((_, i) => ({
      ts: new Date(ts[i] ?? '').getTime(),
      x: (hist.length ? hist[hist.length - 1].x : 0) + (i + 1),
      close: null as number | null,
      p10: pred.fan_chart.p10[i],
      p25: pred.fan_chart.p25[i],
      p50: pred.fan_chart.p50[i],
      p75: pred.fan_chart.p75[i],
      p90: pred.fan_chart.p90[i],
      range: [pred.fan_chart.p10[i], pred.fan_chart.p90[i]] as [number, number],
      rangeInner: [pred.fan_chart.p25[i], pred.fan_chart.p75[i]] as [number, number],
      phase: 'forecast' as const,
    }));
    const baseTs = hist[hist.length - 1]?.ts ?? Date.now();
    for (let i = 0; i < forecast.length; i++) {
      const row = forecast[i];
      if (!Number.isFinite(row.ts)) row.ts = baseTs + (i + 1) * 3600_000;
    }

    // Avoid duplicate point if forecast starts at same label as anchor
    return [...hist, ...forecast];
  };

  const _kronosDistributionMetrics = (pred: KronosPrediction | null) => {
    if (!pred) return null;
    const lastClose = pred.history.at(-1)?.close;
    const lastP10 = pred.fan_chart.p10.at(-1);
    const lastP50 = pred.fan_chart.p50.at(-1);
    const lastP90 = pred.fan_chart.p90.at(-1);
    const canFallback = typeof lastClose === 'number' && Number.isFinite(lastClose) && lastClose !== 0;

    return {
      fanUncertainty:
        pred.metrics.fan_uncertainty ??
        (canFallback && typeof lastP10 === 'number' && typeof lastP90 === 'number'
          ? (lastP90 - lastP10) / lastClose
          : null),
      upsideSampleRatio: pred.metrics.upside_sample_ratio ?? null,
      medianExpectedReturn:
        pred.metrics.median_expected_return ??
        (canFallback && typeof lastP50 === 'number' ? (lastP50 - lastClose) / lastClose : null),
      bandP10:
        pred.metrics.prediction_band_p10_return ??
        (canFallback && typeof lastP10 === 'number' ? (lastP10 - lastClose) / lastClose : null),
      bandP90:
        pred.metrics.prediction_band_p90_return ??
        (canFallback && typeof lastP90 === 'number' ? (lastP90 - lastClose) / lastClose : null),
    };
  };

  const isKronosChart = chartTab === 'kronos5m' || chartTab === 'kronos' || chartTab === 'kronosLong';
  const activeKronosPrediction =
    chartTab === 'kronosLong'
      ? kronosLongPrediction
      : chartTab === 'kronos5m'
        ? kronos5mPrediction
        : kronosPrediction;
  const activeKronosLoading =
    chartTab === 'kronosLong'
      ? kronosLongLoading
      : chartTab === 'kronos5m'
        ? kronos5mLoading
        : kronosLoading;
  const activeKronosHistoryLabel =
    chartTab === 'kronosLong' ? '실측 (T-20D~T)' : chartTab === 'kronos5m' ? '실측 (T-3D~T)' : '실측 (T-5D~T)';
  // IMPORTANT: bars per "day" must be derived from actual trading-session candles,
  // not calendar 24h. Otherwise KR/KQ will show wrong T-?D labels.
  const activeStepsPerDay = _inferBarsPerTradingDay(activeKronosPrediction, chartTab === 'kronosLong' ? 1 : chartTab === 'kronos5m' ? 78 : 26);
  const fanChartData = _fanDataFor(activeKronosPrediction);
  const kronosBoundaryX = (fanChartData.find((d) => d.phase === 'anchor') ?? fanChartData[fanChartData.length - 1])?.x ?? null;
  const kronosDayBreakXs = (() => {
    // Mark trading-day boundaries using candle timestamps (date changes).
    const out: number[] = [];
    if (!fanChartData.length) return out;
    let prevDay = _kstDayKey(fanChartData[0].ts);
    for (let i = 1; i < fanChartData.length; i++) {
      const day = _kstDayKey(fanChartData[i].ts);
      if (day !== prevDay) {
        out.push(fanChartData[i].x);
        prevDay = day;
      }
    }
    return out;
  })();

  return (
    <div className="space-y-6">

      {/* 캔들 데이터 상태 배너 */}
      {hasRealCandles ? (
        <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-3 text-emerald-400">
          <div className="flex items-center gap-2 text-sm font-semibold">
            <span>✅</span>
            <span>Yahoo Finance 캔들 데이터 {candleCount}개 수신 완료</span>
          </div>
          <div className="text-xs opacity-70 mt-1 flex flex-wrap gap-4">
            <span>📅 기간: {candleDateRange}</span>
            <span>📊 OHLCV 전체 활성 (Yahoo Finance Chart API)</span>
            <span>{priceBasis === 'adjusted' ? '🧮 수정주가 기준' : '⚠️ 명목주가 fallback'}</span>
            <span>
              {drlLoading
                ? '🤖 서버 PPO·XGB 추론 로딩 중…'
                : drlError
                  ? '🤖 서버 하이브리드 연결 실패(로컬 Q 보조)'
                  : drlPrediction
                    ? `🤖 하이브리드 정책(PPO+XGB) 연동됨${ppoRegionLabel ? ` · ${ppoRegionLabel}` : ''}`
                    : '🤖 기술적 엔진·규칙 분석 완료'}
            </span>
          </div>
        </div>
      ) : (
        <div className={`rounded-xl border px-4 py-3 flex items-start gap-3 text-sm ${
          hasAnyData
            ? 'border-amber-500/40 bg-amber-500/10 text-amber-300'
            : 'border-rose-500/40 bg-rose-500/10 text-rose-300'
        }`}>
          <span className="text-lg leading-none mt-0.5">{hasAnyData ? '⚠️' : '❌'}</span>
          <div>
            <p className="font-semibold">
              {hasAnyData
                ? `Yahoo Finance 캔들 수신 부족 (수신: ${candleCount}개) — Quote 기반 추정 모드`
                : 'Yahoo Finance에서 캔들 데이터를 불러올 수 없습니다'}
            </p>
            <p className="text-xs opacity-75 mt-1">
              {hasAnyData
                ? 'Yahoo Finance CORS 프록시 경유 중 일부 데이터만 수신되었습니다. 현재가·52주 고저가를 기반으로 시뮬레이션 캔들을 생성하여 분석합니다.'
                : '브라우저 콘솔(F12)에서 [Yahoo] 로그를 확인하세요. CORS 프록시 접속 제한이 있을 수 있습니다.'}
            </p>
            {candleCount > 0 && candleCount < 30 && (
              <p className="text-xs text-amber-200 mt-1">💡 {candleCount}개 수신되었으나 최소 30개 필요 — 더 긴 기간 자동 재시도 중</p>
            )}
          </div>
        </div>
      )}

      {/* 상단 종목 스냅샷 */}
      <div className="rounded-2xl border border-slate-700/50 bg-slate-800/50 p-6 backdrop-blur">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          <div className="min-w-0">
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-500">Selected Equity</p>
            <h3 className="mt-2 truncate text-2xl font-bold text-white">{companyName}</h3>
            <div className="mt-2 flex flex-wrap items-center gap-2 text-sm text-slate-400">
              {displayTicker && (
                <span className="rounded-md border border-slate-700/70 bg-slate-950/40 px-2 py-1 font-mono text-xs text-slate-300">
                  {displayTicker}
                </span>
              )}
              <span>{data.profile?.exchange || '거래소 정보 없음'}</span>
              {data.profile?.currency && <span>통화 {data.profile.currency}</span>}
            </div>
          </div>

          <div className="flex flex-col items-start gap-3 sm:flex-row sm:items-end lg:items-center">
            <div>
              <p className="text-xs text-slate-500">현재 주가</p>
              <p className="mt-1 font-mono text-4xl font-bold text-cyan-200">
                {currentPrice == null ? '—' : formatUiPrice(currentPrice, isKrUi)}
              </p>
            </div>
            <div className={`rounded-xl border px-4 py-3 ${priceMoveBadge}`}>
              <p className="text-xs text-slate-500">전일 대비</p>
              <div className={`mt-1 flex items-baseline gap-2 font-mono font-semibold ${priceMoveTone}`}>
                <span className="text-xl">{formatSignedPctValue(priceChangePct)}</span>
                <span className="text-sm opacity-80">{signedPriceChange}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 하이브리드 스크리닝 판단 · PPO / XGB */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Screening decision */}
        <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
          <h4 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-4">
            <Zap size={16} className="text-yellow-400" />
            {drlLoading
              ? '스크리닝 확신도 (불러오는 중)'
              : drlPrediction
                ? '최종 스크리닝 판단'
                : '로컬 Q 에이전트 보조'}
          </h4>
          {drlLoading ? (
            <p className="text-sm text-slate-400" role="status" aria-live="polite">
              `/api/predict/v2` 요청 중…
            </p>
          ) : drlError ? (
            <p className="text-sm text-amber-400/95" role="alert">
              {drlError}
            </p>
          ) : (
            <>
              <div className={`rounded-xl border px-4 py-3 mb-4 ${drlPrediction ? investmentTier.border : 'border-slate-700/50 bg-slate-900/40'}`}>
                <div className={`text-2xl font-bold ${drlPrediction ? investmentTier.tone : ACTION_COLORS[displayRlAction]}`}>
                  {drlPrediction ? investmentTier.label : ACTION_LABELS[displayRlAction]}
                </div>
                <p className="mt-1 text-xs text-slate-400">
                  {drlPrediction ? investmentTier.note : '서버 모델 미연결 시 로컬 Q 보조 판단을 표시합니다.'}
                </p>
              </div>
              <div className="flex items-center gap-2 mb-4">
                <div className="flex-1 bg-slate-700 rounded-full h-2">
                  <div className="bg-emerald-500 h-2 rounded-full transition-all" style={{ width: `${Math.min(100, displayConfidence)}%` }} />
                </div>
                <span className="text-sm text-slate-300 font-semibold">{displayConfidence.toFixed(0)}%</span>
              </div>
              {drlPrediction ? (
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div className="rounded-lg bg-slate-900/50 px-3 py-2">
                    <p className="text-slate-500">
                      {xgbBinary ? `XGB P(상승>${xgbThresholdLabel})` : `XGB P(target ≥ ${xgbThresholdLabel})`}
                    </p>
                    <p className="mt-1 font-mono text-cyan-200">{formatPctValue(drlPrediction.xgb_probability)}</p>
                  </div>
                  <div className="rounded-lg bg-slate-900/50 px-3 py-2">
                    {xgbBinary ? (
                      <>
                        <p className="text-slate-500">학습 라벨</p>
                        <p className="mt-1 text-[11px] leading-snug text-slate-300">
                          {describeXgbBinaryLabel(drlPrediction, xgbHorizonDays)}
                        </p>
                      </>
                    ) : (
                      <>
                        <p className="text-slate-500">
                          {isVolAdjTarget(drlPrediction) ? `${xgbShortHorizonLabel} 기대값 μ (ATR 배수)` : `${xgbShortHorizonLabel} 기대수익 E[R]`}
                        </p>
                        <p className={`mt-1 font-mono ${expectedReturnToneValue >= 0 ? 'text-emerald-200' : 'text-rose-200'}`}>
                          {fmtMuLabelForPrediction(drlPrediction)}
                        </p>
                      </>
                    )}
                  </div>
                </div>
              ) : null}
            </>
          )}
          <div className="text-xs text-slate-500 space-y-1 mt-3">
            {drlPrediction ? (
              <>
                {ppoRegionLabel ? (
                  <p>
                    <span className="rounded-md border border-cyan-500/35 bg-cyan-500/10 px-2 py-0.5 text-cyan-200/95">
                      {ppoRegionLabel}
                    </span>
                    {drlPrediction.ppo_model_filename ? (
                      <span className="ml-2 font-mono text-slate-500">{drlPrediction.ppo_model_filename}</span>
                    ) : null}
                  </p>
                ) : null}
                <p>
                  ticker <code className="text-cyan-400">{drlPrediction.ticker}</code> · 기준{' '}
                  <code className="text-slate-400">{drlPrediction.asof_date}</code>
                </p>
                <p className="text-[11px] text-slate-600">
                  상태벡터 차원 {drlPrediction.ppo_observation_dim ?? drlPrediction.state_vector?.length ?? '—'}
                  {drlPrediction.ppo_stack_depth != null && drlPrediction.ppo_stack_depth > 1
                    ? ` (${drlPrediction.ppo_stack_depth}×${drlPrediction.ppo_state_feature_dim ?? stateVectorLayout.featureDim})`
                    : ''}{' '}
                  · 연속형 confidence scorer
                </p>
              </>
            ) : (
              <>
                <p>
                  상태 키: <code className="text-violet-400">{rlDecision.stateKey}</code>
                </p>
                <p className="text-[11px] text-slate-600">백엔드 연결 시 동일 영역에 서버 PPO 결과가 표시됩니다.</p>
              </>
            )}
          </div>
        </div>

        {/* 스크리닝 구성: PPO confidence / XGB alpha 또는 로컬 Q값 */}
        <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
          <h4 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-4">
            <BarChart3 size={16} className="text-blue-400" />
            {drlLoading && !drlPrediction ? '스크리닝 구성' : drlPrediction ? '스크리닝 구성 점수' : 'Q-Value 분포 (로컬)'}
            <HelpTooltip
              label={
                drlPrediction
                  ? xgbBinary
                    ? `PPO 확신도, XGB 이진 상승 확률, 라벨(수익 허들) 대비 여유를 나란히 봅니다. 회귀형 E[R] 스케일과 무관합니다. 참고용 우선순위일 뿐 매수 지시가 아닙니다.`
                    : `PPO confidence, XGB P(target ≥ threshold), XGB ${xgbHorizonLabel} 기대값 μ를 투자 검토용으로 나란히 표시합니다. 타겟이 vol-adj(ATR 배수)면 μ도 ATR 배수 단위입니다. 이는 매수 지시가 아니라 후보 우선순위 판단 보조입니다.`
                  : '로컬 Q-Learning의 상태별 행동 가치입니다. 행동 간 상대 크기가 더 중요합니다.'
              }
            />
          </h4>
          <div className="h-[150px]">
            {drlLoading && !drlPrediction ? (
              <div className="flex h-full items-center justify-center text-sm text-slate-500" role="status" aria-live="polite">
                스크리닝 점수 로딩…
              </div>
            ) : (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={drlPrediction ? screeningScoreData : qValueData}
                margin={{ top: 5, right: 5, left: -10, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey={drlPrediction ? 'label' : 'action'} tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <YAxis
                  tick={{ fontSize: 10, fill: '#94a3b8' }}
                  domain={drlPrediction ? [0, 100] : undefined}
                  tickFormatter={(v) => (drlPrediction ? `${v}%` : `${v}`)}
                />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px', fontSize: '12px' }}
                  formatter={(value: number) =>
                    drlPrediction ? `${Number(value).toFixed(1)}%` : Number(value).toFixed(6)
                  }
                />
                <Bar dataKey={drlPrediction ? 'pct' : 'value'} radius={[4, 4, 0, 0]} name={drlPrediction ? '점수' : 'Q'}>
                  {(drlPrediction ? screeningScoreData : qValueData).map((entry, i) => (
                    <Cell key={i} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            )}
          </div>
        </div>

        {/* 하이브리드 요약 또는 구 로컬 학습 통계 */}
        <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
          {drlLoading && !drlPrediction ? (
            <div className="flex h-[150px] flex-col items-center justify-center text-sm text-slate-500" role="status">
              XGB 메타 로딩…
            </div>
          ) : drlPrediction ? (
            <>
              <h4 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-4">
                <Target size={16} className="text-cyan-400" /> XGBoost 예측 + 메타
                <HelpTooltip
                  label={
                    xgbBinary
                      ? `통합 XGB 이진 분류(binary:logistic): ${xgbHorizonLabel} 누적 수익이 ${xgbThresholdLabel}를 넘는지에 대한 P(y=1)입니다. 연속 μ·σ 회귀 분포는 사용하지 않습니다.`
                      : `XGBoost 회귀: ${xgbHorizonLabel} 타겟의 기대값 μ를 예측하고, 학습 OOF residual 분산 σ²로 예측분포 N(μ, σ²)를 구성합니다. 확률은 P(target >= threshold), 분위수는 이 분포에서 계산됩니다. (vol-adj 타겟이면 단위는 ATR 배수)`
                  }
                />
              </h4>
              <div className="space-y-3">
                <div>
                  <div className="flex justify-between text-xs text-slate-400 mb-1">
                    <span>
                      {xgbBinary
                        ? `P(y=1) · ${xgbHorizonLabel} 상승 라벨`
                        : drlPrediction.xgb_return_10d != null
                          ? isVolAdjTarget(drlPrediction) ? `μ (ATR 배수) · ${xgbHorizonLabel}` : `E[R] (${xgbHorizonLabel})`
                          : `P(target ≥ ${xgbThresholdLabel})`}
                    </span>
                    <span className="font-mono text-cyan-200">
                      {xgbBinary
                        ? `${((drlPrediction.xgb_probability ?? 0.5) * 100).toFixed(1)}%`
                        : drlPrediction.xgb_return_10d != null
                          ? isVolAdjTarget(drlPrediction)
                            ? `${drlPrediction.xgb_return_10d.toFixed(2)}×ATR`
                            : `${(drlPrediction.xgb_return_10d * 100).toFixed(1)}%`
                          : `${((drlPrediction.xgb_probability ?? 0.5) * 100).toFixed(1)}%`}
                    </span>
                  </div>
                  <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-cyan-500 rounded-full transition-all"
                      style={{
                        width: `${Math.min(
                          100,
                          Math.max(
                            0,
                            xgbBinary
                              ? (drlPrediction.xgb_probability ?? 0.5) * 100
                              : (drlPrediction.xgb_return_10d != null
                                  ? (isVolAdjTarget(drlPrediction)
                                      ? (drlPrediction.xgb_return_10d + 2.0) / 4.0
                                      : (drlPrediction.xgb_return_10d + 0.10) / 0.20)
                                  : (drlPrediction.xgb_probability ?? 0.5)) * 100,
                          ),
                        )}%`,
                      }}
                    />
                  </div>
                  {xgbBinary ? (
                    <p className="text-[11px] text-slate-500 pt-1">
                      타깃 메타:{' '}
                      <span className="font-mono text-slate-300">
                        {drlPrediction.xgb_target_kind || '—'}
                      </span>
                      {drlPrediction.xgb_benchmark_symbol ? (
                        <>
                          {' · '}벤치: <span className="font-mono text-slate-300">{drlPrediction.xgb_benchmark_symbol}</span>
                        </>
                      ) : null}
                    </p>
                  ) : drlPrediction.xgb_return_10d != null ? (
                    <p className="text-[11px] text-slate-500 pt-1">
                      {`P(${xgbHorizonLabel} 내 target ≥ ${xgbThresholdLabel}): `}
                      <span className="font-mono text-slate-300">
                        {((drlPrediction.xgb_probability ?? 0.5) * 100).toFixed(1)}%
                      </span>
                      {drlPrediction.xgb_benchmark_symbol ? (
                        <>
                          {' · '}벤치마크(정보): <span className="font-mono text-slate-300">{drlPrediction.xgb_benchmark_symbol}</span>
                        </>
                      ) : null}
                      {drlPrediction.xgb_sigma != null || drlPrediction.xgb_variance != null ? (
                        <>
                          {' · '}분포:{' '}
                          <span className="font-mono text-slate-300">
                            {isVolAdjTarget(drlPrediction)
                              ? `σ ${drlPrediction.xgb_sigma != null ? drlPrediction.xgb_sigma.toFixed(2) : '—'}×ATR · σ² ${drlPrediction.xgb_variance != null ? drlPrediction.xgb_variance.toFixed(2) : '—'}`
                              : `σ ${drlPrediction.xgb_sigma != null ? (drlPrediction.xgb_sigma * 100).toFixed(1) : '—'}% · σ² ${drlPrediction.xgb_variance != null ? (drlPrediction.xgb_variance * 10000).toFixed(2) : '—'} %²`}
                          </span>
                        </>
                      ) : null}
                      {(drlPrediction.xgb_return_p10 != null ||
                        drlPrediction.xgb_return_p25 != null ||
                        drlPrediction.xgb_return_p75 != null ||
                        drlPrediction.xgb_return_p90 != null) && (
                        <>
                          {' · '}분위수 N(μ,σ²)(p10/p25/p75/p90):{' '}
                          <span className="font-mono text-slate-300">
                            {isVolAdjTarget(drlPrediction)
                              ? `p10 ${drlPrediction.xgb_return_p10 != null ? drlPrediction.xgb_return_p10.toFixed(2) : '—'}×ATR · p25 ${drlPrediction.xgb_return_p25 != null ? drlPrediction.xgb_return_p25.toFixed(2) : '—'}×ATR · p75 ${drlPrediction.xgb_return_p75 != null ? drlPrediction.xgb_return_p75.toFixed(2) : '—'}×ATR · p90 ${drlPrediction.xgb_return_p90 != null ? drlPrediction.xgb_return_p90.toFixed(2) : '—'}×ATR`
                              : `p10 ${drlPrediction.xgb_return_p10 != null ? (drlPrediction.xgb_return_p10 * 100).toFixed(1) : '—'}% · p25 ${drlPrediction.xgb_return_p25 != null ? (drlPrediction.xgb_return_p25 * 100).toFixed(1) : '—'}% · p75 ${drlPrediction.xgb_return_p75 != null ? (drlPrediction.xgb_return_p75 * 100).toFixed(1) : '—'}% · p90 ${drlPrediction.xgb_return_p90 != null ? (drlPrediction.xgb_return_p90 * 100).toFixed(1) : '—'}%`}
                          </span>
                        </>
                      )}
                    </p>
                  ) : null}
                </div>
                {(drlPrediction.xgb_feature_importance?.length ?? 0) > 0 ? (
                  <ul className="space-y-1.5 pt-1">
                    {drlPrediction.xgb_feature_importance!.slice(0, 5).map((row, i) => (
                      <li key={i} className="flex items-center justify-between gap-2 text-[11px]">
                        <span className="text-slate-400 truncate" title={row.feature_name}>
                          {row.feature_name}
                        </span>
                        <span className="font-mono text-slate-200 shrink-0">
                          {(row.weight * 100).toFixed(1)}%
                        </span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-[11px] text-slate-500">XGB 피처 가중치 요약 없음 (모델 또는 엔진 폴백).</p>
                )}
              </div>
            </>
          ) : (
            <>
              <h4 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-4">
                <Activity size={16} className="text-green-400" /> 로컬 학습 통계 (레거시)
                {isPretrained && <HelpTooltip label="브라우저 저장 구버전 섹터 모델 기준 통계입니다. 현재 파이프라인은 서버 PPO+XGB입니다." />}
              </h4>
              <div className="space-y-2.5">
                <div className="flex justify-between"><span className="text-xs text-slate-400">{isPretrained ? '섹터 총 학습 에피소드' : '학습 에피소드'}</span><span className="text-sm font-semibold text-white">{rlTraining.totalEpisodes.toLocaleString()}</span></div>
                <div className="flex justify-between"><span className="text-xs text-slate-400">승률 (최종정책)</span><span className={`text-sm font-semibold ${rlTraining.winRate > 55 ? 'text-emerald-400' : rlTraining.winRate > 45 ? 'text-amber-400' : 'text-rose-400'}`}>{rlTraining.winRate.toFixed(1)}%</span></div>
                <div className="flex justify-between"><span className="text-xs text-slate-400">샤프 비율</span><span className={`text-sm font-semibold ${rlTraining.sharpeRatio > 1 ? 'text-emerald-400' : rlTraining.sharpeRatio > 0 ? 'text-amber-400' : 'text-rose-400'}`}>{rlTraining.sharpeRatio.toFixed(2)}</span></div>
                <div className="flex justify-between"><span className="text-xs text-slate-400">최대 낙폭 (MDD)</span><span className={`text-sm font-semibold ${rlTraining.maxDrawdown < 10 ? 'text-emerald-400' : rlTraining.maxDrawdown < 20 ? 'text-amber-400' : 'text-rose-400'}`}>{rlTraining.maxDrawdown.toFixed(1)}%</span></div>
                <div className="flex justify-between"><span className="text-xs text-slate-400">평균 낙폭</span><span className={`text-sm font-semibold ${rlTraining.avgDrawdown < 8 ? 'text-emerald-400' : rlTraining.avgDrawdown < 15 ? 'text-amber-400' : 'text-rose-400'}`}>{rlTraining.avgDrawdown.toFixed(1)}%</span></div>
                <div className="flex justify-between"><span className="text-xs text-slate-400">칼마 비율</span><span className={`text-sm font-semibold ${rlTraining.calmarRatio > 1 ? 'text-emerald-400' : rlTraining.calmarRatio > 0 ? 'text-amber-400' : 'text-rose-400'}`}>{rlTraining.calmarRatio.toFixed(2)}</span></div>
                <div className="flex justify-between"><span className="text-xs text-slate-400">거래수 (최종정책)</span><span className="text-sm font-semibold text-white">{rlTraining.tradesExecuted.toLocaleString()}</span></div>
              </div>
            </>
          )}
        </div>
      </div>

      {/* US300/KR300 LightGBM panels removed (PPO live path only). */}

      {/* 모델 입력 피처 맵 */}
      <section className="rounded-2xl border border-slate-700/50 bg-slate-800/50 p-6 backdrop-blur" aria-labelledby="model-feature-map-title">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
          <div>
            <h4 id="model-feature-map-title" className="flex items-center gap-2 text-sm font-semibold text-slate-200">
              <Activity size={16} className="text-cyan-400" />
              XGB-PPO 모델 입력 피처 맵
              <HelpTooltip
                label={
                  stateVectorLayout.stackDepth > 1
                    ? `프레임 스택 관측(${stateVectorLayout.stackDepth}×${stateVectorLayout.featureDim}=${stateVectorLayout.totalDims}차원 평탄화). 카드에는 최신 거래일 슬라이스(마지막 ${stateVectorLayout.featureDim}개)만 표시합니다. 순서는 백엔드 STATE_COLUMNS와 동일합니다.`
                    : '서버 PPO가 실제로 받는 state_vector를 백엔드 STATE_COLUMNS 순서에 맞춰 표시합니다. 값은 대부분 [-1,1]로 정규화되어 있으며, 양수는 상방/강세/높은 레짐, 음수는 하방/약세/낮은 레짐 쪽 입력입니다.'
                }
              />
            </h4>
            <p className="mt-1 text-xs text-slate-500">
              기술·재무·매크로·상대강도·XGB 알파가 어떤 값으로 정책 네트워크에 들어가는지 바로 확인합니다.
              {drlPrediction && stateVectorLayout.stackDepth > 1 ? (
                <span className="text-slate-500">
                  {' '}
                  (스택 {stateVectorLayout.stackDepth}일분 중 <span className="text-slate-400">최신일</span> 피처만 카드에 표시)
                </span>
              ) : null}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-400">
            {drlPrediction ? (
              <>
                <span className="rounded-md border border-cyan-500/30 bg-cyan-500/10 px-2 py-1 text-cyan-200">
                  state {drlPrediction.ppo_observation_dim ?? drlPrediction.state_vector?.length ?? 0}D
                  {stateVectorLayout.stackDepth > 1 ? (
                    <span className="text-cyan-100/80"> · {stateVectorLayout.stackDepth}×{stateVectorLayout.featureDim}</span>
                  ) : null}
                </span>
                <span className="rounded-md border border-slate-600/50 bg-slate-900/60 px-2 py-1">
                  cutoff {drlPrediction.feature_cutoff_date ?? drlPrediction.asof_date}
                </span>
              </>
            ) : (
              <span className="rounded-md border border-amber-500/30 bg-amber-500/10 px-2 py-1 text-amber-200">
                서버 PPO 미연결: 입력값은 연결 후 표시
              </span>
            )}
          </div>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-3 xl:grid-cols-5">
          {visibleModelFeatureGroups.map(({ group, meta, rows }) => (
            <div key={group} className={`rounded-xl border p-4 ${meta.tone}`}>
              <div className="mb-3 flex items-start justify-between gap-3">
                <div>
                  <div className="flex items-center gap-2">
                    <span className={`h-2 w-2 rounded-full ${meta.dot}`} />
                    <p className="text-xs font-semibold text-slate-200">{meta.title}</p>
                  </div>
                  <p className="mt-1 text-[11px] leading-relaxed text-slate-500">{meta.description}</p>
                </div>
                <span className="rounded-md bg-slate-950/40 px-1.5 py-0.5 text-[10px] text-slate-400">
                  {rows.length}
                </span>
              </div>
              <div className="space-y-1.5">
                {rows.slice(0, group === 'tech' ? 13 : 5).map((row) => {
                  const normalizedWidth =
                    typeof row.value === 'number' && Number.isFinite(row.value)
                      ? Math.max(0, Math.min(100, ((row.value + 1) / 2) * 100))
                      : 50;
                  return (
                    <div key={row.key} className="rounded-lg bg-slate-950/30 px-2 py-1.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="truncate text-[11px] text-slate-300" title={`${row.key} · ${row.help}`}>
                          {row.label}
                        </span>
                        <span className={`font-mono text-[11px] ${featureValueTone(row.value)}`}>
                          {formatModelInputValue(row.value)}
                        </span>
                      </div>
                      <div className="mt-1 h-1 rounded-full bg-slate-800">
                        <div
                          className={`h-1 rounded-full ${typeof row.value === 'number' && row.value < -0.25 ? 'bg-rose-400' : typeof row.value === 'number' && row.value > 0.25 ? 'bg-emerald-400' : meta.dot}`}
                          style={{ width: `${normalizedWidth}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Rule Checklist */}
      <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3 mb-4">
          <div>
            <h4 className="text-sm font-semibold text-slate-300 flex items-center gap-2">📋 규칙 충족도 체크리스트</h4>
            <p className="text-xs text-slate-500 mt-1">가중치(우선도) 기반으로 규칙 충족도를 점수화합니다.</p>
            {marketContext && (
              <p className="text-[11px] text-slate-500 mt-1">
                시장: {marketContext.marketTrend} · 변동성: {marketContext.marketVolatility} · 심리: {marketContext.riskSentiment} ·
                섹터 상대강도: {marketContext.sectorRelativeStrength.toFixed(2)}
              </p>
            )}
          </div>
          <div className="text-right">
            <p className={`text-2xl font-bold ${ruleScore >= 70 ? 'text-emerald-400' : ruleScore >= 50 ? 'text-amber-400' : 'text-rose-400'}`}>{ruleScore.toFixed(0)}</p>
            <p className="text-xs text-slate-500">/100 · {ruleSatisfiedCount}/{ruleChecklist.length} 충족</p>
          </div>
        </div>
        <div className="w-full bg-slate-700 rounded-full h-2 mb-4">
          <div className={`h-2 rounded-full transition-all ${ruleScore >= 70 ? 'bg-emerald-500' : ruleScore >= 50 ? 'bg-amber-500' : 'bg-rose-500'}`} style={{ width: `${Math.max(0, Math.min(100, ruleScore))}%` }} />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
          {ruleChecklist.map(rule => (
            <div key={rule.id} className={`rounded-lg border px-3 py-2 ${rule.satisfied ? 'border-emerald-500/30 bg-emerald-500/10' : 'border-rose-500/30 bg-rose-500/10'}`}>
              <div className="flex items-center justify-between gap-2">
                <span className={`text-xs font-semibold ${rule.satisfied ? 'text-emerald-300' : 'text-rose-300'}`}>
                  {rule.satisfied ? '✅' : '❌'} {rule.title}
                </span>
                <span className="text-[10px] text-slate-400">우선도 {priorityLabel(rule.priority)} · w {rule.weight}</span>
              </div>
              <p className="text-[11px] text-slate-400 mt-1">{rule.description}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3 mb-4">
          <div>
            <h4 className="text-sm font-semibold text-slate-300 flex items-center gap-2">
              <Shield size={16} className="text-cyan-400" /> 레짐 기반 팩터 모델
            </h4>
            <p className="text-xs text-slate-500 mt-1">패턴 이름 대신 시장 상태를 5개 팩터로 측정하고 레짐별로 가중합합니다.</p>
          </div>
          <div className="text-right">
            <p className={`text-2xl font-bold ${factorScores.master >= buyTh ? 'text-emerald-400' : factorScores.master <= sellTh ? 'text-rose-400' : 'text-amber-400'}`}>{factorScores.master.toFixed(1)}</p>
            <p className="text-xs text-slate-500">/100 · {regimeLabel} · 임계 {sellTh.toFixed(0)}~{buyTh.toFixed(0)}</p>
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-3">
          {factorCardData.map((item) => (
            <div key={item.label} className={`rounded-xl border p-4 ${
              item.type === 'bullish'
                ? 'border-emerald-500/30 bg-emerald-500/10'
                : item.type === 'bearish'
                  ? 'border-rose-500/30 bg-rose-500/10'
                  : 'border-slate-700/60 bg-slate-900/40'
            }`}>
              <p className="text-xs text-slate-400">{item.label}</p>
              <p className={`text-2xl font-bold mt-2 ${
                item.type === 'bullish'
                  ? 'text-emerald-400'
                  : item.type === 'bearish'
                    ? 'text-rose-400'
                    : 'text-slate-200'
              }`}>
                {item.value > 0 && item.label !== '변동성' ? '+' : ''}{item.value.toFixed(1)}
              </p>
              <p className="text-[11px] text-slate-500 mt-2">
                {item.label === '변동성' ? '0~100' : '-100~+100'}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Disparity + Radar */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Disparity */}
        <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
          <h4 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-4">
            <Target size={16} className="text-amber-400" /> 이평선 이격도
            <HelpTooltip label="이격도는 현재가가 특정 이동평균선에서 얼마나 떨어져 있는지(%)를 보여줍니다. 0에 가까우면 평균 근처, 양수는 평균 위, 음수는 평균 아래입니다." />
          </h4>
          <div className="h-[200px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={disparityData} margin={{ top: 5, right: 5, left: -10, bottom: 5 }} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis type="number" tick={{ fontSize: 10, fill: '#94a3b8' }} domain={['auto', 'auto']} />
                <YAxis type="category" dataKey="name" tick={{ fontSize: 12, fill: '#94a3b8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px', fontSize: '12px' }} formatter={(v) => `${Number(v).toFixed(2)}%`} />
                <ReferenceLine x={0} stroke="#64748b" />
                <Bar dataKey="value" radius={[0, 4, 4, 0]} name="이격도 (%)">
                  {disparityData.map((entry, i) => <Cell key={i} fill={entry.fill} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-3 text-xs text-slate-500">
            이평선 배열: <span className={features.maAlignment === 1 ? 'text-emerald-400 font-bold' : features.maAlignment === -1 ? 'text-rose-400 font-bold' : 'text-amber-400'}>
              {features.maAlignment === 1 ? '✅ 정배열 (강세)' : features.maAlignment === -1 ? '❌ 역배열 (약세)' : '⚠️ 혼합 배열'}
            </span>
          </div>
        </div>

        {/* Radar */}
        <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
          <h4 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-4">
            <Shield size={16} className="text-cyan-400" /> 다차원 피처 레이더
            <HelpTooltip label="레이더는 서로 단위가 다른 지표를 0~100으로 정규화해 비교한 시각화입니다. 값이 낮아도 나쁘다는 뜻이 아니라, 해당 축에서 상대적으로 약한 상태일 수 있음을 뜻합니다." />
          </h4>
          <div className="h-[220px]">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid stroke="#334155" />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 8, fill: '#64748b' }} />
                <Radar name="피처" dataKey="A" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.3} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #475569', borderRadius: '8px', fontSize: '11px' }}
                  formatter={(value: any, _name: any, entry: any) => [`${Number(value).toFixed(1)}/100 (raw: ${entry.payload.raw})`, '정규화 점수']}
                />
              </RadarChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-x-4 gap-y-2">
            {radarData.map(item => (
              <div key={item.subject} className="flex items-center justify-between border-b border-slate-700/40 py-1.5">
                <div className="flex items-center gap-1.5">
                  <span className="text-xs text-slate-300">{item.subject}</span>
                  <HelpTooltip label={RADAR_HELP[item.subject as keyof typeof RADAR_HELP] || ''} />
                </div>
                <div className="text-right">
                  <p className="text-xs text-white font-semibold">{item.A.toFixed(1)}/100</p>
                  <p className="text-[10px] text-slate-500">{item.raw}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {kronosPrediction || kronos5mPrediction || kronosLongPrediction ? (
        <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
          <h4 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-4">
            <Shield size={16} className="text-cyan-400" /> Kronos 팬차트 분포 지표
            <HelpTooltip label="Kronos 샘플 경로 분포에서 계산한 지표입니다. 구간 폭이 좁고 상승 샘플 비율이 한쪽으로 높을수록 샘플 경로가 더 일관적입니다." />
          </h4>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {[
              { key: 'micro', label: '초단기 (5m·22D입력 / 5m·1D예측)', pred: kronos5mPrediction },
              { key: 'short', label: '단기 (15m·25D입력 / 15m·3D예측)', pred: kronosPrediction },
              { key: 'long', label: '장기 (1D·63D입력 / 1D·20D예측)', pred: kronosLongPrediction },
            ].map(({ key, label, pred }) => {
              const metrics = _kronosDistributionMetrics(pred);
              const medianTone =
                (metrics?.medianExpectedReturn ?? 0) > 0
                  ? 'text-emerald-300'
                  : (metrics?.medianExpectedReturn ?? 0) < 0
                    ? 'text-rose-300'
                    : 'text-slate-300';
              return (
                <div key={key} className="rounded-xl border border-slate-700/40 bg-slate-900/40 p-5">
                  <div className="mb-4 flex items-start justify-between gap-3">
                    <div className="text-xs font-semibold text-slate-400">{label}</div>
                    {pred?.metrics?.is_mock ? (
                      <span className="rounded-full border border-rose-500/30 bg-rose-500/10 px-2 py-0.5 text-[10px] font-semibold text-rose-300">
                        mock
                      </span>
                    ) : pred ? (
                      <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2 py-0.5 text-[10px] font-semibold text-emerald-300">
                        real
                      </span>
                    ) : null}
                  </div>

                  {pred && metrics ? (
                    <div className="space-y-3">
                      {pred.metrics?.is_mock && (
                        <div className="rounded-lg border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-[11px] text-rose-200">
                          실모델 추론 실패로 mock 경로 기준입니다.
                        </div>
                      )}
                      <div className="grid grid-cols-2 gap-2">
                        <div className="rounded-lg bg-slate-950/45 px-3 py-2">
                          <p className="text-[10px] text-slate-500">Fan uncertainty</p>
                          <p className="mt-1 font-mono text-sm font-semibold text-cyan-200">{fmtMetricPct(metrics.fanUncertainty)}</p>
                        </div>
                        <div className="rounded-lg bg-slate-950/45 px-3 py-2">
                          <p className="text-[10px] text-slate-500">Upside sample ratio</p>
                          <p className="mt-1 font-mono text-sm font-semibold text-emerald-200">{fmtMetricPct(metrics.upsideSampleRatio)}</p>
                        </div>
                        <div className="rounded-lg bg-slate-950/45 px-3 py-2">
                          <p className="text-[10px] text-slate-500">Median expected return</p>
                          <p className={`mt-1 font-mono text-sm font-semibold ${medianTone}`}>
                            {fmtSignedMetricPct(metrics.medianExpectedReturn)}
                          </p>
                        </div>
                        <div className="rounded-lg bg-slate-950/45 px-3 py-2">
                          <p className="text-[10px] text-slate-500">Prediction band</p>
                          <p className="mt-1 font-mono text-sm font-semibold text-slate-200">
                            {fmtSignedMetricPct(metrics.bandP10)} ~ {fmtSignedMetricPct(metrics.bandP90)}
                          </p>
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="text-xs text-slate-500">미로드/대기중</div>
                  )}
                </div>
              );
            })}
          </div>

          <div className="mt-4 text-xs text-slate-500 text-center px-4">
            Fan uncertainty와 prediction band는 마지막 예측 시점 기준이며, 가격 방향의 정답 확률이 아니라 샘플 경로의 분산과 방향 일관성을 나타냅니다.
          </div>
        </div>
      ) : null}

      {/* Chart Tabs */}
      <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
        <div className="flex flex-wrap gap-2 mb-4">
          {chartTabs.map(tab => (
            <button
              key={tab.key}
              onClick={() => setChartTab(tab.key)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                chartTab === tab.key
                  ? 'bg-violet-600 text-white'
                  : 'bg-slate-700/50 text-slate-400 hover:bg-slate-700 hover:text-white'
              }`}
            >
              {tab.icon} {tab.label}
            </button>
          ))}
        </div>

        <div className="h-[380px]">
          {isKronosChart && activeKronosPrediction?.metrics?.is_mock ? (
            <div className="h-full w-full flex items-center justify-center">
              <div className="max-w-[560px] rounded-xl border border-rose-500/30 bg-rose-500/10 px-5 py-4">
                <p className="text-sm font-semibold text-rose-300">Kronos 예측을 표시할 수 없습니다</p>
                <p className="text-xs text-rose-200 mt-1 leading-relaxed">
                  {activeKronosPrediction.metrics.error_message || '실모델 추론에 실패하여 mock(모의 경로)로 대체되었습니다.'}
                </p>
                <p className="text-[11px] text-slate-400 mt-2">
                  팁: 잠시 후 재시도하거나, `KRONOS_DEVICE`/`KRONOS_SAMPLE_COUNT`를 낮춰 서버 부담을 줄여보세요.
                </p>
              </div>
            </div>
          ) : (
          <ResponsiveContainer width="100%" height="100%">
            {isKronosChart ? (
              <ComposedChart data={fanChartData} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
                <defs>
                  <linearGradient id="fanGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0.05} />
                  </linearGradient>
                  <linearGradient id="fanGradInner" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#22c55e" stopOpacity={0.22} />
                    <stop offset="95%" stopColor="#22c55e" stopOpacity={0.04} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis
                  dataKey="x"
                  type="number"
                  domain={['auto', 'auto']}
                  tick={{ fontSize: 9, fill: '#94a3b8' }}
                  ticks={kronosDayBreakXs.length ? kronosDayBreakXs : undefined}
                  tickFormatter={(v) => {
                    const bx = typeof kronosBoundaryX === 'number' ? kronosBoundaryX : 0;
                    return _fmtRelT(Number(v) - bx, activeStepsPerDay);
                  }}
                />
                <YAxis domain={['auto', 'auto']} tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <Tooltip
                  labelFormatter={(v) => {
                    const bx = typeof kronosBoundaryX === 'number' ? kronosBoundaryX : 0;
                    return _fmtRelT(Number(v) - bx, activeStepsPerDay);
                  }}
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px', fontSize: '11px' }}
                />
                <Legend wrapperStyle={{ fontSize: '11px' }} />

                {activeKronosLoading && (
                  <ReferenceLine y={0} stroke="transparent" label={{ value: 'Kronos 로딩 중…', position: 'center', fill: '#94a3b8', fontSize: 12 }} />
                )}

                {kronosDayBreakXs.map((x) => (
                  <ReferenceLine
                    key={`daybreak-${x}`}
                    x={x}
                    stroke="#334155"
                    strokeOpacity={0.7}
                    strokeDasharray="2 6"
                  />
                ))}

                {kronosBoundaryX && (
                  <ReferenceLine
                    x={kronosBoundaryX}
                    stroke="#60a5fa"
                    strokeDasharray="6 4"
                    strokeOpacity={0.9}
                    label={{ value: 'T', position: 'top', fill: '#93c5fd', fontSize: 11 }}
                  />
                )}
                
                <Area 
                  type="monotone" 
                  dataKey="range" 
                  fill="url(#fanGrad)" 
                  stroke="none" 
                  name="예측 신뢰 구간 (P10-P90)" 
                />

                <Area
                  type="monotone"
                  dataKey="rangeInner"
                  fill="url(#fanGradInner)"
                  stroke="none"
                  name="중앙 구간 (P25-P75)"
                />

                <Line type="monotone" dataKey="close" stroke="#e2e8f0" strokeWidth={1.5} dot={false} connectNulls={false} name={activeKronosHistoryLabel} />
                
                <Line type="monotone" dataKey="p90" stroke="#c084fc" strokeWidth={1} dot={false} strokeDasharray="3 3" name="상단 (P90)" />
                <Line type="monotone" dataKey="p75" stroke="#34d399" strokeWidth={1} dot={false} strokeDasharray="2 2" name="상단 (P75)" />
                <Line type="monotone" dataKey="p50" stroke="#a855f7" strokeWidth={2} dot={false} name="평균 예상 궤적 (P50)" />
                <Line type="monotone" dataKey="p25" stroke="#34d399" strokeWidth={1} dot={false} strokeDasharray="2 2" name="하단 (P25)" />
                <Line type="monotone" dataKey="p10" stroke="#f43f5e" strokeWidth={1} dot={false} strokeDasharray="3 3" name="하단 (P10)" />
              </ComposedChart>
            ) : chartTab === 'price' ? (
              <ComposedChart data={smaData} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
                <defs>
                  <linearGradient id="priceGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.2} />
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" tick={{ fontSize: 9, fill: '#94a3b8' }} interval={Math.floor(smaData.length / 10)} />
                <YAxis domain={['auto', 'auto']} tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px', fontSize: '11px' }} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                {supportLevels.slice(0, 2).map((s, i) => <ReferenceLine key={`s${i}`} y={s} stroke="#10b981" strokeDasharray="5 5" strokeOpacity={0.5} />)}
                {resistanceLevels.slice(0, 2).map((r, i) => <ReferenceLine key={`r${i}`} y={r} stroke="#ef4444" strokeDasharray="5 5" strokeOpacity={0.5} />)}
                <Area type="monotone" dataKey="price" stroke="#3b82f6" fill="url(#priceGrad)" strokeWidth={2} name="종가" />
                <Line type="monotone" dataKey="sma5" stroke="#f59e0b" strokeWidth={1} dot={false} name="SMA 5" connectNulls={false} />
                <Line type="monotone" dataKey="sma20" stroke="#a855f7" strokeWidth={1} dot={false} name="SMA 20" connectNulls={false} />
                <Line type="monotone" dataKey="sma60" stroke="#06b6d4" strokeWidth={1} dot={false} name="SMA 60" connectNulls={false} />
                <Line type="monotone" dataKey="sma120" stroke="#f43e5c" strokeWidth={1} dot={false} name="SMA 120" connectNulls={false} />
              </ComposedChart>
            ) : chartTab === 'macd' ? (
              <ComposedChart data={macdData} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" tick={{ fontSize: 9, fill: '#94a3b8' }} interval={Math.floor(macdData.length / 10)} />
                <YAxis tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px', fontSize: '11px' }} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <ReferenceLine y={0} stroke="#64748b" />
                <Bar dataKey="histogram" name="히스토그램" radius={[2, 2, 0, 0]}>
                  {macdData.map((entry, i) => <Cell key={i} fill={entry.histogram >= 0 ? '#10b981' : '#ef4444'} />)}
                </Bar>
                <Line type="monotone" dataKey="macd" stroke="#3b82f6" strokeWidth={1.5} dot={false} name="MACD" />
                <Line type="monotone" dataKey="signal" stroke="#f59e0b" strokeWidth={1.5} dot={false} name="Signal" />
              </ComposedChart>
            ) : chartTab === 'rsi' ? (
              <ComposedChart data={rsiData} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" tick={{ fontSize: 9, fill: '#94a3b8' }} interval={Math.floor(rsiData.length / 10)} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px', fontSize: '11px' }} />
                <ReferenceLine y={70} stroke="#ef4444" strokeDasharray="5 5" label={{ value: '과매수 70', fill: '#ef4444', fontSize: 10, position: 'right' }} />
                <ReferenceLine y={30} stroke="#10b981" strokeDasharray="5 5" label={{ value: '과매도 30', fill: '#10b981', fontSize: 10, position: 'right' }} />
                <ReferenceLine y={50} stroke="#64748b" strokeDasharray="3 3" />
                <Area type="monotone" dataKey="rsi" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.15} strokeWidth={2} name="RSI" />
              </ComposedChart>
            ) : chartTab === 'bollinger' ? (
              <ComposedChart data={bollingerData} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" tick={{ fontSize: 9, fill: '#94a3b8' }} interval={Math.floor(bollingerData.length / 10)} />
                <YAxis domain={['auto', 'auto']} tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px', fontSize: '11px' }} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Line type="monotone" dataKey="upper" stroke="#ef4444" strokeWidth={1} dot={false} name="상단" strokeDasharray="3 3" />
                <Line type="monotone" dataKey="middle" stroke="#64748b" strokeWidth={1} dot={false} name="중앙" />
                <Line type="monotone" dataKey="lower" stroke="#10b981" strokeWidth={1} dot={false} name="하단" strokeDasharray="3 3" />
                <Area type="monotone" dataKey="price" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.1} strokeWidth={2} name="종가" />
              </ComposedChart>
            ) : (
              <ComposedChart data={volumeProfile} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" tick={{ fontSize: 9, fill: '#94a3b8' }} interval={Math.floor(volumeProfile.length / 8)} />
                <YAxis tick={{ fontSize: 10, fill: '#94a3b8' }} tickFormatter={(v) => v > 1e6 ? `${(v / 1e6).toFixed(0)}M` : `${(v / 1000).toFixed(0)}K`} />
                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px', fontSize: '11px' }} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Bar dataKey="volume" name="거래량" radius={[2, 2, 0, 0]}>
                  {volumeProfile.map((entry, i) => <Cell key={i} fill={entry.ratio > 1.5 ? '#10b981' : entry.ratio < 0.5 ? '#ef4444' : '#6366f1'} />)}
                </Bar>
                <Line type="monotone" dataKey="avgVolume" stroke="#f59e0b" strokeWidth={1.5} dot={false} name="20일 평균" />
              </ComposedChart>
            )}
          </ResponsiveContainer>
          )}
        </div>

        {/* Support/Resistance info */}
        {chartTab === 'price' && (supportLevels.length > 0 || resistanceLevels.length > 0) && (
          <div className="flex flex-wrap gap-4 mt-4 pt-4 border-t border-slate-700/50">
            {supportLevels.length > 0 && (
              <div>
                <span className="text-xs text-emerald-400 font-semibold">지지선:</span>
                {supportLevels.map((s, i) => (
                  <span key={i} className="text-xs text-emerald-300 ml-2">{formatUiPrice(s, isKrUi)}</span>
                ))}
              </div>
            )}
            {resistanceLevels.length > 0 && (
              <div>
                <span className="text-xs text-rose-400 font-semibold">저항선:</span>
                {resistanceLevels.map((r, i) => (
                  <span key={i} className="text-xs text-rose-300 ml-2">{formatUiPrice(r, isKrUi)}</span>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* 피처 설명: 서버 XGB 가중치 또는 로컬 Q 상태 기여 */}
      <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
        <button
          type="button"
          onClick={() => setShowFeatures(!showFeatures)}
          className="w-full flex items-center justify-between text-sm font-semibold text-slate-300"
        >
          <span className="flex items-center gap-2">
            🔬{' '}
            {drlPrediction?.xgb_feature_importance?.length
              ? `XGB 피처 가중치 (상위 ${Math.min(18, drlPrediction.xgb_feature_importance!.length)}개)`
              : `상태 피처 기여 (로컬 Q · ${rlDecision.featureImportance.length}개)`}
          </span>
          {showFeatures ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </button>
        {showFeatures && (
          <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
            {drlPrediction?.xgb_feature_importance?.length ? (
              drlPrediction.xgb_feature_importance.slice(0, 18).map((row, i) => (
                <div key={i} className="flex items-center justify-between bg-slate-900/50 rounded-lg px-3 py-2">
                  <span className="text-xs text-slate-400 truncate mr-2" title={row.feature_name}>
                    {row.feature_name}
                  </span>
                  <span className="text-xs font-mono text-cyan-200 shrink-0">
                    {(row.weight * 100).toFixed(1)}%
                  </span>
                </div>
              ))
            ) : (
              rlDecision.featureImportance.slice(0, 18).map((f, i) => (
                <div key={i} className="flex items-center justify-between bg-slate-900/50 rounded-lg px-3 py-2">
                  <span className="text-xs text-slate-400 truncate mr-2">{f.feature}</span>
                  <div className="flex items-center gap-2 shrink-0">
                    <span className="text-xs font-mono text-white">{f.value}</span>
                    <span className={`text-[10px] px-1.5 py-0.5 rounded ${
                      f.impact === '강세' ? 'bg-emerald-500/20 text-emerald-400' :
                      f.impact === '약세' ? 'bg-rose-500/20 text-rose-400' :
                      'bg-slate-600/30 text-slate-400'
                    }`}>{f.impact}</span>
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>

      {/* Individual Signals */}
      <div className="bg-slate-800/50 backdrop-blur rounded-2xl border border-slate-700/50 p-6">
        <button
          type="button"
          onClick={() => setShowAllSignals(!showAllSignals)}
          className="w-full flex items-center justify-between text-sm font-semibold text-slate-300"
        >
          <span className="flex items-center gap-2">
            🔍 개별 지표 신호 ({displaySignals.length}개)
            <HelpTooltip label="'신호'는 각 지표의 현재 상태 판단 결과입니다. 강세/약세/중립 분류와 가중치가 함께 최종 점수에 반영됩니다." />
          </span>
          {showAllSignals ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </button>
        {showAllSignals && (
          <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {displaySignals.map((signal, i) => <SignalBadge key={i} signal={signal} />)}
          </div>
        )}
      </div>
    </div>
  );
}
