# -*- coding: utf-8 -*-
"""메타에 접속하지 않는 테스트. 실행: python tests/test_tool.py"""
import csv
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import meta_csv_setup as m  # noqa: E402
from graph import MetaApiError  # noqa: E402

A_HDR = ["참조키", "세트", "광고명", "형식", "이미지_기본", "이미지_세로", "영상", "썸네일", "기본텍스트", "헤드라인", "설명", "CTA", "링크", "URL파라미터"]
S_HDR = ["참조키", "캠페인", "세트명", "일예산", "최적화", "픽셀ID", "전환이벤트", "상품세트ID", "국가", "최소나이", "최대나이", "포함타겟", "제외타겟", "어드밴티지타겟", "노출위치", "시작일시", "종료일시"]
C_HDR = ["참조키", "캠페인명", "목표", "일예산", "입찰전략"]


class FakeGraph:
    """메타 대신 호출을 기록하고 가짜 ID를 돌려준다."""
    def __init__(self, fail_on=None, reject_value=False):
        self.calls, self.n = [], 1000
        self.fail_on, self.reject_value = fail_on, reject_value

    def _id(self):
        self.n += 1
        return str(1200000000000 + self.n)

    def post(self, path, data=None, files=None):
        self.calls.append(("POST", path, data))
        if self.fail_on and data and data.get("name") == self.fail_on:
            raise MetaApiError(400, {"message": "가짜 실패", "code": 100})
        if self.reject_value and path.endswith("/adsets") and data.get("optimization_goal") == "VALUE":
            raise MetaApiError(400, {"message": "VALUE not allowed", "code": 100})
        return {"id": self._id(), "success": True}

    def upload_image(self, act, p):
        self.calls.append(("UPLOAD", "adimages", os.path.basename(p)))
        return "hash_" + os.path.basename(p)

    def upload_video(self, act, p, title=None):
        self.calls.append(("UPLOAD", "advideos", os.path.basename(p)))
        return self._id()

    def wait_video_ready(self, vid):
        return True

    def video_thumbnail_url(self, vid):
        return "https://example.com/thumb.jpg"


def write(path, hdr, rows, enc="utf-8-sig"):
    with open(path, "w", encoding=enc, newline="") as f:
        w = csv.writer(f)
        w.writerow(hdr)
        w.writerows(rows)


def setup_dir():
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "images"))
    for f in ("feed_1x1.jpg", "vertical_3x4.jpg"):
        shutil.copy(os.path.join(HERE, "input", "images", f), os.path.join(d, "images", f))
    return d


def cfg():
    c = m.load_config(os.path.join(HERE, "config.ini.example"))
    c["meta"].update(ad_account_id="111111111", page_id="222222222", instagram_user_id="333333333")
    c["defaults"]["link"] = "https://example.com/p"
    return c


def ok_rows():
    return ([["C1", "테스트캠페인", "", "100000", ""]],
            [["S1", "C1", "테스트세트", "", "VALUE", "999999999", "", "", "KR", "", "", "", "", "1", "fb_ig_threads", "", ""]],
            [["A1", "S1", "광고1", "image", "images/feed_1x1.jpg", "images/vertical_3x4.jpg", "", "", "본문\\n둘째 줄", "헤드", "", "", "", ""],
             ["A2", "123456789012", "광고2", "image", "images/feed_1x1.jpg", "", "", "", "본문", "", "", "", "", ""]])


def test_validation_catches_problems():
    d = setup_dir()
    write(os.path.join(d, "campaigns.csv"), C_HDR, [["C1", "캠페인", "", "100000", ""]])
    write(os.path.join(d, "adsets.csv"), S_HDR, [["S1", "C1", "세트", "50000", "", "", "", "", "KR", "", "", "abc", "", "1", "auto", "", ""]])
    write(os.path.join(d, "ads.csv"), A_HDR, [
        ["A1", "S9", "광고", "image", "images/없음.jpg", "", "", "", "단돈 14,900원 특가 30g", "", "", "BUY_IT", "ftp://x", ""],
        ["#A2", "S1", "예시줄", "image", "", "", "", "", "", "", "", "", "", ""],
    ])
    iss = m.validate(m.load_data(d), cfg(), d)
    text = "\n".join(iss.errors)
    for must in ("세트 일예산은 비워야", "픽셀ID가 필요", "ID가 아닌 값", "세트 'S9'", "파일이 없습니다", "14,900원", "30g", "CTA 'BUY_IT'", "https://"):
        assert must in text, f"검사에서 빠짐: {must}\n{text}"
    assert "예시줄" not in text, "#으로 시작하는 줄은 무시해야 함"


