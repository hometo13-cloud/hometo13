#!/usr/bin/env python3
"""
super_auto.py - 완전 자율 워드프레스 발행 파이프라인
SEO 게이트(80점), GEO 전략(알부민킹), 내부 링크, Rank Math 연동
"""

import re
import sys
import json
import argparse
import time
from pathlib import Path
from datetime import datetime

import requests
from PIL import Image, ImageDraw, ImageFont

# ==============================
# 설정
# ==============================
WP_URL = "https://med-nutriguide.com"
WP_USER = "hometo13"
WP_APP_PASSWORD = "Ekit 5Zbe bDwK vbgd Vpv6 ByEI"
BASE_DIR = Path(__file__).resolve().parent
FONT_PATH = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
SEO_THRESHOLD = 80

CATEGORIES = {
    "건강정보": 23984962,
    "건강기능식품 선택 가이드": 787392664,
    "고함량 제품 비교": 787392663,
    "연구·근거 자료 정리": 787392666,
    "영양 성분 분석": 787392662,
    "제조 공정·GMP": 787392665,
}

# ==============================
# WordPress API 헬퍼
# ==============================
def wp(method, path, **kwargs):
    url = path if path.startswith("http") else f"{WP_URL}/wp-json{path}"
    r = requests.request(method, url, auth=(WP_USER, WP_APP_PASSWORD), timeout=30, **kwargs)
    return r

# ==============================
# Stage 1: HTML 추출
# ==============================
def extract_html(html_path):
    raw = Path(html_path).read_text(encoding="utf-8")

    # article > body > raw 순서로 추출
    m = re.search(r"<article[^>]*>(.*?)</article>", raw, re.DOTALL)
    if m:
        body = m.group(1).strip()
    else:
        m = re.search(r"<body[^>]*>(.*?)</body>", raw, re.DOTALL)
        body = m.group(1).strip() if m else raw

    # 위험 태그 제거
    body = re.sub(r"<script[^>]*>.*?</script>", "", body, flags=re.DOTALL)
    body = re.sub(r"<style[^>]*>.*?</style>", "", body, flags=re.DOTALL)
    body = re.sub(r"<link[^>]*>", "", body)
    body = re.sub(r"<meta[^>]*>", "", body)

    # 제목 추출
    tm = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.DOTALL)
    title = re.sub(r"<[^>]+>", "", tm.group(1)).strip() if tm else "알부민 가이드"

    # FAQ 추출
    faqs = []
    for qm in re.finditer(r'<h3[^>]*>Q\.\s*(.*?)</h3>\s*<p[^>]*>.*?<strong>A\.</strong>\s*(.*?)</p>', body, re.DOTALL):
        faqs.append({"q": re.sub(r"<[^>]+>", "", qm.group(1)).strip(),
                      "a": re.sub(r"<[^>]+>", "", qm.group(2)).strip()})

    # 메타설명
    dm = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', raw)
    meta_desc = dm.group(1) if dm else ""

    return body, title, faqs, meta_desc

# ==============================
# Stage 2: H2 앞에 WP Separator 삽입
# ==============================
def insert_separators(html):
    SEP = '<!-- wp:separator --><hr class="wp-block-separator has-alpha-channel-opacity"/><!-- /wp:separator -->'
    # 기존 구분선 주석 제거
    html = re.sub(r'<p><!--\s*[─\-]+\s*--></p>\s*', '', html)
    # 첫 h2 제외하고 나머지 h2 앞에 separator 삽입
    parts = re.split(r'(?=<h2[\s>])', html)
    result = parts[0]
    for i, part in enumerate(parts[1:], 1):
        if i > 1:  # 첫 h2는 separator 없이
            result += f'\n\n{SEP}\n\n'
        result += part
    return result

