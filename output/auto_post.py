import re
import requests
from pathlib import Path
from datetime import datetime

# ==============================
# 워드프레스 설정
# ==============================

WP_URL = "https://med-nutriguide.com"
WP_USER = "hometo13"
WP_APP_PASSWORD = "Ekit 5Zbe bDwK vbgd Vpv6 ByEI"

# ==============================
# 경로 설정
# ==============================

BASE_DIR = Path(__file__).resolve().parent
IMAGE_PATH = BASE_DIR / "thumbnail_03.png"
HTML_PATH = BASE_DIR / "geo_albumin_03.html"

# ==============================
# 이미지 업로드
# ==============================

print(">>> 이미지 업로드 중...")

with open(IMAGE_PATH, "rb") as img:
    media = img.read()

media_url = f"{WP_URL}/wp-json/wp/v2/media"
timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
filename = f"albumin-safety-guide-{timestamp}.png"

response = requests.post(
    media_url,
    headers={
        "Content-Disposition": f"attachment; filename={filename}",
        "Content-Type": "image/png"
    },
    auth=(WP_USER, WP_APP_PASSWORD),
    data=media
)

if response.status_code != 201:
    print(f"이미지 업로드 실패: {response.status_code}")
    print(response.text[:500])
    exit()

image_id = response.json()["id"]
image_url = response.json().get("source_url", "")
print(f"이미지 업로드 완료 (ID: {image_id}, URL: {image_url})")

# ==============================
# HTML 불러오기 (순수 본문 텍스트만 추출)
# ==============================

with open(HTML_PATH, "r", encoding="utf-8") as f:
    raw_html = f.read()

# <article> 태그 안의 본문만 추출 (없으면 <body> 안의 내용 추출)
article_match = re.search(r"<article[^>]*>(.*?)</article>", raw_html, re.DOTALL)
if article_match:
    html_content = article_match.group(1).strip()
else:
    body_match = re.search(r"<body[^>]*>(.*?)</body>", raw_html, re.DOTALL)
    html_content = body_match.group(1).strip() if body_match else raw_html

# 워드프레스가 strip하는 태그 제거: <script>, <style>, <link>, <meta>
html_content = re.sub(r"<script[^>]*>.*?</script>", "", html_content, flags=re.DOTALL)
html_content = re.sub(r"<style[^>]*>.*?</style>", "", html_content, flags=re.DOTALL)
html_content = re.sub(r"<link[^>]*>", "", html_content)
html_content = re.sub(r"<meta[^>]*>", "", html_content)

# 연속 빈 줄 정리
html_content = re.sub(r"\n{3,}", "\n\n", html_content).strip()

# 검증: 본문에 실제 HTML 텍스트 태그가 있는지 확인
has_h2 = bool(re.search(r"<h2", html_content))
has_p = bool(re.search(r"<p", html_content))
print(f"본문 추출 완료 ({len(html_content)}자, h2:{has_h2}, p:{has_p})")

if not has_h2 or not has_p:
    print("본문에 <h2>/<p> 태그가 없습니다. HTML 파일을 확인하세요.")
    exit()

# ==============================
# 글 생성
# ==============================

print(">>> 글 생성 중...")

post_url = f"{WP_URL}/wp-json/wp/v2/posts"

post = {
    "title": "알부민 부작용과 주의사항 - 의학 근거 기반 안전 가이드 (2025)",
    "content": html_content,
    "status": "draft",
    "featured_media": image_id
}

response = requests.post(
    post_url,
    json=post,
    auth=(WP_USER, WP_APP_PASSWORD)
)

if response.status_code != 201:
    print(f"글 생성 실패: {response.status_code}")
    print(response.text[:500])
    exit()

post_data = response.json()
post_id = post_data["id"]
post_link = post_data["link"]
print(f"Draft 생성 완료 (ID: {post_id}, Link: {post_link})")

# ==============================
# 발행 후 검증: 본문이 텍스트 HTML인지 확인
# ==============================

print(">>> 발행 검증 중...")

verify = requests.get(
    f"{post_url}/{post_id}?context=edit",
    auth=(WP_USER, WP_APP_PASSWORD)
)

if verify.status_code == 200:
    saved = verify.json()
    raw_saved = saved["content"]["raw"]
    has_text_tags = bool(re.search(r"<(h2|h3|p|ul|table)", raw_saved))
    is_image_only = bool(re.search(r"^<img\s", raw_saved.strip()))

    if has_text_tags and not is_image_only:
        print("검증 통과: 본문이 편집 가능한 HTML 텍스트입니다.")
    else:
        print("검증 실패: 본문이 텍스트가 아닐 수 있습니다.")
        print(f"  raw content 앞 200자: {raw_saved[:200]}")
else:
    print(f"검증 요청 실패: {verify.status_code}")

print("=== 완료 ===")
