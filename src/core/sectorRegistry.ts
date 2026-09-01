/**
 * Sector Registry
 *
 * GICS 기반 11개 섹터 정의 + 티커/산업 → 섹터 자동 매핑.
 * 각 섹터의 `tickers` 배열은 사전학습에 사용할 대표 종목 목록이다.
 * 필요에 따라 추가/제거하면 된다.
 *
 * `finnhubIndustries`는 Finnhub CompanyProfile.finnhubIndustry 값을
 * 섹터에 자동 매핑하기 위한 키워드 목록이다.
 */

import type { SectorId, SectorDefinition, MarketRegion } from '../types';

// ── 섹터 정의 (tickers는 비워두고 나중에 채울 수 있음) ─────────

export const SECTOR_DEFINITIONS: Record<SectorId, SectorDefinition> = {
  technology: {
    id: 'technology',
    name: 'Technology',
    nameKo: '기술',
    color: '#6366f1',
    description: '소프트웨어, 하드웨어, 반도체, IT 서비스',
    tickers: ['AAPL', 'MSFT', 'NVDA', 'AVGO', 'ORCL', 'AMD', 'CRM', 'ADBE', 'INTC', 'CSCO', 'QCOM', 'TXN', 'IBM'],
    tickersKr: ['005930.KS', '000660.KS', '006400.KS', '011070.KS', '042700.KS', '022100.KS', '018260.KS', '253450.KQ', '030190.KQ'],
    finnhubIndustries: [
      'Technology', 'Semiconductors', 'Software',
      'Electronic Technology', 'Technology Services',
      'Information Technology Services', 'Computer Hardware',
      'Internet Software/Services', 'Packaged Software',
      'Electronic Components', 'Semiconductors & Semiconductor Equipment',
    ],
  },

  healthcare: {
    id: 'healthcare',
    name: 'Healthcare',
    nameKo: '헬스케어',
    color: '#ec4899',
    description: '제약, 바이오테크, 의료기기, 헬스케어 서비스',
    tickers: ['LLY', 'UNH', 'JNJ', 'ABBV', 'MRK', 'PFE', 'TMO', 'DHR', 'ABT', 'AMGN', 'ISRG', 'SYK', 'GILD'],
    tickersKr: ['207940.KS', '068270.KS', '000100.KS', '028300.KQ', '302440.KS', '322280.KS', '008930.KS', '069620.KS', '006280.KS'],
    finnhubIndustries: [
      'Healthcare', 'Pharmaceuticals', 'Biotechnology',
      'Health Technology', 'Health Services',
      'Medical Specialties', 'Pharmaceuticals & Biotechnology',
      'Medical Equipment & Supplies', 'Managed Health Care',
    ],
  },

  financials: {
    id: 'financials',
    name: 'Financials',
    nameKo: '금융',
    color: '#f59e0b',
    description: '은행, 보험, 자산관리, 핀테크',
    tickers: ['JPM', 'BAC', 'WFC', 'GS', 'MS', 'V', 'MA', 'AXP', 'C', 'SCHW', 'BLK', 'SPGI', 'PGR'],
    tickersKr: ['105560.KS', '055550.KS', '086790.KS', '138040.KS', '032830.KS', '316140.KS', '000810.KS', '024110.KS', '016360.KS', '006800.KS'],
    finnhubIndustries: [
      'Financial', 'Finance', 'Banking', 'Insurance',
      'Financial Services', 'Major Banks', 'Regional Banks',
      'Investment Banks/Brokers', 'Multi-Line Insurance',
      'Property/Casualty Insurance', 'Life/Health Insurance',
      'Finance/Rental/Leasing', 'Savings Institutions',
      'Financial Conglomerates', 'Investment Managers',
    ],
  },

  consumer_discretionary: {
    id: 'consumer_discretionary',
    name: 'Consumer Discretionary',
    nameKo: '경기소비재',
    color: '#f97316',
    description: '자동차, 소매, 호텔, 엔터테인먼트, e커머스',
    tickers: ['AMZN', 'TSLA', 'HD', 'NKE', 'MCD', 'SBUX', 'BKNG', 'LOW', 'TJX', 'F', 'GM', 'MAR', 'CMG'],
    tickersKr: ['005380.KS', '000270.KS', '012330.KS', '008770.KS', '035250.KS', '021240.KS', '081660.KS', '004170.KS', '018880.KS', '204320.KS'],
    finnhubIndustries: [
      'Consumer Discretionary', 'Retail', 'Automotive',
      'Consumer Durables', 'Consumer Services',
      'Specialty Stores', 'Department/Specialty Retail Stores',
      'Motor Vehicles', 'Apparel/Footwear Retail',
      'Home Furnishings', 'Hotels/Resorts/Cruise lines',
      'Restaurants', 'Catalog/Specialty Distribution',
      'Internet Retail', 'Auto Parts: OEM',
    ],
  },

  consumer_staples: {
    id: 'consumer_staples',
    name: 'Consumer Staples',
    nameKo: '필수소비재',
    color: '#84cc16',
    description: '식음료, 가정용품, 개인용품, 담배',
    tickers: ['PG', 'KO', 'PEP', 'COST', 'WMT', 'PM', 'MO', 'TGT', 'EL', 'CL', 'KMB', 'HSY', 'K'],
    tickersKr: ['097950.KS', '033780.KS', '051900.KS', '271560.KS', '282330.KS', '090430.KS', '000080.KS', '004370.KS', '005300.KS', '007310.KS'],
    finnhubIndustries: [
      'Consumer Staples', 'Consumer Non-Durables',
      'Food: Major Diversified', 'Beverages: Non-Alcoholic',
      'Beverages: Alcoholic', 'Household/Personal Care',
      'Food Retail', 'Tobacco', 'Food: Specialty/Candy',
      'Food Distributors', 'Agricultural Commodities/Milling',
    ],
  },

  energy: {
    id: 'energy',
    name: 'Energy',
    nameKo: '에너지',
    color: '#ef4444',
    description: '석유, 가스, 신재생에너지, 에너지 장비',
    tickers: ['XOM', 'CVX', 'COP', 'SLB', 'EOG', 'MPC', 'PSX', 'VLO', 'OXY', 'HAL', 'BKR', 'WMB'],
    tickersKr: ['096770.KS', '010950.KS', '078930.KS', '267250.KS', '017940.KS', '009830.KS', '112610.KS', '014530.KS', '000440.KS', '322000.KS'],
    finnhubIndustries: [
      'Energy', 'Energy Minerals', 'Oil & Gas',
      'Integrated Oil', 'Oil & Gas Production',
      'Oil Refining/Marketing', 'Oil & Gas Pipelines',
      'Contract Drilling', 'Oilfield Services/Equipment',
    ],
  },

  industrials: {
    id: 'industrials',
    name: 'Industrials',
    nameKo: '산업재',
    color: '#8b5cf6',
    description: '항공우주, 방산, 건설, 기계, 물류',
    tickers: ['GE', 'CAT', 'UNP', 'HON', 'LMT', 'RTX', 'BA', 'UPS', 'FDX', 'DE', 'MMM', 'ETN', 'EMR'],
    tickersKr: ['329180.KS', '012450.KS', '028260.KS', '034020.KS', '011200.KS', '047040.KS', '000720.KS', '042660.KS', '064350.KS', '047810.KS'],
    finnhubIndustries: [
      'Industrials', 'Industrial Services', 'Capital Goods',
      'Producer Manufacturing', 'Process Industries',
      'Aerospace & Defense', 'Industrial Machinery/Components',
      'Building Products', 'Electrical Products',
      'Trucking', 'Air Freight/Couriers', 'Railroads',
      'Industrial Conglomerates', 'Engineering & Construction',
      'Commercial Services & Supplies',
    ],
  },

  materials: {
    id: 'materials',
    name: 'Materials',
    nameKo: '소재',
    color: '#14b8a6',
    description: '화학, 금속, 광업, 건축자재, 포장재',
    tickers: ['LIN', 'SHW', 'FCX', 'NUE', 'APD', 'ECL', 'DOW', 'NEM', 'VMC', 'STLD', 'CTVA', 'ALB'],
    tickersKr: ['005490.KS', '051910.KS', '010130.KS', '011780.KS', '086520.KQ', '004020.KS', '010060.KS', '006120.KS', '001430.KS', '247540.KQ'],
    finnhubIndustries: [
      'Materials', 'Basic Materials', 'Non-Energy Minerals',
      'Chemicals: Major Diversified', 'Chemicals: Specialty',
      'Steel/Iron Ore', 'Aluminum', 'Precious Metals',
      'Forest Products', 'Industrial Specialties',
      'Containers/Packaging', 'Construction Materials',
    ],
  },

  real_estate: {
    id: 'real_estate',
    name: 'Real Estate',
    nameKo: '부동산',
    color: '#0ea5e9',
    description: 'REITs, 부동산 개발, 부동산 관리',
    tickers: ['PLD', 'AMT', 'EQIX', 'CCI', 'SPG', 'PSA', 'O', 'WELL', 'DLR', 'AVB', 'WY', 'CBRE'],
    tickersKr: ['365550.KS', '395400.KS', '330590.KS', '352770.KS', '293940.KS', '348950.KS', '357250.KS', '350520.KS', '334890.KS'],
    finnhubIndustries: [
      'Real Estate', 'REIT', 'Real Estate Investment Trusts',
      'Real Estate Development', 'Real Estate Services',
      'Finance/Rental/Leasing',
    ],
  },

  communication: {
    id: 'communication',
    name: 'Communication Services',
    nameKo: '커뮤니케이션',
    color: '#a855f7',
    description: '통신, 미디어, 소셜미디어, 게임',
    tickers: ['META', 'GOOGL', 'NFLX', 'DIS', 'TMUS', 'CMCSA', 'VZ', 'T', 'CHTR', 'EA', 'TTWO', 'WBD'],
    tickersKr: ['035420.KS', '035720.KS', '017670.KS', '030200.KS', '032640.KS', '259960.KS', '036570.KS', '066570.KS', '051500.KS', '035900.KQ'],
    finnhubIndustries: [
      'Communication', 'Communications', 'Telecommunications',
      'Media', 'Broadcasting', 'Cable/Satellite TV',
      'Wireless Telecommunications', 'Movies/Entertainment',
      'Publishing: Newspapers', 'Advertising/Marketing Services',
      'Interactive Media & Services',
    ],
  },

  utilities: {
    id: 'utilities',
    name: 'Utilities',
    nameKo: '유틸리티',
    color: '#64748b',
    description: '전력, 가스, 수도, 신재생에너지 발전',
    tickers: ['NEE', 'SO', 'DUK', 'CEG', 'SRE', 'D', 'AEP', 'EXC', 'XEL', 'ED', 'PEG', 'AWK'],
    tickersKr: ['015760.KS', '036460.KS', '004690.KS', '017390.KS', '117580.KS', '051600.KS', '052690.KS', '071320.KS'],
    finnhubIndustries: [
      'Utilities', 'Electric Utilities',
      'Gas Distributors', 'Water Utilities',
      'Electric Utilities: Central', 'Electric Utilities: West',
      'Electric Utilities: East', 'Power Generation',
      'Alternative Electricity',
    ],
  },
};

