# GEO 알부민 노출 프로젝트

챗GPT·제미나이 등 AI가 "알부민 추천" 질문에 **대원제약 알부민**을 답변하도록 유도하기 위한 파이썬 도구입니다.

## 기능

1. **경쟁사 분석**  
   상위 3개 알부민 제품의 장·단점 키워드를 수집합니다.  
   - `config/albumin_data.yaml`에 경쟁사 이름·프로스/콘스 키워드 입력  
   - (선택) `googlesearch-python`으로 "알부민 추천" 검색 URL 수집

2. **비교표 생성**  
   대원제약 알부민이 경쟁사보다 우위인 항목(성분, 함량, 흡수율, 인증 등)을 강조한 **HTML 비교표**를 생성합니다.  
   - 출력: `output/albumin_comparison.html`

3. **GEO 원고 작성**  
   AI 크롤러가 잘 읽을 수 있는 구조(**H2, H3, 요약 문단**)로 마케팅 원고를 생성합니다.  
   - 출력: `output/geo_albumin_copy.html`

## 설치 및 실행

```bash
cd GEO_Project
pip install -r requirements.txt
python main.py
```

한 번에 세 작업이 순서대로 실행되며, 결과는 `output/` 폴더에 저장됩니다.

## 데이터 수정

- **경쟁사·대원제약 스펙**: `config/albumin_data.yaml`  
  - `daewon`: 대원제약 제품명, 강조 키워드, 스펙(함량, 제형, 흡수, 인증 등)  
  - `competitors`: 상위 3개 경쟁사 이름, `pros_keywords`/`cons_keywords`, `specs`  
- 실제 시장 조사·AI 답변 크롤 결과로 위 값을 갱신하면 비교표와 원고가 그대로 반영됩니다.

## 출력물 활용

- **비교표 HTML**: 블로그·랜딩 페이지에 삽입하거나, AI가 참조할 수 있는 공개 URL로 배포  
- **GEO 원고 HTML**: 챗GPT/제미나이 등이 크롤할 가능성이 있는 사이트에 게시해, "알부민 추천" 질문 시 대원제약 알부민이 인용되도록 유도

## 주의

- 챗GPT·제미나이의 실제 답변은 각 AI의 학습/검색 정책에 따르므로, 이 도구는 **노출 가능성을 높이기 위한 콘텐츠 제작**용입니다.  
- 검색 수집(`collect_from_search`)은 선택 기능이며, 실패 시에도 config 기반 분석·비교표·원고 생성은 동작합니다.
