import type {
  DeepQConfig,
  DeepQModelState,
  FeatureVector,
  QTableState,
  RLAction,
  RLTrainingResult,
  StockCandle,
} from '../../types';
import { ACTIONS, extractFeatures, featuresToState } from '../technicalEngine';
import { buildStateVector, flattenStateVector } from './featureEncoder';
import { ReplayBuffer } from './replayBuffer';

interface MatrixPair {
  w1: number[][];
  b1: number[];
  w2: number[][];
  b2: number[];
}

interface TrainDeepQInput {
  candles: StockCandle;
  episodes: number;
  exogenous?: {
    sentimentScore?: number;
    macroScore?: number;
    llmConfidence?: number;
  };
  config?: Partial<DeepQConfig>;
}

interface TrainDeepQOutput {
  qTable: QTableState;
  trainingResult: RLTrainingResult;
  deepQState: DeepQModelState;
}

const DEFAULT_DEEP_Q_CONFIG: DeepQConfig = {
  hiddenSize: 48,
  batchSize: 48,
  replaySize: 30_000,
  warmupSteps: 220,
  gamma: 0.985,
  learningRate: 0.0008,
  targetUpdateInterval: 120,
  epsilonStart: 0.28,
  epsilonEnd: 0.04,
  epsilonDecay: 0.9985,
  transactionCostBps: 20,
};

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

function randW(scale = 0.08): number {
  return (Math.random() * 2 - 1) * scale;
}

function initModel(inputSize: number, hiddenSize: number, actionCount: number): MatrixPair {
  const w1 = Array.from({ length: inputSize }, () => Array.from({ length: hiddenSize }, () => randW()));
  const b1 = Array.from({ length: hiddenSize }, () => 0);
  const w2 = Array.from({ length: hiddenSize }, () => Array.from({ length: actionCount }, () => randW()));
  const b2 = Array.from({ length: actionCount }, () => 0);
  return { w1, b1, w2, b2 };
}

function cloneModel(m: MatrixPair): MatrixPair {
  return {
    w1: m.w1.map((r) => [...r]),
    b1: [...m.b1],
    w2: m.w2.map((r) => [...r]),
    b2: [...m.b2],
  };
}

function forward(model: MatrixPair, x: number[]): { z1: number[]; h: number[]; q: number[] } {
  const h = new Array(model.b1.length).fill(0);
  const z1 = new Array(model.b1.length).fill(0);
  for (let j = 0; j < model.b1.length; j++) {
    let s = model.b1[j];
    for (let i = 0; i < x.length; i++) {
      s += x[i] * model.w1[i][j];
    }
    z1[j] = s;
    h[j] = s > 0 ? s : 0;
  }
  const q = new Array(model.b2.length).fill(0);
  for (let a = 0; a < model.b2.length; a++) {
    let s = model.b2[a];
    for (let j = 0; j < h.length; j++) {
      s += h[j] * model.w2[j][a];
    }
    q[a] = s;
  }
  return { z1, h, q };
}

function argmax(v: number[]): number {
  let idx = 0;
  let best = -Infinity;
  for (let i = 0; i < v.length; i++) {
    if (v[i] > best) {
      best = v[i];
      idx = i;
    }
  }
  return idx;
}

function positionFromAction(action: RLAction): number {
  switch (action) {
    case 'strong_buy': return 1;
    case 'buy': return 0.5;
    case 'sell': return -0.5;
    case 'strong_sell': return -1;
    default: return 0;
  }
}

