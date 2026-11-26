# banobagi-meta-ads (v0.3.0)

메타 광고 운영을 팀 공통 기준으로 돌리기 위한 Claude 플러그인. 조회·분석·초안 작성은 Claude가 하고, 사람은 판단과 승인만 한다.

## 두 층 구조
- 공통 층(`references/`): 운영 원칙, 지표 해석, MCP 주의, 카피 규칙. 다른 브랜드·계정에도 그대로 쓴다.
- 계정 층(`config/accounts/<brand>.yaml`): 계정 ID, 세트 구조, 픽셀, 링크, 소재 기본값, 판정 기준값. 계정마다 바꿔 끼운다.

## 구성 요소
| 종류 | 이름 | 하는 일 |
|---|---|---|
| 스킬 | meta-performance-report | 성과 보고(결론→표→주의) |
| 스킬 | meta-efficiency-diagnosis | 원인 진단, 소재 신호등·위너 판정, 변경안+승인 질문 |
| 스킬 | meta-apply-changes | 승인된 변경 적용→게시→재조회 확인 |
| 스킬 | meta-creative-setup | 시트의 'AI 작업 지침' 탭을 읽고 소재 등록(카탈로그 포함, 꺼진 상태로 게시) |
| 스킬 | meta-spend-report-ppt | 기간별 소재 소진 PPT |
| 스킬 | meta-scheduled-check | D+2 퀵 / D+7 트렌드 예약 점검(조회 전용) |
| 스킬 | meta-dashboard | 실시간 연동 대시보드 |
| 에이전트 | meta-analyst | 조회 전용 분석(본 대화 맥락 절약) |
| 훅 | 쓰기 전 확인 | 메타 쓰기 도구 호출 시 사용자 확인 요청 |
| 훅 | 보관·타겟 점검 | ARCHIVED 차단, 노출 위치 빠진 타겟 수정 차단 |

## 쓰는 법 (예시 문장)
- "어제 성과 보고해줘" / "주간 성과" → 성과 보고
- "CPC가 너무 높아" / "소재 효율 봐줘" → 진단
- "1안으로 진행" / "검수 끝 켜줘" → 적용
- "문구 써줘" → "시트 처리해줘" → "켜줘" → 세팅
- "10/1~11/17 소재별 소진 PPT" → PPT
- "내일 퀵 보고, 일주일 뒤 트렌드" → 예약 점검
- "대시보드 만들어줘" → 대시보드

## 설치 전 준비
`CONNECTORS.md` 참고(메타 광고 필수, 세팅 시 구글 시트·드라이브).

## 문서
- `docs/ARCHITECTURE.md` — 설계도
- `docs/HANDOVER.md` — 인수인계서(운영 루틴, 문제 해결, 테스트 체크리스트, 현재 상태)

## 수정
- 기준 수치·ID: `config/accounts/banobagi.yaml`
- 규칙: `references/*.md`
- 바꾼 뒤 `plugin.json` 버전을 올리고 다시 패키징해 팀에 배포한다.
