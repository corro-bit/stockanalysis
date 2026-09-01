"""
한국 종목 재무·밸류 메트릭: DART(다층 폴백) + Yahoo quoteSummary + pykrx + Jina Reader(Google/Naver) 폴백.
"""
from __future__ import annotations

try:
    from dotenv_bootstrap import load_repo_dotenv

    load_repo_dotenv()
except ImportError:
    pass

import asyncio
import concurrent.futures
import contextlib
import io
import os
import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

import aiohttp
import requests

try:
    from cachetools import TTLCache as _TTLCache

    _CACHETOOLS = True
except ImportError:
    _TTLCache = None  # type: ignore[assignment,misc]
    _CACHETOOLS = False

from web_fundamentals_fallback import merge_metric_patch, scrape_web_fundamentals_fallback

if TYPE_CHECKING:
    from naver_mobile_api import NaverMobileEnrichment

_YAHOO_PLACEHOLDER_RATIO_KEYS = frozenset(
    {
        "roeRfy",
        "roaRfy",
        "netProfitMarginAnnual",
        "operatingMarginAnnual",
        "grossMarginAnnual",
    }
)

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
DART_BASE = "https://opendart.fss.or.kr/api"

try:
    from pykrx import stock as krx_stock

    _PYKRX = True
except ImportError:
    krx_stock = None
    _PYKRX = False

PYKRX_AVAILABLE = _PYKRX

# ── 인메모리 TTL 캐시 (종목코드 → KrFundamentalsResult, 유효기간 12시간) ──
# cachetools가 없으면 간단한 타임스탬프 딕셔너리로 대체
_KR_METRICS_TTL = 43_200  # 12 hours in seconds
if _CACHETOOLS and _TTLCache is not None:
    _kr_metrics_cache: "_TTLCache[tuple[str, str], Any] | dict[tuple[str, str], Any]" = (
        _TTLCache(maxsize=2048, ttl=_KR_METRICS_TTL)
    )
else:
    import time as _time

    _kr_metrics_cache = {}  # type: ignore[assignment]
    _kr_metrics_cache_ts: dict[tuple[str, str], float] = {}


def _cache_get(key: tuple[str, str]) -> Any:
    if _CACHETOOLS:
        return _kr_metrics_cache.get(key)
    ts = _kr_metrics_cache_ts.get(key, 0.0)
    if _time.monotonic() - ts > _KR_METRICS_TTL:
        _kr_metrics_cache.pop(key, None)
        return None
    return _kr_metrics_cache.get(key)


def _cache_set(key: tuple[str, str], value: Any) -> None:
    _kr_metrics_cache[key] = value
    if not _CACHETOOLS:
        _kr_metrics_cache_ts[key] = _time.monotonic()


def _dart_key() -> str:
    return os.environ.get("DART_API_KEY", "").strip()


def dart_api_get(path: str, params: dict[str, Any]) -> dict[str, Any]:
    key = _dart_key()
    if not key:
        return {}
    q = {"crtfc_key": key, **params}
    r = requests.get(f"{DART_BASE}/{path}", params=q, timeout=45)
    r.raise_for_status()
    return r.json()


def parse_dart_amount(s: str | None) -> float | None:
    if not s or not str(s).strip():
        return None
    t = str(s).strip().replace(",", "").replace(" ", "")
    if t in ("", "-"):
        return None
    try:
        return float(t)
    except ValueError:
        return None


def _norm_nm(s: str) -> str:
    return re.sub(r"\s+", "", (s or "").lower())


@dataclass
class StmtParsed:
    revenue: float | None = None
    net_income: float | None = None
    operating_income: float | None = None
    gross_profit: float | None = None
    total_assets: float | None = None
    total_equity: float | None = None
    total_liabilities: float | None = None
    current_assets: float | None = None
    current_liabilities: float | None = None
    cash: float | None = None
    depreciation: float | None = None
    interest_bearing_debt: float | None = None


