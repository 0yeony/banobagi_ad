# 설계도 — banobagi-meta-ads v0.9.1

## 목표
자연어로 바노바기 메타 광고의 세팅·운영·리뷰·분석을 한다. 원 담당자가 없어도, 광고 경험이 적은 사람도 같은 품질로.

## 핵심 설계 결정
1. **실계정 우선**: 캠페인 구조는 자주 바뀐다. ID를 외우지 않고 매번 운영 중 캠페인을 찾는다(references/live-discovery.md).
2. **시트가 정본**: 계정·세트·예산·픽셀·소재 기본값·광고 세팅·변경 이력(작업 기록)은 구글 세팅 시트. 패키지 설정 파일에는 시트 위치와 판정 기준값만.
3. **실측된 API 동작만 규칙으로**: 2026-11-23 실계정 조회로 확인한 것(references/metric-interpretation.md §1, mcp-notes.md).
4. **3겹 안전장치**: 운영 원칙(승인 규칙) → 훅(쓰기 확인·위험 패턴 차단) → 앱 확인창.

## 전체 구조
```mermaid
flowchart TB
  U[운영자] -->|말로 요청·승인| S
  subgraph P[banobagi-meta-ads]
    S[스킬 9개]
    R[references 규칙]
    C[config 시트 위치·기준값]
    A[meta-analyst 조회 전용]
    H[훅]
    T[대시보드 템플릿]
  end
  S --> R & C
  S -.조회 위임.-> A
  S -->|조회| M[(메타 광고)]
  A -->|조회| M
  S -->|승인된 쓰기| H --> M
  S <-->|기준 읽기·결과 기록| G[(구글 세팅 시트)]
  S --> O[리포트 · 대시보드 · PPT]
```

## 스킬 흐름
```mermaid
flowchart LR
  ST[meta-start 점검·오늘 할 일] --> DR[meta-daily-report]
  DR -->|문제| DG[meta-efficiency-diagnosis]
  DG -->|실행 목록 + 승인| AP[meta-apply-changes]
  AP -->|시트 기록| SH[(세팅 시트)]
  AP -->|추적| SC[meta-scheduled-check]
  CS[meta-creative-setup] -->|PAUSED 등록 → 검수| AP
  PR[meta-performance-report]
  DB[meta-dashboard]
  PPT[meta-spend-report-ppt]
```

| 스킬 | 쓰기 | 역할 |
|---|---|---|
| meta-start | 없음 | 연결 점검, 운영 중 캠페인, 오늘 할 일 |
| meta-daily-report | 없음 | 정본 일일 리포트 ①~⑤ |
| meta-performance-report | 없음 | 맞춤 기간 성과 |
| meta-efficiency-diagnosis | 없음 | 원인 진단, 소재 신호등, 변경안 |
| meta-apply-changes | 승인 후 | 끄기·켜기·예산·타겟·삭제·이름 + 시트 기록 |
| meta-creative-setup | 승인 후 | 시트 기반 소재 세팅(PAUSED) |
| meta-spend-report-ppt | 없음 | 소재별 소진 PPT |
| meta-scheduled-check | 예약 생성만 | 조회 전용 예약 |
| meta-dashboard | 없음 | 실시간 대시보드 |

## 데이터 규칙 요약
- 구매 = 공유 항목 구매. 캠페인 레벨은 mixed → 세트 합산. 세트·광고 레벨에서 ROAS 계산.
- 링크 클릭당 비용, 링크 CTR. 14일 이상 일별 추이. 당일분 제외, 7일 기여 지연.
- 소재는 같은 세트 안에서만 비교. 프로모션·테스트 분리. 위너 3게이트(학습 상태는 사람 확인).

## 승인·안전장치
```mermaid
sequenceDiagram
  participant U as 운영자
  participant C as Claude
  participant H as 훅
  participant M as 메타
  participant G as 시트
  C->>M: 대상 재조회
  C->>U: 실행 목록 표(전→후, 영향)
  U->>C: 승인
  C->>H: 쓰기 호출
  H-->>C: 위험 패턴이면 차단(이유 반환)
  H->>U: 확인창
  U->>H: 허용
  H->>M: 실행
  C->>M: 재조회로 반영 확인
  C->>G: 작업 기록 탭에 기록
  C->>U: 변경 전/후 표
```

## 파일 구조
```
banobagi-meta-ads/
├── .claude-plugin/plugin.json
├── README.md · CONNECTORS.md · CHANGELOG.md
├── config/accounts/banobagi.yaml        시트 위치·판정 기준값
├── references/                          운영 원칙·실계정 찾기·지표 해석·MCP 주의·시트 사용법·검수·용어집·카피·리포트 형식·견본
├── skills/                              9개
├── agents/meta-analyst.md               조회 전용
├── hooks/hooks.json                     쓰기 확인·위험 패턴 차단
├── assets/dashboard-template.html       실시간 대시보드
└── docs/                                설계도·인수인계서·인수 테스트
```

## 새 광고 등록 (초안 모드)
```mermaid
sequenceDiagram
  participant C as Claude
  participant M as 메타(초안)
  participant L as 메타(실계정)
  C->>M: 광고 생성 → DRAFT
  C->>M: 초안 상태 PAUSED 저장 · 확인
  C->>L: 이번 광고만 게시(publish_as_active=false)
  C->>L: 재조회 → PAUSED 확인(ACTIVE면 즉시 단독 끄기)
  Note over C,L: 사람 검수(광고 관리자) → "켜줘" → publish_as_active=true
```

## 알려진 한계
- 훅의 규칙 검사는 프롬프트 훅(LLM 판정)이라 100% 결정적이지 않다. 확인창(ask)이 앞단에 있고, 예약 실행은 `scheduled_task_run`·조회 전용 문구·확인창 3중으로 막는다. 실기기 동작은 인수 테스트 C-1·C-8·C-10으로 확인한다.
- 초안 상태 PAUSED 저장이 게시 때 지켜지는지는 도구 설명 기반이다 → 캠페인이 꺼진 상태에서 C-9로 먼저 확인한다.
- 학습 상태, 픽셀 지정, 노출 위치별 이미지 소재의 카탈로그 설정은 API로 안 된다 → 광고 관리자.
- 한글 이름 변경이 깨질 수 있다 → 재조회, 실패 시 광고 관리자.
