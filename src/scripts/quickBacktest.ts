import { runPretraining, DEFAULT_PRETRAIN_CONFIG } from '../services/pretrainPipeline';

type KV = Record<string, string>;

function installLocalStorageShim(): void {
  const store: KV = {};
  const shim = {
    getItem: (k: string) => (k in store ? store[k] : null),
    setItem: (k: string, v: string) => { store[k] = String(v); },
    removeItem: (k: string) => { delete store[k]; },
    clear: () => {
      for (const key of Object.keys(store)) delete store[key];
    },
  };
  (globalThis as any).localStorage = shim;
}

async function main(): Promise<void> {
  installLocalStorageShim();

  if (!process.env.BACKEND_BASE_URL?.trim()) {
    process.env.BACKEND_BASE_URL = 'http://127.0.0.1:8765';
  }
  console.log(`[Backtest] backend=${process.env.BACKEND_BASE_URL}`);

  const tickers = process.argv.slice(2);
  const targetTickers = tickers.length > 0 ? tickers : ['AAPL', 'MSFT', 'NVDA', 'AMZN', 'META'];

  const model = await runPretraining(
    {
      ...DEFAULT_PRETRAIN_CONFIG,
      modelName: `quick-backtest-${Date.now()}`,
      tickers: targetTickers,
      episodes: 80,
      optimizeWeights: true,
      mergeStrategy: 'weighted_average',
      marketRegion: 'us',
    },
    (p) => {
      if (p.phase === 'optimizing' || p.phase === 'complete') {
        console.log(`[Backtest] ${p.phase}: ${p.message}`);
      }
    },
  );

  console.log('\n=== Quick Backtest Result ===');
  console.log(`Tickers: ${model.tickers.join(', ')}`);
  console.log(`Avg WinRate: ${model.trainingStats.avgWinRate.toFixed(2)}%`);
  console.log(`Avg Sharpe: ${model.trainingStats.avgSharpe.toFixed(3)}`);
  console.log(`Avg MaxDD: ${model.trainingStats.avgMaxDrawdown.toFixed(2)}%`);
  if (model.optimizationReport?.bestProfileSummary) {
    console.log(`Signal Optimization: ${model.optimizationReport.bestProfileSummary}`);
  }
  if (model.factorOptimizationReport?.bestProfileSummary) {
    console.log(`Factor Optimization: ${model.factorOptimizationReport.bestProfileSummary}`);
  }
}

main().catch((e) => {
  console.error('[Backtest] failed:', e);
  process.exitCode = 1;
});
