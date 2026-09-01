"""
한국 상장주: Yahoo 시세·캔들, 네이버 모바일 JSON(폴링·integration) 1차,
PC증권(Jina·Scrapling) 보강, Open DART, kr_fundamentals.
"""
from __future__ import annotations

import html as html_lib
import io
import json
import os
import re
import threading
import time
import zipfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from urllib.parse import quote
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from naver_finance_enrich import SCRAPLING_FETCHER_AVAILABLE, enrich_from_naver_finance
from naver_mobile_api import fetch_naver_mobile_enrichment

try:
    from dotenv import load_dotenv

    _backend_dir = os.path.dirname(__file__)
    load_dotenv(os.path.join(_backend_dir, ".env"))
    _root_env = os.path.normpath(os.path.join(_backend_dir, "..", ".env"))
    if os.path.isfile(_root_env):
        load_dotenv(_root_env, override=False)
except ImportError:
    pass

from kr_fundamentals import PYKRX_AVAILABLE, build_kr_fundamental_metrics
from kr_sector import infer_kr_sector_key
try:
    from ml.inference_api import router as drl_inference_router
except Exception as e:
    print(f"[Backend] DRL Inference Router load failed (possibly missing packages): {e}")
    drl_inference_router = None
try:
    from ml.sector_train_api import router as hybrid_sector_train_router
except Exception as e:
    print(f"[Backend] Hybrid sector training router load failed: {e}")
    hybrid_sector_train_router = None
try:
    from ml.us300_router import router as us300_predict_router
except Exception as e:
    print(f"[Backend] US300 predict router load failed: {e}")
    us300_predict_router = None
try:
    from ml.kr300_router import router as kr300_predict_router
except Exception as e:
    print(f"[Backend] KR300 predict router load failed: {e}")
    kr300_predict_router = None

DART_API_KEY = os.environ.get("DART_API_KEY", "").strip()
DART_BASE = "https://opendart.fss.or.kr/api"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

