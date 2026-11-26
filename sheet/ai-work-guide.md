# AI 작업 지침 (시트 탭 사본)

> 원본은 구글 시트의 `AI 작업 지침` 탭이다. AI는 항상 시트를 읽는다. 이 파일은 버전 관리와 검토용 사본으로, 시트를 고치면 이 파일도 같이 고친다. (사본 기준일 2026-11-26)
> 괄호 안 기능 이름은 Claude의 메타 연결 도구 기준이다.

## 0. 시작 전
- **0-1** 이 탭은 메타 광고 연결 도구(Meta Ads MCP)와 이 구글 시트를 읽고 쓸 수 있는 AI가 따르는 작업 순서다. AI가 바뀌어도 순서는 같고 도구 이름만 다를 수 있다. 작업 방식을 바꾸려면 이 탭만 고친다.
- **0-2** 필요한 연결: 메타 광고 연결 도구, 이 시트 읽기·쓰기. 하나라도 없으면 담당자에게 연결을 요청하고 멈춘다.
- **0-3** 먼저 읽을 탭: 기준값(광고 계정, 페이지, 인스타그램, 카탈로그, 제품 세트, 세트 ID), 기본 세팅값(문구·이미지·링크·이름 규칙), 이 탭. ID와 기본값은 항상 그 탭에서 읽는다.
- **0-4** 메타 계정을 바꾸는 일(만들기, 켜기, 끄기, 삭제, 예산 변경)은 채팅에서 바뀔 내용을 보여 주고 확인을 받은 뒤에 한다. 조회는 확인 없이 해도 된다.

## 1. 광고 등록 ("시트 처리해줘")
- **1-1** 광고 세팅 탭에서 상태가 `등록 요청`이고 확인(자동)이 `OK`인 행만 고른다. 새 세트 탭에 `등록 요청`이 있으면 그것부터(2장).
- **1-2** 행마다 넣을 세트를 풀어 광고를 한 건씩 만든다. `cold, warm`이면 cold 1건 + warm 1건. 세트 ID는 기준값의 세트 표(또는 새 세트 탭의 세트 ID).
- **1-3** 빈 칸 기본값: 소재 코드는 기준값의 다음 소재 코드부터 차례로, CTA는 SHOP_NOW, 연결 링크는 기본 세팅값의 연결 링크.
- **1-4** 만들 목록(광고명, 세트, 형식, 파일, 문구 요약, 링크)을 표로 보여 주고 "진행해"를 받는다. 같은 세트에 들어갈 건은 한 번에 묶는다.
- **1-5** 파일 업로드: 업로드 창을 띄워 담당자가 PC에서 파일을 고르게 하고, 돌아온 이미지 hash를 파일 이름과 짝짓는다. 미디어 라이브러리에 같은 파일이 있으면 그 hash를 써도 된다. (`ads_creative_upload_media` LOCAL_FILE, `ads_get_ad_images`)
- **1-6** 단일 이미지(파일 세로 칸이 빈 행): inline creative = `object_story_spec`(page_id, instagram_user_id, link_data: link, image_hash, message, name, description, call_to_action) + `degrees_of_freedom_spec.creative_features_spec`(product_extensions=OPT_IN, inline_comment·image_brightness_and_contrast·enhance_cta·text_optimizations·image_touchups·reveal_details_over_time=OPT_OUT) + `creative_sourcing_spec.associated_product_set_id`=All Products. url_tags는 넣지 않는다(올리브영 쪽 자동). (`ads_create_ad`; `product_extensions_product_set_id`는 거절되므로 쓰지 않음)
- **1-7** 노출 위치별 이미지(파일 세로 칸이 있는 행): inline creative = `object_story_spec`(page_id, instagram_user_id만) + `asset_feed_spec`(images: 세로 파일(4:5 또는 9:16) img_vertical + 1:1 파일 img_main, bodies, titles, descriptions, link_urls, call_to_action_types, ad_formats [SINGLE_IMAGE], optimization_type PLACEMENT, asset_customization_rules: ① img_vertical → instagram stream·story·reels + facebook story·facebook_reels, priority 1 ② img_main → facebook·instagram·messenger·audience_network·threads, priority 2) + 1-6과 같은 degrees_of_freedom_spec·creative_sourcing_spec. url_tags는 넣지 않는다. (`ads_create_ad`; `ads_create_creative`의 placement_customizations로는 카탈로그를 넣을 수 없음)
- **1-8** 꺼진 상태로 게시: 초안의 상태를 PAUSED로 바꾼 뒤 그 광고만 게시한다. 켜기 옵션을 쓰지 않고, 캠페인·세트는 게시하거나 켜지 않는다. 초안은 만든 사람에게만 보이므로 반드시 게시한다. (`ads_update_entity` {"status":"PAUSED"} → `ads_activate_entity` entity_type=ad, object_ids=[광고 ID], publish_as_active=false)
- **1-9** 확인: 다시 조회해 상태가 PAUSED인지, product_extensions가 켜졌는지 본다. (`ads_get_ad_entities`, `ads_get_creatives`)
- **1-10** 기록: R 처리 일시, S 결과 광고 ID(`cold: <ID>` 줄바꿈 `warm: <ID>`), T 크리에이티브 ID, U 카탈로그 확인(`켜짐` 또는 확인되지 않으면 `광고 관리자에서 확인 필요`), V 처리 메시지, 빈 A 소재 코드를 채우고 상태를 `등록됨`으로. 작업 기록 탭에 한 줄 추가.
- **1-11** 담당자에게 남은 일을 알린다: 광고 관리자에서 미리보기, 추적의 타사 보고, URL 매개변수, 광고 소스의 카탈로그를 확인하고 "켜줘".
- **1-12** 실패하면 그 행만 `오류`, V에 메타 오류 원문, 나머지는 계속. 다시 하기 전에 S 칸과 그 세트의 광고 이름을 조회해 중복 생성을 막는다.

