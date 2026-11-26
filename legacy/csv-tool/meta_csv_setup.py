# -*- coding: utf-8 -*-
"""CSV 기반 메타 광고 세팅 자동화 도구.

input/ 폴더의 campaigns.csv, adsets.csv, ads.csv를 읽어
메타 광고(캠페인 → 광고 세트 → 소재 → 광고)를 만든다. 모든 대상은 꺼진 상태(PAUSED)로 만든다.

사용법 (자세한 내용은 README.md):
  python meta_csv_setup.py check                 토큰·계정 연결 확인
  python meta_csv_setup.py validate              CSV 검사만 (메타에 접속하지 않음)
  python meta_csv_setup.py run                   미리보기: 무엇이 만들어질지 보여 주기만 함
  python meta_csv_setup.py run --live            실제 생성 (꺼진 상태)
  python meta_csv_setup.py run --live --only A1,A2   지정한 참조키만 생성
"""
import argparse
import configparser
import csv
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# ---------------------------------------------------------------------------
# 1. CSV 열 이름 (한글/영문 둘 다 받는다)
# ---------------------------------------------------------------------------
CAMPAIGN_COLS = {
    "ref": ["참조키", "ref"], "name": ["캠페인명", "name"], "objective": ["목표", "objective"],
    "daily_budget": ["일예산", "daily_budget"], "bid_strategy": ["입찰전략", "bid_strategy"],
}
ADSET_COLS = {
    "ref": ["참조키", "ref"], "campaign": ["캠페인", "campaign"], "name": ["세트명", "name"],
    "daily_budget": ["일예산", "daily_budget"], "optimization_goal": ["최적화", "optimization_goal"],
    "pixel_id": ["픽셀ID", "pixel_id"], "event": ["전환이벤트", "event"], "product_set_id": ["상품세트ID", "product_set_id"],
    "countries": ["국가", "countries"], "age_min": ["최소나이", "age_min"], "age_max": ["최대나이", "age_max"],
    "include_audiences": ["포함타겟", "include_audiences"], "exclude_audiences": ["제외타겟", "exclude_audiences"],
    "advantage_audience": ["어드밴티지타겟", "advantage_audience"], "placements": ["노출위치", "placements"],
    "start_time": ["시작일시", "start_time"], "end_time": ["종료일시", "end_time"],
}
AD_COLS = {
    "ref": ["참조키", "ref"], "adset": ["세트", "adset"], "name": ["광고명", "name"], "format": ["형식", "format"],
    "image_main": ["이미지_기본", "image_main"], "image_vertical": ["이미지_세로", "image_vertical"],
    "video_file": ["영상", "video_file"], "thumbnail_file": ["썸네일", "thumbnail_file"],
    "primary_text": ["기본텍스트", "primary_text"], "headline": ["헤드라인", "headline"], "description": ["설명", "description"],
    "cta": ["CTA", "cta"], "link": ["링크", "link"], "url_tags": ["URL파라미터", "url_tags"],
}

OBJECTIVES = {"OUTCOME_SALES", "OUTCOME_TRAFFIC", "OUTCOME_ENGAGEMENT", "OUTCOME_LEADS", "OUTCOME_AWARENESS", "OUTCOME_APP_PROMOTION"}
OPT_GOALS = {"OFFSITE_CONVERSIONS", "VALUE", "LINK_CLICKS", "LANDING_PAGE_VIEWS", "REACH", "IMPRESSIONS"}
BID_STRATEGIES = {"LOWEST_COST_WITHOUT_CAP", "LOWEST_COST_WITH_BID_CAP", "COST_CAP", "LOWEST_COST_WITH_MIN_ROAS"}
CTAS = {"SHOP_NOW", "LEARN_MORE", "BUY_NOW", "ORDER_NOW", "GET_OFFER", "SIGN_UP", "SUBSCRIBE", "CONTACT_US", "DOWNLOAD", "APPLY_NOW", "BOOK_NOW", "SEE_MORE", "NO_BUTTON"}
IMAGE_EXT = {".jpg", ".jpeg", ".png"}
VIDEO_EXT = {".mp4", ".mov"}

PLACEMENT_PRESETS = {
    "auto": None,
    "fb_ig": {
        "publisher_platforms": ["facebook", "instagram"],
        "facebook_positions": ["feed", "profile_feed", "story", "facebook_reels", "facebook_reels_overlay", "instream_video", "search", "notification"],
        "instagram_positions": ["stream", "profile_feed", "story", "reels", "explore", "explore_home", "ig_search"],
        "device_platforms": ["mobile", "desktop"],
    },
}
PLACEMENT_PRESETS["fb_ig_threads"] = dict(PLACEMENT_PRESETS["fb_ig"],
                                          publisher_platforms=["facebook", "instagram", "threads"],
                                          threads_positions=["threads_stream"])