app = FastAPI(title="StockLens KR API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
if drl_inference_router is not None:
    app.include_router(drl_inference_router)
if hybrid_sector_train_router is not None:
    app.include_router(hybrid_sector_train_router)
if us300_predict_router is not None:
    app.include_router(us300_predict_router, prefix="/api/predict")
if kr300_predict_router is not None:
    app.include_router(kr300_predict_router, prefix="/api/predict")

_corp_map: dict[str, str] | None = None
_corp_bg_started = False
_corp_lock = threading.Lock()
_yahoo_search_cache: dict[str, tuple[float, list[dict[str, str]]]] = {}
_yahoo_candle_cache: dict[str, tuple[float, dict[str, Any]]] = {}


def normalize_kr_ticker(raw: str) -> str:
    s = raw.strip().upper()
    s = re.sub(r"\.(KS|KQ)$", "", s)
    if not re.fullmatch(r"\d{1,6}", s):
        raise HTTPException(400, "한국 종목코드는 6자리 숫자(예: 005930)입니다.")
    return s.zfill(6)


def yahoo_resolve_suffix(code: str) -> str:
    """005930 -> 005930.KS 또는 .KQ (Yahoo Finance). 반환 심볼 검증."""
    for suf in (".KS", ".KQ"):
        sym = f"{code}{suf}"
        js = yahoo_chart_json(sym, range_param="5d")
        if not js:
            continue
        res = js.get("chart", {}).get("result")
        if not res:
            continue
        returned_sym = (res[0].get("meta") or {}).get("symbol", "").upper()
        if returned_sym and returned_sym != sym.upper():
            continue
        return sym
    raise HTTPException(404, f"Yahoo에서 종목을 찾지 못했습니다: {code}")


def yahoo_chart_json(symbol: str, range_param: str = "2y") -> dict[str, Any] | None:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    try:
        r = requests.get(
            url,
            params={"interval": "1d", "range": range_param},
            headers={"User-Agent": UA},
            timeout=45,
        )
        if r.status_code != 200:
            return None
        return r.json()
    except requests.RequestException:
        return None


def yahoo_chart_json_custom(symbol: str, interval: str = "1d", range_param: str = "2y") -> dict[str, Any] | None:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    try:
        r = requests.get(
            url,
            params={"interval": interval, "range": range_param, "includePrePost": "false", "events": "div,split"},
            headers={"User-Agent": UA},
            timeout=45,
        )
        if r.status_code != 200:
            return None
        return r.json()
    except requests.RequestException:
        return None


def yahoo_candle_from_backend_cache(symbol: str, interval: str, range_param: str) -> dict[str, Any] | None:
    key = f"{symbol}|{interval}|{range_param}"
    now = time.time()
    hit = _yahoo_candle_cache.get(key)
    if hit and now - hit[0] < 600:
        return hit[1]

    candidate_ranges = [range_param]
    if range_param == "10y":
        candidate_ranges += ["5y", "2y", "1y", "max"]
    elif range_param == "5y":
        candidate_ranges += ["2y", "1y", "max"]
    elif range_param == "2y":
        candidate_ranges += ["1y", "max"]

    for r in candidate_ranges:
        js = yahoo_chart_json_custom(symbol, interval=interval, range_param=r)
        if not js:
            continue
        candles = parse_yahoo_candles(js)
        if candles and len(candles.get("c", [])) > 0:
            _yahoo_candle_cache[key] = (now, candles)
            return candles
    return None


def parse_yahoo_candles(js: dict[str, Any]) -> dict[str, Any] | None:
    res = js.get("chart", {}).get("result")
    if not res:
        return None
    r0 = res[0]
    ts = r0.get("timestamp") or []
    quote = (r0.get("indicators") or {}).get("quote", [{}])[0]
    if not ts or not quote:
        return None
    o, h, l, c, v = [], [], [], [], []
    t_out: list[int] = []
    for i in range(len(ts)):
        if quote.get("close", [None] * len(ts))[i] is None:
            continue
        t_out.append(int(ts[i]))
        o.append(float(quote["open"][i]))
        h.append(float(quote["high"][i]))
        l.append(float(quote["low"][i]))
        c.append(float(quote["close"][i]))
        vol = quote.get("volume", [0] * len(ts))[i]
        v.append(float(vol or 0))
    if not t_out:
        return None
    return {"s": "ok", "t": t_out, "o": o, "h": h, "l": l, "c": c, "v": v}


def _chart_meta_previous_close(meta: dict[str, Any]) -> float | None:
    for key in ("chartPreviousClose", "previousClose"):
        v = meta.get(key)
        if isinstance(v, (int, float)) and v == v and float(v) > 0:
            return float(v)
    return None


def _kr_reconcile_previous_close(
    c: float,
    pc: float,
    yahoo_bar_prev: float | None,
    meta_prev: float | None,
) -> tuple[float, float, float]:
    """
    스크랩/Jina 오염으로 전일가가 일봉·차트 메타와 크게 어긋나면 야후 일봉(또는 메타)으로 되돌림.
    """
    anchors: list[float] = []
    if yahoo_bar_prev and yahoo_bar_prev > 0:
        anchors.append(float(yahoo_bar_prev))
    if meta_prev and meta_prev > 0:
        if not anchors or min(abs(meta_prev - a) / max(a, 1e-9) for a in anchors) > 0.03:
            anchors.append(float(meta_prev))
    if not anchors:
        d = c - pc
        return pc, d, (d / pc * 100.0) if pc else 0.0
    ref = anchors[0]
    if pc <= 0:
        pc = ref
        d = c - pc
        return pc, d, (d / pc * 100.0) if pc else 0.0
    worst = max(abs(pc - a) / max(a, 1e-9) for a in anchors)
    if worst > 0.48:
        pc = ref
    d = c - pc
    dp = (d / pc * 100.0) if pc else 0.0
    return pc, d, dp


def _corp_cache_path() -> Path:
    return Path(__file__).resolve().parent / "corp_map_cache.json"


def _corp_zip_cache_path() -> Path:
    return Path(__file__).resolve().parent / "corpCode.xml.zip.cache"


def _parse_corp_zip(raw_zip: bytes) -> dict[str, str]:
    z = zipfile.ZipFile(io.BytesIO(raw_zip))
    inner = z.namelist()[0]
    xml_bytes = z.read(inner)
    m: dict[str, str] = {}
    for _event, elem in ET.iterparse(io.BytesIO(xml_bytes), events=("end",)):
        if elem.tag != "list":
            continue
        sc = (elem.findtext("stock_code") or "").strip()
        cc = (elem.findtext("corp_code") or "").strip()
        if len(sc) == 6 and cc:
            m[sc] = cc
        elem.clear()
    return m


def _download_corp_map_job() -> None:
    """DART corpCode.xml 다운로드(느림) — 백그라운드 전용."""
    global _corp_map
    jpath = _corp_cache_path()
    zpath = _corp_zip_cache_path()
    try:
        r = requests.get(
            f"{DART_BASE}/corpCode.xml",
            params={"crtfc_key": DART_API_KEY},
            timeout=600,
        )
        r.raise_for_status()
        try:
            zpath.write_bytes(r.content)
        except OSError:
            pass
        m = _parse_corp_zip(r.content)
        _corp_map = m
        try:
            jpath.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
    except Exception:
        _corp_map = {}


def load_corp_map() -> dict[str, str]:
    """DART 고유번호 매핑. 로컬 캐시가 없으면 백그라운드 다운로드만 시작하고 즉시 {} 반환."""
    global _corp_map, _corp_bg_started
    if _corp_map is not None:
        return _corp_map
    if not DART_API_KEY:
        _corp_map = {}
        return _corp_map

    jpath = _corp_cache_path()
    if jpath.exists():
        age_sec = datetime.now().timestamp() - jpath.stat().st_mtime
        if age_sec < 86400 * 7:
            try:
                _corp_map = json.loads(jpath.read_text(encoding="utf-8"))
                return _corp_map
            except Exception:
                pass

    zpath = _corp_zip_cache_path()
    if zpath.exists() and (datetime.now().timestamp() - zpath.stat().st_mtime) < 86400 * 7:
        try:
            m = _parse_corp_zip(zpath.read_bytes())
            _corp_map = m
            try:
                jpath.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
            except OSError:
                pass
            return _corp_map
        except Exception:
            pass

    with _corp_lock:
        if not _corp_bg_started:
            _corp_bg_started = True
            threading.Thread(target=_download_corp_map_job, daemon=True).start()
    return {}


def dart_get(path: str, params: dict[str, Any]) -> dict[str, Any]:
    if not DART_API_KEY:
        return {}
    q = {"crtfc_key": DART_API_KEY, **params}
    r = requests.get(f"{DART_BASE}/{path}", params=q, timeout=45)
    r.raise_for_status()
    return r.json()


def fetch_dart_disclosures(corp_code: str, ticker: str) -> list[dict[str, Any]]:
    if not corp_code:
        return []
    end = datetime.now().strftime("%Y%m%d")
    beg = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
    js = dart_get(
        "list.json",
        {
            "corp_code": corp_code,
            "bgn_de": beg,
            "end_de": end,
            "page_no": "1",
            "page_count": "40",
            "sort": "date",
        },
    )
    if js.get("status") != "000":
        return []
    out: list[dict[str, Any]] = []
    for row in js.get("list") or []:
        dt_s = (row.get("rcept_dt") or "").strip()
        try:
            dt_obj = datetime.strptime(dt_s, "%Y%m%d")
            ts = int(dt_obj.timestamp())
        except Exception:
            ts = int(datetime.now().timestamp())
        title = (row.get("report_nm") or "공시").strip()
        out.append(
            {
                "category": "company",
                "datetime": ts,
                "headline": f"[DART] {title}",
                "id": hash((row.get("rcept_no"), title)) % (10**9),
                "image": "",
                "related": ticker,
                "source": "Open DART",
                "summary": f"접수일 {dt_s} · {title}",
                "url": f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={row.get('rcept_no') or ''}",
            }
        )
    return out


def _parse_rss_datetime_to_unix(s: str | None) -> int:
    if not s:
        return int(datetime.now().timestamp())
    try:
        dt = parsedate_to_datetime(s)
        return int(dt.timestamp())
    except Exception:
        return int(datetime.now().timestamp())


def _strip_rss_html(raw: str | None, max_len: int = 320) -> str:
    if not raw:
        return ""
    t = html_lib.unescape(str(raw))
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:max_len] if len(t) > max_len else t