# account_id 부분일치 (IFRS / DART 확장)
_ID_ORDER: list[tuple[str, list[str]]] = [
    ("revenue", ["ifrs-full_revenue", "ifrs_revenue", "ifrs17_revenue", "dart_revenues", "dart_operatingrevenue"]),
    ("net_income", ["ifrs-full_profitloss", "ifrs-full_profitlossattributable", "profitlossattributable", "dart_profitloss"]),
    ("operating_income", ["ifrs-full_operatingincomeloss", "dart_operatingincomeloss", "operatingprofit"]),
    ("gross_profit", ["ifrs-full_grossprofit", "dart_grossprofit"]),
    ("total_assets", ["ifrs-full_assets", "dart_assetstotal"]),
    ("total_equity", ["ifrs-full_equity", "ifrs-full_equityattributable", "dart_equity", "dart_totalshareholdersequity"]),
    ("total_liabilities", ["ifrs-full_liabilities", "dart_liabilitiestotal"]),
    ("current_assets", ["ifrs-full_currentassets", "dart_currentassets"]),
    ("current_liabilities", ["ifrs-full_currentliabilities", "dart_currentliabilities"]),
    ("cash", ["ifrs-full_cashandcashequivalents", "dart_cashandcashequivalents"]),
    ("depreciation", ["depreciation", "amortisation", "감가상각", "무형자산상각"]),
    ("interest_bearing_debt", ["borrowings", "차입금", "사채", "bonds", "장기차입", "단기차입", "유동성장기부채"]),
]

_NM_ORDER: list[tuple[str, list[str]]] = [
    ("revenue", ["매출액", "수익(매출", "영업수익", "매출", "수익"]),
    ("net_income", ["당기순이익", "분기순이익", "반기순이익", "순이익", "연결당기순이익"]),
    ("operating_income", ["영업이익", "영업이익(손실)"]),
    ("gross_profit", ["매출총이익", "매출총이익(손실)"]),
    ("total_assets", ["자산총계"]),
    ("total_equity", ["자본총계", "순자산", "총자본"]),
    ("total_liabilities", ["부채총계"]),
    ("current_assets", ["유동자산"]),
    ("current_liabilities", ["유동부채"]),
    ("cash", ["현금및현금성자산", "현금및예치금"]),
    ("depreciation", ["감가상각비", "무형자산상각비", "감가상각"]),
    ("interest_bearing_debt", ["단기차입금", "장기차입금", "유동성장기부채", "사채", "리스부채"]),
]


def _pick_by_id(rows: list[dict[str, Any]], field: str, hints: list[str]) -> float | None:
    aid_norm = [(r, _norm_nm(r.get("account_id") or "")) for r in rows]
    for hint in hints:
        h = hint.lower()
        for r, an in aid_norm:
            if h in an:
                v = parse_dart_amount(r.get("thstrm_amount"))
                if v is not None:
                    return v
    return None


def _pick_by_nm(rows: list[dict[str, Any]], field: str, hints: list[str]) -> float | None:
    for r in rows:
        an = _norm_nm(r.get("account_nm") or "")
        for hint in hints:
            if _norm_nm(hint) in an or hint.lower() in an:
                v = parse_dart_amount(r.get("thstrm_amount"))
                if v is not None:
                    return v
    return None


def parse_statement_rows(rows: list[dict[str, Any]]) -> StmtParsed:
    """단일 연도 재무제표 행에서 주요 계정 추출 (ID 우선, 계정명 보조)."""
    out = StmtParsed()
    # BS / IS 혼재 시 같은 이름 중복 가능 — sj_div 우선 정렬
    def sort_key(r: dict[str, Any]) -> tuple[int, str]:
        sj = r.get("sj_div") or ""
        pr = 0 if sj in ("IS", "CIS") else 1 if sj == "BS" else 2
        return (pr, str(r.get("ord") or "999999"))

    rows_sorted = sorted(rows, key=sort_key)

    debt_parts: list[float] = []
    nm_by_field = dict(_NM_ORDER)
    for field, hints in _ID_ORDER:
        if field == "interest_bearing_debt":
            continue
        v = _pick_by_id(rows_sorted, field, hints)
        if v is None:
            v = _pick_by_nm(rows_sorted, field, nm_by_field.get(field, []))
        setattr(out, field, v)

    # 이자부담 차입금류 합산 (여러 행)
    for r in rows_sorted:
        an = _norm_nm(r.get("account_nm") or "")
        aid = _norm_nm(r.get("account_id") or "")
        for hint in ["단기차입금", "장기차입금", "유동성장기부채", "사채", "borrowings"]:
            if hint.lower() in aid or _norm_nm(hint) in an:
                v = parse_dart_amount(r.get("thstrm_amount"))
                if v is not None and v > 0:
                    debt_parts.append(v)
                break
    if debt_parts:
        out.interest_bearing_debt = sum(debt_parts)

    return out