## 2. 새 세트
- **2-1** 새 세트 탭의 `등록 요청` 행은 기반 세트(cold/warm)를 복사해 만들고 이름·예산·바꿀 설정만 바꾼다. 예산이 들어가므로 표로 보여 주고 반드시 확인받는다. (`ads_create_ad_set` source_adset_id)
- **2-2** 세트도 초안 → PAUSED → 게시(1-8과 같은 방식). 결과를 N~Q 칸에, 상태 `등록됨`.
- **2-3** 픽셀이나 최적화 설정에서 오류가 나면 멈추고 광고 관리자에서 만들도록 안내한다.

## 3. 켜기·끄기·삭제
- **3-1** "켜줘": 말한 광고만 켠다. 세트나 캠페인이 꺼져 있으면 함께 켤지 먼저 묻는다. 상태 `켜짐`, 작업 기록. (`ads_activate_entity`)
- **3-2** "꺼줘": PAUSED로 바꾸고 상태 `꺼짐`. 게시된 광고는 이 한 번으로 바로 꺼진다. (`ads_update_entity` {"status":"PAUSED"})
- **3-3** 교체되거나 필요 없는 광고는 확인받고 삭제한다. 보관(ARCHIVED)하지 않는다. 되돌릴 수 없다는 것도 알린다. (`ads_update_entity` {"status":"DELETED"} → `ads_activate_entity` object_ids=[광고 ID], publish_as_active=false)
- **3-4** 사용 종료일이 지나도 스스로 끄지 않는다. 알리고 확인받는다.

## 4. 문구 초안 ("문구 써줘")
- **4-1** 이미지를 보고 기본 세팅값의 문구 구조로 기본 텍스트·헤드라인·설명 초안을 쓴다. 에센스는 30ml(g 금지), 정확한 판매가 금지(10+2, 특가 등으로), 미백·주름 2중 기능성은 화이트닝 제품 소재에만.
- **4-2** 광고명은 이름 규칙으로, 이미지 크기로 비율을 나눠 파일 칸에 넣는다(1080x1080 = 1:1 → 파일 1:1 칸, 1080x1350 = 4:5와 1080x1920 = 9:16 → 파일 세로 칸).
- **4-3** 초안을 광고 세팅 새 행에 `작성 중`으로 적는다. 모르는 값(모델 사용 기간, AI 제작 여부)은 비워 두고 묻는다.

## 5. 점검 ("점검해줘")
- **5-1** 등록됨·켜짐 행의 광고를 조회만 해서 상태, 카탈로그, 사용 종료일을 표로 보고한다. 시트는 U·V 칸만 고친다. 메타 계정은 바꾸지 않는다.

## 6. 지킬 것
- **6-1** 켜진 상태로 만들지 않는다. 켜는 것은 요청했을 때만.
- **6-2** cold 세트에는 웹 링크 소재만.
- **6-3** 켜져서 잘 도는 광고는 요청 없이 고치지 않는다.
- **6-4** 기준값의 ID와 메타 조회 결과가 다르면 진행하지 않고 알린다.
- **6-5** 초록·회색 칸 중 지침이 적으라고 한 칸만 쓴다. 머리글과 수식은 고치지 않는다.