_MARKET_NEWS_CACHE: tuple[float, list[dict[str, Any]]] | None = None
_MARKET_NEWS_LOCK = threading.Lock()
_MARKET_NEWS_TTL_SEC = float(os.environ.get("KR_MARKET_NEWS_CACHE_TTL", "300"))


def _http_get_rss_bytes(
    url: str,
    params: dict[str, Any] | None = None,
    timeout: float = 18.0,
    retries: int = 3,
) -> bytes | None:
    headers = {
        "User-Agent": UA,
        "Accept": "application/rss+xml, application/xml, text/xml, */*",
        "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
    }
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, headers=headers, timeout=timeout)
            if r.status_code == 200 and r.content:
                return r.content
            if r.status_code in (429, 502, 503, 504) and attempt < retries - 1:
                time.sleep(min(2.0, 0.4 * (2**attempt)))
        except (requests.Timeout, requests.ConnectionError, OSError):
            if attempt < retries - 1:
                time.sleep(min(2.0, 0.35 * (2**attempt)))
    return None


def _append_rss_channel_items(
    xml_bytes: bytes,
    seen_h: set[str],
    out: list[dict[str, Any]],
    limit: int,
    fallback_source: str,
    summary_fallback: str,
) -> None:
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return
    for item in root.iter("item"):
        if len(out) >= limit:
            break
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or item.findtext("guid") or "").strip()
        if not title or title in seen_h:
            continue
        seen_h.add(title)
        pub = item.findtext("pubDate")
        desc_raw = (item.findtext("description") or "").strip()
        source = ""
        src_node = item.find("source")
        if src_node is not None and (src_node.text or "").strip():
            source = (src_node.text or "").strip()
        desc = _strip_rss_html(desc_raw) or summary_fallback
        out.append(
            {
                "category": "market",
                "datetime": _parse_rss_datetime_to_unix(pub),
                "headline": title[:200],
                "id": hash((title, link, source or fallback_source)) % (10**9),
                "image": "",
                "related": "",
                "source": source or fallback_source,
                "summary": desc,
                "url": link or "https://news.google.com/",
            }
        )


