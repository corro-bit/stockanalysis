from __future__ import annotations

try:
    from dotenv_bootstrap import load_repo_dotenv

    load_repo_dotenv()
except ImportError:
    try:
        from backend.dotenv_bootstrap import load_repo_dotenv

        load_repo_dotenv()
    except ImportError:
        pass

import re
from dataclasses import dataclass
from datetime import date, timedelta
from io import StringIO

import pandas as pd
import requests

_ASOF_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def normalize_kr_asof_optional(asof: str | None) -> str | None:
    """If `asof` is YYYY-MM-DD return it; placeholders / garbage → None (use latest snapshot)."""
    if asof is None:
        return None
    s = str(asof).strip()
    if not s or s in ("...", "…", ".") or s.lower() in ("ellipsis", "tbd", "none"):
        return None
    if _ASOF_ISO.fullmatch(s):
        return s
    return None


SECTOR_ORDER = [
    "technology",
    "healthcare",
    "financials",
    "consumer_discretionary",
    "consumer_staples",
    "energy",
    "industrials",
    "materials",
    "real_estate",
    "communication",
    "utilities",
]

SP500_BY_SECTOR_URL = "https://us500.com/sp500-companies-by-sector"
IWB_HOLDINGS_URL = (
    "https://www.ishares.com/us/products/239707/ishares-russell-1000-etf/"
    "?fileType=csv&fileName=IWB_holdings&dataType=fund"
)
KR_STOCK_MASTER_URL = "https://github.com/FinanceData/stock_master/raw/master/stock_master.csv.gz"
KR_MARCAP_URL_TEMPLATE = "https://raw.githubusercontent.com/FinanceData/marcap/master/data/marcap-{year}.parquet"
KOSDAQ_MIN_AVG_AMOUNT_20D = 3_000_000_000
KR_BAD_DEPT_KEYWORDS = ("관리", "투자주의", "환기", "정리매매", "SPAC", "스팩")

US_SECTOR_ALIASES = {
    "information technology": "technology",
    "technology": "technology",
    "health care": "healthcare",
    "healthcare": "healthcare",
    "financials": "financials",
    "financial services": "financials",
    "consumer discretionary": "consumer_discretionary",
    "consumer cyclical": "consumer_discretionary",
    "consumer staples": "consumer_staples",
    "consumer defensive": "consumer_staples",
    "energy": "energy",
    "industrials": "industrials",
    "materials": "materials",
    "basic materials": "materials",
    "real estate": "real_estate",
    "communication services": "communication",
    "communication": "communication",
    "utilities": "utilities",
}

KR_KEYWORD_SECTORS: list[tuple[str, tuple[str, ...]]] = [
    ("technology", ("소프트웨어", "반도체", "전자", "컴퓨터", "통신장비", "전기", "정보", "디스플레이", "기계장비")),
    ("healthcare", ("의약", "제약", "바이오", "의료", "헬스", "동물용")),
    ("financials", ("금융", "은행", "보험", "증권", "신탁", "지주회사", "기타 금융")),
    ("consumer_discretionary", ("자동차", "운송장비", "호텔", "레저", "게임", "오락", "유통", "백화점", "방송", "의복", "섬유")),
    ("consumer_staples", ("식품", "음료", "담배", "화장품", "생활용품", "농업", "어업")),
    ("energy", ("석유", "가스", "에너지", "전력", "연료")),
    ("industrials", ("건설", "조선", "항공", "운수", "창고", "기계", "플랜트", "방산", "금속가공")),
    ("materials", ("화학", "철강", "금속", "비금속", "종이", "목재", "광업", "소재")),
    ("real_estate", ("부동산", "리츠", "임대")),
    ("communication", ("통신", "인터넷", "미디어", "콘텐츠", "출판", "광고")),
    ("utilities", ("전기", "수도", "가스 공급", "증기", "공기업")),
]


@dataclass(frozen=True)
class DynamicUniverse:
    us_by_sector: dict[str, list[str]]
    kr_by_sector: dict[str, list[str]]
    us_tickers: list[str]
    kr_tickers: list[str]
    asof: str | None = None


def _dedupe_keep_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        t = str(item).strip().upper()
        if not t or t in seen:
            continue
        seen.add(t)
        out.append(t)
    return out


