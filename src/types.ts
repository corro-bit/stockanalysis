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

export interface BasicFinancials {
  metric: Record<string, number | string | null | undefined>;
  metricType: string;
  series: Record<string, any>;
  symbol: string;
}

export interface Recommendation {
  buy: number;
  hold: number;
  period: string;
  sell: number;
  strongBuy: number;
  strongSell: number;
  symbol: string;
}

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

export interface SearchItem {
  description: string;
  displaySymbol: string;
  symbol: string;
  type: string;
}

export interface TechnicalSignal {
  name: string;
  type: 'bullish' | 'bearish' | 'neutral';
  description: string;
  value: string;
  weight: number;
}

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

export interface ProcessedNews extends CompanyNews {
  relevanceScore: number;
  sentiment: 'positive' | 'negative' | 'neutral';
  sentimentScore: number;
  categories: string[];
}

/** 휴리스틱 기업 유형 — 지표 가중치·Gemini 프롬프트 분기에 사용 */
export type StockArchetypeId =
  | 'earnings_quality'
  | 'growth_expectation'
  | 'cyclical'
  | 'asset_value'
  | 'speculative_small'
  | 'balanced';

export interface StockArchetypeResult {
  id: StockArchetypeId;
  labelKo: string;
  /** 0~1, 낮을수록 균형 가중과 혼합 */
  confidence: number;
  rationale: string;
  weights: { tech: number; fund: number; sentiment: number; analyst: number };
  blendNote: string;
}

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

export interface DRLActionProbabilities {
  sell?: number;
  hold?: number;
  buy?: number;
  [key: string]: number | undefined;
}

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

/** KR300 — 응답 스키마 동일, 한국 전용 매크로·아티팩트 (`GET /api/predict/kr300`) */
export type KR300Prediction = US300Prediction;

/** 종목 1회 로드 시 Gemini 에이전트 파이프라인(최대 5회 호출) 결과 */
export type GeminiAgentId = 'news' | 'data' | 'open' | 'synthesis' | 'report';

/** Gemini 1-call JSON: 기사별 이 종목에 대한 영향 추정 */
export interface GeminiNewsImpactArticleRow {
  idx: number;
  headlineTilt: 'positive' | 'negative' | 'neutral';
  stockImpact: 'positive' | 'negative' | 'neutral';
  relevance: 'high' | 'medium' | 'low';
  magnitude: number;
  rationale: string;
}

export interface GeminiNewsStockImpactResult {
  model: string;
  overallStockNewsTone: 'positive' | 'negative' | 'neutral';
  overallConfidence: number;
  summaryForStock: string;
  articles: GeminiNewsImpactArticleRow[];
}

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

// ============== 다계층 뉴스 인텔리전스 ==============

export type NewsLayer =
  | 'company'       // 해당 회사 직접 이슈
  | 'industry'      // 해당 업계 이슈
  | 'adjacent'      // 관련 업계 이슈
  | 'national'      // 국가 이슈 (정책, 규제, 경제)
  | 'international'; // 국제 이슈 (글로벌 경제, 지정학)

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

// ============== 강화학습 기술적 분석 ==============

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

export type RLAction = 'strong_buy' | 'buy' | 'hold' | 'sell' | 'strong_sell';

export interface RLState {
  features: FeatureVector;
  discreteState: string;  // 이산화된 상태 키
}

export interface QTableEntry {
  state: string;
  actions: Record<RLAction, number>;  // Q-values
  visitCount: number;
}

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

export interface RLDecision {
  action: RLAction;
  confidence: number;
  qValues: Record<RLAction, number>;
  stateKey: string;
  featureImportance: { feature: string; value: number; impact: string }[];
}

export type RulePriority = 'high' | 'medium' | 'low';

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

export type TechnicalMarketRegime = 'goldilocks' | 'inflation' | 'stagflation' | 'panic' | 'unknown';

export interface FactorModelScores {
  trend: number;          // -100 ~ +100
  momentum: number;      // -100 ~ +100
  volatility: number;    // 0 ~ 100
  volume: number;        // -100 ~ +100
  meanReversion: number; // -100 ~ +100
  master: number;        // 0 ~ 100
}