def _fetch_kr_market_news_uncached(limit: int = 40) -> list[dict[str, Any]]:
    """
    한국 거시/정책/국제 이슈를 marketNews로 공급.
    Google 헤드라인 → 검색 보강 → 국내 언론 RSS 폴백으로 가용성을 높인다.
    """
    out: list[dict[str, Any]] = []
    seen_h: set[str] = set()
    now_ts = int(datetime.now().timestamp())

    # 1) Google News 한국 헤드라인 (단일 피드, 검색 대비 안정적)
    head_xml = _http_get_rss_bytes(
        "https://news.google.com/rss",
        params={"hl": "ko", "gl": "KR", "ceid": "KR:ko"},
        timeout=20.0,
        retries=3,
    )
    if head_xml:
        _append_rss_channel_items(
            head_xml,
            seen_h,
            out,
            limit,
            fallback_source="Google News",
            summary_fallback="국내 주요 뉴스 헤드라인",
        )

    # 2) 키워드 검색 RSS (헤드라인만으로 부족할 때)
    queries = [
        "한국은행 기준금리 경제",
        "코스피 코스닥 수급 환율",
        "미국 연준 금리 인플레이션",
        "중국 관세 공급망 지정학",
    ]
    for q in queries:
        if len(out) >= limit:
            break
        xml_b = _http_get_rss_bytes(
            "https://news.google.com/rss/search",
            params={"q": q, "hl": "ko", "gl": "KR", "ceid": "KR:ko"},
            timeout=16.0,
            retries=2,
        )
        if not xml_b:
            continue
        _append_rss_channel_items(
            xml_b,
            seen_h,
            out,
            limit,
            fallback_source="Google News",
            summary_fallback=f"{q} 관련 시장 뉴스",
        )

    # 3) 국내 언론 RSS (Google 지연/차단 시 폴백)
    secondary_feeds: list[tuple[str, str]] = [
        ("https://www.hankyung.com/feed/economy", "한국경제"),
        ("https://www.mk.co.kr/rss/30000001/", "매일경제"),
    ]
    if len(out) < max(12, limit // 3):
        for feed_url, label in secondary_feeds:
            if len(out) >= limit:
                break
            xml_b = _http_get_rss_bytes(feed_url, timeout=14.0, retries=2)
            if not xml_b:
                continue
            _append_rss_channel_items(
                xml_b,
                seen_h,
                out,
                limit,
                fallback_source=label,
                summary_fallback=f"{label} 경제 뉴스",
            )

    out.sort(key=lambda x: -int(x.get("datetime") or now_ts))
    return out[:limit]


def fetch_kr_market_news(limit: int = 40) -> list[dict[str, Any]]:
    """TTL 캐시로 동시 요청·외부 API 과호출을 완화한다."""
    global _MARKET_NEWS_CACHE
    now = time.time()
    with _MARKET_NEWS_LOCK:
        if _MARKET_NEWS_CACHE is not None:
            ts, cached = _MARKET_NEWS_CACHE
            if now - ts < _MARKET_NEWS_TTL_SEC:
                return cached[:limit]
    fresh = _fetch_kr_market_news_uncached(limit=max(limit, 40))
    with _MARKET_NEWS_LOCK:
        _MARKET_NEWS_CACHE = (now, fresh)
    return fresh[:limit]


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "dart": bool(DART_API_KEY),
        "pykrx": PYKRX_AVAILABLE,
        "scrapling_fetcher": SCRAPLING_FETCHER_AVAILABLE,
        "naver_mobile_api": True,
    }


