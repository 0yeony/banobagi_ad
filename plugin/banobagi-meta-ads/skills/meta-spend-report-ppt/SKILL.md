---
name: meta-spend-report-ppt
description: 기간별 메타 광고 소재 단위 소진 금액을 PPT로 만든다. "소재별 소진 PPT", "기간별 소재 소진 금액 PPT로", "10/1~11/17 소재별 소진", "소진 보고서 만들어줘", "/meta-spend-ppt" 같은 요청에서 사용한다.
metadata:
  version: "0.2.0"
---

# 소재별 소진 보고 PPT

## 먼저 읽기
- `${CLAUDE_PLUGIN_ROOT}/references/mcp-notes.md` (§소재 이미지 가져오기, 합계 차이)
- `${CLAUDE_PLUGIN_ROOT}/references/operating-principles.md` (§3 보고 방식)
- PPT 생성은 pptx 스킬 지침을 따른다.

## 인자
- 시작일, 종료일(필수). 없으면 묻는다.

## 순서
1. 광고 단위로 기간 조회(광고비, 구매, CPR, 노출, 링크 클릭, creative 정보).
2. `_cold` 등 세트 표시만 다른 광고를 한 소재로 합친다(이름에서 접미사 제거 기준). 합친 내역을 기록.
3. 계정·캠페인 합계와 대조하고 차이를 적는다.
4. 소재 이미지를 수집한다(mcp-notes: 영상은 og:image 1080px 표지, 이미지형은 thumbnail_url 안의 원본 주소, DPA는 "카탈로그(동적)").
5. PPT 생성:
   - 요약 1장(기간 총 소진, 상위 소재, 합계 대조).
   - 유형별 1장(이미지/영상/카탈로그 등).
   - 소재별 표(소재명·소진·구매·CPR).
   - 소재당 이미지 1장.
   - 링크: 표의 소재명 → 해당 이미지 슬라이드, 이미지 슬라이드 → 표로 돌아가기·광고 관리자 링크.
   - 글꼴 Pretendard.

## 산출물
- .pptx 파일 + 합계 대조 결과 한 줄.

## 주의
- Pretendard가 설치되지 않은 PC에서는 다른 글꼴로 보인다고 알린다.
- `ads_get_ad_preview`는 광고당 1만 5천 자라 반복 호출하지 않는다.