function trainStep(
  model: MatrixPair,
  targetModel: MatrixPair,
  batch: Array<{
    state: number[];
    actionIndex: number;
    reward: number;
    nextState: number[];
    done: boolean;
  }>,
  cfg: DeepQConfig,
): void {
  if (batch.length === 0) return;

  const dW1 = model.w1.map((row) => row.map(() => 0));
  const dB1 = model.b1.map(() => 0);
  const dW2 = model.w2.map((row) => row.map(() => 0));
  const dB2 = model.b2.map(() => 0);

  for (const item of batch) {
    const { z1, h, q } = forward(model, item.state);
    const nextQ = forward(targetModel, item.nextState).q;
    const target = item.reward + (item.done ? 0 : cfg.gamma * Math.max(...nextQ));
    const pred = q[item.actionIndex];
    const diff = pred - target;

    // output layer grads
    for (let j = 0; j < h.length; j++) {
      dW2[j][item.actionIndex] += diff * h[j];
    }
    dB2[item.actionIndex] += diff;

    // hidden grads (only selected action path)
    for (let j = 0; j < h.length; j++) {
      const reluGrad = z1[j] > 0 ? 1 : 0;
      const hiddenDelta = diff * model.w2[j][item.actionIndex] * reluGrad;
      dB1[j] += hiddenDelta;
      for (let i = 0; i < item.state.length; i++) {
        dW1[i][j] += hiddenDelta * item.state[i];
      }
    }
  }

  const lr = cfg.learningRate / batch.length;
  for (let i = 0; i < model.w1.length; i++) {
    for (let j = 0; j < model.w1[i].length; j++) {
      model.w1[i][j] -= lr * dW1[i][j];
    }
  }
  for (let j = 0; j < model.b1.length; j++) {
    model.b1[j] -= lr * dB1[j];
  }
  for (let j = 0; j < model.w2.length; j++) {
    for (let a = 0; a < model.w2[j].length; a++) {
      model.w2[j][a] -= lr * dW2[j][a];
    }
  }
  for (let a = 0; a < model.b2.length; a++) {
    model.b2[a] -= lr * dB2[a];
  }
}

function buildFlatState(
  feat: FeatureVector,
  prevPos: number,
  cfg: DeepQConfig,
  exo?: TrainDeepQInput['exogenous'],
): number[] {
  const vec = buildStateVector(feat, {
    sentimentScore: exo?.sentimentScore ?? 0,
    macroScore: exo?.macroScore ?? 0,
    llmConfidence: exo?.llmConfidence ?? 0,
    position: prevPos,
    transactionCostBps: cfg.transactionCostBps,
  });
  return flattenStateVector(vec);
}

