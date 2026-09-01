"""
네이버 모바일/폴링 공개 JSON API — HTML·Jina 없이 시총·밸류·시세·종목 뉴스·리서치 수집.
`/api/news/stock/{code}` 로 일반 뉴스를 가져오며, PC 증권 페이지 차단 시에도 동작하는 1차 소스.
"""
from __future__ import annotations

import html as html_lib
import re
from dataclasses import dataclass, field
from datetime import datetime
import time
from typing import Any

import requests

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
REF_M = "https://m.stock.naver.com/"
REF_PC = "https://finance.naver.com/"


def _headers_m() -> dict[str, str]:
    return {
        "User-Agent": UA,
        "Accept": "application/json",
        "Referer": REF_M,
    }


def _headers_poll() -> dict[str, str]:
    return {
        "User-Agent": UA,
        "Accept": "application/json",
        "Referer": REF_PC,
    }


def _to_int(x: Any) -> int | None:
    if x is None:
        return None
    try:
        v = int(float(str(x).replace(",", "")))
        return v
    except (TypeError, ValueError):
        return None


def _float_from_kr_ratio(s: str | None) -> float | None:
    if not s:
        return None
    m = re.search(r"([0-9]+\.?[0-9]*)", str(s).replace(",", ""))
    if not m:
        return None
    try:
        v = float(m.group(1))
        return v if v == v and v >= 0 else None
    except ValueError:
        return None


def _parse_jo_eok_millions(s: str | None) -> float | None:
    """시가총액 문자열 → profile.marketCapitalization 단위(백만 KRW)."""
    if not s:
        return None
    t = str(s).replace(",", "")
    jo = 0.0
    eok = 0.0
    mj = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*조", t)
    if mj:
        jo = float(mj.group(1))
    me = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*억", t)
    if me:
        eok = float(me.group(1))
    if jo <= 0 and eok <= 0:
        return None
    return jo * 1_000_000.0 + eok * 100.0


@dataclass
class NaverMobileEnrichment:
    market_cap_krw: float | None = None
    market_cap_millions: float | None = None
    shares_outstanding: float | None = None
    close: float | None = None
    previous_close: float | None = None
    open_p: float | None = None
    high_p: float | None = None
    low_p: float | None = None
    pe: float | None = None
    pb: float | None = None
    dividend_yield_pct: float | None = None
    stock_name: str | None = None
    exchange_kor: str | None = None
    description: str | None = None
    # 네이버 모바일 integration industryCode — 거시 뉴스·섹터 감성용
    industry_code: int | None = None
    news: list[dict[str, Any]] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)


def _fetch_polling(code: str) -> dict[str, Any] | None:
    url = f"https://polling.finance.naver.com/api/realtime/domestic/stock/{code}"
    try:
        r = requests.get(url, headers=_headers_poll(), timeout=20)
        if r.status_code != 200:
            return None
        js = r.json()
        rows = js.get("datas") or []
        return rows[0] if rows else None
    except Exception:
        return None


def _fetch_integration(code: str) -> dict[str, Any] | None:
    url = f"https://m.stock.naver.com/api/stock/{code}/integration"
    try:
        r = requests.get(url, headers=_headers_m(), timeout=20)
        if r.status_code != 200:
            return None
        return r.json()
    except Exception:
        return None


def _parse_naver_news_datetime(s: str | None) -> int:
    """모바일 API datetime 문자열(YYYYMMDDHHmm 등) → Unix 초."""
    if not s or not isinstance(s, str):
        return int(datetime.now().timestamp())
    d = s.strip()
    if len(d) >= 12 and d[:12].isdigit():
        try:
            return int(datetime.strptime(d[:12], "%Y%m%d%H%M").timestamp())
        except ValueError:
            pass
    if len(d) >= 8 and d[:8].isdigit():
        try:
            return int(datetime.strptime(d[:8], "%Y%m%d").timestamp())
        except ValueError:
            pass
    return int(datetime.now().timestamp())


def _strip_news_body(raw: str | None) -> str:
    if not raw:
        return ""
    t = html_lib.unescape(str(raw))
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:500] if len(t) > 500 else t