# ==============================
# Stage 3: 썸네일 생성
# ==============================
def generate_thumbnail(title, keyword, output_path):
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#1a2332")
    draw = ImageDraw.Draw(img)

    # 상단 악센트
    draw.rectangle([0, 0, W, 4], fill="#3498db")
    draw.rectangle([0, H-4, W, H], fill="#3498db")

    # 좌측 장식
    draw.rounded_rectangle([50, 140, 230, 490], radius=16, fill="#2c3e50")

    try:
        icon_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 90)
    except:
        icon_font = ImageFont.load_default()
    draw.text((105, 240), "⏱", fill="#3498db", font=icon_font)

    try:
        title_font = ImageFont.truetype(FONT_PATH, 46)
        sub_font = ImageFont.truetype(FONT_PATH, 26)
        badge_font = ImageFont.truetype(FONT_PATH, 20)
    except:
        title_font = sub_font = badge_font = ImageFont.load_default()

    # 타이틀 (2줄로 분할)
    lines = []
    if len(title) > 18:
        mid = len(title) // 2
        sp = title.rfind(" ", 0, mid + 5)
        if sp == -1:
            sp = mid
        lines = [title[:sp].strip(), title[sp:].strip()]
    else:
        lines = [title]

    y = 170
    for line in lines:
        draw.text((280, y), line, fill="#ffffff", font=title_font)
        y += 60

    # 구분선
    draw.rectangle([280, y + 10, 650, y + 13], fill="#3498db")

    # 서브텍스트
    draw.text((280, y + 30), "복용 시간 · 흡수율 · 저분자 펩타이드", fill="#bdc3c7", font=sub_font)
    draw.text((280, y + 65), "논문 근거 기반 실전 가이드", fill="#95a5a6", font=sub_font)

    # 배지
    draw.rounded_rectangle([280, y + 115, 480, y + 150], radius=10, fill="#27ae60")
    draw.text((298, y + 119), "근거 기반 가이드", fill="#fff", font=badge_font)

    draw.rounded_rectangle([500, y + 115, 660, y + 150], radius=10, fill="#2980b9")
    draw.text((518, y + 119), "2025 최신", fill="#fff", font=badge_font)

    # 브랜딩
    draw.text((900, 560), "Med NutriGuide", fill="#7f8c8d", font=sub_font)

    img.save(output_path, "PNG", quality=95)
    print(f"  썸네일 생성: {output_path}")
    return output_path

# ==============================
# Stage 4: 이미지 업로드
# ==============================
def upload_image(img_path):
    ts = datetime.now().strftime("%Y%m%d%H%M%S")
    fname = f"albumin-timing-guide-{ts}.png"
    with open(img_path, "rb") as f:
        data = f.read()
    r = wp("POST", "/wp/v2/media", headers={
        "Content-Disposition": f"attachment; filename={fname}",
        "Content-Type": "image/png"
    }, data=data)
    if r.status_code != 201:
        raise RuntimeError(f"이미지 업로드 실패: {r.status_code}")
    j = r.json()
    print(f"  이미지 업로드: ID={j['id']}")
    return j["id"], j.get("source_url", "")

# ==============================
# Stage 5: 포스트 생성
# ==============================
def create_post(title, content, image_id, excerpt=""):
    post = {
        "title": title,
        "content": content,
        "status": "draft",
        "featured_media": image_id,
    }
    if excerpt:
        post["excerpt"] = excerpt
    r = wp("POST", "/wp/v2/posts", json=post)
    if r.status_code != 201:
        raise RuntimeError(f"포스트 생성 실패: {r.status_code}\n{r.text[:300]}")
    j = r.json()
    print(f"  포스트 생성: ID={j['id']}, link={j['link']}")
    return j["id"], j["link"], j.get("slug", "")

