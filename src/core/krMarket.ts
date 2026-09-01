import type { CompanyProfile } from '../types';

/** 한국 거래소 6자리(또는 .KS/.KQ) 여부 — 미국 등은 Finnhub 경로 */

export function isKoreanTicker(symbol: string): boolean {
  const s = symbol.trim().toUpperCase();
  return /^\d{1,6}(\.(KS|KQ))?$/.test(s);
}

export function isKoreanSearchQuery(q: string): boolean {
  const t = q.trim();
  if (!t) return false;
  if (/[가-힣]/.test(t)) return true;
  if (/^\d{1,6}(\.(KS|KQ))?$/i.test(t)) return true;
  return false;
}

export function normalizeKrSymbol(symbol: string): string {
  return symbol
    .trim()
    .toUpperCase()
    .replace(/\.(KS|KQ)$/, "")
    .padStart(6, "0");
}

/**
 * UI에서 원/달러 구분: 한국 상장 티커면 원화, 그 외 달러.
 * (Finnhub 등에서 currency가 KRW가 아닌 경우가 있어 티커를 우선합니다.)
 */
export function isKrMarketUi(symbol: string, profile?: CompanyProfile | null): boolean {
  const t = (symbol || profile?.ticker || "").trim();
  if (isKoreanTicker(t)) return true;
  return profile?.currency === "KRW";
}

/** 주가 UI — KR: ₩, US·기타: $ */
export function formatUiPrice(n: number, isKr: boolean): string {
  if (isKr) {
    return `₩${n.toLocaleString("ko-KR", { maximumFractionDigits: n >= 1000 ? 0 : 2 })}`;
  }
  return `$${n.toFixed(2)}`;
}