# ---------------------------------------------------------------------------
# 2. 설정
# ---------------------------------------------------------------------------
DEFAULT_CONFIG = {
    "meta": {"access_token": "", "api_version": "v24.0", "ad_account_id": "", "page_id": "", "instagram_user_id": ""},
    "defaults": {"objective": "OUTCOME_SALES", "optimization_goal": "OFFSITE_CONVERSIONS", "event": "PURCHASE",
                 "countries": "KR", "age_min": "18", "age_max": "65", "advantage_audience": "1",
                 "placements": "fb_ig_threads", "cta": "SHOP_NOW", "link": "", "url_tags": "",
                 "vertical_positions": "instagram.stream, instagram.story, instagram.reels, facebook.story, facebook.facebook_reels",
                 "creative_opt_out": "inline_comment, image_brightness_and_contrast, enhance_cta, text_optimizations, image_touchups"},
    "rules": {"banned_patterns": r"\d{1,3}(,\d{3})+\s*원 | 30\s*g(?![a-zA-Z])",
              "primary_text_max": "125", "headline_max": "40", "description_max": "30"},
}


def load_config(path):
    cp = configparser.ConfigParser(interpolation=None)
    cp.read_dict(DEFAULT_CONFIG)
    if os.path.exists(path):
        cp.read(path, encoding="utf-8")
    cfg = {s: dict(cp[s]) for s in cp.sections()}
    cfg["meta"]["access_token"] = os.environ.get("META_ACCESS_TOKEN") or cfg["meta"].get("access_token", "")
    acc = cfg["meta"].get("ad_account_id", "").replace("act_", "").strip()
    cfg["meta"]["ad_account_id"] = acc
    return cfg


# ---------------------------------------------------------------------------
# 3. CSV 읽기
# ---------------------------------------------------------------------------
def read_csv(path, colmap):
    """CSV를 읽어 [{표준키: 값, '_row': 줄번호}] 로 돌려준다. 엑셀 저장(UTF-8 BOM, CP949)을 모두 받는다."""
    if not os.path.exists(path):
        return []
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp949"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError(f"{os.path.basename(path)}: 인코딩을 읽을 수 없습니다. UTF-8로 저장해 주세요.")
    reader = csv.DictReader(text.splitlines(keepends=True))
    lookup = {}
    for key, names in colmap.items():
        for n in names:
            lookup[n.strip().lower()] = key
    rows = []
    for i, r in enumerate(reader, start=2):
        row = {"_row": i}
        for h, v in r.items():
            if h is None:
                continue
            key = lookup.get(h.strip().lower())
            if key:
                row[key] = (v or "").strip().replace("\\n", "\n")
        ref = row.get("ref", "")
        if not any(v for k, v in row.items() if k != "_row") or ref.startswith("#"):
            continue  # 빈 줄, #으로 시작하는 예시·메모 줄은 건너뜀
        rows.append(row)
    return rows


def to_int(v):
    if v in (None, ""):
        return None
    s = re.sub(r"[,\s원₩]", "", str(v))
    if not re.fullmatch(r"\d+", s):
        raise ValueError(f"숫자가 아닙니다: {v}")
    return int(s)


def split_ids(v):
    return [x for x in re.split(r"[;,\s]+", v or "") if x]


def is_id(v):
    return bool(re.fullmatch(r"\d{6,}", (v or "").strip()))


def resolve_file(base_dir, p):
    if not p:
        return None
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(base_dir, p))