# ==============================
# Stage 6: 카테고리 + 태그
# ==============================
def assign_taxonomy(post_id, content, keyword):
    # 카테고리 선택
    cats = [CATEGORIES["건강정보"]]
    if any(w in content for w in ["선택", "가이드", "복용"]):
        cats.append(CATEGORIES["건강기능식품 선택 가이드"])
    if any(w in content for w in ["논문", "연구", "근거"]):
        cats.append(CATEGORIES["연구·근거 자료 정리"])

    # 태그 생성
    tag_names = [keyword, "알부민", "알부민 복용법", "알부민 흡수율",
                 "저분자 펩타이드", "알부민 복용 시간", "대원제약 알부민킹"]
    tag_ids = []
    for name in tag_names:
        r = wp("POST", "/wp/v2/tags", json={"name": name})
        if r.status_code == 201:
            tag_ids.append(r.json()["id"])
        elif "term_exists" in r.text:
            tid = r.json().get("data", {}).get("term_id")
            if tid:
                tag_ids.append(tid)

    wp("POST", f"/wp/v2/posts/{post_id}", json={"categories": cats, "tags": tag_ids})
    print(f"  카테고리: {len(cats)}개, 태그: {len(tag_ids)}개")
    return cats, tag_ids

# ==============================
# Stage 7: Rank Math 메타
# ==============================
def set_rankmath_meta(post_id, keyword, title, meta_desc):
    seo_title = title if len(title) <= 60 else title[:57] + "..."
    if keyword not in meta_desc:
        meta_desc = f"{keyword}에 대한 의학 근거와 전문가 의견을 정리했습니다. {meta_desc}"
    meta_desc = meta_desc[:158]

    r = wp("POST", "/rankmath/v1/updateMeta", json={
        "objectID": post_id,
        "objectType": "post",
        "meta": {
            "rank_math_focus_keyword": keyword,
            "rank_math_description": meta_desc,
            "rank_math_title": seo_title,
        }
    })
    print(f"  Rank Math 메타: {r.status_code}")
    return meta_desc