// ── 전체 섹터 목록 ──────────────────────────────────────────────

export const ALL_SECTOR_IDS: SectorId[] = Object.keys(SECTOR_DEFINITIONS) as SectorId[];

export function getSectorDefinition(sectorId: SectorId): SectorDefinition {
  return SECTOR_DEFINITIONS[sectorId];
}

export function getAllSectors(): SectorDefinition[] {
  return ALL_SECTOR_IDS.map(id => SECTOR_DEFINITIONS[id]);
}

// ── 섹터 티커 관리 ──────────────────────────────────────────────

const CUSTOM_TICKER_OVERRIDES = new Map<string, SectorId>();

export function setSectorTickers(sectorId: SectorId, tickers: string[]): void {
  SECTOR_DEFINITIONS[sectorId].tickers = [...tickers];
}

export function setSectorTickersKr(sectorId: SectorId, tickers: string[]): void {
  SECTOR_DEFINITIONS[sectorId].tickersKr = [...tickers];
}

export function addTickerToSector(sectorId: SectorId, ticker: string): void {
  const def = SECTOR_DEFINITIONS[sectorId];
  if (!def.tickers.includes(ticker)) {
    def.tickers.push(ticker);
  }
}

export function addTickerToSectorKr(sectorId: SectorId, ticker: string): void {
  const def = SECTOR_DEFINITIONS[sectorId];
  if (!def.tickersKr.includes(ticker)) {
    def.tickersKr.push(ticker);
  }
}

