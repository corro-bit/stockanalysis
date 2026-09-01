/**
 * Pre-trained Model Store
 *
 * Backend filesystem 기반 모델 영속 계층 + localStorage fallback.
 * 여러 모델을 이름으로 관리하고, 활성(active) 모델을 지정할 수 있다.
 */

import type { PretrainedModelData, SectorId, MarketRegion } from '../types';
import { sectorModelName } from './sectorRegistry';

const STORAGE_PREFIX = 'pretrained_model_';
const ACTIVE_KEY = 'pretrained_active_model';
const INDEX_KEY = 'pretrained_model_index';

// ── helpers ──────────────────────────────────────────────────────

function getModelIndex(): string[] {
  try {
    const raw = localStorage.getItem(INDEX_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function setModelIndex(names: string[]): void {
  localStorage.setItem(INDEX_KEY, JSON.stringify(names));
}

// ── CRUD ─────────────────────────────────────────────────────────

export async function saveModel(model: PretrainedModelData): Promise<void> {
  const name = model.modelName;

  // Technical-only build: localStorage only.
  const key = STORAGE_PREFIX + name;
  localStorage.setItem(key, JSON.stringify(model));

  const localIndex = getModelIndex();
  if (!localIndex.includes(name)) {
    localIndex.push(name);
    setModelIndex(localIndex);
  }
}

export async function loadModel(name: string): Promise<PretrainedModelData | null> {
  try {
    const raw = localStorage.getItem(STORAGE_PREFIX + name);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export async function deleteModel(name: string): Promise<void> {
  localStorage.removeItem(STORAGE_PREFIX + name);
  const index = getModelIndex().filter(n => n !== name);
  setModelIndex(index);

  if (getActiveModelName() === name) {
    localStorage.removeItem(ACTIVE_KEY);
  }
}

export async function listModels(): Promise<string[]> {
  return getModelIndex();
}

export async function getModelLocations(): Promise<Record<string, { backend: boolean; local: boolean }>> {
  const map: Record<string, { backend: boolean; local: boolean }> = {};

  const localModels = getModelIndex();
  for (const m of localModels) {
    map[m] = { backend: false, local: true };
  }

  return map;
}

export async function listModelsWithMeta(): Promise<Array<{
  name: string;
  tickers: string[];
  createdAt: string;
  updatedAt: string;
  tickerCount: number;
  avgWinRate: number;
}>> {
  const names = await listModels();
  const metas = await Promise.all(names.map(async name => {
    const model = await loadModel(name);
    if (!model) return { name, tickers: [], createdAt: '', updatedAt: '', tickerCount: 0, avgWinRate: 0 };
    return {
      name,
      tickers: model.tickers || [],
      createdAt: model.createdAt || '',
      updatedAt: model.updatedAt || '',
      tickerCount: (model.tickers || []).length,
      avgWinRate: model.trainingStats?.avgWinRate || 0,
    };
  }));

  return metas;
}

// ── Active model ─────────────────────────────────────────────────

export function setActiveModel(name: string): void {
  localStorage.setItem(ACTIVE_KEY, name);
}

export function clearActiveModel(): void {
  localStorage.removeItem(ACTIVE_KEY);
}

export function getActiveModelName(): string | null {
  return localStorage.getItem(ACTIVE_KEY);
}

export async function getActiveModel(): Promise<PretrainedModelData | null> {
  const name = getActiveModelName();
  return name ? await loadModel(name) : null;
}

// ── JSON Export / Import ─────────────────────────────────────────

export async function exportModelToJSON(name: string): Promise<string | null> {
  const model = await loadModel(name);
  if (!model) return null;
  return JSON.stringify(model, null, 2);
}

export async function downloadModel(name: string): Promise<void> {
  const json = await exportModelToJSON(name);
  if (!json) return;

  const blob = new Blob([json], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `pretrained-${name}-${new Date().toISOString().slice(0, 10)}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

export async function importModelFromJSON(jsonString: string): Promise<PretrainedModelData | null> {
  try {
    const model = JSON.parse(jsonString) as PretrainedModelData;
    if (!model.version || !model.modelName || !model.qTable || !model.signalWeights) {
      console.error('[ModelStore] 유효하지 않은 모델 형식');
      return null;
    }
    await saveModel(model);
    return model;
  } catch (e) {
    console.error('[ModelStore] JSON 파싱 실패:', e);
    return null;
  }
}

export async function importModelFromFile(file: File): Promise<PretrainedModelData | null> {
  const text = await file.text();
  return await importModelFromJSON(text);
}

// ── Sector-aware model access (legacy tabular/Q-table JSON) ───────
// Deprecated: 섹터 사전학습은 서버 하이브리드(XGB + PPO zip, /api/predict)로 통합됨.
// UI 인벤토리는 GET /api/train/sector-hybrid-inventory 를 사용한다.

export async function loadSectorModel(
  _sectorId: SectorId,
  _marketRegion: MarketRegion = 'us',
): Promise<PretrainedModelData | null> {
  return null;
}

export async function hasSectorModel(_sectorId: SectorId, _marketRegion: MarketRegion = 'us'): Promise<boolean> {
  return false;
}

export async function listSectorModels(): Promise<Array<{
  sectorId: SectorId;
  marketRegion: MarketRegion;
  modelName: string;
  tickers: string[];
  avgWinRate: number;
  updatedAt: string;
}>> {
  return [];
}

/**
 * @deprecated 브라우저 섹터 JSON 사전학습은 제거됨. 서버 PPO+XGB 사용.
 */
export async function getModelForTicker(
  _ticker: string,
  _finnhubIndustry?: string,
): Promise<PretrainedModelData | null> {
  return null;
}

export async function deleteSectorModel(sectorId: SectorId, marketRegion: MarketRegion = 'us'): Promise<void> {
  await deleteModel(sectorModelName(sectorId, marketRegion));
}

export async function deleteAllSectorModels(): Promise<void> {
  const allNames = await listModels();
  for (const name of allNames) {
    if (name.startsWith('sector-')) {
      await deleteModel(name);
    }
  }
}

// ── Storage size estimate ────────────────────────────────────────

export async function estimateStorageUsage(): Promise<{ totalBytes: number; perModel: Record<string, number> }> {
  const perModel: Record<string, number> = {};
  let totalBytes = 0;

  const allNames = await listModels();
  for (const name of allNames) {
    const model = await loadModel(name);
    if (model) {
      const bytes = new Blob([JSON.stringify(model)]).size;
      perModel[name] = bytes;
      totalBytes += bytes;
    }
  }

  return { totalBytes, perModel };
}
