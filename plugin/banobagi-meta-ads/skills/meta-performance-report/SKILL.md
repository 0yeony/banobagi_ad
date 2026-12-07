---
name: meta-performance-report
description: 사용자가 지정한 기간·범위의 메타 광고 성과를 보고한다(일일 리포트가 아닌 맞춤 조회). "지난주 성과", "11월 성과", "이번 달 효율", "10/1~11/17 성과", "warm이랑 cold 비교", "캠페인별 성과", "새 광고 성과 보고해줘", "/meta-report" 같은 요청에서 사용한다. 매일 아침 정형 리포트는 meta-daily-report를 쓴다.
metadata:
  version: "0.9.1"
---

# 기간 성과 보고

## 먼저 읽기
- `${CLAUDE_PLUGIN_ROOT}/references/operating-principles.md`
- `${CLAUDE_PLUGIN_ROOT}/references/live-discovery.md`
- `${CLAUDE_PLUGIN_ROOT}/references/metric-interpretation.md`
- `${CLAUDE_PLUGIN_ROOT}/references/mcp-notes.md`

## 순서
1. 기간·범위를 확정한다. 말이 모호하면 해석한 기간을 첫 줄에 적는다(예: "지난주 = 11/16(월)~11/22(일)로 봤습니다").
2. 필드 확인 → 대상 캠페인 찾기(live-discovery. 과거 기간이면 그 기간에 광고비가 있던 캠페인).
3. 세트 레벨 조회, 구매·전환값은 세트 합산으로 캠페인 합계. 필요하면 광고 레벨(페이지 끝까지).
4. 추이는 `time_increment: "1"`. 14일 이상이면 일별 표 대신 요약(최고·최저일, 행사일)으로.
5. 신규 광고는 같은 세트의 기존 광고와 비교.
6. 합계가 변했으면 세트 지출 비중 변화를 먼저 보여 준다.

## 산출물
결론 한 문장 → 세트별 표(광고비·구매·CPR·전환값·ROAS·링크 클릭당 비용·링크 CTR·CPM·빈도·지출 비중) → 주목할 광고(ID·링크) → 주의 → 다음에 할 수 있는 말("원인 진단해줘" 등).

## 하지 않는 것
쓰기 도구 호출, 3일 미만 데이터로 끄기 판단, 클릭당 비용만으로 결론.
