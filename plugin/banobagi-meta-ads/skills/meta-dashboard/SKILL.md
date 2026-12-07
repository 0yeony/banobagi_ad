---
name: meta-dashboard
description: 바노바기 메타 광고 효율을 열 때마다 실계정을 조회하는 실시간 대시보드로 만들거나 고친다. "대시보드 만들어줘", "대시보드 열어줘", "대시보드 업데이트", "실시간 대시보드", "효율을 대시보드로 보여줘" 같은 요청에서 사용한다.
metadata:
  version: "0.9.1"
---

# 실시간 대시보드

동봉된 템플릿 `${CLAUDE_PLUGIN_ROOT}/assets/dashboard-template.html`을 쓴다. 새로 짜지 않는다.

## 먼저 읽기
- `${CLAUDE_PLUGIN_ROOT}/references/metric-interpretation.md`, `${CLAUDE_PLUGIN_ROOT}/references/mcp-notes.md`
- `${CLAUDE_PLUGIN_ROOT}/config/accounts/banobagi.yaml`

## 순서
1. 이 세션에서 메타 광고 조회 도구 `…__ads_get_ad_entities`의 **실제 전체 이름**을 확인하고, 한 번 호출해(level=campaign, last_7d) 응답이 오는지 본다(아티팩트에 쓸 도구는 세션에서 먼저 호출해 봐야 한다).
2. 템플릿을 읽어 두 자리표시를 바꿔 작업 폴더에 저장한다:
   - `__ADS_TOOL__` → 1번의 전체 도구 이름
   - `__ACCOUNT_ID__` → config `primary_account_id`(사용자가 다른 계정을 말하면 그 계정)
   그리고 config `thresholds` 값이 템플릿 상단 `TH` 객체와 같은지 확인(다르면 맞춘다).
3. 이미 대시보드가 있으면(`list_artifacts`에 `banobagi-meta-dashboard`) `update_artifact`, 없으면 `create_artifact`(id `banobagi-meta-dashboard`, `mcp_tools`에 1번 도구 이름).
4. `verify_artifact`로 콘솔 오류와 도구 호출 결과를 확인하고, 화면을 확인(스크린샷 도구가 있으면).
5. 사용자에게: 기간 선택, 운영 중 캠페인 자동 표시, 세트 → 광고 펼치기, 신호등 뜻을 3줄로 안내.

## 템플릿이 하는 일
운영 중·최근 운영 캠페인 자동 발견(종료 접두사 제외) → 세트 레벨로 구매·전환값 합산(캠페인 레벨 mixed 대응) → 광고 레벨 페이지 끝까지 → 신호등·프로모션 분리 → 두 가지 응답 형식 모두 파싱.

## 하지 않는 것
대시보드에서 쓰기 도구 호출(조회 전용).
