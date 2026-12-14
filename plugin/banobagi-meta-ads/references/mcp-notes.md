# 메타 광고 MCP 사용 주의 (실측·실패 사례 기반)

## 도구 이름
메타 광고 도구 이름은 `mcp__<연결ID>__ads_*` 형식이고 연결ID는 설치마다 다를 수 있다. 세션에서 실제 이름을 확인해 쓴다.

## 조회
- **필드 확인은 필수**: 세션에서 처음 조회하기 전, 요청할 필드를 `ads_get_field_context`로 한 번에 확인하고 canonical 이름을 쓴다.
- 응답의 `ad_entities`는 JSON **문자열**일 수 있다 → 문자열이면 다시 parse.
- **숫자 형식이 두 가지다**(2026-06 이전과 이후가 다름). 모두 처리한다:
  - 금액: `"₩1,234 KRW"` 문자열 또는 `{"value":"1234","unit":"KRW"}` 객체
  - 결과: `"3 (Purchases with shared items)"` 문자열 / `{"indicator":…, "values":[{"value":"3"}]}` / `{"indicator":…, "value":"Not available"}` / `"Not available"`
  - CTR: `"0.81%"`(ctr) 또는 `"1.311015"`(website_ctr)
  - 날짜: `"2026-11-09"` 또는 `"2026년 6월 29일"`
  - 값 없음: `null`
- 광고 레벨 목록은 **페이지가 나뉜다**(`pagination.next_cursor`). 다음 페이지를 다른 인자는 그대로 두고 cursor만 넣어 끝까지 받는다.
- 광고 레벨은 `filtering`에 `{"field":"amount_spent","operator":"GREATER_THAN","value":["0"]}`을 함께 넣으면 광고비가 있는 광고만 와서 페이지가 줄어든다(실측: 20개 한 번에).
- 계정 레벨(level=account)은 필터·정렬·`cost_per_result` 불가.
- 하위 조회: 캠페인의 세트 → `filtering [{"field":"campaign.id","operator":"IN","value":[…]}]`, 세트의 광고 → `adset.id`. 특정 ID만 → `object_ids`.
- "직전 7일" 같은 preset이 없는 기간은 `time_range`에 `{"since":"YYYY-MM-DD","until":"YYYY-MM-DD"}` **문자열**로.
- `time_increment`는 문자열(`"1"`).
- 결과값이 비어 오면(`{}`) 결과 필드만 따로 다시 조회한다(과거 사례, 2026-11 실측에선 재현 안 됨).
- `ads_get_ad_preview`는 광고당 약 1만 5천 자 → 반복 호출 금지. 광고 문구는 미리보기 텍스트에서 확인된다.
- 광고 단위 합계와 계정 합계는 수십 원 다를 수 있다 → 보고에 표기.

## 초안(draft) 모드 — 이 계정은 초안 모드다 (2026-11-23 도구 설명 확인)
- 생성(`ads_create_ad`·`ads_create_ad_set`·`ads_create_campaign`)은 실계정에 바로 만들어지지 않고 **초안(status=DRAFT)**으로 쌓인다. 실계정 조회에는 보이지 않는다 → `ads_get_ad_entities`에 `object_state="draft"`로 확인(`ad_object_id`, `values.<필드>.new`, `active_errors`).
- **초안을 게시하면 켜진 상태(ACTIVE)로 나갈 수 있다**("published objects go live ACTIVE"). 검수 전 게시는 돈이 나가는 경로다.
- **새 광고를 꺼진 상태로 등록하는 정해진 순서**:
  1. 생성 → 응답 status가 DRAFT인지 확인(DRAFT가 아니면 비초안 모드라 실계정에 PAUSED로 생성된 것 → 3단계 확인만).
  2. 각 새 광고에 `ads_update_entity` `fields={"status":"PAUSED"}`를 보내 **초안 상태를 PAUSED로 저장**하고, `object_state=draft` 조회로 `values.status.new == "PAUSED"`를 확인. 확인 안 되면 멈추고 보고.
  3. 게시: `ads_activate_entity`에 `entity_id`=새 광고 하나, `entity_type="ad"`, `object_ids`=[이번에 만든 새 광고 ID들만], `publish_as_active=false`.
  4. 실계정 재조회로 새 광고가 **PAUSED**인지 확인. 하나라도 ACTIVE면 즉시 그 광고만 `{"status":"PAUSED"}` 단독 호출로 끄고 사용자에게 알린다.
  - 부모 캠페인·세트가 꺼져 있는 동안 처음 시험하면 혹시 켜져도 돈이 나가지 않는다(인수 테스트 C-9).