def _normalize_us_ticker(symbol: str) -> str:
    # Yahoo Finance uses hyphenated class-share symbols such as BRK-B/BF-B.
    t = str(symbol).strip().upper().replace("/", "-").replace(".", "-")
    # Tables sometimes emit BRKB / BRKA without hyphen.
    if t == "BRKB":
        return "BRK-B"
    if t == "BRKA":
        return "BRK-A"
    return t


def _normalize_us_sector(sector: str) -> str | None:
    key = str(sector).strip().lower()
    return US_SECTOR_ALIASES.get(key)


def _init_sector_map() -> dict[str, list[str]]:
    return {s: [] for s in SECTOR_ORDER}


def _top_by_sector(df: pd.DataFrame, *, sector_col: str, ticker_col: str, rank_col: str | None, top_n: int) -> dict[str, list[str]]:
    out = _init_sector_map()
    work = df.copy()
    work["__sector"] = work[sector_col].map(_normalize_us_sector)
    work["__ticker"] = work[ticker_col].map(_normalize_us_ticker)
    work = work.dropna(subset=["__sector", "__ticker"])
    if rank_col and rank_col in work.columns:
        work["__rank"] = pd.to_numeric(work[rank_col].astype(str).str.replace("%", "", regex=False), errors="coerce")
        work = work.sort_values("__rank", ascending=True)
    for sector in SECTOR_ORDER:
        out[sector] = _dedupe_keep_order(work.loc[work["__sector"] == sector, "__ticker"].tolist())[:top_n]
    return out


