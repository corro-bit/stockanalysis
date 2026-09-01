"""
네이버 페이 증권 종목 메인 페이지 보강: Jina Reader + (선택) Scrapling/requests HTML.
전일가·시세·기업개요·시총·뉴스 등 API/Yahoo 공백을 채운다.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from urllib.parse import quote

import requests

from web_fundamentals_fallback import jina_reader_fetch

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def _num(s: str | None) -> float | None:
    if not s:
        return None
    t = s.replace(",", "").replace(" ", "").strip()
    if not t or t == "-":
        return None
    try:
        v = float(t)
        return v if v == v and v > 0 else None
    except ValueError:
        return None


def naver_item_main_url(code: str) -> str:
    c = code.strip().zfill(6) if code.strip().isdigit() else code.strip()
    return f"https://finance.naver.com/item/main.naver?code={c}"


def _try_scrapling_html(url: str) -> str | None:
    try:
        from scrapling.fetchers import Fetcher

        page = Fetcher.get(url, stealthy_headers=True, timeout=45)
        text = getattr(page, "text", None)
        if text and isinstance(text, str) and len(text) > 2000:
            return text
        body = getattr(page, "body", None)
        if body:
            if isinstance(body, bytes):
                return body.decode("utf-8", errors="replace")
            if isinstance(body, str) and len(body) > 2000:
                return body
    except Exception:
        pass
    return None


def _try_requests_html(url: str) -> str | None:
    try:
        r = requests.get(
            url,
            headers={
                "User-Agent": UA,
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
                "Referer": "https://finance.naver.com/",
            },
            timeout=30,
        )
        if r.status_code == 200 and len(r.text) > 2000:
            return r.text
    except Exception:
        pass
    return None


def fetch_naver_page_html(url: str) -> str | None:
    """Scrapling(가능 시) → 일반 requests 순."""
    h = _try_scrapling_html(url)
    if h:
        return h
    return _try_requests_html(url)


def parse_naver_from_plain_text(text: str, code: str) -> dict[str, Any]:
    """Jina text/markdown에서 추출."""
    out: dict[str, Any] = {
        "name": None,
        "exchange_label": None,
        "previous_close": None,
        "current_price": None,
        "open_p": None,
        "high_p": None,
        "low_p": None,
        "market_cap_millions_krw": None,
        "shares_outstanding": None,
        "company_overview": None,
    }
    if not text or len(text) < 80:
        return out

    m = re.search(r"종목명\s+([^\n\r]+?)(?:\n|$)", text)
    if m:
        out["name"] = m.group(1).strip().split()[0:8]
        out["name"] = " ".join(out["name"]).strip()

    m = re.search(r"종목코드\s+" + re.escape(code) + r"\s+([^\n\r]+)", text)
    if m:
        ex = m.group(1).strip()
        if ex and len(ex) < 24:
            out["exchange_label"] = ex.split()[0] if ex.split() else ex

    m = re.search(r"전일가\s+_?([0-9,]+)_?", text)
    if not m:
        m = re.search(r"전일\s+_?([0-9,]+)_?", text)
    if m:
        out["previous_close"] = _num(m.group(1))

    m = re.search(r"현재가\s+_?([0-9,]+)_?", text)
    if m:
        out["current_price"] = _num(m.group(1))
    if out["current_price"] is None:
        m = re.search(r"오늘의시세\s+_?([0-9,]+)_?", text)
        if m:
            out["current_price"] = _num(m.group(1))

    m = re.search(r"시가\s+_?([0-9,]+)_?", text)
    if m:
        out["open_p"] = _num(m.group(1))
    m = re.search(r"고가\s+_?([0-9,]+)_?", text)
    if m:
        out["high_p"] = _num(m.group(1))
    m = re.search(r"저가\s+_?([0-9,]+)_?", text)
    if m:
        out["low_p"] = _num(m.group(1))

    # 시가총액: "1,063조 7,589억" / 단일 억
    m = re.search(
        r"시가총액[^\d]{0,80}?_?([0-9,]+)\s*조\s*([0-9,]*)\s*억",
        text,
        re.I,
    )
    if m:
        jo = _num(m.group(1)) or 0.0
        eok = _num(m.group(2)) or 0.0
        millions = jo * 1_000_000.0 + eok * 100.0
        if millions > 0:
            out["market_cap_millions_krw"] = millions
    else:
        m2 = re.search(
            r"시가총액[^\d]{0,60}?_?([0-9,]+)\s*억",
            text,
            re.I,
        )
        if m2:
            eok = _num(m2.group(1))
            if eok:
                out["market_cap_millions_krw"] = eok * 100.0

    m = re.search(r"상장주식수\s*\|?\s*_?([0-9,]+)_?", text)
    if not m:
        m = re.search(r"상장주식수[^\d]{0,20}([0-9,]{6,})", text)
    if m:
        out["shares_outstanding"] = _num(m.group(1))

    # 기업개요: #### 기업개요 다음 블록
    m = re.search(
        r"(?:기업개요|####\s*기업개요)[^\n]*\n+((?:[^\n#].*\n?){1,12})",
        text,
        re.I,
    )
    if m:
        blob = m.group(1).strip()
        blob = re.sub(r"^[_*\s]+|[_*\s]+$", "", blob)
        blob = re.sub(r"\s+", " ", blob)
        if 20 < len(blob) < 1200:
            out["company_overview"] = blob

    return out


def parse_naver_news_from_text(text: str, code: str, limit: int = 25) -> list[dict[str, Any]]:
    """Jina 마크다운 본문에서 뉴스·공시 헤드라인 후보 추출."""
    items: list[dict[str, Any]] = []
    if not text:
        return items

    # * "제목" … _MM/DD_  또는  * 제목 _MM/DD_
    for m in re.finditer(
        r"^\*\s*(?:[\"'「]([^\"'」]+)[\"'」]|([^_\n\*]{8,120}))\s*[^\d_]*_(\d{1,2}/\d{1,2})_",
        text,
        re.MULTILINE,
    ):
        title = (m.group(1) or m.group(2) or "").strip()
        if not title or len(title) < 6:
            continue
        if title.startswith("http"):
            continue
        d_s = m.group(3)
        try:
            mo, da = d_s.split("/")
            now = datetime.now()
            dt = datetime(now.year, int(mo), int(da))
            if dt > now:
                dt = datetime(now.year - 1, int(mo), int(da))
            ts = int(dt.timestamp())
        except Exception:
            ts = int(datetime.now().timestamp())
        q = quote(title[:80])
        items.append(
            {
                "category": "company",
                "datetime": ts,
                "headline": title[:200],
                "id": hash((title, ts, code)) % (10**9),
                "image": "",
                "related": code,
                "source": "Naver Finance",
                "summary": f"{d_s} · 네이버 증권",
                "url": f"https://search.naver.com/search.naver?where=news&query={q}",
            }
        )
        if len(items) >= limit:
            break

    return items


def parse_naver_from_html(html: str, code: str) -> dict[str, Any]:
    """HTML(Scrapling/requests)에서 보조 추출 — 텍스트 파서가 비었을 때 보강."""
    out: dict[str, Any] = {
        "name": None,
        "exchange_label": None,
        "previous_close": None,
        "current_price": None,
        "open_p": None,
        "high_p": None,
        "low_p": None,
        "market_cap_millions_krw": None,
        "shares_outstanding": None,
        "company_overview": None,
    }
    if not html or len(html) < 2000:
        return out

    def rx(pat: str, group: int = 1) -> str | None:
        m = re.search(pat, html, re.I | re.S)
        return m.group(group).strip() if m else None

    # 전일가 blind + 다음 td/em
    if out["previous_close"] is None:
        v = rx(r'blind">전일가</span>[^<]*</th>\s*<td[^>]*>\s*<em[^>]*>([0-9,]+)</em>')
        if v:
            out["previous_close"] = _num(v)
    if out["previous_close"] is None:
        v = rx(r"전일가[^0-9]{0,40}([0-9,]{2,12})")
        if v:
            out["previous_close"] = _num(v)

    if out["current_price"] is None:
        v = rx(r'blind">오늘</span>[^<]*</span>\s*<em[^>]*>([0-9,]+)</em>')
        if not v:
            v = rx(r"id=\"_nowVal\"[^>]*>([0-9,]+)<")
        if v:
            out["current_price"] = _num(v)

    if out["name"] is None:
        v = rx(r'<h2[^>]*class="wrap_company_h2"[^>]*>\s*<a[^>]*>([^<]+)</a>')
        if not v:
            v = rx(r"<title>([^<]+)\s*:\s*Npay")
        if v:
            out["name"] = v.strip().split(":")[0].strip()

    if out["open_p"] is None:
        for label, key in (
            (r"시가", "open_p"),
            (r"고가", "high_p"),
            (r"저가", "low_p"),
        ):
            v = rx(
                rf'blind">{label}</span>[^<]*</th>\s*<td[^>]*>\s*<em[^>]*>([0-9,]+)</em>'
            )
            if v and key in out:
                out[key] = _num(v)

    if out["market_cap_millions_krw"] is None:
        m = re.search(
            r"시가총액[^0-9]{0,120}?([0-9,]+)\s*조\s*([0-9,]*)\s*억",
            html,
            re.I | re.S,
        )
        if m:
            jo = _num(m.group(1)) or 0.0
            eok = _num(m.group(2)) or 0.0
            tot = jo * 1_000_000.0 + eok * 100.0
            if tot > 0:
                out["market_cap_millions_krw"] = tot

    if out["shares_outstanding"] is None:
        v = rx(r"상장주식수[^0-9]{0,40}([0-9,]{6,})")
        if v:
            out["shares_outstanding"] = _num(v)

    return out


def parse_naver_news_from_html(html: str, code: str, limit: int = 20) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not html:
        return items
    seen: set[str] = set()
    for m in re.finditer(
        r'href="(https?://n\.news\.naver\.com[^"]+)"[^>]*>([^<]{10,200})</a>',
        html,
    ):
        url, title = m.group(1), re.sub(r"\s+", " ", m.group(2).strip())
        if title in seen or "네이버뉴스" in title:
            continue
        seen.add(title)
        items.append(
            {
                "category": "company",
                "datetime": int(datetime.now().timestamp()),
                "headline": title[:200],
                "id": hash((url, title)) % (10**9),
                "image": "",
                "related": code,
                "source": "Naver Finance",
                "summary": "네이버 증권 뉴스",
                "url": url,
            }
        )
        if len(items) >= limit:
            break
    if len(items) < 5:
        for m in re.finditer(
            r'href="(/item/news_read\.naver\?[^"]+)"[^>]*>([^<]{10,200})</a>',
            html,
        ):
            path = m.group(1)
            title = re.sub(r"\s+", " ", m.group(2).strip())
            if title in seen:
                continue
            seen.add(title)
            url = f"https://finance.naver.com{path}"
            items.append(
                {
                    "category": "company",
                    "datetime": int(datetime.now().timestamp()),
                    "headline": title[:200],
                    "id": hash((url, title)) % (10**9),
                    "image": "",
                    "related": code,
                    "source": "Naver Finance",
                    "summary": "네이버 증권",
                    "url": url,
                }
            )
            if len(items) >= limit:
                break
    return items


def _merge_dict(
    base: dict[str, Any],
    patch: dict[str, Any],
) -> None:
    for k, v in patch.items():
        if v is None:
            continue
        if base.get(k) is None:
            base[k] = v


_HTML_OVERRIDES_JINA_PRICE_KEYS = frozenset(
    {
        "previous_close",
        "current_price",
        "open_p",
        "high_p",
        "low_p",
    }
)


def _overwrite_price_fields_from_html(merged: dict[str, Any], hf: dict[str, Any]) -> None:
    """Jina 마크다운이 잘못된 전일가 등을 먼저 넣어도, HTML 파싱이 있으면 가격 필드는 HTML이 우선."""
    for k in _HTML_OVERRIDES_JINA_PRICE_KEYS:
        v = hf.get(k)
        if v is not None:
            merged[k] = v


@dataclass
class NaverEnrichBundle:
    fields: dict[str, Any] = field(default_factory=dict)
    news: list[dict[str, Any]] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)


def enrich_from_naver_finance(code: str) -> NaverEnrichBundle:
    """
    Jina → HTML(Scrapling/requests) 순으로 페이지를 받아 필드·뉴스 병합.
    """
    url = naver_item_main_url(code)
    bundle = NaverEnrichBundle()
    merged: dict[str, Any] = {
        "name": None,
        "exchange_label": None,
        "previous_close": None,
        "current_price": None,
        "open_p": None,
        "high_p": None,
        "low_p": None,
        "market_cap_millions_krw": None,
        "shares_outstanding": None,
        "company_overview": None,
    }
    all_news: list[dict[str, Any]] = []

    jina_text = jina_reader_fetch(url)
    if jina_text:
        bundle.sources.append("jina")
        jf = parse_naver_from_plain_text(jina_text, code)
        _merge_dict(merged, jf)
        all_news.extend(parse_naver_news_from_text(jina_text, code))

    html = fetch_naver_page_html(url)
    hf: dict[str, Any] = {}
    if html:
        bundle.sources.append("html")
        hf = parse_naver_from_html(html, code)
        _merge_dict(merged, hf)
        _overwrite_price_fields_from_html(merged, hf)
        all_news.extend(parse_naver_news_from_html(html, code))

    bundle.fields = merged
    # 중복 헤드라인 제거
    seen_h: set[str] = set()
    uniq: list[dict[str, Any]] = []
    for n in all_news:
        h = n.get("headline") or ""
        if h in seen_h:
            continue
        seen_h.add(h)
        uniq.append(n)
    bundle.news = uniq[:30]
    return bundle


SCRAPLING_FETCHER_AVAILABLE = False
try:
    from scrapling.fetchers import Fetcher as _SF  # noqa: F401

    SCRAPLING_FETCHER_AVAILABLE = True
except Exception:
    pass