def _flatten_naver_news_json(js: Any) -> list[dict[str, Any]]:
    """API 응답(리스트·단일 객체)에서 기사 dict 목록 추출."""
    raw_items: list[dict[str, Any]] = []
    if isinstance(js, list):
        for block in js:
            if isinstance(block, dict):
                for it in block.get("items") or []:
                    if isinstance(it, dict):
                        raw_items.append(it)
    elif isinstance(js, dict):
        for it in js.get("items") or []:
            if isinstance(it, dict):
                raw_items.append(it)
    return raw_items


def _raw_news_item_to_entry(it: dict[str, Any], c: str) -> dict[str, Any] | None:
    tit = it.get("titleFull") or it.get("title")
    if not tit or not str(tit).strip():
        return None
    title = str(tit).strip()[:200]
    nid = str(it.get("id") or "")
    url_n = str(it.get("mobileNewsUrl") or "").strip()
    if not url_n and it.get("officeId") and it.get("articleId"):
        oid, aid = str(it.get("officeId")), str(it.get("articleId"))
        url_n = f"https://n.news.naver.com/mnews/article/{oid}/{aid}"
    ts = _parse_naver_news_datetime(str(it.get("datetime") or ""))
    office = str(it.get("officeName") or "네이버 뉴스").strip() or "네이버 뉴스"
    body = _strip_news_body(it.get("body"))
    img = str(it.get("imageOriginLink") or "").strip()
    return {
        "category": "company",
        "datetime": ts,
        "headline": title,
        "id": hash((nid, title, ts)) % (10**9),
        "image": img,
        "related": c,
        "source": office,
        "summary": body or f"{office} · 네이버 증권",
        "url": url_n or f"https://m.stock.naver.com/domestic/stock/{c}/news",
    }


def fetch_naver_stock_news_api(
    code: str,
    page_size: int = 40,
    max_pages: int = 5,
    max_items: int = 120,
    sleep_between_pages: float = 0.0,
) -> list[dict[str, Any]]:
    """
    네이버 모바일 증권 공개 JSON — PC 스크래핑 없이 종목 뉴스 수집.
    `page` 를 올려 여러 페이지를 이어 붙이고, 헤드라인 기준 중복은 제거한다.

    https://m.stock.naver.com/api/news/stock/{code}?page=&pageSize=
    """
    c = code.strip().zfill(6) if code.strip().isdigit() else code.strip()
    out: list[dict[str, Any]] = []
    seen: set[str] = set()

    for page in range(1, max_pages + 1):
        if len(out) >= max_items:
            break
        if page > 1 and sleep_between_pages and sleep_between_pages > 0:
            time.sleep(sleep_between_pages)
        url = f"https://m.stock.naver.com/api/news/stock/{c}?page={page}&pageSize={page_size}"
        try:
            r = requests.get(url, headers=_headers_m(), timeout=22)
            if r.status_code != 200:
                break
            js = r.json()
        except Exception:
            break

        raw_items = _flatten_naver_news_json(js)
        if not raw_items:
            break

        added = 0
        for it in raw_items:
            if len(out) >= max_items:
                break
            tit = it.get("titleFull") or it.get("title")
            if not tit or not str(tit).strip():
                continue
            title = str(tit).strip()[:200]
            if title in seen:
                continue
            seen.add(title)
            entry = _raw_news_item_to_entry(it, c)
            if entry:
                out.append(entry)
                added += 1

        # 새 기사가 하나도 없으면(전부 중복) 또는 한 페이지에 신규가 없으면 이후도 의미 없음
        if added == 0:
            break

    return out


def _apply_polling(row: dict[str, Any], out: NaverMobileEnrichment) -> None:
    c = _to_int(row.get("closePriceRaw"))
    chg = _to_int(row.get("compareToPreviousClosePriceRaw"))
    if c is not None and c > 0:
        out.close = float(c)
        if chg is not None:
            out.previous_close = float(c - chg)
    o = _to_int(row.get("openPriceRaw"))
    h = _to_int(row.get("highPriceRaw"))
    lo = _to_int(row.get("lowPriceRaw"))
    if o and o > 0:
        out.open_p = float(o)
    if h and h > 0:
        out.high_p = float(h)
    if lo and lo > 0:
        out.low_p = float(lo)
    mvr = _to_int(row.get("marketValueFullRaw"))
    if mvr and mvr > 0:
        out.market_cap_krw = float(mvr)
        out.market_cap_millions = float(mvr) / 1_000_000.0
    if out.market_cap_krw and out.close and out.close > 0:
        out.shares_outstanding = out.market_cap_krw / out.close
    nm = row.get("stockName")
    if isinstance(nm, str) and nm.strip():
        out.stock_name = nm.strip()
    ste = row.get("stockExchangeType") or {}
    if isinstance(ste, dict):
        nk = ste.get("nameKor") or ste.get("name")
        if isinstance(nk, str) and nk.strip():
            out.exchange_kor = nk.strip()


