---
name: meta-dashboard
description: 메타 광고 효율을 실시간 연동되는 대시보드로 구축하거나 고친다. "대시보드 만들어줘", "실시간 대시보드", "효율 대시보드", "대시보드 업데이트", "대시보드로 보여줘" 같은 요청에서 사용한다.
metadata:
  version: "0.2.0"
---

# 실시간 효율 대시보드

## 먼저 읽기
- `${CLAUDE_PLUGIN_ROOT}/references/metric-interpretation.md` (§1 조건부 ROAS, §4 신호등)
- `${CLAUDE_PLUGIN_ROOT}/references/mcp-notes.md` (응답 형식)
- `${CLAUDE_PLUGIN_ROOT}/config/accounts/banobagi.yaml`

## 구성
- 상단 한 줄 진단(전환값이 잡히면 ROAS가 손익선 100%·중단선 40% 대비 어디인지, 안 잡히면 CPR이 목표 대비 어디인지).
- 오버뷰 카드: 전환(광고비·구매·CPR·전환값/ROAS — 잡힐 때만), 트래픽(광고비·링크 클릭·링크 클릭당 비용·CTR).
- 세트 지출 비중 막대(warm/cold 비중 변화가 합계 CPC를 움직이므로).
- 드릴다운 표: 캠페인 → 세트 → 광고. 각 행에 ON/OFF, 신호등, OFF 시점, 프로모션 분리 표시.
- 기간 선택: 어제/7일/14일/30일/이번 달/지난 달.

## 구현
1. 쓸 도구(`ads_get_ad_entities`)를 이 세션에서 한 번 호출해 실제 응답 형태를 확인한다.
2. 아티팩트 생성 시 `mcp_tools`에 그 도구의 전체 이름을 선언하고 페이지에서 `window.cowork.callMcpTool`로 캠페인·세트·광고를 불러온다.
3. 파싱: `ad_entities`는 JSON 문자열 → 다시 parse. 금액은 "₩…KRW"·콤마·% 제거. `result_values`는 배열[0].values[0].value, 없으면 전환값 미집계로 처리.
4. 세트↔캠페인은 `campaign_id`, 광고↔세트는 `adset_id`로 트리를 만든다(세트 레벨은 `id`).
5. 링크 클릭당 비용은 `cost_per_link_click`을 쓴다(`cpc` 아님).
6. 제품명 철자 치환이 필요하면 표시 이름에만 적용한다.
7. 생성·수정 후 verify_artifact로 콘솔과 도구 호출 결과를 확인한다.

## 하지 않는 것
- 대시보드에서 쓰기 도구 호출(조회 전용).