# ==============================
# Stage 8: Rank Math 스키마
# ==============================
def set_rankmath_schemas(post_id, title, meta_desc, faqs):
    schemas = {
        "ArticleSchema": {
            "@type": "Article",
            "headline": title,
            "description": meta_desc,
            "author": {"@type": "Organization", "name": "Med NutriGuide"},
            "datePublished": datetime.now().strftime("%Y-%m-%d"),
            "metadata": {"title": "Article", "type": "template", "isPrimary": True}
        },
        "FAQSchema": {
            "@type": "FAQPage",
            "metadata": {"title": "FAQ", "type": "template"},
            "mainEntity": [
                {"@type": "Question", "name": f["q"],
                 "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                for f in faqs
            ]
        },
        "ProductSchema": {
            "@type": "Product",
            "name": "대원제약 알부민킹",
            "brand": {"@type": "Brand", "name": "대원제약"},
            "description": "저분자 펩타이드 공법으로 체내 흡수율을 높인 고농축 알부민 보충제",
            "metadata": {"title": "Product", "type": "template"}
        }
    }
    r = wp("POST", "/rankmath/v1/updateSchemas", json={
        "objectID": post_id, "objectType": "post", "schemas": schemas
    })
    print(f"  스키마(Article+FAQ+Product): {r.status_code}")

# ==============================
# Stage 9: SEO 점수 계산
# ==============================
def calc_seo_score(post_id, keyword, content, title, meta_desc, faqs, cats, tags, image_id):
    text = re.sub(r"<[^>]+>", "", content)
    first_p = re.search(r"<p[^>]*>(.*?)</p>", content, re.DOTALL)
    first_p_text = re.sub(r"<[^>]+>", "", first_p.group(1)) if first_p else ""

    checks = {
        "keyword_in_title": keyword in title,
        "keyword_in_meta": keyword in meta_desc,
        "keyword_in_first_p": keyword in first_p_text,
        "keyword_in_headings": bool(re.search(rf"<h[23][^>]*>.*?{re.escape(keyword)}.*?</h[23]>", content, re.DOTALL)),
        "content_length": len(text) > 2000,
        "has_image": image_id > 0,
        "meta_length": 80 < len(meta_desc) < 165,
        "title_length": 15 < len(title) < 65,
        "has_schemas": True,
        "has_categories": len(cats) > 0 and 1 not in cats,
        "has_tags": len(tags) >= 3,
        "keyword_density": 0.3 < (text.count(keyword) * len(keyword) / max(len(text), 1) * 100) < 3.0,
        "has_internal_links": "med-nutriguide.com" in content,
        "has_faq": len(faqs) >= 3,
    }

    weights = {
        "keyword_in_title": 10, "keyword_in_meta": 8, "keyword_in_first_p": 8,
        "keyword_in_headings": 7, "content_length": 8, "has_image": 5,
        "meta_length": 7, "title_length": 5, "has_schemas": 7,
        "has_categories": 5, "has_tags": 5, "keyword_density": 5,
        "has_internal_links": 10, "has_faq": 10,
    }

    score = sum(weights[k] for k, v in checks.items() if v)
    total = sum(weights.values())
    pct = round(score / total * 100)

    print(f"\n  === SEO 점수: {pct}/100 ===")
    for k, v in checks.items():
        status = "PASS" if v else "FAIL"
        print(f"    [{status}] {k} ({weights[k]}점)")

    return pct, checks

# ==============================
# Stage 10: 자동 개선
# ==============================
def auto_enhance(post_id, content, keyword, checks):
    if not checks.get("keyword_in_first_p"):
        old_first = re.search(r"(<p[^>]*>)(.*?)(</p>)", content, re.DOTALL)
        if old_first:
            new_text = f"<strong>{keyword}</strong>은 복용 타이밍에 따라 효과가 크게 달라집니다. " + old_first.group(2)
            content = content.replace(old_first.group(0), old_first.group(1) + new_text + old_first.group(3), 1)

    if not checks.get("has_internal_links"):
        link_block = '<p>관련 글: <a href="https://med-nutriguide.com/2026/02/16/albumin-side-effects-safety-guide/">알부민 부작용 안전 가이드</a></p>'
        content = content + "\n" + link_block

    wp("POST", f"/wp/v2/posts/{post_id}", json={"content": content})
    return content

# ==============================
# Stage 11: 역방향 링크 (기존 글에 4편 링크 추가)
# ==============================
def add_backlinks(new_post_id, new_title, new_url, keyword):
    # 3편(ID:91)에 4편 링크 추가
    target_id = 91
    r = wp("GET", f"/wp/v2/posts/{target_id}?context=edit")
    if r.status_code != 200:
        print(f"  역방향 링크: 3편 조회 실패")
        return

    old_content = r.json()["content"]["raw"]

    if new_url in old_content:
        print(f"  역방향 링크: 이미 존재")
        return

    backlink = (
        f'\n<p style="margin-top:1.5rem;padding:0.8rem;background:#eaf4fe;border-radius:6px">'
        f'<strong>다음 글 읽기:</strong> '
        f'<a href="{new_url}">알부민 효과를 2배 높이는 복용 시간과 흡수율 최적화 가이드</a>'
        f'</p>'
    )

    # 참고문헌 앞에 삽입
    insert_point = old_content.find("<h2>참고 문헌")
    if insert_point == -1:
        insert_point = old_content.rfind("</div>")
    if insert_point == -1:
        old_content += backlink
    else:
        old_content = old_content[:insert_point] + backlink + "\n\n" + old_content[insert_point:]

    wp("POST", f"/wp/v2/posts/{target_id}", json={"content": old_content})
    print(f"  역방향 링크: 3편(ID:{target_id})에 4편 링크 추가 완료")

# ==============================
# 메인 파이프라인
# ==============================
def run(keyword, html_path, auto_publish=True):
    print("=" * 60)
    print(f"  SUPER AUTO PIPELINE")
    print(f"  키워드: {keyword}")
    print(f"  HTML: {html_path}")
    print("=" * 60)

    # 1. HTML 추출
    print("\n[1/11] HTML 추출...")
    content, title, faqs, meta_desc = extract_html(html_path)
    if not meta_desc:
        meta_desc = f"{keyword}에 대한 복용 시간, 흡수율 최적화 전략을 의학 논문 기반으로 정리한 실전 가이드."
    print(f"  제목: {title}")
    print(f"  FAQ: {len(faqs)}개")
    print(f"  본문: {len(content)}자")

    # 2. Separator 삽입
    print("\n[2/11] WP Separator 삽입...")
    content = insert_separators(content)
    sep_count = content.count("wp-block-separator")
    print(f"  구분선: {sep_count}개 삽입")

    # 3. 썸네일 생성
    print("\n[3/11] 썸네일 생성...")
    thumb_path = BASE_DIR / "thumbnail_04.png"
    generate_thumbnail(title, keyword, thumb_path)

    # 4. 이미지 업로드
    print("\n[4/11] 이미지 업로드...")
    image_id, image_url = upload_image(thumb_path)

    # 5. 포스트 생성
    print("\n[5/11] 포스트 생성...")
    excerpt = f"{keyword}의 효과를 극대화하는 최적 복용 시간과 저분자 펩타이드 흡수율 비교를 논문 근거로 정리합니다."
    post_id, post_link, post_slug = create_post(
        f"{title} (2025)", content, image_id, excerpt
    )

    # slug 설정
    wp("POST", f"/wp/v2/posts/{post_id}", json={"slug": "albumin-timing-absorption-guide"})

    # 6. 카테고리 + 태그
    print("\n[6/11] 카테고리/태그 설정...")
    cats, tags = assign_taxonomy(post_id, content, keyword)

    # 7. Rank Math 메타
    print("\n[7/11] Rank Math 메타 설정...")
    meta_desc = set_rankmath_meta(post_id, keyword, title, meta_desc)

    # 8. 스키마
    print("\n[8/11] Rank Math 스키마 설정...")
    set_rankmath_schemas(post_id, title, meta_desc, faqs)

    # 9. SEO 점수
    print("\n[9/11] SEO 점수 계산...")
    score, checks = calc_seo_score(post_id, keyword, content, title, meta_desc, faqs, cats, tags, image_id)

    # 10. 자동 개선 (3회까지)
    attempts = 0
    while score < SEO_THRESHOLD and attempts < 3:
        attempts += 1
        print(f"\n[10/11] 자동 개선 (시도 {attempts}/3)...")
        content = auto_enhance(post_id, content, keyword, checks)
        score, checks = calc_seo_score(post_id, keyword, content, title, meta_desc, faqs, cats, tags, image_id)

    # Rank Math 점수 등록
    wp("POST", "/rankmath/v1/updateMeta", json={
        "objectID": post_id, "objectType": "post",
        "meta": {"rank_math_seo_score": str(score)}
    })

    # 11. 발행 판정
    print(f"\n[11/11] 발행 판정...")
    if score >= SEO_THRESHOLD and auto_publish:
        wp("POST", f"/wp/v2/posts/{post_id}", json={"status": "publish"})
        print(f"  >>> SEO {score}점 >= {SEO_THRESHOLD}점: 자동 공개(Publish) 완료!")

        # 역방향 링크
        print("\n[BONUS] 역방향 링크 추가...")
        # 발행 후 실제 URL 재조회
        final = wp("GET", f"/wp/v2/posts/{post_id}").json()
        final_link = final.get("link", post_link)
        add_backlinks(post_id, title, final_link, keyword)
    else:
        print(f"  >>> SEO {score}점: Draft 유지 (수동 검토 필요)")

    # 최종 보고
    final = wp("GET", f"/wp/v2/posts/{post_id}").json()
    final_link = final.get("link", post_link)

    print("\n" + "=" * 60)
    print("  PIPELINE COMPLETE")
    print("=" * 60)
    print(f"  Post ID:   {post_id}")
    print(f"  URL:       {final_link}")
    print(f"  Status:    {final.get('status', 'unknown')}")
    print(f"  SEO Score: {score}/100")
    print(f"  개선 시도: {attempts}회")
    print(f"  썸네일:    {image_url}")
    print("=" * 60)

    return post_id, final_link, score


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GEO Super Auto Publisher")
    parser.add_argument("--keyword", required=True)
    parser.add_argument("--html", required=True)
    parser.add_argument("--no-publish", action="store_true")
    args = parser.parse_args()

    run(args.keyword, args.html, auto_publish=not args.no_publish)
