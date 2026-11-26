---
name: meta-performance-report
description: 메타 광고 성과를 조회해 결론·표·주의 순서로 보고한다. "어제 성과", "새 광고 성과 보고해줘", "일일 리포트", "주간 성과", "이번 달 광고 효율", "ROAS 어때", "/meta-report" 같은 요청과 예약 보고에서 사용한다. 계정 변경은 하지 않는다.
metadata:
  version: "0.2.0"
---

# 성과 보고

## 먼저 읽기
- `${CLAUDE_PLUGIN_ROOT}/references/operating-principles.md` (보고 방식·금지사항)
- `${CLAUDE_PLUGIN_ROOT}/references/metric-interpretation.md` (구매·ROAS 조건부 규칙, CPC 정의, 판단 기간)
- `${CLAUDE_PLUGIN_ROOT}/config/accounts/banobagi.yaml` (계정·세트 ID 스냅샷 — 실제 값은 매번 재조회)
- 오류가 나면 `${CLAUDE_PLUGIN_ROOT}/references/mcp-notes.md`

## 인자
- 기간: 기본 어제. "주간"=최근 7일 vs 직전 7일, "월간"=이번 달 vs 지난 달. 사용자가 기간을 주면 그대로.
- 범위: 기본 config의 주 계정 전체 세트. 세트·캠페인을 지정하면 그 범위만.

## 순서
1. `ads_get_ad_accounts`로 대상 계정 `is_queryable` 확인. 불가면 사유를 알리고 멈춘다.
2. 세트 단위, 광고 단위로 조회한다. 필드: `name, id, campaign_id, adset_id(광고만), effective_status, amount_spent, results, result_values, cost_per_result, cost_per_link_click, cpm, ctr, impressions, reach, frequency`. 필드가 불확실하면 `ads_get_field_context`.
3. 구매·전환값은 metric-interpretation §1 조건부 규칙으로 처리한다. 전환값이 있으면 ROAS 계산, 없으면 구매·CPR만 쓰고 "전환값 미집계"로 표기.
4. 추이가 필요하면 `time_increment: "1"`로 최소 14일 일별을 본다(올영 행사일 쏠림). 하루·한 주 합계로 결론 내리지 않는다.
5. 신규 광고는 같은 세트의 기존 광고와 비교한다(세트 효과 때문에 다른 세트와 직접 비교하지 않는다).
6. 합계 CPC·CPA가 변했으면 세트별 지출 비중 변화부터 표시한다.
7. 광고 단위 합계와 계정·캠페인 합계가 다르면 차이를 적는다.

## 산출물 (한국어)
1. 결론 한 문장(첫 줄).
2. 세트별 표: 광고비, 구매, CPR, (전환값·ROAS — 잡힐 때만), 링크 클릭당 비용, CPM, CTR, 빈도, 지출 비중. 주간·월간 요청이면 비교 열(증감 %)을 추가.
3. 주목할 광고: 광고 ID + 미리보기 링크(`ads_manager_url` 또는 미리보기).
4. 주의 1~3줄: 데이터 기준(기간, 조회 시각, 당일분 집계 중 여부), 표본 부족, 픽셀 차이 등.
5. 문제가 보이면 "진단이 필요하면 meta-efficiency-diagnosis로 원인과 변경안을 만들 수 있다"고 제안한다.

## 하지 않는 것
- 계정 변경(쓰기 도구 호출 금지).
- 3일 미만 데이터로 끄기 판단.
- 클릭당 비용만으로 결론.
- 전환값이 없는데 ROAS를 추정해서 쓰기.
