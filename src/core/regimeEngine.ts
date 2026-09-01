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

import type { MacroSnapshot } from '../types';

export type MarketRegime = 'goldilocks' | 'inflation' | 'stagflation' | 'panic';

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

const REGIME_LABELS: Record<MarketRegime, string> = {
  goldilocks: '골디락스 (저변동·성장)',
  inflation: '인플레이션 (보통 리스크)',
  stagflation: '스태그플레이션 (경기침체 경계)',
  panic: '패닉 (위기 레짐)',
};

/**
 * MacroSnapshot에서 VIX와 장단기 금리차를 추출하여 레짐을 분류한다.
 *
 * 규칙 우선순위:
 *   1. VIX_Z(252d) > +2.0 → PANIC (dynamic rule, 다른 조건 무시)
 *   2. (T10Y2Y_Slope60d > 0 AND T10Y2Y_60dAgo < 0) → STAGFLATION risk-off (steepening after inversion)
 *   3. VIX_Z(252d) < -1.0 AND T10Y2Y > 0 → GOLDILOCKS
 *   4. otherwise → INFLATION
 */
export function classifyRegime(snapshot: MacroSnapshot | null | undefined): RegimeResult {
  const defaultResult: RegimeResult = {
    regime: 'inflation',
    label: REGIME_LABELS['inflation'],
    confidence: 0.5,
    blockedActions: [],
    rationale: '매크로 데이터 없음 — 기본값(인플레이션) 적용',
    vix: null,
    yieldSpread: null,
  };

  if (!snapshot) return defaultResult;

  const vixRow = snapshot.quotes.find(q => q.id === 'vix');
  const yieldRow = snapshot.fred.find(r => r.seriesId === 'T10Y2Y');
  const spyRow = snapshot.quotes.find(q => q.id === 'spy');

  const vix = vixRow?.price ?? null;
  const yieldSpread = yieldRow?.value ?? null;
  const spyChangePct = spyRow?.changePct ?? null;
  const vixZ = snapshot.derived?.vixZ252 ?? null;
  const t10y2y60dAgo = snapshot.derived?.t10y2y60dAgo ?? null;
  const t10y2ySlope60d = snapshot.derived?.t10y2ySlope60d ?? null;

  if (vix == null && yieldSpread == null) return defaultResult;

  // ── 레짐 1: PANIC ────────────────────────────────────────────────
  // Prefer rolling Z-score if available (baseline shifts across macro regimes).
  if ((vixZ != null && vixZ > 2.0) || (vixZ == null && vix != null && vix > 30)) {
    return {
      regime: 'panic',
      label: REGIME_LABELS['panic'],
      confidence:
        vixZ != null
          ? (vixZ > 3.0 ? 0.97 : 0.82 + Math.min(0.15, (vixZ - 2.0) * 0.08))
          : (vix! > 40 ? 0.97 : 0.82 + (vix! - 30) * 0.015),
      blockedActions: ['strong_buy', 'buy'],
      rationale:
        vixZ != null
          ? `VIX Z(252d) ${vixZ.toFixed(2)} — 베이스라인 대비 극단 공포. 매수 차단.`
          : `VIX ${vix?.toFixed(1)} — 공포 레짐. 모든 자산 동조화(Coupling), 매수 차단.`,
      vix,
      yieldSpread,
    };
  }

  // ── 레짐 2: STAGFLATION ─────────────────────────────────────────
  const isInverted = yieldSpread != null && yieldSpread < 0;
  const steepeningAfterInversion =
    t10y2ySlope60d != null && t10y2y60dAgo != null && t10y2ySlope60d > 0 && t10y2y60dAgo < 0;
  const highVix = vixZ != null ? vixZ > 0.6 : (vix != null && vix > 20);
  if (steepeningAfterInversion || (isInverted && highVix)) {
    return {
      regime: 'stagflation',
      label: REGIME_LABELS['stagflation'],
      confidence: steepeningAfterInversion
        ? 0.78 + Math.min(0.18, Math.max(0, t10y2ySlope60d!) * 0.08 + Math.max(0, -t10y2y60dAgo!) * 0.05)
        : 0.70 + Math.min(0.20, Math.abs(yieldSpread!) * 0.1 + (vixZ != null ? Math.max(0, vixZ) * 0.06 : (vix! - 20) * 0.01)),
      blockedActions: ['strong_buy'],
      rationale: steepeningAfterInversion
        ? `T10Y2Y 60d slope ${t10y2ySlope60d?.toFixed(2)} (60dAgo ${t10y2y60dAgo?.toFixed(2)}<0) — 역전 해소(steepening) 국면 risk-off. 강매수 차단.`
        : `T10Y2Y ${yieldSpread?.toFixed(2)} (역전) + ${vixZ != null ? `VIX Z ${vixZ.toFixed(2)}` : `VIX ${vix?.toFixed(1)}`} — 경기침체 경계. 강매수 차단.`,
      vix,
      yieldSpread,
    };
  }

  // ── 레짐 3: GOLDILOCKS ──────────────────────────────────────────
  const lowVix = vixZ != null ? vixZ < -1.0 : (vix != null && vix < 18);
  const normalCurve = yieldSpread == null || yieldSpread > 0;
  const spyPositive = spyChangePct == null || spyChangePct > -0.5;
  if (lowVix && normalCurve && spyPositive) {
    return {
      regime: 'goldilocks',
      label: REGIME_LABELS['goldilocks'],
      confidence: vixZ != null ? 0.68 + Math.min(0.22, Math.max(0, (-1.0 - vixZ) * 0.10)) : (0.68 + Math.min(0.22, (18 - vix!) * 0.025)),
      blockedActions: [],
      rationale:
        vixZ != null
          ? `VIX Z(252d) ${vixZ.toFixed(2)} (저공포) + 정상 금리곡선 — 이상적 성장 환경.`
          : `VIX ${vix?.toFixed(1)} (저공포) + 정상 금리곡선 — 이상적 성장 환경.`,
      vix,
      yieldSpread,
    };
  }

  // ── 레짐 4: INFLATION (default) ─────────────────────────────────
  return {
    regime: 'inflation',
    label: REGIME_LABELS['inflation'],
    confidence: 0.58,
    blockedActions: [],
    rationale: `VIX ${vix?.toFixed(1) ?? 'N/A'}, T10Y2Y ${yieldSpread?.toFixed(2) ?? 'N/A'} — 보통 리스크 인플레이션 환경.`,
    vix,
    yieldSpread,
  };
}

