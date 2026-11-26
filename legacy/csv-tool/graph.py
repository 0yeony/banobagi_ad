# -*- coding: utf-8 -*-
"""Meta Graph(Marketing) API 호출을 맡는 얇은 클라이언트.

- 토큰은 Authorization 헤더로만 보낸다(주소·로그에 남지 않게).
- 응답 오류는 MetaApiError로 바꿔 메타가 보낸 사용자용 메시지를 그대로 보여 준다.
- 일시적 오류(속도 제한, 5xx)는 몇 번 기다렸다가 다시 시도한다.
"""
import json
import os
import time

import requests

RETRYABLE_CODES = {1, 2, 4, 17, 32, 341, 613, 80004}


class MetaApiError(Exception):
    def __init__(self, status, error):
        self.status = status
        self.error = error or {}
        msg = self.error.get("error_user_msg") or self.error.get("message") or "알 수 없는 오류"
        title = self.error.get("error_user_title")
        code = self.error.get("code")
        sub = self.error.get("error_subcode")
        detail = f"{title}: {msg}" if title else msg
        super().__init__(f"[HTTP {status} / code {code}{'/' + str(sub) if sub else ''}] {detail}")


class Graph:
    def __init__(self, token, version="v24.0", base="https://graph.facebook.com", timeout=120, max_retries=3):
        if not token:
            raise ValueError("액세스 토큰이 없습니다. config.ini의 [meta] access_token 또는 환경변수 META_ACCESS_TOKEN을 확인하세요.")
        self.base = f"{base}/{version}"
        self.timeout = timeout
        self.max_retries = max_retries
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"

    # 내부 공통 호출 --------------------------------------------------------
    def _call(self, method, path, params=None, data=None, files=None):
        url = f"{self.base}/{path.lstrip('/')}"
        payload = None
        if data is not None:
            # 중첩 객체(targeting, object_story_spec 등)는 JSON 문자열로 보낸다
            payload = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v)
                       for k, v in data.items() if v is not None}
        for attempt in range(self.max_retries + 1):
            r = self.s.request(method, url, params=params, data=payload, files=files, timeout=self.timeout)
            try:
                body = r.json()
            except ValueError:
                body = {"error": {"message": r.text[:300]}}
            if r.ok and "error" not in body:
                return body
            err = body.get("error", {})
            transient = err.get("is_transient") or err.get("code") in RETRYABLE_CODES or r.status_code >= 500
            if transient and attempt < self.max_retries:
                time.sleep(5 * (attempt + 1))
                if files:  # 파일 핸들을 처음으로 되돌린다
                    for f in files.values():
                        if hasattr(f[1], "seek"):
                            f[1].seek(0)
                continue
            raise MetaApiError(r.status_code, err)

    def get(self, path, **params):
        return self._call("GET", path, params=params)

    def post(self, path, data=None, files=None):
        return self._call("POST", path, data=data or {}, files=files)

    # 자주 쓰는 호출 ---------------------------------------------------------
    def upload_image(self, act, file_path):
        """광고 이미지 업로드 → image hash"""
        name = os.path.basename(file_path)
        with open(file_path, "rb") as fh:
            res = self.post(f"{act}/adimages", files={"filename": (name, fh)})
        images = res.get("images", {})
        if not images:
            raise MetaApiError(200, {"message": f"이미지 업로드 응답에 hash가 없습니다: {res}"})
        return next(iter(images.values()))["hash"]

    def upload_video(self, act, file_path, title=None):
        """광고 영상 업로드 → video id (1GB 미만 단일 업로드)"""
        name = os.path.basename(file_path)
        with open(file_path, "rb") as fh:
            res = self.post(f"{act}/advideos", data={"name": title or name},
                            files={"source": (name, fh, "video/mp4")})
        return res["id"]

    def wait_video_ready(self, video_id, timeout_sec=900):
        """메타가 영상 처리를 끝낼 때까지 기다린다."""
        start = time.time()
        while time.time() - start < timeout_sec:
            st = self.get(video_id, fields="status").get("status", {})
            vs = st.get("video_status")
            if vs == "ready":
                return True
            if vs == "error":
                raise MetaApiError(200, {"message": f"영상 처리 실패: {st}"})
            time.sleep(10)
        raise MetaApiError(200, {"message": "영상 처리가 15분 안에 끝나지 않았습니다. 잠시 뒤 다시 실행하세요."})

    def video_thumbnail_url(self, video_id):
        data = self.get(f"{video_id}/thumbnails").get("data", [])
        if not data:
            return None
        preferred = [t for t in data if t.get("is_preferred")]
        return (preferred or data)[0].get("uri")
