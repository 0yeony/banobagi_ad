---
name: meta-scheduled-check
description: 메타 광고 조회 전용 예약 작업을 만든다(매일 아침 일일 리포트, 변경 후 D+2 퀵 보고·D+7 트렌드 보고). "매일 아침 리포트 예약해줘", "내일 퀵 보고, 일주일 뒤 트렌드", "변경 후 추적 예약", "모레 아침에 확인해줘", "예약 점검 걸어줘" 같은 요청에서 사용한다.
metadata:
  version: "0.9.1"
---

# 예약 점검 (조회 전용)

## 먼저 읽기
- `${CLAUDE_PLUGIN_ROOT}/references/operating-principles.md` (§1-4)

## 도구
`mcp__scheduled-tasks__create_scheduled_task`. 반복은 `cronExpression`(서울 시간 기준 예: 매일 08:00 → `0 8 * * *`), 1회성은 `fireAt`(+09:00 포함 ISO). 예약은 **Claude 앱이 켜져 있을 때** 실행된다고 안내한다.

## 순서
1. 무엇을 언제 예약할지 표로 보여 주고 확인받는다.
2. 예약 프롬프트는 이 대화를 기억하지 못하므로 아래를 모두 넣는다.
3. 만든 뒤 예약 목록(이름·실행 시각)을 보여 준다.

## 예약 프롬프트 필수 내용
- **첫 줄 그대로**: `[META-READONLY] 이 작업은 조회 전용이다. ads_update_entity, ads_activate_entity, ads_create_*, ads_duplicate_entity, 삭제 등 어떤 쓰기 도구도 호출하지 않는다. 메타 도구 호출 시 scheduled_task_run=true. 제안은 목록으로만 보고한다.`
- 패키지가 설치돼 있으면: "banobagi-meta-ads 패키지의 meta-daily-report 스킬(또는 meta-performance-report)을 따른다."
- 계정 ID, (변경 추적이면) 대상 캠페인·세트·광고 ID, 변경 내용(전 → 후, 시각), 변경 전 기준 수치.
- 해석 요약: 구매 = 공유 항목 구매(세트·광고 레벨), 캠페인 레벨은 mixed라 세트 합산, 전환값이 있으면 ROAS, 링크 클릭당 비용·링크 CTR 사용, 당일분 제외, 최근 7일 구매는 기여 지연.
- 보고 형식: 일일 리포트면 daily-report-template, 추적이면 "결론 한 문장 → 표 하나 → 주의 1~3줄".

## 주의
기존 예약 작업(daily-meta-ads-efficiency-oliveyoung 등)은 구 캠페인 기준이고 조회 전용 문구가 없다. 새로 만들 때 기존 것은 끈 채로 두고 이 스킬로 다시 만든다.