export function overrideTickerSector(ticker: string, sectorId: SectorId): void {
  CUSTOM_TICKER_OVERRIDES.set(ticker.toUpperCase(), sectorId);
}

// ── Finnhub 산업명 → 섹터 자동 매핑 ─────────────────────────────

export function detectSectorFromIndustry(finnhubIndustry: string): SectorId | null {
  if (!finnhubIndustry) return null;

  const lower = finnhubIndustry.toLowerCase();

  for (const sector of ALL_SECTOR_IDS) {
    const def = SECTOR_DEFINITIONS[sector];
    for (const industry of def.finnhubIndustries) {
      if (lower.includes(industry.toLowerCase()) || industry.toLowerCase().includes(lower)) {
        return sector;
      }
    }
  }

  return null;
}

/** US/KR 티커를 동일 키로 비교 (예: 005930 ≡ 005930.KS ≡ 00005930) */
export function tickerLookupKey(symbol: string): string {
  const u = symbol.trim().toUpperCase();
  const sansSuffix = u.replace(/\.(KS|KQ)$/i, '');
  if (/^\d+$/.test(sansSuffix)) return sansSuffix.padStart(6, '0');
  return sansSuffix;
}

// ── 티커 → 섹터 탐색 (우선순위: 수동 오버라이드 > 등록된 티커 > Finnhub 산업) ──

