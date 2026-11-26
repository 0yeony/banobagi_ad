# 연결(커넥터) 안내

인증은 플러그인에 담을 수 없다. 팀원 각자 아래 커넥터를 먼저 연결한다. 연결 도구와 플러그인을 쓸 수 있는 Claude 유료 플랜(Pro·Max·Team·Enterprise)이 필요하다.

| 역할 | 커넥터 | 필요한 스킬 | 필수 |
|---|---|---|---|
| 광고 조회·변경 | 메타(Facebook) 광고 | 전체 | 필수 |
| 소재 세팅 시트 | 구글 시트 | meta-creative-setup | 세팅 시 |
| 소재 이미지 폴더 | 구글 드라이브 | meta-creative-setup | 세팅 시 |
| PPT 생성 | (기본 제공 pptx 스킬) | meta-spend-report-ppt | 보고 시 |

## 팀원 설정 순서
1. Claude 커넥터 설정에서 메타(Facebook) 광고를 연결한다. 본인 메타 계정이 config의 광고 계정에 권한이 있어야 한다.
2. 세팅 업무를 하면 구글 시트·드라이브도 연결하고, `config/accounts/banobagi.yaml`의 `setup_sheet` 시트에 접근 권한을 받는다.
3. 플러그인을 설치한다.
4. "어제 성과 보고해줘"로 동작을 확인한다.