- **켜기**("검수 끝, 켜줘"): 대상 광고마다 `ads_activate_entity`(`entity_type="ad"`, `publish_as_active=true`). 실계정에서 ACTIVE 확인. 부모 세트·캠페인이 꺼져 있으면 "광고는 켜졌지만 세트/캠페인이 꺼져 있어 노출되지 않습니다"라고 알리고, 부모를 켤지 따로 묻는다(켤 때는 캠페인 → 세트 → 광고 순서).
- **켜져 있던 캠페인·세트를 다시 켤 때**(재개): 먼저 `ads_get_ad_entities`에 `object_state="draft"`, `object_ids=[그 캠페인 또는 세트]`로 **대기 중인 초안**이 있는지 본다.
  - 초안이 없으면 → `ads_activate_entity`에 `entity_id`=그 대상, `entity_type` 맞게, `object_ids` 없이 부른다(그 대상만 켜진다. 자식은 따로 켜야 한다). 캠페인 → 세트 → 광고 순서.
  - 초안이 있으면 → `object_ids` 없이 부르면 그 아래 초안이 **전부 게시**된다. 멈추고 초안 목록을 보여 준 뒤, 게시할지(실행 목록으로 승인) 정리할지 사용자에게 묻는다.
  - `allow_partial_publish`·`ignore_validation_errors`는 쓰지 않는다(훅 차단).
- 초안 게시 응답 PUBLISHING은 완료가 아니다. 실계정 재조회로 확인하고, 안 보이면 "처리 중"으로 보고한다(재시도 반복 금지).

## 수정
- **끄기(PAUSED)는 단독 호출**: 게시된 대상에 `fields={"status":"PAUSED"}`만 보내면 즉시 반영(`is_draft=false`). 이후 `ads_activate_entity`를 **부르지 않는다**(일시정지가 풀릴 수 있음). 다른 필드와 섞으면 초안이 되고, 그 초안을 게시하면 다시 켜질 수 있다.
- 그 밖의 수정은 초안 모드면 초안으로 저장된다(`is_draft=true`) → `active_errors` 확인 → `ads_activate_entity`로 게시. 게시 직후 `IN_PROCESS`는 정상일 수 있다.
- 초안 모드가 꺼진 계정에서는 켜져 있는 대상을 수정하면 **자동으로 꺼질 수 있다**(`status_forced_to_paused=true`). 응답에 이 값이 있으면 사용자에게 알리고, 원래 켜져 있었으면 승인받아 다시 켠다.
- 삭제(`status: DELETED`): 응답의 `is_draft`를 확인하고 true면 삭제 목록을 다시 확인받아 게시한다.
- 타겟 수정은 **전체 교체**다. 기존 타겟을 조회해 그대로 바탕으로 쓴다.
  - 조회 응답의 번호 키 객체(예: `{"0":"facebook","1":"instagram"}`)는 배열(`["facebook","instagram"]`)로 바꾼다.
  - 읽기 전용 키(`effective_*`, `page_types`, `dt_consolidation_state`)는 뺀다.
  - 그대로 유지할 것: 노출 위치(`publisher_platforms`, `*_positions`), `custom_audiences`, **`excluded_custom_audiences`**(cold가 warm 대상을 빼는 설정), `targeting_automation`, `targeting_relaxation_types`, `targeting_optimization`, `locales`, 나이·성별, 지역.
  - `custom_audiences`·`excluded_custom_audiences` 항목은 조회 응답에 이름 등 부가 키가 붙어 온다 → `{"id": "…"}`만 남긴다.
  - 보내기 전 바뀌는 키만 전 → 후 표로 보여 주고 승인받는다.
