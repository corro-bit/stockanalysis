import type { FeatureVector, RLStateVector } from '../../types';

export interface ExogenousSignalContext {
  sentimentScore?: number;
  macroScore?: number;
  llmConfidence?: number;
  position?: number;
  marketVolatility?: number;
  transactionCostBps?: number;
}

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

export function buildStateVector(
  f: FeatureVector,
  exo?: ExogenousSignalContext,
): RLStateVector {
  const sentiment = clamp(exo?.sentimentScore ?? 0, -1, 1);
  const macro = clamp(exo?.macroScore ?? 0, -1, 1);
  const conf = clamp(exo?.llmConfidence ?? 0, 0, 1);
  const position = clamp(exo?.position ?? 0, -1, 1);
  const mktVol = clamp(exo?.marketVolatility ?? 0.015, 0, 0.2);
  const txBps = clamp(exo?.transactionCostBps ?? 18, 0, 200);

  return {
    technical: [
      f.maAlignment,
      f.rsi / 100,
      Math.tanh(f.macdHistogram * 4),
      clamp(f.atrRatio / 0.05, 0, 2),
      Math.tanh(f.momentum5 / 10),
      Math.tanh(f.momentum20 / 16),
      Math.tanh(f.momentum60 / 24),
      Math.tanh(f.priceStructure / 40),
      clamp(f.volumeRatio / 3, 0, 2),
      clamp(f.yearPosition, 0, 1),
      clamp(f.adx / 60, 0, 1.5),
      Math.tanh(f.rsiDivergence),
      Math.tanh(f.obvDivergence),
      clamp(1 - f.supportProximity * 8, 0, 1),
      clamp(1 - f.resistanceProximity * 8, 0, 1),
    ],
    sentiment: [
      sentiment,
      conf,
      sentiment * conf,
    ],
    macro: [
      macro,
      mktVol / 0.06,
      macro * (1 - mktVol / 0.2),
    ],
    position: [
      position,
      Math.abs(position),
    ],
    cost: [
      txBps / 100,
    ],
  };
}

export function flattenStateVector(v: RLStateVector): number[] {
  return [...v.technical, ...v.sentiment, ...v.macro, ...v.position, ...v.cost];
}