def test_live_flow_creates_everything_paused_and_resumes():
    d = setup_dir()
    c, s, a = ok_rows()
    write(os.path.join(d, "campaigns.csv"), C_HDR, c)
    write(os.path.join(d, "adsets.csv"), S_HDR, s)
    write(os.path.join(d, "ads.csv"), A_HDR, a)
    data = m.load_data(d)
    assert not m.validate(data, cfg(), d).errors
    out = os.path.join(d, "out")
    g = FakeGraph()
    res = m.Runner(cfg(), data, d, out, graph=g, live=True, log=lambda *x: None).run()
    assert [r["결과"] for r in res].count("실패") == 0, res
    posts = [(p, dta) for kind, p, dta in g.calls if kind == "POST"]
    paths = [p for p, _ in posts]
    assert paths == ["act_111111111/campaigns", "act_111111111/adsets", "act_111111111/adcreatives",
                     "act_111111111/ads", "act_111111111/adcreatives", "act_111111111/ads"], paths
    for p, dta in posts:
        if p.endswith(("/campaigns", "/adsets", "/ads")):
            assert dta["status"] == "PAUSED", (p, dta)
    camp = posts[0][1]
    assert camp["daily_budget"] == 100000 and camp["objective"] == "OUTCOME_SALES"
    st = posts[1][1]
    assert "daily_budget" not in st and st["promoted_object"]["pixel_id"] == "999999999"
    cr1 = posts[2][1]
    assert cr1["asset_feed_spec"]["optimization_type"] == "PLACEMENT"
    assert cr1["asset_feed_spec"]["bodies"][0]["text"] == "본문\n둘째 줄"
    cr2 = posts[4][1]
    assert cr2["object_story_spec"]["link_data"]["image_hash"] == "hash_feed_1x1.jpg"
    assert posts[5][1]["adset_id"] == "123456789012", "기존 세트 ID를 그대로 써야 함"
    uploads = [x for x in g.calls if x[0] == "UPLOAD"]
    assert len(uploads) == 2, f"같은 이미지는 한 번만 올려야 함: {uploads}"
    # 다시 실행하면 아무것도 새로 만들지 않는다
    g2 = FakeGraph()
    res2 = m.Runner(cfg(), m.load_data(d), d, out, graph=g2, live=True, log=lambda *x: None).run()
    assert not [x for x in g2.calls if x[0] == "POST"], g2.calls
    assert all(r["결과"] == "건너뜀" for r in res2 if r["단계"] == "광고"), res2


def test_value_fallback():
    d = setup_dir()
    c, s, a = ok_rows()
    write(os.path.join(d, "campaigns.csv"), C_HDR, c)
    write(os.path.join(d, "adsets.csv"), S_HDR, s)
    write(os.path.join(d, "ads.csv"), A_HDR, a[:1])
    g = FakeGraph(reject_value=True)
    res = m.Runner(cfg(), m.load_data(d), d, os.path.join(d, "out"), graph=g, live=True, log=lambda *x: None).run()
    assert any("VALUE로 변경" in r["메시지"] for r in res), res
    assert any(p.startswith("12") and dta == {"optimization_goal": "VALUE"} for k, p, dta in g.calls if k == "POST")


def test_one_failure_does_not_stop_others():
    d = setup_dir()
    _, _, a = ok_rows()
    a[0][1] = "123456789012"
    write(os.path.join(d, "ads.csv"), A_HDR, a)
    g = FakeGraph(fail_on="광고1")
    res = m.Runner(cfg(), m.load_data(d), d, os.path.join(d, "out"), graph=g, live=True, log=lambda *x: None).run()
    by = {r["참조키"]: r["결과"] for r in res}
    assert by == {"A1": "실패", "A2": "생성(꺼짐)"}, by


def test_reads_cp949_csv_and_english_headers():
    d = setup_dir()
    write(os.path.join(d, "ads.csv"), A_HDR, [["A1", "123456789012", "광고", "", "images/feed_1x1.jpg", "", "", "", "본문", "", "", "", "", ""]], enc="cp949")
    rows = m.load_data(d)["ads"]
    assert rows[0]["name"] == "광고" and m.ad_format(rows[0]) == "image"
    write(os.path.join(d, "ads.csv"), ["ref", "adset", "name", "image_main", "primary_text"], [["A1", "123456789012", "ad", "images/feed_1x1.jpg", "body"]])
    rows = m.load_data(d)["ads"]
    assert rows[0]["primary_text"] == "body"


def test_age_with_advantage_audience_becomes_suggestion():
    t = m.targeting_spec({"age_min": "30", "age_max": "45", "advantage_audience": "1"}, cfg())
    assert t["age_range"] == [30, 45] and t["age_max"] == 65
    t = m.targeting_spec({"age_min": "30", "age_max": "45", "advantage_audience": "0"}, cfg())
    assert "age_range" not in t and t["age_min"] == 30 and t["age_max"] == 45


def test_graph_client_encodes_and_reports_errors():
    import graph

    class Resp:
        def __init__(self, status, body):
            self.status_code, self._b, self.ok, self.text = status, body, status < 400, ""

        def json(self):
            return self._b

    sent = []
    g = graph.Graph("TOKEN123", "v24.0", max_retries=0)

    def fake_request(method, url, params=None, data=None, files=None, timeout=None):
        sent.append((method, url, data))
        if url.endswith("/bad"):
            return Resp(400, {"error": {"message": "Invalid parameter", "error_user_title": "타겟 오류",
                                        "error_user_msg": "나이 범위를 확인하세요", "code": 100, "error_subcode": 1885}})
        return Resp(200, {"id": "42"})

    g.s.request = fake_request
    assert g.post("act_1/adsets", {"targeting": {"age_min": 18}, "name": "세트"})["id"] == "42"
    method, url, data = sent[0]
    assert "TOKEN123" not in url and g.s.headers["Authorization"] == "Bearer TOKEN123"
    assert data["targeting"] == '{"age_min": 18}' and data["name"] == "세트"
    try:
        g.post("bad", {"x": 1})
        raise AssertionError("오류가 나야 함")
    except graph.MetaApiError as e:
        assert "타겟 오류: 나이 범위를 확인하세요" in str(e) and "1885" in str(e)


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"통과  {t.__name__}")
        except Exception as e:
            failed += 1
            print(f"실패  {t.__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} 통과")
    sys.exit(1 if failed else 0)