export function trainDeepQOnCandles(input: TrainDeepQInput): TrainDeepQOutput {
  const cfg: DeepQConfig = { ...DEFAULT_DEEP_Q_CONFIG, ...(input.config ?? {}) };
  const { candles } = input;
  const closes = candles.c;
  const n = closes.length;
  const startIdx = 120;

  const seedFeat = extractFeatures(candles, Math.max(startIdx, 140));
  if (!seedFeat) {
    throw new Error('DeepQ 학습용 피처를 만들 수 없습니다.');
  }
  const inputSize = buildFlatState(seedFeat, 0, cfg, input.exogenous).length;
  const actionCount = ACTIONS.length;

  const model = initModel(inputSize, cfg.hiddenSize, actionCount);
  let targetModel = cloneModel(model);
  const replay = new ReplayBuffer(cfg.replaySize);

  const convergenceHistory: number[] = [];
  const evalWins: number[] = [];
  const evalTrades: number[] = [];
  const evalReturns: number[] = [];
  const episodeMDDs: number[] = [];
  const stateStats = new Map<string, { q: number[]; visits: number }>();

  let epsilon = cfg.epsilonStart;
  let totalReward = 0;
  let step = 0;

  for (let ep = 0; ep < input.episodes; ep++) {
    let epReward = 0;
    let portfolioValue = 1;
    let peak = 1;
    let mdd = 0;
    let prevPos = 0;
    let wins = 0;
    let trades = 0;

    for (let i = startIdx; i < n - 6; i++) {
      const feat = extractFeatures(candles, i);
      const nextFeat = extractFeatures(candles, i + 1);
      if (!feat || !nextFeat || closes[i] <= 0) continue;

      const state = buildFlatState(feat, prevPos, cfg, input.exogenous);
      const stateKey = featuresToState(feat);
      const qVals = forward(model, state).q;
      const actionIndex = Math.random() < epsilon
        ? Math.floor(Math.random() * actionCount)
        : argmax(qVals);
      const action = ACTIONS[actionIndex];
      const pos = positionFromAction(action);

      const future5d = i + 5 < n ? (closes[i + 5] - closes[i]) / closes[i] : 0;
      const turnover = Math.abs(pos - prevPos);
      const cost = turnover * (cfg.transactionCostBps / 10_000);
      const reward = pos * future5d - cost;
      const safeStep = clamp(reward, -0.9, 2.5);

      const nextState = buildFlatState(nextFeat, pos, cfg, input.exogenous);
      replay.push({
        state,
        actionIndex,
        reward,
        nextState,
        done: false,
        stateKey,
      });

      if (replay.size >= cfg.warmupSteps) {
        const batch = replay.sample(cfg.batchSize).map((x) => ({
          state: x.state,
          actionIndex: x.actionIndex,
          reward: x.reward,
          nextState: x.nextState,
          done: x.done,
        }));
        trainStep(model, targetModel, batch, cfg);
      }

      step++;
      if (step % cfg.targetUpdateInterval === 0) {
        targetModel = cloneModel(model);
      }

      const s = stateStats.get(stateKey) ?? { q: new Array(actionCount).fill(0), visits: 0 };
      for (let a = 0; a < actionCount; a++) {
        s.q[a] = (s.q[a] * s.visits + qVals[a]) / (s.visits + 1);
      }
      s.visits += 1;
      stateStats.set(stateKey, s);

      if (action !== 'hold') {
        trades++;
        if (safeStep > 0) wins++;
      }
      portfolioValue *= (1 + safeStep);
      peak = Math.max(peak, portfolioValue);
      mdd = Math.max(mdd, (peak - portfolioValue) / peak);
      epReward += reward;
      prevPos = pos;
    }

    epsilon = Math.max(cfg.epsilonEnd, epsilon * cfg.epsilonDecay);
    totalReward += epReward;
    convergenceHistory.push(epReward);
    episodeMDDs.push(mdd);

    const evalWindow = 15;
    if (ep >= Math.max(0, input.episodes - evalWindow)) {
      evalWins.push(wins);
      evalTrades.push(trades);
      evalReturns.push(portfolioValue - 1);
    }
  }

  const totalEvalWins = evalWins.reduce((a, b) => a + b, 0);
  const totalEvalTrades = evalTrades.reduce((a, b) => a + b, 0);
  const winRate = totalEvalTrades > 0 ? (totalEvalWins / totalEvalTrades) * 100 : 50;

  const evalMDDs = episodeMDDs.slice(-15).sort((a, b) => a - b);
  const medianMDD = evalMDDs.length ? evalMDDs[Math.floor(evalMDDs.length / 2)] : 0;
  const maxDrawdown = medianMDD * 100;
  const avgDrawdown = episodeMDDs.length
    ? (episodeMDDs.reduce((a, b) => a + b, 0) / episodeMDDs.length) * 100
    : 0;
  const avgEvalReturn = evalReturns.length
    ? evalReturns.reduce((a, b) => a + b, 0) / evalReturns.length
    : 0;
  const calmarRatio = medianMDD > 1e-6 ? avgEvalReturn / medianMDD : 0;

  const avgReward = convergenceHistory.length
    ? convergenceHistory.reduce((a, b) => a + b, 0) / convergenceHistory.length
    : 0;
  const variance = convergenceHistory.length
    ? convergenceHistory.reduce((s, x) => s + (x - avgReward) ** 2, 0) / convergenceHistory.length
    : 0;
  const sharpeRatio = variance > 1e-10 ? avgReward / Math.sqrt(variance) : 0;

  const entries = Array.from(stateStats.entries()).map(([state, stat]) => ({
    state,
    qValues: {
      strong_buy: stat.q[0] ?? 0,
      buy: stat.q[1] ?? 0,
      hold: stat.q[2] ?? 0,
      sell: stat.q[3] ?? 0,
      strong_sell: stat.q[4] ?? 0,
    },
    visitCount: stat.visits,
  }));

  const trainingResult: RLTrainingResult = {
    totalEpisodes: input.episodes,
    totalReward,
    avgReward: input.episodes > 0 ? totalReward / input.episodes : 0,
    winRate,
    sharpeRatio,
    maxDrawdown,
    avgDrawdown,
    calmarRatio,
    tradesExecuted: totalEvalTrades,
    convergenceHistory,
  };

  const deepQState: DeepQModelState = {
    inputSize,
    hiddenSize: cfg.hiddenSize,
    actionCount,
    w1: model.w1,
    b1: model.b1,
    w2: model.w2,
    b2: model.b2,
    featureSpec: [
      'technical(15)',
      'sentiment(3)',
      'macro(3)',
      'position(2)',
      'cost(1)',
    ],
  };

  return {
    qTable: { entries },
    trainingResult,
    deepQState,
  };
}

