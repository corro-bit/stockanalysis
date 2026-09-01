import { useState, useCallback, useEffect } from 'react';
import { Layers, RefreshCw, ChevronDown, ChevronUp, Shield } from 'lucide-react';
import { fetchSectorHybridInventory } from '../data/api';
import type { HybridSectorInventory } from '../types';

interface SectorModelStatusPanelProps {
  inventoryRevision: number;
  onRequestRefresh?: () => void;
}

type PpoStatus = {
  present: boolean;
  filename: string;
};

function ArtifactCard({ label, status }: { label: string; status: PpoStatus }) {
  return (
    <div className="rounded-xl border border-slate-700/60 bg-slate-950/30 p-3">
      <div className="flex items-center justify-between gap-3">
        <p className="text-xs font-semibold text-slate-300 flex items-center gap-2">
          <Shield size={14} className={status.present ? 'text-emerald-400' : 'text-amber-400'} />
          {label}
        </p>
        <span
          className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${
            status.present
              ? 'text-emerald-300 bg-emerald-500/10 border-emerald-500/25'
              : 'text-amber-300 bg-amber-500/10 border-amber-500/25'
          }`}
        >
          {status.present ? '준비' : '없음'}
        </span>
      </div>
      <p className="mt-2 text-[11px] text-slate-500 font-mono truncate" title={status.filename}>
        {status.filename || '—'}
      </p>
    </div>
  );
}

export default function SectorModelStatusPanel({
  inventoryRevision,
  onRequestRefresh,
}: SectorModelStatusPanelProps) {
  const [open, setOpen] = useState(false);
  const [loadError, setLoadError] = useState(false);
  const [artifactDir, setArtifactDir] = useState('');
  const [inv, setInv] = useState<HybridSectorInventory | null>(null);
  const [refreshTick, setRefreshTick] = useState(0);

  useEffect(() => {
    let cancelled = false;
    async function run() {
      const next = await fetchSectorHybridInventory('markets');
      if (cancelled) return;
      if (!next) {
        setLoadError(true);
        setArtifactDir('');
        setInv(null);
        return;
      }
      setLoadError(false);
      setArtifactDir(next.artifact_dir);
      setInv(next);
    }
    void run();
    return () => {
      cancelled = true;
    };
  }, [inventoryRevision, refreshTick]);

  const handleRefresh = useCallback(() => {
    onRequestRefresh?.();
    setRefreshTick((n) => n + 1);
  }, [onRequestRefresh]);

  const us: PpoStatus = {
    present: Boolean(inv?.us55_ppo_present),
    filename: inv?.us55_ppo_filename ?? '',
  };
  const kr: PpoStatus = {
    present: Boolean(inv?.kr55_ppo_present),
    filename: inv?.kr55_ppo_filename ?? '',
  };
  const usXgb: PpoStatus = {
    present: Boolean(inv?.us55_xgb_present),
    filename: inv?.us55_xgb_filename ?? '',
  };
  const krXgb: PpoStatus = {
    present: Boolean(inv?.kr55_xgb_present),
    filename: inv?.kr55_xgb_filename ?? '',
  };

  const profileLabel = (inv?.profile || 'markets').toLowerCase();
  const usTag = us.filename.replace(/^best_model_UNIFIED_/, '').replace(/\.zip$/i, '') || 'US300';
  const krTag = kr.filename.replace(/^best_model_UNIFIED_/, '').replace(/\.zip$/i, '') || 'KR300';

  return (
    <section className="mb-4 rounded-2xl border border-slate-700/70 bg-slate-900/50 backdrop-blur-sm overflow-hidden shadow-[0_0_0_1px_rgba(255,255,255,0.03)_inset]">
      <div className="flex items-stretch gap-1 px-2 py-2">
        <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          className="flex-1 flex items-center justify-between gap-3 px-2 py-2 rounded-xl text-left hover:bg-slate-800/40 transition-colors min-w-0"
        >
          <div className="flex items-center gap-2 min-w-0">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-slate-700/80 to-slate-800 border border-slate-600/50">
              <Layers size={16} className="text-cyan-300" />
            </div>
            <div className="min-w-0">
              <p className="text-sm font-medium text-white truncate font-display">
                국가별 하이브리드 모델 ({usTag} · {krTag})
              </p>
              <p className="text-[11px] text-slate-500 truncate">
                PiT 데이터 → Alpha XGB → PPO 실행 정책을 지역별 1세트로 사용합니다 ·{' '}
                <span className="text-slate-400">backend/ml/artifacts</span>
              </p>
              <p className="text-[10px] text-slate-600 truncate mt-0.5" title={artifactDir}>
                {loadError ? (
                  <span className="text-amber-500/90">인벤토리를 불러오지 못했습니다. 백엔드(8765)와 프록시를 확인하세요.</span>
                ) : (
                  <>
                    {profileLabel} · {usTag}{' '}
                    <span className={us.present && usXgb.present ? 'text-emerald-400/90' : 'text-amber-400/90'}>
                      {us.present && usXgb.present ? '준비' : '미완'}
                    </span>
                    {' · '}{krTag}{' '}
                    <span className={kr.present && krXgb.present ? 'text-emerald-400/90' : 'text-amber-400/90'}>
                      {kr.present && krXgb.present ? '준비' : '미완'}
                    </span>
                    {' · '}
                    <span className="font-mono text-slate-500">{artifactDir || '—'}</span>
                  </>
                )}
              </p>
            </div>
          </div>
          {open ? (
            <ChevronUp size={18} className="text-slate-500 shrink-0" />
          ) : (
            <ChevronDown size={18} className="text-slate-500 shrink-0" />
          )}
        </button>
        <button
          type="button"
          onClick={handleRefresh}
          className="self-center p-2.5 rounded-xl text-slate-500 hover:text-cyan-300 hover:bg-slate-800/80 border border-slate-700/50 hover:border-slate-600/60 transition-all shrink-0"
          title="목록 새로고침"
          aria-label="목록 새로고침"
        >
          <RefreshCw size={14} />
        </button>
      </div>

      {open && (
        <div className="px-3 pb-3 pt-0">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2 px-1">
            <ArtifactCard label={`${usTag} Alpha XGB`} status={usXgb} />
            <ArtifactCard label={`${krTag} Alpha XGB`} status={krXgb} />
            <ArtifactCard label={`${usTag} PPO`} status={us} />
            <ArtifactCard label={`${krTag} PPO`} status={kr} />
          </div>
          <div className="mt-2 px-1">
            {loadError ? (
              <p className="text-[11px] text-amber-300/90">
                인벤토리를 불러오지 못했습니다. 백엔드(8765)와 프록시 설정을 확인하세요.
              </p>
            ) : (
              <p className="text-[11px] text-slate-600">
                섹터 학습 버튼은 <span className="text-slate-400">state_daily_v2 재생성 → Alpha XGB 학습/확률 backfill → PPO 학습</span> 순서로 실행됩니다.
              </p>
            )}
          </div>
        </div>
      )}
    </section>
  );
}