def fetch_annual_statement(corp_code: str, year: int) -> tuple[list[dict[str, Any]] | None, str | None]:
    for fs in ("CFS", "OFS"):
        try:
            js = dart_api_get(
                "fnlttSinglAcntAll.json",
                {
                    "corp_code": corp_code,
                    "bsns_year": str(year),
                    "reprt_code": "11011",
                    "fs_div": fs,
                },
            )
        except Exception:
            continue
        if js.get("status") == "000":
            lst = js.get("list") or []
            if lst:
                return lst, fs
    return None, None


async def _fetch_annual_stmt_async(
    session: aiohttp.ClientSession,
    corp_code: str,
    year: int,
    key: str,
) -> tuple[list[dict[str, Any]] | None, str | None]:
    """단일 연도 재무제표를 비동기로 조회 (CFS → OFS 폴백)."""
    timeout = aiohttp.ClientTimeout(total=45)
    for fs in ("CFS", "OFS"):
        params = {
            "crtfc_key": key,
            "corp_code": corp_code,
            "bsns_year": str(year),
            "reprt_code": "11011",
            "fs_div": fs,
        }
        try:
            async with session.get(
                f"{DART_BASE}/fnlttSinglAcntAll.json",
                params=params,
                timeout=timeout,
            ) as resp:
                js: dict[str, Any] = await resp.json(content_type=None)
        except Exception:
            continue
        if js.get("status") == "000":
            lst = js.get("list") or []
            if lst:
                return lst, fs
    return None, None


async def _dart_multi_year_series_async(corp_code: str, back: int = 6) -> dict[int, StmtParsed]:
    """다년도 재무제표를 asyncio.gather로 병렬 조회."""
    key = _dart_key()
    if not key:
        return {}
    cy = datetime.now().year
    years = list(range(cy - 1, cy - 1 - back, -1))
    connector = aiohttp.TCPConnector(limit=10)
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [_fetch_annual_stmt_async(session, corp_code, y, key) for y in years]
        results = await asyncio.gather(*tasks, return_exceptions=True)
    out: dict[int, StmtParsed] = {}
    for y, res in zip(years, results):
        if isinstance(res, Exception) or res is None:
            continue
        rows, _fs = res  # type: ignore[misc]
        if not rows:
            continue
        out[y] = parse_statement_rows(rows)
    return out


def dart_multi_year_series(corp_code: str, back: int = 6) -> dict[int, StmtParsed]:
    """동기 래퍼: 이벤트 루프 유무와 무관하게 비동기 병렬 조회를 실행."""
    coro = _dart_multi_year_series_async(corp_code, back)
    try:
        asyncio.get_running_loop()
        # 이미 실행 중인 루프 내부 → 스레드풀에서 별도 asyncio.run() 실행
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(asyncio.run, coro).result()
    except RuntimeError:
        return asyncio.run(coro)


def _cagr_pct(start_v: float, end_v: float, years: float) -> float | None:
    if years <= 0 or start_v is None or end_v is None or start_v <= 0:
        return None
    try:
        return ((end_v / start_v) ** (1.0 / years) - 1.0) * 100.0
    except Exception:
        return None


def dart_multi_year_series(corp_code: str, back: int = 6) -> dict[int, StmtParsed]:
    cy = datetime.now().year
    out: dict[int, StmtParsed] = {}
    for y in range(cy - 1, cy - 1 - back, -1):
        rows, _fs = fetch_annual_statement(corp_code, y)
        if not rows:
            continue
        out[y] = parse_statement_rows(rows)
    return out