def file_sha1(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# 4. 검사
# ---------------------------------------------------------------------------
class Issues:
    def __init__(self):
        self.errors, self.warnings = [], []

    def err(self, where, msg):
        self.errors.append(f"[오류] {where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"[주의] {where}: {msg}")


def image_size(p):
    from PIL import Image
    with Image.open(p) as im:
        return im.size


def ratio_name(w, h):
    r = w / h
    for name, val in (("1:1", 1.0), ("4:5", 0.8), ("3:4", 0.75), ("9:16", 0.5625), ("16:9", 1.7778), ("1.91:1", 1.91)):
        if abs(r - val) < 0.02:
            return name
    return f"{w}x{h}"


def validate(data, cfg, base_dir):
    iss = Issues()
    d, rules = cfg["defaults"], cfg["rules"]
    banned = [p.strip() for p in rules.get("banned_patterns", "").split("|") if p.strip()]
    for k in ("ad_account_id", "page_id"):
        if not cfg["meta"].get(k):
            iss.err("config.ini", f"[meta] {k} 값이 비어 있습니다")
    if not cfg["meta"].get("instagram_user_id"):
        iss.warn("config.ini", "instagram_user_id가 비어 있으면 인스타그램에 노출되지 않습니다")

    camp_refs, cbo_camps = set(), set()
    for c in data["campaigns"]:
        w = f"campaigns.csv {c['_row']}행"
        if not c.get("ref"):
            iss.err(w, "참조키가 비어 있습니다")
        elif c["ref"] in camp_refs:
            iss.err(w, f"참조키 '{c['ref']}'가 중복됩니다")
        camp_refs.add(c.get("ref"))
        if not c.get("name"):
            iss.err(w, "캠페인명이 비어 있습니다")
        obj = (c.get("objective") or d["objective"]).upper()
        if obj not in OBJECTIVES:
            iss.err(w, f"목표 '{obj}'는 쓸 수 없습니다. {sorted(OBJECTIVES)} 중 하나")
        try:
            if to_int(c.get("daily_budget")):
                cbo_camps.add(c.get("ref"))
        except ValueError as e:
            iss.err(w, f"일예산: {e}")
        bs = (c.get("bid_strategy") or "LOWEST_COST_WITHOUT_CAP").upper()
        if bs not in BID_STRATEGIES:
            iss.err(w, f"입찰전략 '{bs}'는 쓸 수 없습니다")
        if bs != "LOWEST_COST_WITHOUT_CAP":
            iss.warn(w, f"입찰전략 {bs}는 세트에 입찰가/목표 값이 필요할 수 있습니다. 이 도구는 기본 입찰(최대 볼륨)만 검증했습니다")

    set_refs = set()
    for s in data["adsets"]:
        w = f"adsets.csv {s['_row']}행"
        if not s.get("ref"):
            iss.err(w, "참조키가 비어 있습니다")
        elif s["ref"] in set_refs:
            iss.err(w, f"참조키 '{s['ref']}'가 중복됩니다")
        set_refs.add(s.get("ref"))
        if not s.get("name"):
            iss.err(w, "세트명이 비어 있습니다")
        camp = s.get("campaign", "")
        if not camp:
            iss.err(w, "캠페인(참조키 또는 기존 캠페인 ID)이 비어 있습니다")
        elif camp not in camp_refs and not is_id(camp):
            iss.err(w, f"캠페인 '{camp}'를 campaigns.csv에서 찾을 수 없고 캠페인 ID 형식도 아닙니다")
        try:
            budget = to_int(s.get("daily_budget"))
        except ValueError as e:
            iss.err(w, f"일예산: {e}")
            budget = None
        if camp in cbo_camps and budget:
            iss.err(w, "캠페인에 일예산(CBO)이 있으면 세트 일예산은 비워야 합니다")
        if camp in camp_refs and camp not in cbo_camps and not budget:
            iss.err(w, "캠페인에 예산이 없으면(ABO) 세트 일예산이 필요합니다")
        if is_id(camp) and not budget:
            iss.warn(w, "기존 캠페인에 넣는 세트입니다. 그 캠페인이 세트 예산(ABO)이면 일예산이 필요합니다")
        goal = (s.get("optimization_goal") or d["optimization_goal"]).upper()
        if goal not in OPT_GOALS:
            iss.err(w, f"최적화 '{goal}'는 쓸 수 없습니다. {sorted(OPT_GOALS)} 중 하나")
        if goal in ("OFFSITE_CONVERSIONS", "VALUE") and not s.get("pixel_id"):
            iss.err(w, "구매 최적화에는 픽셀ID가 필요합니다")
        try:
            amin = to_int(s.get("age_min") or d["age_min"])
            amax = to_int(s.get("age_max") or d["age_max"])
            if not (13 <= amin <= amax <= 65):
                iss.err(w, "나이는 13~65 사이, 최소 ≤ 최대여야 합니다")
            aa = (s.get("advantage_audience") or d["advantage_audience"]).strip()
            if aa == "1" and (amin > 25 or amax < 65):
                iss.warn(w, "어드밴티지 타겟이 켜져 있으면 나이는 '참고값'으로만 쓰입니다(엄격히 막으려면 어드밴티지타겟=0)")
        except ValueError as e:
            iss.err(w, f"나이: {e}")
        if (s.get("advantage_audience") or d["advantage_audience"]).strip() not in ("0", "1"):
            iss.err(w, "어드밴티지타겟은 1(켜기) 또는 0(끄기)")
        for col in ("include_audiences", "exclude_audiences"):
            bad = [x for x in split_ids(s.get(col)) if not is_id(x)]
            if bad:
                iss.err(w, f"{'포함' if col.startswith('include') else '제외'}타겟에 ID가 아닌 값이 있습니다: {bad}")
        pl = (s.get("placements") or d["placements"]).strip()
        if pl not in PLACEMENT_PRESETS:
            iss.err(w, f"노출위치 '{pl}'는 쓸 수 없습니다. {sorted(PLACEMENT_PRESETS)} 중 하나")
        for col in ("start_time", "end_time"):
            if s.get(col) and not parse_time(s[col]):
                iss.err(w, f"{col} 형식은 2026-12-01 또는 2026-12-01 09:00 이어야 합니다")

    names = set()
    ad_refs = set()
    for a in data["ads"]:
        w = f"ads.csv {a['_row']}행"
        if not a.get("ref"):
            iss.err(w, "참조키가 비어 있습니다")
        elif a["ref"] in ad_refs:
            iss.err(w, f"참조키 '{a['ref']}'가 중복됩니다")
        ad_refs.add(a.get("ref"))
        if not a.get("name"):
            iss.err(w, "광고명이 비어 있습니다")
        elif a["name"] in names:
            iss.warn(w, f"광고명 '{a['name']}'이 같은 파일 안에 또 있습니다")
        names.add(a.get("name"))
        st = a.get("adset", "")
        if not st:
            iss.err(w, "세트(참조키 또는 기존 세트 ID)가 비어 있습니다")
        elif st not in set_refs and not is_id(st):
            iss.err(w, f"세트 '{st}'를 adsets.csv에서 찾을 수 없고 세트 ID 형식도 아닙니다")
        fmt = ad_format(a)
        if fmt == "image":
            main = resolve_file(base_dir, a.get("image_main"))
            vert = resolve_file(base_dir, a.get("image_vertical"))
            if not main:
                iss.err(w, "이미지_기본 파일이 비어 있습니다")
            for label, p, okr in (("이미지_기본", main, {"1:1", "4:5"}), ("이미지_세로", vert, {"9:16", "3:4", "4:5"})):
                if not p:
                    continue
                if not os.path.exists(p):
                    iss.err(w, f"{label} 파일이 없습니다: {p}")
                    continue
                if os.path.splitext(p)[1].lower() not in IMAGE_EXT:
                    iss.err(w, f"{label}는 jpg/png만 됩니다: {p}")
                    continue
                wpx, hpx = image_size(p)
                rn = ratio_name(wpx, hpx)
                if rn not in okr:
                    iss.warn(w, f"{label} 비율이 {rn}입니다(권장 {'/'.join(sorted(okr))})")
                if wpx < 600:
                    iss.warn(w, f"{label} 가로가 {wpx}px로 작습니다(1080px 권장)")
        elif fmt == "video":
            vp = resolve_file(base_dir, a.get("video_file"))
            if not vp or not os.path.exists(vp):
                iss.err(w, f"영상 파일이 없습니다: {vp}")
            elif os.path.splitext(vp)[1].lower() not in VIDEO_EXT:
                iss.err(w, "영상은 mp4/mov만 됩니다")
            elif os.path.getsize(vp) > 1024 ** 3:
                iss.err(w, "영상이 1GB를 넘습니다. 이 도구는 1GB 미만만 올립니다")
            tp = resolve_file(base_dir, a.get("thumbnail_file"))
            if tp and not os.path.exists(tp):
                iss.err(w, f"썸네일 파일이 없습니다: {tp}")
        else:
            iss.err(w, f"형식 '{a.get('format')}'를 알 수 없습니다(image 또는 video)")
        text = a.get("primary_text", "")
        if not text:
            iss.err(w, "기본텍스트가 비어 있습니다")
        for label, key, lim in (("기본텍스트", "primary_text", "primary_text_max"), ("헤드라인", "headline", "headline_max"),
                                ("설명", "description", "description_max")):
            v = a.get(key, "")
            first = v.split("\n")[0] if key == "primary_text" else v
            if v and len(first) > int(rules[lim]):
                iss.warn(w, f"{label}가 {len(first)}자로 길어 잘려 보일 수 있습니다(권장 {rules[lim]}자 이내)")
            for pat in banned:
                m = re.search(pat, v)
                if m:
                    iss.err(w, f"{label}에 금지 표현 '{m.group(0)}'이 있습니다(config.ini [rules] banned_patterns)")
        cta = (a.get("cta") or d["cta"]).upper()
        if cta not in CTAS:
            iss.err(w, f"CTA '{cta}'는 쓸 수 없습니다. {sorted(CTAS)} 중 하나")
        link = a.get("link") or d.get("link")
        if not link:
            iss.err(w, "링크가 비어 있습니다(ads.csv 링크 또는 config.ini [defaults] link)")
        elif not re.match(r"^https?://", link):
            iss.err(w, f"링크는 http:// 또는 https://로 시작해야 합니다: {link}")
    return iss


def ad_format(a):
    f = (a.get("format") or "").lower().strip()
    if f in ("image", "이미지"):
        return "image"
    if f in ("video", "영상"):
        return "video"
    if not f:
        return "video" if a.get("video_file") else "image"
    return f


def parse_time(v):
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(v.strip(), fmt)
        except ValueError:
            pass
    return None


def iso_kst(v):
    t = parse_time(v)
    return t.strftime("%Y-%m-%dT%H:%M:%S+0900") if t else None


# ---------------------------------------------------------------------------
# 5. 메타로 보낼 내용 만들기
# ---------------------------------------------------------------------------
def campaign_payload(c, cfg):
    d = cfg["defaults"]
    p = {"name": c["name"], "objective": (c.get("objective") or d["objective"]).upper(),
         "status": "PAUSED", "special_ad_categories": [], "buying_type": "AUCTION"}
    budget = to_int(c.get("daily_budget"))
    if budget:
        p["daily_budget"] = budget
        p["bid_strategy"] = (c.get("bid_strategy") or "LOWEST_COST_WITHOUT_CAP").upper()
    else:
        p["is_adset_budget_sharing_enabled"] = False
    return p


def targeting_spec(s, cfg):
    d = cfg["defaults"]
    amin = to_int(s.get("age_min") or d["age_min"])
    amax = to_int(s.get("age_max") or d["age_max"])
    aa = int((s.get("advantage_audience") or d["advantage_audience"]).strip())
    t = {"geo_locations": {"countries": [x.upper() for x in split_ids(s.get("countries") or d["countries"])]},
         "age_min": amin, "age_max": amax,
         "targeting_automation": {"advantage_audience": aa}}
    if aa == 1 and (amin > 25 or amax < 65):
        # 어드밴티지 타겟에서는 나이를 엄격히 막을 수 없어 참고값(age_range)으로 보낸다
        t["age_range"] = [amin, amax]
        t["age_min"], t["age_max"] = min(amin, 25), 65
    inc, exc = split_ids(s.get("include_audiences")), split_ids(s.get("exclude_audiences"))
    if inc:
        t["custom_audiences"] = [{"id": x} for x in inc]
    if exc:
        t["excluded_custom_audiences"] = [{"id": x} for x in exc]
    pl = PLACEMENT_PRESETS[(s.get("placements") or d["placements"]).strip()]
    if pl:
        t.update(json.loads(json.dumps(pl)))
    return t


def adset_payload(s, cfg, campaign_id):
    d = cfg["defaults"]
    goal = (s.get("optimization_goal") or d["optimization_goal"]).upper()
    p = {"name": s["name"], "campaign_id": campaign_id, "status": "PAUSED",
         "billing_event": "IMPRESSIONS", "optimization_goal": goal, "targeting": targeting_spec(s, cfg)}
    budget = to_int(s.get("daily_budget"))
    if budget:
        p["daily_budget"] = budget
        p["bid_strategy"] = "LOWEST_COST_WITHOUT_CAP"
    if goal in ("OFFSITE_CONVERSIONS", "VALUE"):
        po = {"pixel_id": s["pixel_id"], "custom_event_type": (s.get("event") or d["event"]).upper()}
        if s.get("product_set_id"):
            po["product_set_id"] = s["product_set_id"]
        p["promoted_object"] = po
    if s.get("start_time"):
        p["start_time"] = iso_kst(s["start_time"])
    if s.get("end_time"):
        p["end_time"] = iso_kst(s["end_time"])
    return p


def vertical_rule_spec(cfg):
    """config의 vertical_positions(예: instagram.story)를 노출 위치 규칙으로 바꾼다."""
    spec = {}
    for item in [x.strip() for x in cfg["defaults"]["vertical_positions"].split(",") if x.strip()]:
        plat, pos = item.split(".", 1)
        spec.setdefault("publisher_platforms", [])
        if plat not in spec["publisher_platforms"]:
            spec["publisher_platforms"].append(plat)
        spec.setdefault(f"{plat}_positions", []).append(pos)
    return spec


def opt_out_spec(cfg):
    feats = [x.strip() for x in cfg["defaults"].get("creative_opt_out", "").split(",") if x.strip()]
    if not feats:
        return None
    return {"creative_features_spec": {f: {"enroll_status": "OPT_OUT"} for f in feats}}


def creative_payload(a, cfg, media):
    """media: {'image_main': hash, 'image_vertical': hash, 'video_id': id, 'thumb_hash': hash, 'thumb_url': url}"""
    d, m = cfg["defaults"], cfg["meta"]
    link = a.get("link") or d["link"]
    cta = (a.get("cta") or d["cta"]).upper()
    story = {"page_id": m["page_id"]}
    if m.get("instagram_user_id"):
        story["instagram_user_id"] = m["instagram_user_id"]
    p = {"name": a["name"]}
    fmt = ad_format(a)
    if fmt == "image" and media.get("image_vertical"):
        # 노출 위치별 이미지: 세로 이미지는 vertical_positions에, 기본 이미지는 그 밖 모든 위치에
        afs = {
            "images": [{"hash": media["image_vertical"], "adlabels": [{"name": "img_vertical"}]},
                       {"hash": media["image_main"], "adlabels": [{"name": "img_main"}]}],
            "bodies": [{"text": a["primary_text"]}],
            "link_urls": [{"website_url": link}],
            "call_to_action_types": [cta],
            "ad_formats": ["SINGLE_IMAGE"],
            "optimization_type": "PLACEMENT",
            "asset_customization_rules": [
                {"customization_spec": vertical_rule_spec(cfg), "image_label": {"name": "img_vertical"}, "priority": 1},
                {"customization_spec": {"publisher_platforms": ["facebook", "instagram", "messenger", "audience_network", "threads"]},
                 "image_label": {"name": "img_main"}, "priority": 2},
            ],
        }
        if a.get("headline"):
            afs["titles"] = [{"text": a["headline"]}]
        if a.get("description"):
            afs["descriptions"] = [{"text": a["description"]}]
        p["asset_feed_spec"] = afs
        p["object_story_spec"] = story
    elif fmt == "image":
        ld = {"image_hash": media["image_main"], "link": link, "message": a["primary_text"],
              "call_to_action": {"type": cta, "value": {"link": link}}}
        if a.get("headline"):
            ld["name"] = a["headline"]
        if a.get("description"):
            ld["description"] = a["description"]
        story["link_data"] = ld
        p["object_story_spec"] = story
    else:
        vd = {"video_id": media["video_id"], "message": a["primary_text"],
              "call_to_action": {"type": cta, "value": {"link": link}}}
        if media.get("thumb_hash"):
            vd["image_hash"] = media["thumb_hash"]
        elif media.get("thumb_url"):
            vd["image_url"] = media["thumb_url"]
        if a.get("headline"):
            vd["title"] = a["headline"]
        if a.get("description"):
            vd["link_description"] = a["description"]
        story["video_data"] = vd
        p["object_story_spec"] = story
    tags = a.get("url_tags") or d.get("url_tags")
    if tags:
        p["url_tags"] = tags
    dof = opt_out_spec(cfg)
    if dof:
        p["degrees_of_freedom_spec"] = dof
    return p


def ad_payload(a, adset_id, creative_id):
    return {"name": a["name"], "adset_id": adset_id, "creative": {"creative_id": creative_id}, "status": "PAUSED"}


# ---------------------------------------------------------------------------
# 6. 상태 저장(다시 실행해도 중복 생성하지 않게)
# ---------------------------------------------------------------------------
class State:
    def __init__(self, path, account):
        self.path, self.account = path, account
        self.data = {}
        if os.path.exists(path):
            self.data = json.load(open(path, encoding="utf-8"))
        self.acc = self.data.setdefault(account, {})
        for k in ("campaign", "adset", "creative", "ad", "image", "video"):
            self.acc.setdefault(k, {})

    def get(self, kind, key):
        return self.acc[kind].get(key)

    def put(self, kind, key, value):
        self.acc[kind][key] = value
        self.save()

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        json.dump(self.data, open(self.path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# ---------------------------------------------------------------------------
# 7. 실행
# ---------------------------------------------------------------------------
class Runner:
    def __init__(self, cfg, data, base_dir, out_dir, graph=None, live=False, only=None, log=print):
        self.cfg, self.data, self.base, self.out = cfg, data, base_dir, out_dir
        self.g, self.live, self.only, self.log = graph, live, set(only or []), log
        self.act = f"act_{cfg['meta']['ad_account_id']}"
        self.state = State(os.path.join(out_dir, "state.json"), cfg["meta"]["ad_account_id"])
        self.results, self.plan = [], []
        self.camp_by_ref = {c["ref"]: c for c in data["campaigns"]}
        self.set_by_ref = {s["ref"]: s for s in data["adsets"]}

    def wanted(self, ref):
        return not self.only or ref in self.only

    def record(self, level, ref, name, result, oid="", msg=""):
        link = ""
        if oid and level == "광고":
            link = f"https://www.facebook.com/adsmanager/manage/ads?act={self.cfg['meta']['ad_account_id']}&selected_ad_ids={oid}"
        self.results.append({"단계": level, "참조키": ref, "이름": name, "결과": result, "ID": oid, "메시지": msg, "광고관리자": link})
        self.log(f"  {level:<4} {ref:<12} {result:<8} {oid} {msg}".rstrip())

    # 의존 관계를 따라 필요한 상위 객체를 만든다
    def campaign_id(self, key):
        if is_id(key):
            return key
        done = self.state.get("campaign", key)
        if done:
            return done
        c = self.camp_by_ref[key]
        payload = campaign_payload(c, self.cfg)
        if not self.live:
            self.plan.append({"level": "campaign", "ref": key, "payload": payload})
            fake = f"(새 캠페인:{key})"
            self.state.acc["campaign"][key] = fake  # 미리보기 동안만 메모리에 둔다
            self.record("캠페인", key, c["name"], "생성 예정")
            return fake
        res = self.g.post(f"{self.act}/campaigns", payload)
        self.state.put("campaign", key, res["id"])
        self.record("캠페인", key, c["name"], "생성", res["id"])
        return res["id"]

    def adset_id(self, key):
        if is_id(key):
            return key
        done = self.state.get("adset", key)
        if done:
            return done
        s = self.set_by_ref[key]
        cid = self.campaign_id(s["campaign"])
        payload = adset_payload(s, self.cfg, cid)
        if not self.live:
            self.plan.append({"level": "adset", "ref": key, "payload": payload})
            fake = f"(새 세트:{key})"
            self.state.acc["adset"][key] = fake
            self.record("세트", key, s["name"], "생성 예정")
            return fake
        note = ""
        try:
            res = self.g.post(f"{self.act}/adsets", payload)
        except Exception as e:  # 일부 계정은 세트 생성 때 VALUE를 거절한다 → 전환수로 만든 뒤 VALUE로 바꾼다
            if payload["optimization_goal"] != "VALUE":
                raise
            self.log(f"    VALUE로 생성 거절({e}). 전환수로 만든 뒤 VALUE로 바꿉니다")
            payload["optimization_goal"] = "OFFSITE_CONVERSIONS"
            res = self.g.post(f"{self.act}/adsets", payload)
            self.g.post(res["id"], {"optimization_goal": "VALUE"})
            note = "전환수로 생성 후 VALUE로 변경"
        self.state.put("adset", key, res["id"])
        self.record("세트", key, s["name"], "생성", res["id"], note)
        return res["id"]

    def upload_image(self, path):
        key = file_sha1(path)
        done = self.state.get("image", key)
        if done:
            return done
        if not self.live:
            return f"(업로드 예정:{os.path.basename(path)})"
        h = self.g.upload_image(self.act, path)
        self.state.put("image", key, h)
        self.log(f"    이미지 업로드 {os.path.basename(path)} → {h}")
        return h

    def upload_video(self, path, title):
        key = file_sha1(path)
        done = self.state.get("video", key)
        if done:
            return done
        if not self.live:
            return f"(업로드 예정:{os.path.basename(path)})"
        vid = self.g.upload_video(self.act, path, title)
        self.log(f"    영상 업로드 {os.path.basename(path)} → {vid}, 메타 처리 대기 중…")
        self.g.wait_video_ready(vid)
        self.state.put("video", key, vid)
        return vid

    def make_ad(self, a):
        ref = a["ref"]
        if self.state.get("ad", ref) and not str(self.state.get("ad", ref)).startswith("("):
            self.record("광고", ref, a["name"], "건너뜀", self.state.get("ad", ref), "이미 만든 광고(state.json)")
            return
        set_id = self.adset_id(a["adset"])
        media = {}
        if ad_format(a) == "image":
            media["image_main"] = self.upload_image(resolve_file(self.base, a["image_main"]))
            if a.get("image_vertical"):
                media["image_vertical"] = self.upload_image(resolve_file(self.base, a["image_vertical"]))
        else:
            media["video_id"] = self.upload_video(resolve_file(self.base, a["video_file"]), a["name"])
            if a.get("thumbnail_file"):
                media["thumb_hash"] = self.upload_image(resolve_file(self.base, a["thumbnail_file"]))
            elif self.live:
                media["thumb_url"] = self.g.video_thumbnail_url(media["video_id"])
        cpay = creative_payload(a, self.cfg, media)
        if not self.live:
            self.plan.append({"level": "creative", "ref": ref, "payload": cpay})
            self.plan.append({"level": "ad", "ref": ref, "payload": ad_payload(a, set_id, "(새 소재)")})
            self.record("광고", ref, a["name"], "생성 예정", "", f"세트 {set_id}")
            return
        cid = self.state.get("creative", ref)
        if not cid:
            cid = self.g.post(f"{self.act}/adcreatives", cpay)["id"]
            self.state.put("creative", ref, cid)
        res = self.g.post(f"{self.act}/ads", ad_payload(a, set_id, cid))
        self.state.put("ad", ref, res["id"])
        self.record("광고", ref, a["name"], "생성(꺼짐)", res["id"], f"소재 {cid}")

    def run(self):
        # 광고가 쓰는 세트·캠페인만이 아니라, 광고 없이 세트만 적은 줄도 만든다
        for c in self.data["campaigns"]:
            if self.wanted(c["ref"]):
                self.guard("캠페인", c["ref"], c["name"], lambda c=c: self.campaign_id(c["ref"]))
        for s in self.data["adsets"]:
            if self.wanted(s["ref"]):
                self.guard("세트", s["ref"], s["name"], lambda s=s: self.adset_id(s["ref"]))
        for a in self.data["ads"]:
            if self.wanted(a["ref"]):
                self.guard("광고", a["ref"], a["name"], lambda a=a: self.make_ad(a))
        return self.results

    def guard(self, level, ref, name, fn):
        try:
            fn()
        except Exception as e:  # 한 줄이 실패해도 나머지는 계속한다
            self.record(level, ref, name, "실패", "", str(e))


# ---------------------------------------------------------------------------
# 8. 명령
# ---------------------------------------------------------------------------
def load_data(in_dir):
    return {"campaigns": read_csv(os.path.join(in_dir, "campaigns.csv"), CAMPAIGN_COLS),
            "adsets": read_csv(os.path.join(in_dir, "adsets.csv"), ADSET_COLS),
            "ads": read_csv(os.path.join(in_dir, "ads.csv"), AD_COLS)}


def print_issues(iss):
    for m in iss.errors + iss.warnings:
        print(m)
    print(f"\n오류 {len(iss.errors)}개, 주의 {len(iss.warnings)}개")


def write_results(out_dir, results, tag):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"result_{tag}_{dt.datetime.now():%Y%m%d_%H%M%S}.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["단계", "참조키", "이름", "결과", "ID", "메시지", "광고관리자"])
        w.writeheader()
        w.writerows(results)
    return path


def cmd_check(cfg):
    from graph import Graph
    g = Graph(cfg["meta"]["access_token"], cfg["meta"]["api_version"])
    me = g.get("me", fields="id,name")
    print(f"토큰 주인: {me.get('name')} ({me.get('id')})")
    acc = g.get(f"act_{cfg['meta']['ad_account_id']}", fields="name,currency,account_status,timezone_name")
    status = {1: "정상", 2: "비활성", 3: "미결제", 7: "검토 중", 9: "유예", 101: "종료"}.get(acc.get("account_status"), acc.get("account_status"))
    print(f"광고 계정: {acc.get('name')} · 통화 {acc.get('currency')} · 상태 {status} · 시간대 {acc.get('timezone_name')}")
    page = g.get(cfg["meta"]["page_id"], fields="name")
    print(f"페이지: {page.get('name')}")
    if cfg["meta"].get("instagram_user_id"):
        ig = g.get(cfg["meta"]["instagram_user_id"], fields="username")
        print(f"인스타그램: @{ig.get('username')}")
    print("연결 확인 완료")


def main(argv=None):
    ap = argparse.ArgumentParser(description="CSV 기반 메타 광고 세팅 도구 (모든 대상은 꺼진 상태로 생성)")
    ap.add_argument("command", choices=["check", "validate", "run"])
    ap.add_argument("--dir", default=os.path.join(HERE, "input"), help="CSV와 이미지가 있는 폴더 (기본 input)")
    ap.add_argument("--config", default=os.path.join(HERE, "config.ini"))
    ap.add_argument("--live", action="store_true", help="실제로 메타에 생성 (없으면 미리보기)")
    ap.add_argument("--yes", action="store_true", help="실제 생성 전 확인 질문 건너뛰기")
    ap.add_argument("--only", default="", help="이 참조키만 실행 (쉼표로 구분)")
    args = ap.parse_args(argv)

    cfg = load_config(args.config)
    out_dir = os.path.join(HERE, "output")
    if args.command == "check":
        cmd_check(cfg)
        return 0

    data = load_data(args.dir)
    print(f"읽은 줄: 캠페인 {len(data['campaigns'])}, 세트 {len(data['adsets'])}, 광고 {len(data['ads'])}")
    iss = validate(data, cfg, args.dir)
    print_issues(iss)
    if args.command == "validate":
        return 1 if iss.errors else 0
    if iss.errors:
        print("\n오류를 고친 뒤 다시 실행하세요. 아무것도 만들지 않았습니다.")
        return 1

    only = [x.strip() for x in args.only.split(",") if x.strip()]
    graph = None
    if args.live:
        from graph import Graph
        if not args.yes:
            ans = input("\n메타 계정에 실제로 생성합니다(모두 꺼진 상태). 진행할까요? (y/n): ").strip().lower()
            if ans != "y":
                print("취소했습니다.")
                return 1
        graph = Graph(cfg["meta"]["access_token"], cfg["meta"]["api_version"])
    print("\n실제 생성" if args.live else "\n미리보기 (메타에 접속하지 않음)")
    r = Runner(cfg, data, args.dir, out_dir, graph=graph, live=args.live, only=only)
    results = r.run()
    tag = "live" if args.live else "preview"
    path = write_results(out_dir, results, tag)
    if not args.live:
        plan_path = os.path.join(out_dir, f"plan_{dt.datetime.now():%Y%m%d_%H%M%S}.json")
        json.dump(r.plan, open(plan_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"\n보낼 내용 전체: {plan_path}")
    failed = sum(1 for x in results if x["결과"] == "실패")
    print(f"결과 파일: {path}\n완료 {len(results) - failed}건, 실패 {failed}건")
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # 토큰 없음, 권한 오류 등은 짧은 안내로 보여 준다
        print(f"\n중단: {e}")
        sys.exit(1)
