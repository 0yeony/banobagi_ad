# 온보딩 자료

광고 세팅을 처음 하는 담당자용 슬라이드 27장. 같은 내용이 두 형태로 있다.

| 형태 | 위치 | 비고 |
|---|---|---|
| 웹 슬라이드 | claude.ai 아티팩트 (소유자 비공개, 필요할 때 공유) | 원본. `deck/project/`가 그 파일 사본 |
| PowerPoint | `바노바기_메타광고세팅_온보딩.pptx` | 글자·도형이 편집 가능한 상태로 들어 있음 |

## 구성 (2026-11-26 v2)
1. 먼저 알아 둘 말: 캠페인·세트·광고, cold·warm, 광고가 보이는 모습, 이미지 비율
2. 전체 흐름 + **프로그램 도입**: 준비물 → GitHub 초대 → dist에서 zip 받기 → 연결 도구 → 스킬 설치 → 확인
3. 시트 탭, AI 작업 지침 탭, AI에게 하는 말 다섯 가지
4. 광고 세팅 탭 쓰는 법: 칸별 설명, 목록 칸, 확인(자동), 등록 요청 전 셀프 점검
5. 등록 후: 켜기 전 확인(미리보기·타사 보고·URL 매개변수·카탈로그), 작업 기록, 뷰, 새 세트
6. 여섯 가지 약속, 자주 묻는 질문

프로그램 도입 장의 GitHub·설정 화면은 실제 캡처가 아니라 그린 예시다. 메뉴 이름은 앱 버전에 따라 다를 수 있다.

## 파일
| 경로 | 내용 |
|---|---|
| `deck/project/` | 웹 슬라이드 원본(deck.json 순서, deck.css, slides/*.html) |
| `img/` | 슬라이드에 쓴 시트·광고 관리자 캡처 (예시 행만, 실제 광고 없음) |
| `render_html.py` | 슬라이드를 한 장의 HTML로 펼침(이미지 주소를 `img/`로 바꿈) |
| `extract.js` | 펼친 HTML에서 도형·글자·이미지 위치를 뽑음 |
| `build_pptx.js` | 뽑은 위치로 PPTX 생성 |

## PPTX 다시 만들기
웹 슬라이드를 고친 뒤 `deck/project/`를 아티팩트 최신본으로 바꾸고 아래를 돌린다. Chrome, Python, Node, `pptxgenjs`, Pretendard 글꼴이 필요하다. Windows에서 경로가 길면 Python이 파일을 못 읽으니 짧은 경로에 복사해서 돌린다.

```
python render_html.py . out.html extract.js
chrome --headless=new --allow-file-access-from-files --virtual-time-budget=8000 --window-size=1920,1080 --dump-dom file:///.../out.html > dom.html
# dom.html의 <pre id="DATA"> 안 base64를 풀어 layout.json으로 저장
node build_pptx.js layout.json 바노바기_메타광고세팅_온보딩.pptx
```

새 캡처 이미지를 쓰면 `render_html.py`의 blob 주소 ↔ 파일 이름 표에 한 줄 추가한다.
