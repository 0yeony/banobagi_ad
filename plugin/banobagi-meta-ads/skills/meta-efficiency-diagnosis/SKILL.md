---
name: meta-efficiency-diagnosis
description: 메타 광고 효율이 나빠진 원인을 찾고, 소재별 신호등·위너를 판정해 승인용 변경안을 만든다. "왜 떨어졌어", "CPC가 너무 높아", "CPA 올랐어", "구매가 안 나와", "효율 진단", "소재 판정해줘", "어떤 소재 꺼야 해?", "위너 뭐야", "/meta-diagnose" 같은 질문에서 사용한다. 실행은 하지 않고, 승인되면 meta-apply-changes로 넘긴다.
metadata:
  version: "0.9.2"
---

# 효율 진단 · 소재 판정

## 먼저 읽기
- `${CLAUDE_PLUGIN_ROOT}/references/operating-principles.md`
- `${CLAUDE_PLUGIN_ROOT}/references/live-discovery.md`
- `${CLAUDE_PLUGIN_ROOT}/references/metric-interpretation.md` (§3 진단 순서, §4 신호등, §5 위너, §7 분리, §8 가드레일)
- `${CLAUDE_PLUGIN_ROOT}/references/mcp-notes.md`
- `${CLAUDE_PLUGIN_ROOT}/references/sheet-guide.md` (세트 표·픽셀·행사 캘린더)

## 순서 — 세트·계정 효율이 나빠졌을 때
metric-interpretation §3을 그대로 따른다. 세트 간 비교 전 픽셀 확인. 학습 상태는 사용자에게 광고 관리자 '게재' 열 확인을 부탁한다.

## 순서 — 소재 판정
1. 광고 레벨, 세트별, 최근 7일 + 일별, `created_time`, 페이지 끝까지.
2. 같은 세트 안에서만 신호등 판정(최근 7일). 70,000원·구매 0 규칙은 생성 이후 누적으로. 프로모션·테스트 분리. OFF 필요 시점. 다른 계정은 진단 내용만 설명하고 변경안을 내지 않는다(담당 범위).
3. 가드레일: 끈 뒤 세트 활성 소재가 5개 미만이면 신규 1~2개 보충 제안, 5개 초과면 정리 후보 제안. 행사 4~6주 전이면 경고.
4. 시트 '광고 세팅'의 사용 종료일이 지난 소재도 끄기 후보로 표시.

## 산출물
1. 결론(원인) 한 문장.
2. 근거 표.
3. 변경안 2~3개 — 각각 **실행 목록 표**(대상 이름·ID, 바뀌는 항목, 전 → 후, 예상 효과, 위험). 같은 세트 변경은 한 안으로 묶되, 끄기와 다른 수정은 별도 호출이 된다고 적는다.
4. 하지 말아야 할 변경.
5. "어느 안으로 할까요? '1안 진행'처럼 말해 주세요."

## 하지 않는 것
승인 전 실행, 클릭당 비용만 보고 warm·카탈로그 광고 축소, 관심사 타겟 ID 지어내기.
조회가 많으면 meta-analyst 에이전트(조회 전용)에 맡기고 결론·표·근거만 받는다.