def ratios_from_stmt(p: StmtParsed) -> dict[str, float | None]:
    m: dict[str, float | None] = {
        "roeRfy": None,
        "roaRfy": None,
        "totalDebt/totalEquityAnnual": None,
        "currentRatioAnnual": None,
        "netProfitMarginAnnual": None,
        "operatingMarginAnnual": None,
        "grossMarginAnnual": None,
    }
    if p.total_equity and p.total_equity != 0 and p.net_income is not None:
        m["roeRfy"] = (p.net_income / p.total_equity) * 100.0
    if p.total_assets and p.total_assets != 0 and p.net_income is not None:
        m["roaRfy"] = (p.net_income / p.total_assets) * 100.0
    if p.total_equity and p.total_equity != 0:
        if p.interest_bearing_debt is not None and p.interest_bearing_debt > 0:
            m["totalDebt/totalEquityAnnual"] = (p.interest_bearing_debt / p.total_equity) * 100.0
        elif p.total_liabilities is not None:
            m["totalDebt/totalEquityAnnual"] = (p.total_liabilities / p.total_equity) * 100.0
    if p.current_liabilities and p.current_liabilities != 0 and p.current_assets is not None:
        m["currentRatioAnnual"] = p.current_assets / p.current_liabilities
    if p.revenue and p.revenue != 0 and p.net_income is not None:
        m["netProfitMarginAnnual"] = (p.net_income / p.revenue) * 100.0
    if p.revenue and p.revenue != 0 and p.operating_income is not None:
        m["operatingMarginAnnual"] = (p.operating_income / p.revenue) * 100.0
    if p.revenue and p.revenue != 0 and p.gross_profit is not None:
        m["grossMarginAnnual"] = (p.gross_profit / p.revenue) * 100.0
    return m


@dataclass
class YahooQuoteSummaryResult:
    metrics: dict[str, float | None]
    market_cap: float | None = None       # 원 단위 (KRW) — 그대로
    shares_outstanding: float | None = None

def yahoo_quote_summary_metrics(symbol: str) -> YahooQuoteSummaryResult:
    """Yahoo quoteSummary — 밸류·수익성·시총·발행주식 통합 추출."""
    out: dict[str, float | None] = {
        "peNormalizedAnnual": None,
        "pbAnnual": None,
        "psAnnual": None,
        "currentEv/ebitdaAnnual": None,
        "dividendYieldIndicatedAnnual": None,
        "beta": None,
        "roeRfy": None,
        "roaRfy": None,
        "netProfitMarginAnnual": None,
        "operatingMarginAnnual": None,
        "grossMarginAnnual": None,
    }
    result = YahooQuoteSummaryResult(metrics=out)
    url = f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{symbol}"
    try:
        r = requests.get(
            url,
            params={"modules": "summaryDetail,defaultKeyStatistics,financialData,price"},
            headers={"User-Agent": UA},
            timeout=25,
        )
        if r.status_code != 200:
            return result
        js = r.json()
        res = js.get("quoteSummary", {}).get("result") or []
        if not res:
            return result
        q = res[0]
        sd = q.get("summaryDetail") or {}
        dks = q.get("defaultKeyStatistics") or {}
        fd = q.get("financialData") or {}
        price = q.get("price") or {}

        def raw(meta: dict, key: str) -> float | None:
            x = meta.get(key)
            if isinstance(x, dict) and "raw" in x:
                try:
                    return float(x["raw"])
                except (TypeError, ValueError):
                    return None
            if isinstance(x, (int, float)):
                try:
                    v = float(x)
                    return v if v == v else None
                except (TypeError, ValueError):
                    return None
            return None

        pe = raw(sd, "trailingPE") or raw(dks, "trailingPE")
        pb = raw(sd, "priceToBook") or raw(dks, "priceToBook")
        ps = raw(dks, "priceToSalesTrailing12Months")
        div = raw(sd, "dividendYield")
        if div is not None and 0 < div <= 1.0:
            div = div * 100.0
        beta = raw(dks, "beta")

        out["peNormalizedAnnual"] = pe
        out["pbAnnual"] = pb
        out["psAnnual"] = ps
        out["currentEv/ebitdaAnnual"] = raw(dks, "enterpriseToEbitda")
        out["dividendYieldIndicatedAnnual"] = div
        out["beta"] = beta

        # 수익성 지표 (financialData)
        roe = raw(fd, "returnOnEquity")
        if roe is not None:
            out["roeRfy"] = roe * 100.0 if abs(roe) < 5.0 else roe
        roa = raw(fd, "returnOnAssets")
        if roa is not None:
            out["roaRfy"] = roa * 100.0 if abs(roa) < 5.0 else roa
        npm = raw(fd, "profitMargins")
        if npm is not None:
            out["netProfitMarginAnnual"] = npm * 100.0 if abs(npm) < 5.0 else npm
        opm = raw(fd, "operatingMargins")
        if opm is not None:
            out["operatingMarginAnnual"] = opm * 100.0 if abs(opm) < 5.0 else opm
        gpm = raw(fd, "grossMargins") or raw(fd, "grossProfitMargins")
        if gpm is not None:
            out["grossMarginAnnual"] = gpm * 100.0 if abs(gpm) < 5.0 else gpm

        # 시총·발행주식
        mc = raw(price, "marketCap") or raw(sd, "marketCap")
        if mc and mc > 0:
            result.market_cap = mc
        so = raw(dks, "sharesOutstanding") or raw(price, "sharesOutstanding")
        if so and so > 0:
            result.shares_outstanding = so

    except Exception:
        pass
    result.metrics = out
    return result


