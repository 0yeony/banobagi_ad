---
name: meta-daily-report
description: 바노바기 메타 광고의 매일 아침 정본 리포트(①어제 핵심 지표 ②일·주·월 비교 ③소재 신호등과 OFF 시점 ④테스트 이관 후보 ⑤오늘의 제언)를 만든다. "오늘 리포트", "아침 리포트", "일일 리포트", "데일리 리포트", "어제 성과", "어제 광고 어땠어", "/meta-daily" 같은 요청과 매일 아침 예약 실행에서 사용한다. 조회·보고만 하고 계정을 바꾸지 않는다.
metadata:
  version: "0.9.2"
---

# 일일 리포트 (정본)

## 먼저 읽기
- `${CLAUDE_PLUGIN_ROOT}/references/operating-principles.md`
- `${CLAUDE_PLUGIN_ROOT}/references/live-discovery.md`
- `${CLAUDE_PLUGIN_ROOT}/references/metric-interpretation.md`
- `${CLAUDE_PLUGIN_ROOT}/references/mcp-notes.md`
- `${CLAUDE_PLUGIN_ROOT}/references/daily-report-template.md` ← **출력 형식 정본. 그대로 따른다.**
- `${CLAUDE_PLUGIN_ROOT}/references/sheet-guide.md`
- 견본: `${CLAUDE_PLUGIN_ROOT}/references/examples/daily-report-example.md`
- `${CLAUDE_PLUGIN_ROOT}/config/accounts/banobagi.yaml`

출력 형식은 사용자 개인 선호보다 이 템플릿이 우선한다.

## 순서
1. 필드 확인: 이번 세션 첫 조회 전 `ads_get_field_context`로 쓸 필드를 한 번에 확인.
2. 운영 중 캠페인 찾기(live-discovery). 운영 중·최근 운영 캠페인이 없으면 ①~⑤ 대신 "운영 중 캠페인 없음 + 마지막 운영 기간 요약"만 내고 끝낸다.
3. 날짜: 어제 = 서울 시간 기준 오늘 −1일. 사용자가 기준일을 주면("11/19 기준으로") 그날을 어제로 놓고 모든 기간을 `time_range`로 다시 잡는다. 이때 제목에 "기준일 ○○, 실제 조회 ○○"를 함께 쓰고, **상태·예산은 조회 시점 값이라 기준일 당시와 다를 수 있다**고 밝힌다(당시 값이 필요하면 활동 로그로 확인). 그제, 최근 7일(last_7d), 직전 7일(`time_range`), 이번 달(this_month), 지난 달(last_month).
4. ① 세트 레벨로 어제 지표 조회 → 세트 행 + 캠페인 합계 행(구매·전환값은 세트 합산, 광고비는 캠페인 값과 대조).
5. ② 같은 지표를 그제·최근 7일·직전 7일·이번 달·지난 달로 조회해 증감 %. **각 기간은 그 기간에 광고비가 있는 모든 전환 세트**로 잡는다(세트 레벨 `amount_spent` > 0 필터, 계정 전체). 지금 운영 중인 세트만 보면 지난 달에 돌던 세트가 빠진다. 구매 지표가 `purchase`인 세트는 `omni_purchase` 세트와 합치지 않고 따로 적는다.
6. ③ 광고 레벨, 최근 7일, 세트별(`adset.id` 필터 + `amount_spent` GREATER_THAN 0 필터), `created_time` 포함, **페이지 끝까지**. 광고 단위 꺼짐(PAUSED)과 캠페인 꺼짐(CAMPAIGN_PAUSED)을 구분해 활성 소재 수를 센다. 신호등(metric-interpretation §4), OFF 필요 시점, 프로모션 분리, 위너 판정. 3일 이상 추세가 필요한 판정(“3일 연속”)은 `time_increment: "1"`로 최근 7일 일별을 함께 본다.
7. ④ 테스트 캠페인이 있으면 이관 후보 표.
8. ⑤ 제언 (a)~(e). 각 항목에 실행하려면 할 말을 붙인다.
8-1. **누적 확인**: 최근 7일 구매 0인 광고는 생성일~어제 누적 광고비·구매를 한 번에 조회해(광고 레벨, `time_range`, `amount_spent` > 0 필터) 70,000원 규칙을 누적으로 판정한다. 최근 7일과 누적이 크게 다르면 둘 다 적는다.
8-2. **세트 소재 수**: 세트별 활성 소재(ACTIVE) 수가 5개를 넘거나 끈 뒤 5개 미만이 되면 ⑤에 반영.
9. 확인 필요: 장부에 없는 변경(활동 로그 vs '작업 기록'), 시트 불일치, 종료일 지난 소재(시트 '광고 세팅' 사용 종료일 < 오늘이고 '운영 중 광고'가 있거나 실계정에서 ACTIVE), 행사 일정 미등록.

## 다른 계정
config `other_accounts` 계정을 요청하면 ①·② 형식으로 조회·리포트만 하고 ③ 신호등·⑤ 제언은 "담당 범위 밖 — 조회만"으로 둔다. 금액은 응답 통화(unit) 그대로.

## 하지 않는 것
- 쓰기 도구 호출. 예약 실행 중이면 더더욱.
- 전환값이 측정 불가(mixed)인데 ROAS를 지어내기 — 세트·광고 레벨로 내려가 다시 계산하고, 그래도 안 되면 "측정 불가"로 둔다.
