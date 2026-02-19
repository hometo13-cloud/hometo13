#!/usr/bin/env python3
"""
GEO 알부민 프로젝트 메인 실행기
- 1) 경쟁사 분석 (상위 3개 알부민 장단점 키워드)
- 2) 대원제약 우위 강조 HTML 비교표 생성
- 3) AI 크롤러 친화 GEO 마케팅 원고 생성
"""

import sys
from pathlib import Path

# 프로젝트 루트를 path에 추가
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.competitor_analysis import run_competitor_analysis
from src.comparison_table import build_comparison_html
from src.geo_copywriting import build_geo_copy
import yaml


def main():
    config_path = ROOT / "config" / "albumin_data.yaml"
    output_dir = ROOT / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    print("=== 1. 경쟁사 분석 (상위 3개 알부민 장단점 키워드) ===")
    analysis = run_competitor_analysis(config_path)
    for p in analysis["competitors"]:
        print(f"  [{p.name}]")
        print(f"    장점: {', '.join(p.pros)}")
        print(f"    단점: {', '.join(p.cons)}")
    print()

    print("=== 2. HTML 비교표 생성 ===")
    comparison_path = output_dir / "albumin_comparison.html"
    build_comparison_html(config=config, output_path=comparison_path)
    print(f"  저장: {comparison_path}")
    print()

    print("=== 3. GEO 원고 작성 (H2/H3 구조) ===")
    copy_path = output_dir / "geo_albumin_copy.html"
    build_geo_copy(config=config, output_path=copy_path)
    print(f"  저장: {copy_path}")
    print()
    print("완료. output/ 폴더의 HTML 파일을 확인하세요.")


if __name__ == "__main__":
    main()