def _recent_business_days(n: int = 5) -> list[str]:
    """주말을 미리 필터링하여 최근 n개 영업일 후보 날짜 목록을 반환.

    토요일(5)·일요일(6)은 즉시 건너뛰고 최대 n개의 평일(Mon-Fri)만 수집한다.
    공휴일 여부는 API 응답으로 검증하므로 여기서는 수학적 전처리만 수행한다.
    """
    candidates: list[str] = []
    d = datetime.now().date()
    while len(candidates) < n:
        if d.weekday() < 5:  # 0=Mon … 4=Fri
            candidates.append(d.strftime("%Y%m%d"))
        d -= timedelta(days=1)
    return candidates


def pykrx_fundamentals(code: str) -> dict[str, float | None]:
    out: dict[str, float | None] = {
        "peNormalizedAnnual": None,
        "pbAnnual": None,
        "dividendYieldIndicatedAnnual": None,
    }
    if not _PYKRX or not krx_stock:
        return out

    def fin(x: Any) -> float | None:
        try:
            v = float(x)
            return v if v == v and abs(v) < 1e30 else None
        except (TypeError, ValueError):
            return None

    # 주말을 미리 제거한 영업일 후보(최대 5개)만 순서대로 조회 → API 최소 호출
    for ref in _recent_business_days(5):
        try:
            # pykrx 내부에서 스키마/컬럼 이슈를 stdout으로 찍는 경우가 있어(환경/버전별),
            # 예측 API 로그를 오염시키지 않도록 출력은 억제한다.
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                df = krx_stock.get_market_fundamental_by_date(ref, ref, code)
            if df is None or len(df) == 0:
                continue
            row = df.iloc[-1]
            out["peNormalizedAnnual"] = fin(row.get("PER"))
            out["pbAnnual"] = fin(row.get("PBR"))
            out["dividendYieldIndicatedAnnual"] = fin(row.get("DIV"))
            if any(out[k] is not None for k in out):
                break
        except Exception:
            continue
    return out


def _merge_float(dst: dict[str, Any], key: str, val: float | None) -> None:
    if val is None or val != val:
        return
    if dst.get(key) is None:
        dst[key] = val


def _compute_ev_ebitda_dart(
    p: StmtParsed,
    market_cap_krw: float | None,
) -> float | None:
    if not market_cap_krw or market_cap_krw <= 0:
        return None
    ebitda = None
    if p.operating_income is not None and p.depreciation is not None:
        ebitda = p.operating_income + p.depreciation
    elif p.operating_income is not None:
        ebitda = p.operating_income
    if ebitda is None or ebitda <= 0:
        return None
    cash = p.cash or 0.0
    debt = float(p.interest_bearing_debt) if p.interest_bearing_debt is not None else 0.0
    ev = float(market_cap_krw) + float(debt) - float(cash)
    if ev <= 0:
        return None
    return ev / ebitda


@dataclass
class KrFundamentalsResult:
    metric: dict[str, Any]
    market_cap_millions: float | None = None   # 백만 KRW
    shares_outstanding: float | None = None