/** 레짐별 마스터 스코어 가중치 (합 ≈ 1, volatility 항은 0~100 스케일 그대로 가중) */
export interface FactorRegimeWeights {
  trend: number;
  momentum: number;
  volatility: number;
  volume: number;
  meanReversion: number;
}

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

export type MarketTrend = 'bullish' | 'neutral' | 'bearish';
export type MarketVolatilityRegime = 'low' | 'normal' | 'high';
export type RiskSentiment = 'risk_on' | 'neutral' | 'risk_off';

export interface MarketContextInput {
  marketTrend: MarketTrend;
  marketVolatility: MarketVolatilityRegime;
  riskSentiment: RiskSentiment;
  benchmarkMomentum20: number;
  sectorMomentum20: number;
  sectorRelativeStrength: number; // sector - benchmark momentum
}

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

export interface DynamicPriorityOptimizationReport {
  trials: number;
  bestScore: number;
  avgScore: number;
  bestProfileSummary: string;
}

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

// ============== 거시경제(매크로) 스냅샷 ==============

export interface MacroQuoteRow {
  id: string;
  label: string;
  /** Yahoo Finance 심볼 (표시용) */
  yahooSymbol: string;
  price: number;
  changePct: number | null;
  currency?: string;
}

export interface MacroFredRow {
  seriesId: string;
  label: string;
  value: number | null;
  date: string | null;
  unit?: string;
}

/** 한국은행 ECOS (백엔드 프록시) */
export interface MacroEcosRow {
  statCode: string;
  label: string;
  value: number | null;
  /** ECOS 월별: YYYYMM */
  time: string | null;
  unit?: string;
}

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

// ============== 시스템 리스크 컨텍스트 (Systemic Risk Context) ==============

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

// ============== 사전학습 (Pre-training) ==============

export interface QTableState {
  entries: Array<{
    state: string;
    qValues: Record<RLAction, number>;
    visitCount: number;
  }>;
}

export interface RLStateVector {
  technical: number[];
  sentiment: number[];
  macro: number[];
  position: number[];
  cost: number[];
}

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

// ============== 섹터 관리 (Sector Management) ==============

export type MarketRegion = 'us' | 'kr';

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

/** GET /api/train/sector-hybrid-inventory — XGB per representative; unified PPO (sector110) when present */
export interface HybridLegStatus {
  ticker: string;
  ppo: boolean;
  xgb: boolean;
}

export interface HybridSectorInventoryRow {
  sector_id: string;
  us: HybridLegStatus;
  kr: HybridLegStatus;
}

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

export interface SectorPretrainProgress extends PretrainProgress {
  currentSector: string;
  sectorIndex: number;
  totalSectors: number;
}

// ============== 애널리스트 리포트 분석 (Analyst Report Intelligence) ==============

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

export type NLPSentimentTier = 'caution' | 'neutral' | 'conviction';

export interface NLPKeywordHit {
  keyword: string;
  tier: NLPSentimentTier;
  weight: number;
  interpretation: string;
}

export interface NLPLexiconEntry {
  domain: 'analyst' | 'news';
  language: 'ko' | 'en';
  category: 'positive' | 'negative';
  phrase: string;
  weight: number;
  notes?: string;
}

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

export interface SentimentHeatmapCell {
  period: string;
  analystId: string;
  name: string;
  /** -1 (극도 비관) ~ +1 (극도 낙관) */
  sentiment: number;
  rating: string;
}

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

// ============== Kronos (Time-Series Foundation Model) ==============

export interface KronosFanChart {
  p10: number[];
  p25: number[];
  p50: number[];
  p75: number[];
  p90: number[];
}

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

export interface KronosPrediction {
  ticker: string;
  asof_date: string;
  prediction_length: number;
  fan_chart: KronosFanChart;
  metrics: KronosMetrics;
  history: { ts: string; close: number }[];
  forecast_timestamps: string[];
}