/**
 * 레짐 버킷 (RL 상태 주입용): 0=골디락스, 1=인플레이션, 2=스태그, 3=패닉
 */
export function regimeToBucket(regime: MarketRegime): 0 | 1 | 2 | 3 {
  switch (regime) {
    case 'goldilocks':  return 0;
    case 'inflation':   return 1;
    case 'stagflation': return 2;
    case 'panic':       return 3;
  }
}

/**
 * 감마 노출(GEX) 프록시: VIX 기반 딜러 포지션 추정
 *
 * VIX > 25 → 딜러 네거티브 감마 가능성 높음 (vol 증폭 구간)
 *   → 지지/저항선의 신뢰도 하락, 변동성 가중치 확대 필요
 * VIX <= 20 → 딜러 포지티브 감마 (vol 억제 구간)
 *   → 기존 지지/저항선 신뢰도 유지
 */
export function calcGexVolatilityMultiplier(vix: number | null): number {
  if (vix == null) return 1.0;
  if (vix > 35) return 2.0;       // 극도 패닉: 모든 기술적 레벨 무력화
  if (vix > 25) return 1.5;       // 네거티브 감마 구간: 변동성 증폭
  if (vix > 20) return 1.2;       // 경계 구간
  return 1.0;                      // 포지티브 감마: 정상
}
