# 검증된 생성 방법 (Meta Ads MCP)

2026-11-26 협력광고 계정(929908186158170)의 cold 세트에서 테스트 광고 3개로 확인했다. 캠페인이 꺼져 있는 동안 진행했고, 확인 후 모두 삭제했다. 광고 관리자 화면 확인은 담당자가 했다.

| 테스트 | 광고 ID | 확인한 것 | 결과 |
|---|---|---|---|
| TEST | 120253001510400732 | 꺼진 광고로 게시, product_extensions만 켬 | 꺼짐 ✅, 타사 보고·URL 매개변수 자동 ✅, 광고 소스 카탈로그 ❌ |
| TEST2 | 120253001679030732 | + `creative_sourcing_spec.associated_product_set_id` | 광고 소스에 카탈로그·All Products ✅ |
| TEST3 | 120253002526980732 | 노출 위치별 이미지(asset_feed_spec) + 같은 카탈로그 지정 | 카탈로그·All Products ✅, 위치별 이미지 ✅ |

## 1. 꺼진 광고로 게시 (초안 모드)
초안은 만든 사람에게만 보인다. 다른 담당자도 보려면 게시까지 해야 한다.

1. `ads_create_ad` → 초안(DRAFT)으로 생성
2. `ads_update_entity` `fields={"status":"PAUSED"}` → 아직 게시 전이라 초안에 반영
3. `ads_activate_entity` `entity_type=ad`, `object_ids=[광고 ID]`, `publish_as_active=false` → 그 광고만 꺼진 상태로 게시. 캠페인·세트는 바뀌지 않는다.
4. `ads_get_ad_entities`로 `status=PAUSED` 확인 (게시 직후 몇 초는 조회되지 않을 수 있다)

## 2. 단일 이미지 + 카탈로그
`ads_create_ad`의 `creative`:
```json
{
  "object_story_spec": {
    "page_id": "<페이지 ID>",
    "instagram_user_id": "<인스타 ID>",
    "link_data": {
      "link": "<연결 링크>", "image_hash": "<1:1 hash>",
      "message": "<기본 텍스트>", "name": "<헤드라인>", "description": "<설명>",
      "call_to_action": {"type": "SHOP_NOW", "value": {"link": "<연결 링크>"}}
    }
  },
  "degrees_of_freedom_spec": {"creative_features_spec": {
    "product_extensions": {"enroll_status": "OPT_IN"},
    "inline_comment": {"enroll_status": "OPT_OUT"},
    "image_brightness_and_contrast": {"enroll_status": "OPT_OUT"},
    "enhance_cta": {"enroll_status": "OPT_OUT"},
    "text_optimizations": {"enroll_status": "OPT_OUT"},
    "image_touchups": {"enroll_status": "OPT_OUT"},
    "reveal_details_over_time": {"enroll_status": "OPT_OUT"}
  }},
  "creative_sourcing_spec": {"associated_product_set_id": "<All Products ID>"}
}
```

## 3. 노출 위치별 이미지 + 카탈로그
```json
{
  "object_story_spec": {"page_id": "<페이지 ID>", "instagram_user_id": "<인스타 ID>"},
  "asset_feed_spec": {
    "images": [
      {"hash": "<세로 4:5·9:16 hash>", "adlabels": [{"name": "img_vertical"}]},
      {"hash": "<1:1 hash>", "adlabels": [{"name": "img_main"}]}
    ],
    "bodies": [{"text": "<기본 텍스트>"}],
    "titles": [{"text": "<헤드라인>"}],
    "descriptions": [{"text": "<설명>"}],
    "link_urls": [{"website_url": "<연결 링크>"}],
    "call_to_action_types": ["SHOP_NOW"],
    "ad_formats": ["SINGLE_IMAGE"],
    "optimization_type": "PLACEMENT",
    "asset_customization_rules": [
      {"customization_spec": {"publisher_platforms": ["instagram", "facebook"],
        "instagram_positions": ["stream", "story", "reels"],
        "facebook_positions": ["story", "facebook_reels"]},
       "image_label": {"name": "img_vertical"}, "priority": 1},
      {"customization_spec": {"publisher_platforms": ["facebook", "instagram", "messenger", "audience_network", "threads"]},
       "image_label": {"name": "img_main"}, "priority": 2}
    ]
  },
  "degrees_of_freedom_spec": { "...": "2와 같음" },
  "creative_sourcing_spec": {"associated_product_set_id": "<All Products ID>"}
}
```

## 4. 삭제
`ads_update_entity` `fields={"status":"DELETED"}` → 1-3과 같이 그 광고만 게시. 되돌릴 수 없다.

## 안 되는 것·주의
| 항목 | 내용 |
|---|---|
| `product_extensions_product_set_id` | `ads_create_creative`에서 거절됨("selection unavailable") |
| `ads_create_creative`의 `placement_customizations` | 카탈로그를 함께 넣을 수 없음 → 3번 방식 사용 |
| `url_tags` | 넣지 않는다. 올리브영 쪽에서 자동으로 붙음 |
| 파일 업로드 | `ads_creative_upload_media`(LOCAL_FILE) 채팅 업로드 창만 사용. `ads_create_upload_url` 미개방, 드라이브 공개 링크 URL 업로드·웹 페이지 업로드도 막힘(2026-12-14, [upload.md](upload.md)) |
| 픽셀 | 연결 도구로 지정 불가. 새 세트에서 필요하면 광고 관리자에서 |
| 보관(ARCHIVED) | 보관하면 수정·삭제 불가. 쓰지 않는다 |

더 많은 연결 도구 주의사항: [../plugin/banobagi-meta-ads/references/mcp-notes.md](../plugin/banobagi-meta-ads/references/mcp-notes.md)
