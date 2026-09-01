import type {
  MarketRegion,
  PretrainedModelData,
  SectorPretrainConfig,
  SectorPretrainProgress,
} from '../types';
import {
  DEFAULT_SECTOR_PRETRAIN_CONFIG,
  runSectorPretraining,
} from '../services/pretrainPipeline';

type StartMessage = {
  type: 'start';
  regions: MarketRegion[];
  config?: Partial<SectorPretrainConfig>;
};

type ProgressMessage = {
  type: 'progress';
  region: MarketRegion;
  progress: SectorPretrainProgress;
};

type DoneMessage = {
  type: 'done';
  totalSaved: number;
  models: PretrainedModelData[];
};

type ErrorMessage = {
  type: 'error';
  message: string;
};

type IncomingMessage = StartMessage;
type OutgoingMessage = ProgressMessage | DoneMessage | ErrorMessage;

const ctx: DedicatedWorkerGlobalScope = self as DedicatedWorkerGlobalScope;

const BLOCKED_LLM_HOST_HINTS = [
  'generativelanguage.googleapis.com',
  'googleapis.com/v1beta/models',
  'api.openai.com',
  'anthropic.com',
];

function toUrlString(input: RequestInfo | URL): string {
  if (typeof input === 'string') return input;
  if (input instanceof URL) return input.toString();
  return input.url;
}

function installLlmFetchGuard(allowLlmDuringTraining: boolean): (() => void) {
  const originalFetch = globalThis.fetch.bind(globalThis);
  if (allowLlmDuringTraining) {
    return () => undefined;
  }
  globalThis.fetch = ((input: RequestInfo | URL, init?: RequestInit) => {
    const url = toUrlString(input).toLowerCase();
    if (BLOCKED_LLM_HOST_HINTS.some((hint) => url.includes(hint))) {
      return Promise.reject(new Error(`[TrainingGuard] LLM API blocked during training: ${url}`));
    }
    return originalFetch(input, init);
  }) as typeof fetch;
  return () => {
    globalThis.fetch = originalFetch;
  };
}

ctx.onmessage = async (event: MessageEvent<IncomingMessage>) => {
  const data = event.data;
  if (!data || data.type !== 'start') return;

  let restoreFetch: (() => void) | null = null;
  try {
    const allowLlmDuringTraining = data.config?.allowLlmDuringTraining ?? false;
    restoreFetch = installLlmFetchGuard(allowLlmDuringTraining);

    const models: PretrainedModelData[] = [];
    let totalSaved = 0;

    for (const region of data.regions) {
      const sectorConfig: SectorPretrainConfig = {
        ...DEFAULT_SECTOR_PRETRAIN_CONFIG,
        ...data.config,
        marketRegion: region,
      };

      const result = await runSectorPretraining(
        sectorConfig,
        (progress) => {
          const msg: ProgressMessage = { type: 'progress', region, progress };
          ctx.postMessage(msg satisfies OutgoingMessage);
        },
        { persistModel: false },
      );

      const regionModels = Array.from(result.values());
      models.push(...regionModels);
      totalSaved += regionModels.length;
    }

    const done: DoneMessage = { type: 'done', totalSaved, models };
    ctx.postMessage(done satisfies OutgoingMessage);
    restoreFetch();
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    const fail: ErrorMessage = { type: 'error', message };
    ctx.postMessage(fail satisfies OutgoingMessage);
  } finally {
    restoreFetch?.();
  }
};

export {};
