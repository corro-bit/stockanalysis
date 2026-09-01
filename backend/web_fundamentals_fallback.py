"""
US/KR 공통: r.jina.ai Reader로 Google Finance·Yahoo·네이버 페이지를 텍스트로 받아
시가총액, P/E, P/B, EV/EBITDA 등 공백 필드를 보완한다.
"""
from __future__ import annotations

import re
from typing import Any, Literal

import requests

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
JINA_PREFIX = "https://r.jina.ai/"


def jina_reader_fetch(url: str) -> str | None:
    try:
        ju = JINA_PREFIX + url
        r = requests.get(
            ju,
            headers={"User-Agent": UA, "X-Return-Format": "text"},
            timeout=90,
        )
        if r.status_code != 200:
            return None
        return r.text
    except Exception:
        return None


def _fpat(text: str, patterns: list[str]) -> float | None:
    for pat in patterns:
        m = re.search(pat, text, re.I | re.M)
        if m:
            try:
                raw = m.group(1).replace(",", "").replace(" ", "").replace("−", "-")
                if raw in ("", "-"):
                    continue
                return float(raw)
            except ValueError:
                continue
    return None


def parse_market_cap_millions(text: str, market: Literal["US", "KR"]) -> float | None:
    """
    profile.marketCapitalization 단위와 동일하게 반환.
    US: 백만 USD, KR: 백만 KRW.
    """
    if not text:
        return None
    if market == "KR":
        m = re.search(
            r"(?:시가총액|Market\s*cap)[^0-9\-]{0,40}([0-9,.]+)\s*조",
            text,
            re.I,
        )
        if m:
            jo = float(m.group(1).replace(",", ""))
            if jo > 0:
                return jo * 1_000_000.0
        m2 = re.search(
            r"(?:시가총액|Market\s*cap)[^0-9\-]{0,40}([0-9,.]+)\s*억",
            text,
            re.I,
        )
        if m2:
            eok = float(m2.group(1).replace(",", ""))
            if eok > 0:
                return eok * 100.0
    else:
        m = re.search(
            r"Market\s*cap[^0-9]{0,40}\$\s*([0-9,.]+)\s*([TBM])?",
            text,
            re.I,
        )
        if m:
            return _usd_suffix_to_millions_usd(
                float(m.group(1).replace(",", "")),
                (m.group(2) or "").upper(),
            )
        m2 = re.search(
            r"Market\s*cap[^0-9]{0,40}([0-9,.]+)\s*(trillion|billion|million|T|B|M)\b",
            text,
            re.I,
        )
        if m2:
            suf = m2.group(2).upper()
            mult = 1.0
            if suf in ("T", "TRILLION"):
                mult = 1_000_000.0
            elif suf in ("B", "BILLION"):
                mult = 1000.0
            elif suf in ("M", "MILLION"):
                mult = 1.0
            return float(m2.group(1).replace(",", "")) * mult
    return None


def _usd_suffix_to_millions_usd(val: float, suffix: str) -> float | None:
    if val <= 0:
        return None
    if suffix == "T":
        return val * 1_000_000.0
    if suffix == "B":
        return val * 1000.0
    if suffix == "M":
        return val
    if not suffix and val > 0:
        return val * 1000.0
    return None


def parse_valuation_from_text(text: str) -> dict[str, float | None]:
    out: dict[str, float | None] = {
        "peNormalizedAnnual": None,
        "pbAnnual": None,
        "psAnnual": None,
        "currentEv/ebitdaAnnual": None,
        "dividendYieldIndicatedAnnual": None,
    }
    if not text:
        return out

    out["peNormalizedAnnual"] = _fpat(
        text,
        [
            r"(?:P/E|PER|주가수익비율)\s*[:：]?\s*([0-9]+\.?[0-9]*)",
            r"Trailing\s+P/E\s*[:：]?\s*([0-9]+\.?[0-9]*)",
            r"PE\s*ratio\s*[:：]?\s*([0-9]+\.?[0-9]*)",
            r"Forward\s+P/E\s*[:：]?\s*([0-9]+\.?[0-9]*)",
        ],
    )
    out["pbAnnual"] = _fpat(
        text,
        [
            r"(?:P/B|PBR|주가순자산비율)\s*[:：]?\s*([0-9]+\.?[0-9]*)",
            r"Price[/ ]Book\s*[:：]?\s*([0-9]+\.?[0-9]*)",
        ],
    )
    out["psAnnual"] = _fpat(
        text,
        [
            r"(?:P/S|PSR|주가매출비율)\s*[:：]?\s*([0-9]+\.?[0-9]*)",
            r"Price[/ ]Sales\s*[:：]?\s*([0-9]+\.?[0-9]*)",
        ],
    )
    out["currentEv/ebitdaAnnual"] = _fpat(
        text,
        [
            r"(?:EV[/ ]EBITDA|기업가치\s*/\s*EBITDA)\s*[:：]?\s*([0-9]+\.?[0-9]*)",
            r"Enterprise\s+value\s*/\s*EBITDA\s*[:：]?\s*([0-9]+\.?[0-9]*)",
        ],
    )
    out["dividendYieldIndicatedAnnual"] = _fpat(
        text,
        [
            r"(?:배당\s*수익률|Dividend\s*yield)\s*[:：]?\s*([0-9]+\.?[0-9]*)\s*%",
            r"배당수익률\s*([0-9]+\.?[0-9]*)\s*%",
        ],
    )
    return out