@app.get("/api/kr/search")
def kr_search(q: str = Query(..., min_length=1)):
    """한국 종목 검색: Yahoo Finance Search + (선택) 로컬 6자리 매칭."""
    now = datetime.now().timestamp()
    cache = _yahoo_search_cache.get(q)
    if cache and now - cache[0] < 300:
        return {"count": len(cache[1]), "result": cache[1]}

    url = "https://query2.finance.yahoo.com/v1/finance/search"
    try:
        r = requests.get(
            url,
            params={"q": q, "quotesCount": 25, "newsCount": 0},
            headers={"User-Agent": UA},
            timeout=20,
        )
        # Yahoo search may return 400 for some unicode queries; treat as "no results"
        # instead of bubbling up a 500 to the frontend.
        if r.status_code == 400:
            _yahoo_search_cache[q] = (now, [])
            return {"count": 0, "result": []}
        r.raise_for_status()
        js = r.json()
    except requests.RequestException:
        _yahoo_search_cache[q] = (now, [])
        return {"count": 0, "result": []}
    quotes = js.get("quotes") or []
    result: list[dict[str, str]] = []
    for qu in quotes:
        sym = (qu.get("symbol") or "").upper()
        if not sym.endswith(".KS") and not sym.endswith(".KQ"):
            continue
        code = sym.split(".")[0].zfill(6)
        name = qu.get("shortname") or qu.get("longname") or code
        result.append(
            {
                "symbol": code,
                "name": str(name),
                "displaySymbol": sym,
                "type": "Common Stock",
                "description": str(name),
            }
        )
        if len(result) >= 20:
            break

    # 숫자만 입력 시 Yahoo 결과가 비면 6자리 코드 직접 시도
    if not result and re.fullmatch(r"\d{1,6}", q.strip()):
        code = q.strip().zfill(6)
        try:
            yahoo_resolve_suffix(code)
            # 종목명은 chart meta에서
            sym = f"{code}.KS"
            js2 = yahoo_chart_json(sym, "1d")
            meta = (js2 or {}).get("chart", {}).get("result", [{}])[0].get("meta", {})
            name = meta.get("longName") or meta.get("shortName") or code
            result.append(
                {
                    "symbol": code,
                    "name": str(name),
                    "displaySymbol": sym,
                    "type": "Common Stock",
                    "description": str(name),
                }
            )
        except HTTPException:
            pass

    _yahoo_search_cache[q] = (now, result)
    return {"count": len(result), "result": result}


