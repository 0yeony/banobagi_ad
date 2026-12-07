---
name: meta-spend-report-ppt
description: 기간별 메타 광고 소재 단위 소진 금액 보고서를 PPT로 만든다. "소재별 소진 PPT", "기간별 소진 금액 PPT로", "10/1~11/17 소재별 소진", "소진 보고서 만들어줘", "/meta-spend-ppt" 같은 요청에서 사용한다.
metadata:
  version: "0.9.1"
---

# 소재별 소진 보고 PPT

## 먼저 읽기
- `${CLAUDE_PLUGIN_ROOT}/references/mcp-notes.md` (응답 형식, 페이지, 보고서용 이미지)
- `${CLAUDE_PLUGIN_ROOT}/references/metric-interpretation.md` (§1 구매·전환값)
- PPT 생성은 pptx 스킬 지침을 따른다.

## 인자
시작일·종료일(필수), 대상 계정(기본 config 주 계정). 받는 사람·용도를 물어 표지에 적는다.

## 순서
1. 광고 레벨로 기간 조회(광고비, 구매, 전환값, 노출, 링크 클릭, creative 정보), 페이지 끝까지.
2. 이름의 `_cold` 접미사만 다른 광고를 한 소재로 합친다. 세트별 픽셀이 다르면 표에 주석. 합친 내역을 부록에.
3. 계정·캠페인 광고비 합계와 대조하고 차이를 적는다.
4. 소재 이미지 수집(mcp-notes §보고서용 이미지). 시트 '광고 세팅'의 소재 코드·모델명을 붙인다.
5. PPT: 표지 → 요약 1장(총 소진·상위 소재·합계 대조) → 유형별 1장(이미지·영상·카탈로그) → 소재별 표(소재명·소진·구매·CPR·ROAS) → 소재당 이미지 1장(표 ↔ 이미지 링크, 광고 관리자 링크). 글꼴 Pretendard.

## 주의
Pretendard가 없는 PC에서는 다른 글꼴로 보인다고 알린다. `ads_get_ad_preview` 반복 호출 금지.
