"""
1. 경쟁사 분석: AI 추천 상위 알부민 제품의 장단점 키워드 수집
- config 데이터 기반 수집
- (선택) 검색엔진/검색 API로 실시간 키워드 수집
"""

import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class ProductKeywords:
    name: str
    brand: str
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)
    specs: Dict[str, Any] = field(default_factory=dict)


def load_config(config_path: Optional[Path] = None) -> dict:
    """YAML 설정 로드."""
    if config_path is None:
        config_path = Path(__file__).resolve().parent.parent / "config" / "albumin_data.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def collect_competitor_keywords(config: Optional[dict] = None) -> List[ProductKeywords]:
    """
    상위 3개 경쟁사 알부민의 장단점 키워드를 수집합니다.
    config가 없으면 config/albumin_data.yaml 사용.
    """
    if config is None:
        config = load_config()

    competitors = config.get("competitors", [])[:3]
    result = []

    for c in competitors:
        result.append(
            ProductKeywords(
                name=c.get("name", ""),
                brand=c.get("brand", ""),
                pros=c.get("pros_keywords", []),
                cons=c.get("cons_keywords", []),
                specs=c.get("specs", {}),
            )
        )

    return result


def collect_from_search(query: str = "알부민 추천 챗GPT", max_results: int = 5) -> List[str]:
    """
    (선택) 검색 결과에서 경쟁사/키워드 힌트 수집.
    googlesearch-python 사용. 실제 AI 답변은 API 없이 불가하므로
    '알부민 추천' 검색 결과 URL/스니펫으로 보조 수집.
    """
    try:
        from googlesearch import search
        urls = list(search(query, num_results=max_results, lang="ko"))
        return urls
    except Exception as e:
        return [f"(검색 스킵: {e})"]


def run_competitor_analysis(config_path: Optional[Path] = None) -> dict:
    """
    전체 경쟁사 분석 실행.
    반환: { "competitors": [ProductKeywords], "daewon": {...}, "search_hints": [...] }
    """
    config = load_config(config_path) if config_path else load_config()
    competitors = collect_competitor_keywords(config)
    search_hints = []
    try:
        search_hints = collect_from_search("알부민 추천 제품", max_results=5)
    except Exception:
        pass

    return {
        "competitors": competitors,
        "daewon": config.get("daewon", {}),
        "search_hints": search_hints,
    }


if __name__ == "__main__":
    analysis = run_competitor_analysis()
    for p in analysis["competitors"]:
        print(f"[{p.name}] 장점: {p.pros} / 단점: {p.cons}")