def _total_info_map(integ: dict[str, Any]) -> dict[str, dict[str, Any]]:
    m: dict[str, dict[str, Any]] = {}
    for x in integ.get("totalInfos") or []:
        c = x.get("code")
        if isinstance(c, str):
            m[c] = x
    return m


def _apply_integration(integ: dict[str, Any], out: NaverMobileEnrichment) -> None:
    nm = integ.get("stockName")
    if isinstance(nm, str) and nm.strip() and not out.stock_name:
        out.stock_name = nm.strip()
    desc = integ.get("description")
    if isinstance(desc, str) and len(desc.strip()) > 15:
        out.description = desc.strip()[:2000]

    ic = integ.get("industryCode")
    if ic is not None:
        try:
            out.industry_code = int(ic)
        except (TypeError, ValueError):
            pass

    ti = _total_info_map(integ)
    if out.market_cap_millions is None or out.market_cap_millions <= 0:
        mv = ti.get("marketValue", {}).get("value")
        mm = _parse_jo_eok_millions(str(mv) if mv else "")
        if mm and mm > 0:
            out.market_cap_millions = mm
            out.market_cap_krw = mm * 1_000_000.0

    per_v = ti.get("per", {}).get("value")
    pbr_v = ti.get("pbr", {}).get("value")
    div_v = ti.get("dividendYieldRatio", {}).get("value")
    pe = _float_from_kr_ratio(str(per_v) if per_v else "")
    pb = _float_from_kr_ratio(str(pbr_v) if pbr_v else "")
    if pe is not None and pe > 0:
        out.pe = pe
    if pb is not None and pb > 0:
        out.pb = pb
    if div_v:
        dv = _float_from_kr_ratio(str(div_v).replace("%", " "))
        if dv is not None:
            out.dividend_yield_pct = dv

    if out.shares_outstanding is None and out.market_cap_krw and out.close and out.close > 0:
        out.shares_outstanding = out.market_cap_krw / out.close

    lc = ti.get("lastClosePrice", {}).get("value")
    if lc:
        v = _to_int(str(lc).replace(",", ""))
        if v and v > 0:
            out.previous_close = float(v)

    for r in integ.get("researches") or []:
        if not isinstance(r, dict):
            continue
        nid = r.get("id")
        tit = r.get("tit")
        if tit is None or nid is None:
            continue
        title = str(tit).strip()
        if len(title) < 4:
            continue
        wdt = str(r.get("wdt") or "")
        ts = int(datetime.now().timestamp())
        if len(wdt) >= 8 and wdt.isdigit():
            try:
                ts = int(datetime.strptime(wdt[:8], "%Y%m%d").timestamp())
            except ValueError:
                pass
        url = f"https://finance.naver.com/research/company_read.naver?nid={nid}"
        out.news.append(
            {
                "category": "company",
                "datetime": ts,
                "headline": title[:200],
                "id": hash((nid, title)) % (10**9),
                "image": "",
                "related": integ.get("itemCode") or "",
                "source": "Naver 증권 리서치",
                "summary": f"{r.get('bnm', '')} · {wdt}".strip(" ·"),
                "url": url,
            }
        )


def fetch_naver_mobile_enrichment(code: str) -> NaverMobileEnrichment:
    c = code.strip().zfill(6) if code.strip().isdigit() else code.strip()
    out = NaverMobileEnrichment()

    poll = _fetch_polling(c)
    if poll:
        out.sources.append("polling")
        _apply_polling(poll, out)

    integ = _fetch_integration(c)
    if integ:
        out.sources.append("integration")
        _apply_integration(integ, out)

    api_news = fetch_naver_stock_news_api(c)
    if api_news:
        out.sources.append("news_api")
        # 일반 뉴스를 앞에 두고 리서치·기타는 뒤에 유지 (병합 단계에서 날짜순 정렬됨)
        out.news = api_news + out.news

    return out
