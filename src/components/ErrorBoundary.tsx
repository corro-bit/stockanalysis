import type { ReactNode } from 'react';
import React from 'react';

type ErrorBoundaryProps = {
  children: ReactNode;
};

type ErrorBoundaryState = {
  hasError: boolean;
  error?: Error;
};

export default class ErrorBoundary extends React.Component<ErrorBoundaryProps, ErrorBoundaryState> {
  state: ErrorBoundaryState = { hasError: false };

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    // Keep a console breadcrumb for debugging in devtools.
    // eslint-disable-next-line no-console
    console.error('UI crashed:', error, info);
  }

  render() {
    if (!this.state.hasError) return this.props.children;

    const message = this.state.error?.message || 'Unknown error';
    return (
      <div className="min-h-screen bg-slate-950 text-slate-100">
        <div className="mx-auto max-w-3xl px-6 py-10">
          <h1 className="text-xl font-semibold">화면 렌더링 중 오류가 발생했습니다.</h1>
          <p className="mt-2 text-sm text-slate-300">
            브라우저 개발자도구(Console)에 더 자세한 스택이 있습니다. 아래 메시지를 기반으로 원인을 바로 수정할 수 있습니다.
          </p>

          <div className="mt-6 rounded-xl border border-rose-500/30 bg-rose-950/30 p-4">
            <div className="text-xs text-rose-200/80">Error</div>
            <div className="mt-1 font-mono text-sm text-rose-100 break-words">{message}</div>
          </div>

          <button
            type="button"
            onClick={() => window.location.reload()}
            className="mt-6 inline-flex items-center justify-center rounded-lg border border-slate-700 bg-slate-900/50 px-3 py-2 text-sm text-slate-200 hover:border-cyan-600/40 hover:text-cyan-200"
          >
            새로고침
          </button>
        </div>
      </div>
    );
  }
}

