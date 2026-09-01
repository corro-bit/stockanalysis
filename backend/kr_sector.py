"""
네이버 모바일 integration `industryCode` → 거시 뉴스 감성에 쓰는 거친 섹터 키.
미매핑 코드는 종목명·기업개요 키워드로 보조 추론 후 `general`.
"""
from __future__ import annotations

import re
from typing import Any

# 샘플링 기반 매핑(네이버 업종 코드). 미포함 코드는 휴리스틱 → general
NAVER_INDUSTRY_TO_SECTOR: dict[int, str] = {
    278: "semiconductor",  # 삼성전자, SK하이닉스 등 반도체
    301: "financial_banking",  # 시중은행
    330: "financial_insurance",  # 손·생보 등
    300: "technology",  # IT/플랫폼
    333: "telecom",  # 통신
    283: "battery",  # 2차전지 등
    261: "bio_pharma",  # 바이오·제약
    270: "auto",  # 완성차
    276: "electronics",  # 지주·전자 복합(예: LG 계열)
    291: "shipbuilding",  # 조선·해양
    299: "machinery",  # 기계·중공업
    313: "energy",  # 정유·에너지
    273: "auto",  # 자동차 부품 등
    272: "chemical",  # 화학
    307: "electronics",  # 가전·전자(예: LG전자)
    282: "electronics",  # 전자부품
    322: "consumer_staples",  # 식음료 등
    323: "consumer_staples",
    312: "retail",
    284: "logistics",
    325: "construction",
    326: "media",
}

_NAME_HINTS: list[tuple[str, str]] = [
    (r"(은행|증권|금융지주|캐피탈)", "financial_banking"),
    (r"(손해보험|생명보험|화재보험|보험)", "financial_insurance"),
    (r"(반도체|메모리|시스템\s*반도체|파운드리)", "semiconductor"),
    (r"(바이오|제약|셀트|의약)", "bio_pharma"),
    (r"(자동차|모터|완성차)", "auto"),
    (r"(조선|해양|엔진)", "shipbuilding"),
    (r"(2차전지|배터리)", "battery"),
    (r"(정유|석유화학|에너지)", "energy"),
    (r"(통신|텔레콤)", "telecom"),
    (r"(건설|이엔지)", "construction"),
    (r"(철강|제철)", "steel"),
    (r"(화학|케미칼)", "chemical"),
    (r"(유통|마트|백화점)", "retail"),
    (r"(전력|가스|발전)", "utilities"),
    (r"(기계|중공업|플랜트)", "machinery"),
    (r"(소프트|인터넷|플랫폼)", "technology"),
]


def infer_kr_sector_key(industry_code: int | None, stock_name: str, description: str) -> str:
    if industry_code is not None:
        mapped = NAVER_INDUSTRY_TO_SECTOR.get(int(industry_code))
        if mapped:
            return mapped
    blob = f"{stock_name or ''} {description or ''}"
    for pat, sec in _NAME_HINTS:
        if re.search(pat, blob, re.I):
            return sec
    return "general"


def sector_from_mobile(mobile: Any) -> tuple[str, int | None]:
    """NaverMobileEnrichment 또는 유사 객체에서 (sector_key, industry_code)."""
    code = getattr(mobile, "industry_code", None)
    if code is not None:
        try:
            ic = int(code)
        except (TypeError, ValueError):
            ic = None
    else:
        ic = None
    name = str(getattr(mobile, "stock_name", None) or "")
    desc = str(getattr(mobile, "description", None) or "")
    return infer_kr_sector_key(ic, name, desc), ic