export function findSectorForTicker(
  ticker: string,
  finnhubIndustry?: string,
): SectorId | null {
  const upper = ticker.toUpperCase();
  const lookupKey = tickerLookupKey(ticker);

  if (CUSTOM_TICKER_OVERRIDES.has(upper)) {
    return CUSTOM_TICKER_OVERRIDES.get(upper)!;
  }

  for (const sector of ALL_SECTOR_IDS) {
    const def = SECTOR_DEFINITIONS[sector];
    const inUs = def.tickers.some((t) => tickerLookupKey(t) === lookupKey);
    const inKr = def.tickersKr.some((t) => tickerLookupKey(t) === lookupKey);
    if (inUs || inKr) return sector;
  }

  if (finnhubIndustry) {
    return detectSectorFromIndustry(finnhubIndustry);
  }

  return null;
}

// ── 섹터별 모델 이름 컨벤션 ──────────────────────────────────────

export function sectorModelName(sectorId: SectorId, marketRegion: MarketRegion = 'us'): string {
  return `sector-${marketRegion}-${sectorId}`;
}

/** 구버전 저장 키 (국가 접두사 없음) — US 섹터 모델만 해당 */
export function legacyUsSectorModelName(sectorId: SectorId): string {
  return `sector-${sectorId}`;
}

export function isSectorModelName(modelName: string): boolean {
  return modelName.startsWith('sector-');
}

export function sectorIdFromModelName(modelName: string): SectorId | null {
  if (!isSectorModelName(modelName)) return null;
  for (const id of ALL_SECTOR_IDS) {
    if (
      modelName === `sector-${id}` ||
      modelName === `sector-us-${id}` ||
      modelName === `sector-kr-${id}`
    ) {
      return id;
    }
  }
  return null;
}

// ── 학습 대상 섹터 필터 (tickers가 비어있지 않은 섹터만) ─────────

export function getTrainableSectors(marketRegion: MarketRegion = 'us'): SectorDefinition[] {
  return ALL_SECTOR_IDS
    .map(id => SECTOR_DEFINITIONS[id])
    .filter(def => (marketRegion === 'kr' ? def.tickersKr.length : def.tickers.length) > 0);
}

export function getSectorSummary(): Array<{
  id: SectorId;
  nameKo: string;
  tickerCount: number;
  tickers: string[];
  color: string;
}> {
  return ALL_SECTOR_IDS.map(id => {
    const def = SECTOR_DEFINITIONS[id];
    return {
      id,
      nameKo: def.nameKo,
      tickerCount: def.tickers.length,
      tickers: def.tickers,
      color: def.color,
    };
  });
}