def build_kr_fundamental_metrics(
    code: str,
    corp_code: str,
    ysym: str,
    market_cap_krw: float | None,
    hi52: float,
    lo52: float,
    exchange: str | None = None,
    naver_mobile: "NaverMobileEnrichment | None" = None,
) -> KrFundamentalsResult:
    """
    Finnhub metric 키에 맞춘 한국용 metric dict + 시총·주식수.

    결과는 TTL 12시간짜리 인메모리 캐시에 보관된다.
    캐시 히트 시 외부 API 호출 없이 즉시 반환한다.
    """
    _cache_key = (code, corp_code)
    _cached = _cache_get(_cache_key)
    if _cached is not None:
        return _cached  # type: ignore[return-value]

    metric: dict[str, Any] = {
        "peNormalizedAnnual": None,
        "pbAnnual": None,
        "psAnnual": None,
        "currentEv/ebitdaAnnual": None,
        "roeRfy": None,
        "roaRfy": None,
        "netProfitMarginAnnual": None,
        "operatingMarginAnnual": None,
        "grossMarginAnnual": None,
        "totalDebt/totalEquityAnnual": None,
        "currentRatioAnnual": None,
        "dividendYieldIndicatedAnnual": None,
        "revenueGrowth5Y": None,
        "epsGrowth5Y": None,
        "beta": None,
        "52WeekHigh": hi52,
        "52WeekLow": lo52,
    }

    result = KrFundamentalsResult(metric=metric)

    # 0) 네이버 모바일 JSON(폴링·integration) — HTML 차단과 무관하게 시총·PER 등
    nm = naver_mobile
    if nm is None:
        try:
            from naver_mobile_api import fetch_naver_mobile_enrichment

            nm = fetch_naver_mobile_enrichment(code)
        except Exception:
            nm = None
    if nm is not None:
        if nm.market_cap_krw and nm.market_cap_krw > 0:
            if market_cap_krw is None or market_cap_krw <= 0:
                market_cap_krw = nm.market_cap_krw
            result.market_cap_millions = nm.market_cap_millions
        if nm.shares_outstanding and nm.shares_outstanding > 0:
            result.shares_outstanding = nm.shares_outstanding
        _merge_float(metric, "peNormalizedAnnual", nm.pe)
        _merge_float(metric, "pbAnnual", nm.pb)
        _merge_float(metric, "dividendYieldIndicatedAnnual", nm.dividend_yield_pct)

    # 1) Yahoo quoteSummary — 밸류·수익성·시총·주식수 한번에
    yqs = yahoo_quote_summary_metrics(ysym)
    for k, v in yqs.metrics.items():
        _merge_float(metric, k, v)

    # 시총·주식수: 네이버 모바일이 이미 채웠으면 Yahoo로 덮어쓰지 않음
    if yqs.market_cap is not None and yqs.market_cap > 0:
        if market_cap_krw is None or market_cap_krw <= 0:
            market_cap_krw = yqs.market_cap
        if result.market_cap_millions is None or result.market_cap_millions <= 0:
            result.market_cap_millions = yqs.market_cap / 1_000_000.0
    elif market_cap_krw and market_cap_krw > 0:
        if result.market_cap_millions is None or result.market_cap_millions <= 0:
            result.market_cap_millions = market_cap_krw / 1_000_000.0
    if yqs.shares_outstanding and yqs.shares_outstanding > 0:
        if result.shares_outstanding is None or result.shares_outstanding <= 0:
            result.shares_outstanding = yqs.shares_outstanding

    # 2) pykrx — Yahoo 비어 있을 때 PER/PBR/배당
    pk = pykrx_fundamentals(code)
    for k in ("peNormalizedAnnual", "pbAnnual", "dividendYieldIndicatedAnnual"):
        _merge_float(metric, k, pk.get(k))

    # 3) DART — 다년도 + 최신 연도 비율
    latest_p: StmtParsed | None = None
    if corp_code:
        series = dart_multi_year_series(corp_code, back=7)
        years_sorted = sorted(series.keys())
        if years_sorted:
            latest_y = years_sorted[-1]
            latest_p = series[latest_y]
            rmap = ratios_from_stmt(latest_p)
            for k, v in rmap.items():
                if v is None:
                    continue
                cur = metric.get(k)
                if cur is None or (k in _YAHOO_PLACEHOLDER_RATIO_KEYS and cur == 0):
                    metric[k] = v

            # 매출 CAGR (가능한 최장 구간, 최대 5년)
            rev_pts = [(y, series[y].revenue) for y in years_sorted if series[y].revenue and series[y].revenue > 0]
            if len(rev_pts) >= 2:
                y_end, v_end = rev_pts[-1]
                y_ideal = y_end - 5
                before = [(y, v) for y, v in rev_pts if y <= y_ideal]
                if before:
                    y0, v0 = max(before, key=lambda x: x[0])
                else:
                    y0, v0 = rev_pts[0]
                span = float(y_end - y0)
                if span >= 1 and v0 and v0 > 0 and v_end:
                    cg = _cagr_pct(v0, v_end, span)
                    if cg is not None:
                        metric["revenueGrowth5Y"] = cg

            ni_pts = [
                (y, series[y].net_income)
                for y in years_sorted
                if series[y].net_income is not None and series[y].net_income != 0
            ]
            if len(ni_pts) >= 2:
                y_end, v_end = ni_pts[-1]
                y_ideal = y_end - 5
                before = [(y, v) for y, v in ni_pts if y <= y_ideal]
                if before:
                    y0, v0 = max(before, key=lambda x: x[0])
                else:
                    y0, v0 = ni_pts[0]
                span = float(y_end - y0)
                if span >= 1:
                    cg = _cagr_pct(abs(v0), abs(v_end), span)
                    if cg is not None:
                        metric["epsGrowth5Y"] = cg

            # P/S = 시총 / 매출
            if latest_p.revenue and latest_p.revenue > 0 and market_cap_krw and market_cap_krw > 0:
                ps = float(market_cap_krw) / float(latest_p.revenue)
                if ps > 0:
                    _merge_float(metric, "psAnnual", ps)

            # EV/EBITDA (DART + 시총)
            ev_e = _compute_ev_ebitda_dart(latest_p, market_cap_krw)
            _merge_float(metric, "currentEv/ebitdaAnnual", ev_e)

    # 4) EV/EBITDA Yahoo만 있을 때
    if metric.get("currentEv/ebitdaAnnual") is None:
        _merge_float(metric, "currentEv/ebitdaAnnual", yqs.metrics.get("currentEv/ebitdaAnnual"))

    # 5) US/KR 공통 Jina 웹 폴백 (시총·P/E·P/B·EV/EBITDA 등)
    need_scrape = (
        (result.market_cap_millions is None or result.market_cap_millions <= 0)
        or metric.get("peNormalizedAnnual") is None
        or metric.get("pbAnnual") is None
        or metric.get("currentEv/ebitdaAnnual") is None
    )
    if need_scrape:
        patch, mcap_m = scrape_web_fundamentals_fallback(
            market="KR",
            ticker=code,
            yahoo_symbol=ysym,
            exchange=exchange,
        )
        merge_metric_patch(metric, patch)
        if mcap_m is not None and mcap_m > 0:
            if result.market_cap_millions is None or result.market_cap_millions <= 0:
                result.market_cap_millions = mcap_m

    if nm is not None:
        if (result.market_cap_millions is None or result.market_cap_millions <= 0) and (
            nm.market_cap_krw and nm.market_cap_krw > 0
        ):
            result.market_cap_millions = float(nm.market_cap_krw) / 1_000_000.0

    _sanitize_absurd_kr_metrics(metric)
    result.metric = metric
    _cache_set(_cache_key, result)
    return result


def _sanitize_absurd_kr_metrics(metric: dict[str, Any]) -> None:
    """DART/야후 단위 불일치 등으로 비현실적인 비율이 나오면 표시용으로 제거."""
    roe = metric.get("roeRfy")
    if roe is not None and abs(float(roe)) > 120:
        metric["roeRfy"] = None
    roa = metric.get("roaRfy")
    if roa is not None and abs(float(roa)) > 80:
        metric["roaRfy"] = None
    de = metric.get("totalDebt/totalEquityAnnual")
    if de is not None:
        try:
            dv = float(de)
        except (TypeError, ValueError):
            metric["totalDebt/totalEquityAnnual"] = None
        else:
            if dv < 0 or dv > 2500:
                metric["totalDebt/totalEquityAnnual"] = None