- warm(맞춤 타겟 전용)은 `targeting.targeting_automation.advantage_audience=0` 유지, 도구 **최상위 인자** `advantage_audience_off_reason="CUSTOM_AUDIENCE_ONLY"`.
- 예산은 KRW **원 단위 정수**. 도구 설명의 "minor unit (e.g. cents)" 때문에 100을 곱하지 않는다(KRW는 소수 단위가 없다).
- 예산 변경은 meta-apply-changes의 금액 확인 규칙을 따른다(현재의 2배 초과면 금액 재입력, 하루 200만 원 초과는 훅 차단).
- 세트 생성 때 VALUE 최적화가 거절되면 다른 값으로 만든 뒤 VALUE로 수정.
- 픽셀(데이터셋)은 이 계정에서 MCP로 선택할 수 없다 → 광고 관리자.
- 보관(ARCHIVED) 금지. 도구 설명은 보관 후 삭제가 가능하다고 하나, 현장에서는 메타 연결 도구로 삭제되지 않은 사례가 있다. 보관하지 않으면 문제가 없다.
- **한글 이름 쓰기**가 깨지거나 반영되지 않을 수 있다(2026-06 사례: success인데 이름 그대로, 일부 글자 변형). 변경 뒤 반드시 재조회. 안 되면 재시도하지 말고 광고 관리자 직접 수정 안내. 반영 안 된 원인이 초안 미게시일 수 있으니 `is_draft`도 확인.

## 소재
- **정본은 시트 'AI 작업 지침' 1-6·1-7**이다. 아래는 2026-11-26 실제 계정 테스트로 확인한 방법(저장소 docs/verified-recipes.md).
- **카탈로그(All Products)까지 들어가는 광고 만들기**: `ads_create_ad`의 inline creative에 `degrees_of_freedom_spec.creative_features_spec.product_extensions = OPT_IN`과 `creative_sourcing_spec.associated_product_set_id = <All Products ID>`를 함께 넣는다. 광고 관리자 '광고 소스'에 카탈로그·All Products가 들어간다(담당자 확인).
- **노출 위치별 이미지 광고**(기본 세팅값: 1:1 + 세로 4:5(1080x1350)·9:16): 위와 같은 `ads_create_ad` inline creative에 `object_story_spec`(page_id, instagram_user_id만) + `asset_feed_spec`(images에 adlabels, `optimization_type=PLACEMENT`, `asset_customization_rules`로 위치별 이미지 지정) + 위의 degrees_of_freedom_spec·creative_sourcing_spec을 함께 넣는다. `ads_create_creative`의 placement_customizations로는 카탈로그를 넣을 수 없으니 카탈로그가 필요하면 쓰지 않는다.
- **URL 매개변수**: `url_tags = "utm_source=facebook&utm_medium=display&utm_campaign=md_metacoads-A020461"`을 처음부터 넣는다(2026-12-02 기준 변경. 그 전엔 올리브영 쪽에서 자동으로 붙었으나 빠지는 광고가 있었다). 타사 보고는 자동으로 붙는다.
- **카탈로그(동적) 광고 문구**: 템플릿 `{{product.name}}` / 한 줄 문구 / `{{product.price strip_zeros}} ➞{{product.current_price strip_zeros}}`. 정가→할인가가 보이고 여러 제품이 섞이므로 "10+2 기획" 같은 단일 오퍼 대신 "지금 올리브영에서 할인 중🎁"처럼 모든 제품에 맞는 문구를 쓴다(담당자 결정 2026-12-07). 크리에이티브는 `ads_create_creative`에 `product_set_id`(All Products)·page·IG·link·CTA SHOP_NOW·url_tags로 만든다.
- **초안 광고의 크리에이티브 교체**: 게시 전 초안 광고는 `ads_update_entity` `fields={"creative":{"creative_id":"…"}}`로 바꿀 수 있다(2026-12-07 확인).
- 어드밴티지+ 크리에이티브 기본 보강은 끈다(기본 세팅값). 크리에이티브 생성 때 `degrees_of_freedom_spec.creative_features_spec`에 기능별 `{"enroll_status":"OPT_OUT"}`을 넣고, 응답의 `additional_info.advantage_plus_creative_defaults`로 켜진 것이 없는지 확인한다. **노출 위치별(placement) 크리에이티브는 도구 설명상 opt-out이 무시된다** → 검수 때 광고 관리자에서 사람이 끈다(review-checklist의 "나머지 어드밴티지+ 기능 모두 끔").
- 노출 위치별 이미지 소재(placement-customized)는 만든 뒤에는 API로 Advantage+ 소재 보강·카탈로그 설정을 못 바꾼다 → 처음 만들 때 위 방법으로 넣는다.
- `product_extensions_product_set_id`를 넣으면 거절된다. product_extensions만 켜면 '광고 소스'에 카탈로그가 들어가지 않는다 → 위의 `associated_product_set_id` 방법을 쓴다.
- 광고 관리자에서 검수·수정하면 `creative_id`가 바뀐다(대기 중인 수정이 켜는 순간 함께 게시되는 경우 포함) → 재조회해 시트 '광고 세팅' T열(크리에이티브 ID) 갱신.