def _google_suffix_us(exchange: str | None) -> str:
    if not exchange:
        return "NASDAQ"
    e = exchange.upper().replace(" ", "")
    if "NASDAQ" in e or "NMS" in e:
        return "NASDAQ"
    if "NYSE" in e and "ARCA" not in e:
        return "NYSE"
    if "ARCA" in e or "NYSEARCA" in e:
        return "NYSEARCA"
    if "AMEX" in e or "NYSEMKT" in e or "AMERICAN" in e:
        return "AMEX"
    if "OTC" in e or "PINK" in e:
        return "OTCMKTS"
    if "LSE" in e:
        return "LON"
    return "NASDAQ"


def _urls_for_scrape(
    market: Literal["US", "KR"],
    ticker: str,
    yahoo_symbol: str | None,
    exchange: str | None,
) -> list[str]:
    urls: list[str] = []
    y = (yahoo_symbol or ticker).strip()
    if market == "KR":
        raw = ticker.replace(".KS", "").replace(".KQ", "").strip()
        code = raw.zfill(6) if raw.isdigit() else raw
        ys = y
        if "." not in ys:
            if exchange and "KOSDAQ" in str(exchange).upper():
                ys = f"{code}.KQ"
            else:
                ys = f"{code}.KS"
        suf = "KOSDAQ" if ".KQ" in ys.upper() else "KRX"
        # 네이버 증권 우선 (국내 시총·밸류 정확도), 야후 보조, 구글은 최후
        urls.append(f"https://finance.naver.com/item/main.naver?code={code}")
        urls.append(f"https://finance.yahoo.com/quote/{ys}")
        urls.append(f"https://www.google.com/finance/quote/{code}:{suf}")
    else:
        suf = _google_suffix_us(exchange)
        urls.append(f"https://www.google.com/finance/quote/{ticker}:{suf}")
        urls.append(f"https://finance.yahoo.com/quote/{y}")
    return urls


def scrape_web_fundamentals_fallback(
    *,
    market: Literal["US", "KR"],
    ticker: str,
    yahoo_symbol: str | None = None,
    exchange: str | None = None,
) -> tuple[dict[str, float | None], float | None]:
    """
    (metric에 넣을 부분 필드, profile.marketCapitalization 보정값)
    보정값 단위: US 백만 USD / KR 백만 KRW.
    """
    metric: dict[str, float | None] = {
        "peNormalizedAnnual": None,
        "pbAnnual": None,
        "psAnnual": None,
        "currentEv/ebitdaAnnual": None,
        "dividendYieldIndicatedAnnual": None,
    }
    mcap_millions: float | None = None

    for url in _urls_for_scrape(market, ticker, yahoo_symbol, exchange):
        body = jina_reader_fetch(url)
        if not body:
            continue
        mcap = parse_market_cap_millions(body, market)
        if mcap is not None and mcap > 0:
            mcap_millions = mcap
        vals = parse_valuation_from_text(body)
        for k, v in vals.items():
            if v is not None and metric.get(k) is None:
                metric[k] = v
        if mcap_millions and sum(1 for v in metric.values() if v is not None) >= 3:
            break

    return metric, mcap_millions


def merge_metric_patch(dst: dict[str, Any], patch: dict[str, float | None]) -> None:
    for k, v in patch.items():
        if v is None or v != v:
            continue
        if dst.get(k) is None:
            dst[k] = v