def _fetch_sp500_table() -> pd.DataFrame:
    from bs4 import BeautifulSoup

    html = requests.get(SP500_BY_SECTOR_URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"}).text
    soup = BeautifulSoup(html, "html.parser")
    rows: list[dict[str, str]] = []
    for table in soup.find_all("table"):
        headers = [th.get_text(strip=True) for th in table.find_all("th")]
        lower = [h.lower() for h in headers]
        if not {"rank", "ticker", "sector"}.issubset(set(lower)):
            continue
        idx = {h.lower(): i for i, h in enumerate(headers)}
        for tr in table.find_all("tr"):
            cells = [td.get_text(strip=True) for td in tr.find_all("td")]
            if len(cells) < len(headers):
                continue
            rows.append(
                {
                    "Rank": cells[idx["rank"]],
                    "Ticker": cells[idx["ticker"]],
                    "Sector": cells[idx["sector"]],
                }
            )
        break
    if not rows:
        raise RuntimeError("S&P 500 sector table not found")
    return pd.DataFrame(rows)


def _fetch_sp500_top_by_sector(top_n: int) -> dict[str, list[str]]:
    return _top_by_sector(_fetch_sp500_table(), sector_col="Sector", ticker_col="Ticker", rank_col="Rank", top_n=top_n)


def _read_ishares_csv(url: str) -> pd.DataFrame:
    text = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"}).text
    lines = text.splitlines()
    header_idx = None
    for i, line in enumerate(lines):
        if "Ticker" in line and "Sector" in line and "Market Value" in line:
            header_idx = i
            break
    if header_idx is None:
        raise RuntimeError("iShares holdings CSV header not found")
    data_lines = [lines[header_idx]]
    for line in lines[header_idx + 1 :]:
        if not line.startswith('"'):
            break
        data_lines.append(line)
    return pd.read_csv(StringIO("\n".join(data_lines)))


def _fetch_russell1000_top_by_sector(top_n: int, *, exclude_tickers: set[str] | None = None) -> dict[str, list[str]]:
    df = _read_ishares_csv(IWB_HOLDINGS_URL)
    needed = {"Ticker", "Sector", "Market Value"}
    if not needed.issubset(set(df.columns)):
        raise RuntimeError(f"IWB holdings missing columns: {sorted(needed - set(df.columns))}")
    work = df.copy()
    work["Market Value"] = pd.to_numeric(
        work["Market Value"].astype(str).str.replace(",", "", regex=False),
        errors="coerce",
    )
    work = work[work.get("Asset Class", "Equity").astype(str).str.lower().eq("equity")]
    work = work.sort_values("Market Value", ascending=False)
    out = _init_sector_map()
    work["__sector"] = work["Sector"].map(_normalize_us_sector)
    work["__ticker"] = work["Ticker"].map(_normalize_us_ticker)
    if exclude_tickers:
        work = work[~work["__ticker"].isin(exclude_tickers)].copy()
    for sector in SECTOR_ORDER:
        out[sector] = _dedupe_keep_order(work.loc[work["__sector"] == sector, "__ticker"].tolist())[:top_n]
    return out


def build_dynamic_us_sector_tickers(top_n: int = 15) -> dict[str, list[str]]:
    """S&P 500 top N per sector plus Russell 1000 ex-S&P 500 top N per sector."""
    sp500_table = _fetch_sp500_table()
    sp500 = _top_by_sector(sp500_table, sector_col="Sector", ticker_col="Ticker", rank_col="Rank", top_n=top_n)
    sp500_all = set(sp500_table["Ticker"].map(_normalize_us_ticker).dropna().tolist())
    russell = _fetch_russell1000_top_by_sector(top_n, exclude_tickers=sp500_all)
    out = _init_sector_map()
    for sector in SECTOR_ORDER:
        out[sector] = _dedupe_keep_order(sp500.get(sector, []) + russell.get(sector, []))
    return out


def _last_business_date_yyyymmdd(today: date | None = None) -> str:
    d = today or date.today()
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d.strftime("%Y%m%d")


def kr_yyyymmdd_for_pykrx(asof_iso: str | None) -> str:
    iso = normalize_kr_asof_optional(asof_iso)
    if iso:
        return iso.replace("-", "")
    return _last_business_date_yyyymmdd()


def _pick_col_insensitive(df: pd.DataFrame, *candidates: str) -> str | None:
    lower_map = {str(c).lower(): c for c in df.columns}
    for c in candidates:
        if c in df.columns:
            return c
        if c.lower() in lower_map:
            return lower_map[c.lower()]
    return None


def load_kr_cap_frame_pykrx(asof_iso: str | None = None) -> pd.DataFrame:
    """pykrx fallback; tolerates Korean or English column names from the API."""
    from pykrx import stock

    dt = kr_yyyymmdd_for_pykrx(asof_iso)
    frames: list[pd.DataFrame] = []
    for market in ("KOSPI", "KOSDAQ"):
        cap = stock.get_market_cap_by_ticker(dt, market=market)
        if cap is None or (isinstance(cap, pd.DataFrame) and cap.empty):
            continue
        cap = cap.reset_index()
        tcol = _pick_col_insensitive(cap, "티커", "ticker", "ISU_CD", "ISU_SRT_CD") or str(cap.columns[0])
        mcap_c = _pick_col_insensitive(cap, "시가총액", "MKTCAP", "Marcap")
        if not mcap_c:
            raise RuntimeError(
                f"pykrx get_market_cap_by_ticker({dt!r}, {market}) missing mcap column; "
                f"columns={list(cap.columns)}"
            )
        digits = cap[tcol].astype(str).str.strip().str.replace(r"\D", "", regex=True)
        sym = digits.where(digits.str.len() <= 6, digits.str[-6:])
        sym = sym.str.zfill(6)
        frames.append(
            pd.DataFrame(
                {
                    "Symbol": sym,
                    "Market": market,
                    "Dept": "",
                    "__mcap": pd.to_numeric(cap[mcap_c], errors="coerce"),
                    "__avg_amount_20d": pd.NA,
                }
            )
        )
    if not frames:
        raise RuntimeError(f"pykrx returned no market-cap rows for dt={dt!r}")
    return pd.concat(frames, ignore_index=True)


def _fetch_kr_market_cap_frame(asof: str | None = None) -> pd.DataFrame:
    asof_ok = normalize_kr_asof_optional(asof)
    if asof_ok:
        target_year = int(asof_ok[:4])
    else:
        target_year = date.today().year
    last_error: Exception | None = None
    for year in range(target_year, target_year - 3, -1):
        try:
            url = KR_MARCAP_URL_TEMPLATE.format(year=year)
            df = pd.read_parquet(url)
            df["Code"] = df["Code"].astype(str)
            df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
            if df.empty:
                continue
            if asof_ok:
                cutoff = pd.to_datetime(asof_ok)
                df = df[df["Date"] <= cutoff]
            latest = df["Date"].max()
            recent_dates = sorted(pd.unique(df.loc[df["Date"] <= latest, "Date"].dropna()))[-20:]
            recent = df[df["Date"].isin(recent_dates)].copy()
            avg_amount = (
                recent.assign(__amount=pd.to_numeric(recent.get("Amount"), errors="coerce"))
                .groupby("Code", dropna=False)["__amount"]
                .mean()
                .rename("__avg_amount_20d")
            )
            out = df[df["Date"] == latest].copy()
            out["Symbol"] = out["Code"].astype(str).str.zfill(6)
            out["__mcap"] = pd.to_numeric(out["Marcap"], errors="coerce")
            out = out.join(avg_amount, on="Code")
            if "Dept" not in out.columns:
                out["Dept"] = ""
            return out[["Symbol", "Market", "Dept", "__mcap", "__avg_amount_20d"]].dropna(
                subset=["Symbol", "Market", "__mcap"]
            )
        except Exception as exc:
            last_error = exc
            continue
    raise RuntimeError(f"Failed to load FinanceData marcap data: {last_error}")


def _classify_kr_sector(row: pd.Series) -> str | None:
    text = " ".join(
        str(row.get(c, ""))
        for c in ("Industry", "Sector", "Industy_name", "Name")
        if pd.notna(row.get(c, ""))
    )
    for sector, keywords in KR_KEYWORD_SECTORS:
        if any(k in text for k in keywords):
            return sector
    return None


def _filter_kosdaq_quality(cap: pd.DataFrame) -> pd.DataFrame:
    out = cap.copy()
    dept = out.get("Dept", "").astype(str)
    bad_dept = dept.apply(lambda x: any(keyword in x for keyword in KR_BAD_DEPT_KEYWORDS))
    amount_ok = pd.to_numeric(out.get("__avg_amount_20d"), errors="coerce").fillna(0.0) >= KOSDAQ_MIN_AVG_AMOUNT_20D
    return out[amount_ok & ~bad_dept].copy()


def build_dynamic_kr_sector_tickers(top_n: int = 15, asof: str | None = None) -> dict[str, list[str]]:
    """KOSPI top N per mapped sector plus KOSDAQ top N per mapped sector."""
    master = pd.read_csv(KR_STOCK_MASTER_URL, dtype={"Symbol": str, "Industy_code": str})
    master = master[master["Listing"].astype(str).str.lower().eq("true")].copy()
    master["Symbol"] = master["Symbol"].astype(str).str.zfill(6)
    master["__sector"] = master.apply(_classify_kr_sector, axis=1)

    cap_all: pd.DataFrame
    try:
        cap_all = _fetch_kr_market_cap_frame(asof=asof)
    except Exception:
        cap_all = load_kr_cap_frame_pykrx(asof)

    out = _init_sector_map()
    for market, suffix in (("KOSPI", ".KS"), ("KOSDAQ", ".KQ")):
        cap = cap_all[cap_all["Market"].astype(str).str.upper().eq(market)].copy()
        cap = cap.merge(master[["Symbol", "__sector"]], on="Symbol", how="left")
        if market == "KOSDAQ":
            cap = _filter_kosdaq_quality(cap)
        cap = cap.dropna(subset=["__sector", "__mcap"]).sort_values("__mcap", ascending=False)
        for sector in SECTOR_ORDER:
            picks = [f"{code}{suffix}" for code in cap.loc[cap["__sector"] == sector, "Symbol"].tolist()[:top_n]]
            out[sector].extend(picks)

    for sector in SECTOR_ORDER:
        out[sector] = _dedupe_keep_order(out[sector])
    return out


def flatten_sector_tickers(sector_map: dict[str, list[str]]) -> list[str]:
    out: list[str] = []
    for sector in SECTOR_ORDER:
        out.extend(sector_map.get(sector, []))
    return _dedupe_keep_order(out)


def build_dynamic_universe(top_n: int = 15, asof: str | None = None) -> DynamicUniverse:
    us = build_dynamic_us_sector_tickers(top_n=top_n)
    kr = build_dynamic_kr_sector_tickers(top_n=top_n, asof=asof)
    return DynamicUniverse(
        us_by_sector=us,
        kr_by_sector=kr,
        us_tickers=flatten_sector_tickers(us),
        kr_tickers=flatten_sector_tickers(kr),
        asof=asof,
    )

