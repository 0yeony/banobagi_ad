# 운영 중 캠페인 찾기 (모든 분석·운영 스킬의 첫 단계)

캠페인 구조는 자주 바뀐다(2026년에만 6월·7월·11월 세 번). 캠페인 ID를 외우지 말고 매번 아래 순서로 찾는다.

## 순서
1. 계정 확인: `ads_get_ad_accounts` → 대상 계정의 `is_queryable`. 기본 계정은 config `primary_account_id`. 사용자가 다른 계정을 말하면 그 계정(config `other_accounts`에서 이름으로 찾기).
   - **담당 범위**(config `scope`): 변경·신호등 판정은 올리브영 협력광고 계정만. 다른 계정은 조회·리포트만 하고 신호등·변경 제안을 내지 않는다. 금액은 응답의 `unit`(KRW·USD·JPY 등)을 그대로 표시한다. 다른 계정의 결과 지표는 협력광고와 다를 수 있으니 `results`의 indicator 이름을 그대로 보여 준다.
2. 캠페인 목록: `level=campaign`, fields `id,name,effective_status,objective,daily_budget,amount_spent`, `date_preset=last_7d`. (warm처럼 예산이 캠페인에 있는 경우를 잡기 위해 캠페인 예산도 읽는다.)
   - 이름이 `naming.retired_prefixes`로 시작하면 종료 캠페인 → 제외.
   - **운영 중** = effective_status ACTIVE. **최근 운영** = 최근 7일 광고비 > 0 (지금 꺼져 있어도 포함, "최근 정지"로 표시).
   - 둘 다 없으면 "지금 운영 중이거나 최근 7일에 돈을 쓴 캠페인이 없습니다"라고 보고하고, 가장 최근에 돈을 쓴 기간을 `date_preset=last_30d`로 한 번 더 찾아 알려 준다.
3. 역할 분류:
   - objective `OUTCOME_SALES` → 전환, `OUTCOME_TRAFFIC` → 트래픽, 그 외 → 기타(인스타 게시물 홍보 등).
   - 이름에 `naming.test_keywords` → 테스트 트랙(본 합계에 넣지 않고 따로).
4. 세트: 위 캠페인들에 대해 `level=adset`, `filtering=[{"field":"campaign.id","operator":"IN","value":[…]}]`, fields `id,name,campaign_id,effective_status,optimization_goal,daily_budget,amount_spent,results,result_values,cost_per_result,cost_per_link_click,website_ctr,cpm,frequency`.
   - 세트 이름에 `warm` → 리타겟팅, `cold` → 신규 고객(세팅 시트 '기준값' 세트 표의 '세트 구분'으로 확정).
5. **시트와 대조**: 세팅 시트 '기준값' 탭의 세트 표(세트 ID, 캠페인 ID, 하루 예산, 예산 위치, 상태)와 실계정을 비교해 다른 점을 "시트와 실계정이 다릅니다" 표로 보고한다. 실계정이 사실이다. 시트를 고치는 건 사용자에게 제안만 한다.
   - 예: 2026-11-23 실측 — 시트는 warm·cold '운영 중', 실계정은 둘 다 PAUSED. 시트 cold 하루 예산 110,000, API 50,000.

6. **장부 대조**: 최근 7일 `ads_account_get_activity_logs`를 시트 '작업 기록'과 대조(sheet-guide '장부에 없는 변경 찾기').

## 결과물 (다른 스킬에 넘길 것)
`계정 ID / 캠페인(이름·ID·역할·상태·최근7일 광고비) / 세트(이름·ID·구분 warm·cold·기타·상태·예산) / 시트 불일치 목록`
