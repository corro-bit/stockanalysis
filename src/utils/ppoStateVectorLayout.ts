/**
 * Map flattened PPO state_vector (K or N×K) to the latest frame slice for UI rows.
 * When the API sends ppo_* meta, prefer it when it matches vector length; else heuristic.
 */

export type PpoStateVectorMeta = {
  ppo_observation_dim?: number | null;
  ppo_state_feature_dim?: number | null;
  ppo_stack_depth?: number | null;
};

export type PpoStateVectorLayout = {
  latestFrame: (number | undefined)[];
  stackDepth: number;
  totalDims: number;
  featureDim: number;
};

function heuristicLayout(vector: number[], k: number): PpoStateVectorLayout {
  const n = vector.length;
  if (k <= 0) return { latestFrame: [], stackDepth: 1, totalDims: n, featureDim: 0 };
  if (n === 0) {
    return { latestFrame: Array.from({ length: k }, () => undefined), stackDepth: 1, totalDims: 0, featureDim: k };
  }
  if (n === k) {
    return { latestFrame: vector.map((v) => v), stackDepth: 1, totalDims: k, featureDim: k };
  }
  if (n % k === 0) {
    const depth = n / k;
    return {
      latestFrame: vector.slice(n - k, n).map((v) => (Number.isFinite(v) ? v : undefined)),
      stackDepth: depth,
      totalDims: n,
      featureDim: k,
    };
  }
  if (n > k) {
    return {
      latestFrame: vector.slice(n - k, n).map((v) => (Number.isFinite(v) ? v : undefined)),
      stackDepth: Math.max(1, Math.floor(n / k)),
      totalDims: n,
      featureDim: k,
    };
  }
  return {
    latestFrame: [
      ...vector.map((v) => (Number.isFinite(v) ? v : undefined)),
      ...Array.from({ length: k - n }, () => undefined),
    ],
    stackDepth: 1,
    totalDims: n,
    featureDim: k,
  };
}

function positiveInt(v: unknown): number | null {
  if (typeof v !== 'number' || !Number.isFinite(v)) return null;
  const n = Math.floor(v);
  return n > 0 ? n : null;
}

/**
 * @param fallbackFeatureDim UI row count / default K when API omits ppo_state_feature_dim (must match STATE_COLUMNS).
 */
export function resolvePpoStateVectorLayout(
  vector: number[],
  meta: PpoStateVectorMeta | null | undefined,
  fallbackFeatureDim: number,
): PpoStateVectorLayout {
  const kMeta = positiveInt(meta?.ppo_state_feature_dim);
  const k = kMeta ?? Math.max(0, Math.floor(fallbackFeatureDim));
  const n = vector.length;

  const depthMeta = positiveInt(meta?.ppo_stack_depth);
  const obsMeta = positiveInt(meta?.ppo_observation_dim);

  if (depthMeta != null && k > 0) {
    const expected = depthMeta * k;
    const obsOk = obsMeta != null && obsMeta === n && obsMeta === expected;
    if (n === expected || obsOk) {
      return {
        latestFrame: vector.slice(n - k, n).map((v) => (Number.isFinite(v) ? v : undefined)),
        stackDepth: depthMeta,
        totalDims: n,
        featureDim: k,
      };
    }
  }

  return heuristicLayout(vector, k > 0 ? k : fallbackFeatureDim);
}