@app.get("/api/kr/stock/{ticker}")
def kr_stock(ticker: str):
    code = normalize_kr_ticker(ticker)
    ysym = yahoo_resolve_suffix(code)

    js = yahoo_chart_json(ysym, "2y")
    if not js or not js.get("chart", {}).get("result"):
        raise HTTPException(404, "차트 데이터 없음")

    r0 = js["chart"]["result"][0]
    meta = r0.get("meta") or {}

    # 심볼 검증: Yahoo가 다른 종목 데이터를 반환하면 차단
    returned_sym = (meta.get("symbol") or "").upper()
    if returned_sym and returned_sym != ysym.upper():
        raise HTTPException(
            500,
            f"Yahoo 심볼 불일치: 요청={ysym}, 반환={returned_sym}",
        )

    candles = parse_yahoo_candles(js)
    if not candles or len(candles["c"]) < 1:
        raise HTTPException(404, "가격 데이터 없음")

    yahoo_daily_prev_close = (
        float(candles["c"][-2]) if len(candles["c"]) > 1 else float(candles["c"][-1])
    )
    chart_meta_pc = _chart_meta_previous_close(meta)

    # 가격: 1차는 일봉; 전일가 최종 검증은 네이버/스크랩 반영 후 reconcile
    c = float(candles["c"][-1])
    pc = float(candles["c"][-2]) if len(candles["c"]) > 1 else c
    d = c - pc
    dp = (d / pc * 100) if pc else 0.0
    last_i = len(candles["t"]) - 1
    o = float(candles["o"][last_i])
    h = float(candles["h"][last_i])
    l = float(candles["l"][last_i])
    ts = int(candles["t"][last_i])

    # 시총: chart meta에서는 KR 주식 거의 항상 null → quoteSummary에서 가져옴
    mcap_krw: float | None = None
    mcap_millions_krw: float | None = None
    shares: float | None = None

    name = meta.get("longName") or meta.get("shortName") or code
    exch = meta.get("exchangeName") or ("KOSPI" if ysym.endswith(".KS") else "KOSDAQ")
    exu = str(exch).strip().upper()
    if exu in ("KSC", "YHD", "YAHOO"):
        exch = "KOSPI" if ysym.endswith(".KS") else "KOSDAQ"

    hi = max(candles["h"][-252:]) if len(candles["h"]) >= 5 else max(candles["h"])
    lo = min(candles["l"][-252:]) if len(candles["l"]) >= 5 else min(candles["l"])

    corp_map = load_corp_map()
    corp_code = corp_map.get(code, "")
    disclosures = fetch_dart_disclosures(corp_code, code) if corp_code else []

    mobile = fetch_naver_mobile_enrichment(code)
    if mobile.market_cap_krw and mobile.market_cap_krw > 0:
        mcap_krw = mobile.market_cap_krw

    naver = enrich_from_naver_finance(code)
    nf = naver.fields

    if (mcap_krw is None or mcap_krw <= 0) and nf.get("market_cap_millions_krw"):
        mnv = float(nf["market_cap_millions_krw"])
        if mnv > 0:
            mcap_krw = mnv * 1_000_000.0

    fund_result = build_kr_fundamental_metrics(
        code=code,
        corp_code=corp_code,
        ysym=ysym,
        market_cap_krw=mcap_krw,
        hi52=hi,
        lo52=lo,
        exchange=exch,
        naver_mobile=mobile,
    )
    metric = fund_result.metric
    mcap_millions_krw = fund_result.market_cap_millions or 0
    shares_out = fund_result.shares_outstanding
    if mcap_millions_krw <= 0 and mobile.market_cap_krw and mobile.market_cap_krw > 0:
        mcap_millions_krw = float(mobile.market_cap_krw) / 1_000_000.0

    if mobile.close and mobile.close > 0:
        c = float(mobile.close)
    if mobile.previous_close and mobile.previous_close > 0:
        pc = float(mobile.previous_close)
        d = c - pc
        dp = (d / pc * 100.0) if pc else 0.0
    elif nf.get("previous_close") and float(nf["previous_close"]) > 0:
        pc = float(nf["previous_close"])
        d = c - pc
        dp = (d / pc * 100.0) if pc else 0.0
    if mobile.open_p and mobile.open_p > 0:
        o = float(mobile.open_p)
    elif nf.get("open_p") and float(nf["open_p"]) > 0:
        o = float(nf["open_p"])
    if mobile.high_p and mobile.high_p > 0:
        h = float(mobile.high_p)
    elif nf.get("high_p") and float(nf["high_p"]) > 0:
        h = float(nf["high_p"])
    if mobile.low_p and mobile.low_p > 0:
        l = float(mobile.low_p)
    elif nf.get("low_p") and float(nf["low_p"]) > 0:
        l = float(nf["low_p"])

    pc, d, dp = _kr_reconcile_previous_close(
        c, pc, yahoo_daily_prev_close, chart_meta_pc
    )

    if mobile.stock_name:
        name = str(mobile.stock_name).strip()
    elif nf.get("name"):
        name = str(nf["name"]).strip()
    if mobile.exchange_kor:
        if "코스닥" in mobile.exchange_kor:
            exch = "KOSDAQ"
        elif "코스피" in mobile.exchange_kor:
            exch = "KOSPI"
    el = nf.get("exchange_label")
    if isinstance(el, str) and el.strip():
        if "코스닥" in el:
            exch = "KOSDAQ"
        elif "코스피" in el:
            exch = "KOSPI"

    if mobile.market_cap_millions and mobile.market_cap_millions > 0 and mcap_millions_krw <= 0:
        mcap_millions_krw = float(mobile.market_cap_millions)
    if nf.get("market_cap_millions_krw") and float(nf["market_cap_millions_krw"]) > 0:
        mnv = float(nf["market_cap_millions_krw"])
        if mcap_millions_krw <= 0:
            mcap_millions_krw = mnv
    if mobile.shares_outstanding and mobile.shares_outstanding > 0:
        if not shares_out or shares_out <= 0:
            shares_out = float(mobile.shares_outstanding)
    if nf.get("shares_outstanding") and float(nf["shares_outstanding"]) > 0:
        so = float(nf["shares_outstanding"])
        if not shares_out or shares_out <= 0:
            shares_out = so

    desc_s = (mobile.description or "").strip()
    if not desc_s and nf.get("company_overview"):
        desc_s = str(nf["company_overview"]).strip()

    kr_ic = mobile.industry_code
    kr_sector = infer_kr_sector_key(kr_ic, str(name), desc_s)

    profile = {
        "country": "KR",
        "currency": "KRW",
        "exchange": exch,
        "finnhubIndustry": f"KRX/{exch}",
        "ipo": "",
        "logo": "",
        "marketCapitalization": mcap_millions_krw,
        "name": str(name),
        "phone": "",
        "shareOutstanding": shares_out / 1_000_000.0 if shares_out else 0.0,
        "ticker": code,
        "weburl": f"https://finance.naver.com/item/main.naver?code={code}",
        "description": desc_s,
        "krSector": kr_sector,
        "krIndustryCode": kr_ic,
    }

    quote = {
        "c": c,
        "d": d,
        "dp": dp,
        "h": h,
        "l": l,
        "o": o,
        "pc": pc,
        "t": ts,
    }

    financials = {
        "metric": metric,
        "metricType": "kr",
        "series": {},
        "symbol": code,
    }

    merged_news: list[dict[str, Any]] = []
    seen_h: set[str] = set()
    for block in (mobile.news, disclosures, naver.news):
        for n in block:
            h = (n.get("headline") or "").strip()
            if not h or h in seen_h:
                continue
            seen_h.add(h)
            merged_news.append(n)
    merged_news.sort(key=lambda x: -int(x.get("datetime") or 0))
    merged_news = merged_news[:60]
    market_news = fetch_kr_market_news(limit=40)

    return {
        "quote": quote,
        "profile": profile,
        "financials": financials,
        "news": merged_news,
        "marketNews": market_news,
        "recommendations": [],
        "candles": candles,
        "peers": [],
        "loading": False,
        "error": None,
    }


@app.get("/api/yahoo/candles")
def yahoo_candles_endpoint(
    symbol: str = Query(..., min_length=1),
    interval: str = Query("1d"),
    range_param: str = Query("10y"),
):
    sym = symbol.strip().upper()
    if not sym:
        raise HTTPException(400, "symbol required")
    if interval not in {"1d", "1wk", "1mo"}:
        raise HTTPException(400, "interval must be one of: 1d, 1wk, 1mo")
    if range_param not in {"1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "max"}:
        raise HTTPException(400, "unsupported range_param")

    candles = yahoo_candle_from_backend_cache(sym, interval, range_param)
    if not candles:
        raise HTTPException(404, f"Yahoo candles not found for {sym}")
    return candles
