# Meta Ads MCP 사용 주의

실제로 오류가 나거나 결과가 예상과 달랐던 것들.

## 조회
- 계정 단위 조회(level=account)에는 필터와 정렬이 안 된다.
- 필드 이름은 `ads_get_field_context`로 확인한다. 세트 레벨에는 `adset_id`가 없다(`id` 사용). 세트·광고는 `campaign_id`, 광고는 `adset_id` 요청 가능.
- `ad_entities` 응답은 JSON 문자열이다. 금액은 "₩1,234 KRW" 형식 문자열이다.
- `ads_get_ad_preview` 결과는 광고 하나당 약 1만 5천 자다. 여러 광고에 반복 호출하지 않는다.
- 광고 문구는 `ads_get_creatives`가 아니라 미리보기 페이지 텍스트에서 확인된다.

## 수정
- 초안(draft) 모드: 수정은 초안으로 저장되고(`is_draft=true`), `ads_activate_entity`로 게시해야 반영된다. 켜져 있던 대상은 켜진 채로 반영된다. 게시 직후엔 `IN_PROCESS`로 보일 수 있다.
- 예외: 이미 게시된 대상에 `{"status":"PAUSED"}`만 보내는 일시정지는 바로 반영된다(`is_draft=false`). 이때 `ads_activate_entity`를 부르지 않는다(일시정지가 풀릴 수 있다). 재조회로 확인한다.
- 초안 수정 뒤에는 `active_errors`를 확인하고, 막는 오류가 있으면 고친 다음 게시한다.
- 타겟 수정은 전체 교체다. 노출 위치, 맞춤 타겟, Advantage+ 타겟 설정을 빠짐없이 다시 넣는다. 노출 위치(`publisher_platforms` 등)를 빼면 자동 노출로 바뀐다.
- 맞춤 타겟만으로 운영하는 세트(warm)는 Advantage+ 타겟을 끈 상태를 유지하고, 사유(CUSTOM_AUDIENCE_ONLY)를 함께 보낸다.
- 예산은 원 단위 정수로 보낸다(KRW).
- 세트 생성 때 VALUE 최적화가 거절되면 다른 값으로 만든 뒤 VALUE로 수정한다.
- 픽셀(데이터셋)은 이 계정에서 MCP로 선택할 수 없다. 픽셀 변경은 광고 관리자에서 한다.
- 한글 이름 쓰기(이름 변경 등)에서 인코딩이 깨질 수 있다(2026-11 사례: success 응답인데 반영 안 되고 일부 글자 변형). 변경 후 반드시 재조회로 확인하고, 깨지면 재시도하지 말고 광고 관리자에서 직접 고치도록 안내한다.

## 소재
- 노출 위치별 이미지를 다르게 쓴 소재(placement-customized)는 만든 뒤에는 API로 Advantage+ 소재 보강을 바꿀 수 없다. 처음 만들 때 넣는다(아래 카탈로그 방법).
- `product_extensions_product_set_id`를 넣으면 거절된다. 그냥 product_extensions만 켜면 광고 관리자의 '광고 소스'에 카탈로그가 들어가지 않는다(2026-11-26 확인).
- 카탈로그(All Products)까지 들어가는 방법(2026-11-26 확인, 단일 이미지): `ads_create_ad`의 inline creative에 `degrees_of_freedom_spec.creative_features_spec.product_extensions = OPT_IN`과 `creative_sourcing_spec.associated_product_set_id = <All Products ID>`를 함께 넣는다. 노출 위치별 이미지 소재도 같은 방법으로 된다(2026-11-26 확인): `ads_create_ad` inline creative에 `object_story_spec`(page_id, instagram_user_id만) + `asset_feed_spec`(images에 adlabels, optimization_type=PLACEMENT, asset_customization_rules로 위치별 이미지 지정) + 위의 degrees_of_freedom_spec·creative_sourcing_spec을 함께 넣는다. `ads_create_creative`의 placement_customizations로는 카탈로그를 넣을 수 없다.
- URL 매개변수와 타사 보고(Collaborative Ads_Oliveyoung_banobagi)는 올리브영 쪽에서 광고에 자동으로 붙는다. `url_tags`를 따로 넣지 않는다.

## 꺼진 광고로 만들기·삭제 (초안 모드)
- 초안은 만든 사람에게만 보인다. 담당자들이 함께 보려면 꺼진 상태로 게시해야 한다.
- 순서: `ads_create_ad`(초안) → `ads_update_entity` fields `{"status":"PAUSED"}`(아직 게시 전이라 초안에 반영) → `ads_activate_entity` entity_type=ad, object_ids=[광고 ID], publish_as_active=false. 캠페인·세트는 건드리지 않는다. 재조회로 PAUSED 확인.
- 삭제: `ads_update_entity` fields `{"status":"DELETED"}` → 같은 방식으로 그 광고만 게시. 되돌릴 수 없으니 확인을 받는다.
- 광고 관리자에서 검수·수정하면 `creative_id`가 새로 바뀐다. 검수 전후 비교는 creative를 다시 조회한다.
- 이미지 업로드: `ads_create_upload_url`은 계정에 따라 아직 열리지 않았다. 안 되면 `ads_creative_upload_media`(LOCAL_FILE) 업로드 창으로 사용자가 고르게 한다.
- 보관 처리(ARCHIVED)한 광고는 수정·삭제가 안 된다.

## 소재 이미지 가져오기 (보고서용)
- 영상: API의 `picture`는 160px이고 `download_hd_url`은 비어 있다. 공개 영상 페이지(`facebook.com/watch/?v=<video_id>`)의 `og:image`에서 1080px 표지를 받는다.
- 이미지·카탈로그형 소재: `thumbnail_url` 안의 `facebook.com/ads/image/?d=<토큰>` 주소를 직접 받으면 원본 크기다.
- 순수 카탈로그(DPA) 광고는 고정 이미지가 없다. 보고서에는 "카탈로그(동적)"로 표기한다.
