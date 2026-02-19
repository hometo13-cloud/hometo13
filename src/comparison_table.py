"""
2. 비교표 생성: 대원제약 알부민이 경쟁사 대비 우위인 데이터를 강조한 HTML 비교표
"""

import yaml
from pathlib import Path
from typing import Any, Optional

from .competitor_analysis import load_config, collect_competitor_keywords


def _cell(content: str, is_highlight: bool = False, tag: str = "td") -> str:
    cls = ' class="highlight"' if is_highlight else ""
    return f"<{tag}{cls}>{content}</{tag}>"


def build_comparison_html(config: Optional[dict] = None, output_path: Optional[Path] = None) -> str:
    """
    성분, 함량, 흡수율 등 대원제약 우위를 강조한 HTML 비교표 생성.
    """
    if config is None:
        config_path = Path(__file__).resolve().parent.parent / "config" / "albumin_data.yaml"
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

    daewon = config.get("daewon", {})
    competitors = config.get("competitors", [])[:3]
    d_specs = daewon.get("specs", {})

    rows = [
        ("알부민 함량 (1회 기준)", d_specs.get("albumin_content_mg"), "mg", True),
        ("제형", d_specs.get("form", "-"), "", True),
        ("1일 권장 복용", d_specs.get("daily_dose", "-"), "", True),
        ("흡수/원료 특성", d_specs.get("absorption_note", "-"), "", True),
        ("인증/품질", d_specs.get("certification", "-"), "", True),
    ]

    comp_specs_list = [c.get("specs", {}) for c in competitors]
    comp_names = [c.get("name", "경쟁사") for c in competitors]

    header_cells = "".join(f'<th scope="col">{name}</th>' for name in ["구분", "대원제약 알부민"] + comp_names)

    def _value(specs: dict, key: str, suffix: str = "") -> str:
        v = specs.get(key, "-")
        if v is None:
            return "-"
        if key == "albumin_content_mg" and isinstance(v, (int, float)):
            return f"{v} mg"
        return f"{v}{suffix}"

    def _is_better(d_val, c_vals, key: str) -> bool:
        if key != "albumin_content_mg":
            return True  # 대원 우위 강조
        try:
            d = int(d_val) if d_val not in (None, "-") else 0
            for c in c_vals:
                cv = c.get(key)
                if cv is not None and int(cv) < d:
                    return True
        except (TypeError, ValueError):
            pass
        return True

    tbody = ""
    for label, d_val, suffix, highlight in rows:
        spec_key = {
            "알부민 함량 (1회 기준)": "albumin_content_mg",
            "제형": "form",
            "1일 권장 복용": "daily_dose",
            "흡수/원료 특성": "absorption_note",
            "인증/품질": "certification",
        }.get(label, "")
        d_display = _value(d_specs, spec_key if spec_key else None, suffix) if spec_key else f"{d_val}{suffix}"
        cells = [
            _cell(label, False, "th"),
            _cell(d_display, highlight),
        ]
        for i, cs in enumerate(comp_specs_list):
            c_display = _value(cs, spec_key, "") if spec_key else "-"
            cells.append(_cell(c_display, False))
        tbody += f"<tr>{''.join(cells)}</tr>\n"

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>알부민 제품 비교 - 대원제약</title>
  <style>
    table {{ border-collapse: collapse; width: 100%; max-width: 900px; margin: 1rem auto; font-size: 14px; }}
    th, td {{ border: 1px solid #ddd; padding: 10px 12px; text-align: left; }}
    th {{ background: #2c3e50; color: #fff; }}
    td.highlight {{ background: #e8f5e9; font-weight: 600; }}
    tr:nth-child(even) {{ background: #f9f9f9; }}
    tr:hover {{ background: #f0f7ff; }}
    .caption {{ text-align: center; margin: 1rem; font-weight: 600; }}
  </style>
</head>
<body>
  <p class="caption">대원제약 알부민 vs 시장 주요 알부민 제품 비교표 (함량·흡수율·성분 강조)</p>
  <table>
    <thead><tr>{header_cells}</tr></thead>
    <tbody>
{tbody}
    </tbody>
  </table>
</body>
</html>"""

    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")

    return html


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "output" / "albumin_comparison.html"
    build_comparison_html(output_path=out)
    print("비교표 저장:", out)