## 파일 업로드 (2026-12-14 확정: 채팅 업로드 창)
- **방법은 하나**: `ads_creative_upload_media`(source=LOCAL_FILE, ad_account_id) → 대화 안에 메타 업로드 창이 뜬다 → 사용자가 Choose files → Continue → 자동으로 채워진 메시지(이미지 hash·영상 video ID)를 보낸다. 사용자는 광고 관리자를 열지 않는다. 사람용 안내: 저장소 `docs/upload.md`.
- **받은 뒤 확인**(광고는 만들지 않는다):
  1. `ads_get_ad_images`에 받은 hash를 넣어 width·height를 조회 → 1:1(1080x1080) / 4:5(1080x1350) / 9:16(1080x1920) 판정. 허용 오차 1.5% 안팎이면 같은 비율로 본다. 가로 600px 미만은 경고.
  2. 파일 이름으로 시트 '광고 세팅' 탭의 행을 찾는다: G열 `파일 1:1`, H열 `파일 세로 4:5·9:16`. 정확히 같은 이름이면 그 소재 코드, 숫자 꼬리((1)·-1·_1)만 다르면 "비슷한 기존 소재"로 묻는다. 시트에 없으면 새 소재 후보로 다음 소재 코드를 제안만 한다.
  3. 결과 표: 파일 이름 · hash · 크기·비율 · 짝지은 소재 코드 · 빠진 비율·문제.
- 드라이브 파일은 먼저 PC로 내려받게 안내한다.
- **안 되는 길**(같은 시도 반복 금지): `ads_create_upload_url`은 이 계정에 아직 안 열림("gradually rolled out") / `ads_creative_upload_local_image`의 rupload 주소로 Claude가 직접 보내기 실패(ProcessingFailedError·NotAuthorized) / 드라이브 공개 링크를 URL 업로드에 넣으면 메타가 못 받음(robots.txt) / 아티팩트 `/_blob/` 주소는 공개가 아님 / 아티팩트 페이지에서 메타 직접 요청은 CSP로 막힘. `ads_create_upload_url`이 열리면 웹 페이지 → Claude → 메타 경로를 다시 검토한다.

## 보고서용 이미지
- 영상: API `picture`는 160px → 공개 영상 페이지(`facebook.com/watch/?v=<video_id>`) `og:image`로 1080px 표지.
- 이미지·카탈로그형: `thumbnail_url` 안의 `facebook.com/ads/image/?d=<토큰>` 주소 → 원본 크기.
- 순수 카탈로그(DPA) 광고는 고정 이미지가 없다 → "카탈로그(동적)".
