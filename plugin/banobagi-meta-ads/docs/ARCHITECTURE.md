# 설계도 — banobagi-meta-ads v0.3.0

## 1. 목표
메타 광고 운영의 조회·분석·초안 작성·실행 준비를 Claude가 맡고, 사람은 판단과 승인만 한다. 팀원 누구나 같은 규칙·같은 결과물을 얻도록 규칙과 계정 설정을 플러그인 하나에 담는다.

## 2. 전체 구조

```mermaid
flowchart TB
  U[운영자] -->|요청·승인| S
  subgraph P[플러그인 banobagi-meta-ads]
    S[스킬 7개] --> R[공통 층 references]
    S --> C[계정 층 config]
    S -.조회 위임.-> A[meta-analyst 조회 전용]
    H[훅: 쓰기 확인 / 보관·타겟 차단]
  end
  S -->|조회| M[(Meta Ads MCP)]
  A -->|조회| M
  S -->|승인된 쓰기| H --> M
  S -->|세팅| G[(구글 시트·드라이브)]
  S -->|보고서| O[PPT · 대시보드 · 채팅 보고]
```

## 3. 두 층
| 층 | 위치 | 내용 | 바뀌는 빈도 |
|---|---|---|---|
| 공통 층 | `references/operating-principles.md` | 승인·생성·보고 원칙, 금지사항 | 드묾 |
| 공통 층 | `references/metric-interpretation.md` | 구매·ROAS 조건부 규칙, 지표 해석, 진단 순서, 소재 신호등, 위너 3게이트, 가드레일 | 가끔 |
| 공통 층 | `references/mcp-notes.md` | MCP 오류·함정, 초안 모드, 이미지 수집 | 가끔 |
| 공통 층 | `references/copy-rules.md` | 카피·심의 규칙 | 가끔 |
| 계정 층 | `config/accounts/banobagi.yaml` | 계정·페이지·카탈로그·세트·픽셀·링크·시트 ID, 소재 기본값, 네이밍, 판정 기준값 | 자주 |

스킬은 실행할 때마다 계정을 다시 조회한다. config는 참고 스냅샷이다.

## 4. 스킬 지도와 흐름

```mermaid
flowchart LR
  R1[성과 보고] -->|문제 발견| D1[효율 진단]
  D1 -->|변경안 + 승인 질문| AP{사용자 승인}
  AP -->|승인| X[변경 적용]
  X -->|추적| SC[예약 점검 D+2·D+7]
  SC -->|조회 전용 보고| R1
  ST[소재 세팅 PAUSED 생성] -->|검수 후 켜줘| X
  PPT[소진 PPT]
  DB[대시보드]
```

| 스킬 | 입력 | 산출물 | 쓰기 |
|---|---|---|---|
| meta-performance-report | 기간, 세트 | 결론·세트별 표·주의 | 없음 |
| meta-efficiency-diagnosis | 지표, 기간 | 원인·근거 표·변경안 2~3개·승인 질문 | 없음 |
| meta-apply-changes | 직전 승인안 | 변경 전/후 표·반영 확인 | 승인 후 |
| meta-creative-setup | 폴더 경로 | 시트 행·PAUSED 광고·미리보기 링크 | 승인 후 |
| meta-spend-report-ppt | 시작일, 종료일 | .pptx | 없음 |
| meta-scheduled-check | 변경 내용 | 1회성 예약 2개 | 예약 생성만 |
| meta-dashboard | 없음 | 실시간 대시보드 | 없음 |

## 5. 승인·안전장치 흐름

```mermaid
sequenceDiagram
  participant U as 운영자
  participant C as Claude(스킬)
  participant H as 훅
  participant M as Meta Ads
  C->>M: 조회(상태·지표)
  C->>U: 변경안(전→후, 효과, 위험)
  U->>C: 승인
  C->>M: 대상 재조회
  C->>H: 쓰기 호출
  H->>U: 확인 요청(ask)
  H-->>C: ARCHIVED·노출위치 누락이면 차단
  U->>H: 허용
  H->>M: 실행(초안이면 게시)
  C->>M: 재조회로 반영 확인
  C->>U: 변경 전/후 표
```

안전장치는 3겹이다: ① 운영 원칙(스킬이 읽는 규칙), ② 훅(규칙만으로 지켜지지 않을 수 있는 쓰기·보관·타겟 실수 차단), ③ Claude 앱의 도구 권한 확인.

## 6. 판정 로직 요약
- 구매 = `results`(공유 상품 구매). 전환값(`result_values`)이 잡히면 ROAS 계산, 안 잡히면 구매·CPR만.
- 링크 클릭당 비용은 `cost_per_link_click`. 판단은 14일 이상 일별. 3일 미만은 판정 보류.
- 합계 악화 시 세트 지출 비중 → CPM → CTR → 특정 광고 순으로 원인 분리.
- 소재는 같은 세트 안에서만 비교. 프로모션 소재는 별도 트랙. 위너는 7일·러닝·10~15건 3게이트.

## 7. 파일 구조
```
banobagi-meta-ads/
├── .claude-plugin/plugin.json
├── README.md · CONNECTORS.md
├── config/accounts/banobagi.yaml
├── references/ operating-principles · metric-interpretation · mcp-notes · copy-rules
├── skills/ meta-performance-report · meta-efficiency-diagnosis · meta-apply-changes
│           meta-creative-setup · meta-spend-report-ppt · meta-scheduled-check · meta-dashboard
├── agents/meta-analyst.md
├── hooks/hooks.json
└── docs/ ARCHITECTURE.md · HANDOVER.md
```

## 8. 확장
- 새 브랜드·계정: `config/accounts/<brand>.yaml`을 복사해 값만 바꾼다. 스킬은 config를 기준으로 계정을 고른다.
- 전환 영상 기획(storyboard)은 성격이 달라 별도 플러그인으로 분리 권장.
