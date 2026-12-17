#!/usr/bin/env python3
"""SignCaption backend proxy: keeps the Sign-Speak secret key server-side.

Key source (first hit wins):
  1. env SIGN_SPEAK_API_KEY
  2. ~/workspace/deals/claimed/sign-speak.txt  (lines KEY=VALUE, mode 600)
Base URL: env SIGN_SPEAK_BASE_URL or BASE_URL in that file,
default https://api.sign-speak.com/v1 (per docs.sign-speak.com).

Verified API surface (docs 2026-12-16):
  POST /files                      multipart, `purpose` field BEFORE `file`
  GET  /files/{file_id}            status processing -> ready/rejected
  POST /sign/translations          {input:{file_id}, model:"iris.5.glance"} -> 202 queued
  GET  /sign/translations/{id}     completed -> text, segments, caption_file (SRT)
  GET  /models
  GET  /usage                      (secret key only)
Live-verified 2026-12-17: purpose="input" (or "fine_tune");
POST /sign/translations needs "response_format":"srt" for caption_file;
feedback is POST /feedback {segment_id, rating:"good"|"bad", correction?, comment?};
GET /usage requires start_time (epoch) and reports quota
(input_seconds limit 36000s rolling 30d on this account).
"""
import json, os, re, sys, urllib.request, urllib.error, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
KEY_FILE = Path.home() / "workspace/deals/claimed/sign-speak.txt"

def load_config():
    cfg = {}
    if KEY_FILE.exists():
        for line in KEY_FILE.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip()
    key = (os.environ.get("SIGN_SPEAK_API_KEY") or cfg.get("SIGN_SPEAK_API_KEY")
           or cfg.get("API_KEY") or cfg.get("KEY", ""))
    base = (os.environ.get("SIGN_SPEAK_BASE_URL") or cfg.get("SIGN_SPEAK_BASE_URL")
            or cfg.get("BASE_URL")
            or "https://api.sign-speak.com/v1").rstrip("/")
    return key, base

KEY, BASE = load_config()
PURPOSE = os.environ.get("SIGN_SPEAK_PURPOSE", "input")


def api(method, path, body=None, content_type="application/json"):
    if not KEY:
        return 503, {"error": "no_api_key",
                     "message": "Sign-Speak key not configured yet (activation pending)."}
    req = urllib.request.Request(BASE + path, method=method)
    req.add_header("Authorization", f"Bearer {KEY}")
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        req.add_header("Content-Type", content_type)
    try:
        with urllib.request.urlopen(req, data=data, timeout=120) as r:
            raw = r.read()
            return r.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"error": "upstream", "message": raw[:500].decode("utf-8", "replace")}
    except Exception as e:  # network etc.
        return 502, {"error": "upstream_unreachable", "message": str(e)}

def build_multipart(purpose, filename, mime, data):
    """purpose part MUST precede file part (API refuses file-first)."""
    boundary = "----signcaption" + uuid.uuid4().hex
    head = (f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="purpose"\r\n\r\n'
            f"{purpose}\r\n"
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
            f"Content-Type: {mime}\r\n\r\n").encode()
    tail = f"\r\n--{boundary}--\r\n".encode()
    return head + data + tail, f"multipart/form-data; boundary={boundary}"

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, obj, ctype="application/json"):
        body = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p in ("/", "/index.html"):
            return self._send(200, (ROOT / "static/index.html").read_bytes(),
                              "text/html; charset=utf-8")
        if p == "/api/health":
            return self._send(200, {"ok": True, "key_configured": bool(KEY), "base": BASE})
        m = re.fullmatch(r"/api/files/([\w-]+)", p)
        if m:
            return self._send(*api("GET", f"/files/{m.group(1)}"))
        m = re.fullmatch(r"/api/translations/([\w-]+)", p)
        if m:
            return self._send(*api("GET", f"/sign/translations/{m.group(1)}"))
        if p == "/api/models":
            return self._send(*api("GET", "/models"))
        if p == "/api/usage":
            import time as _t
            return self._send(*api("GET", f"/usage?start_time={int(_t.time())-86400*30}"))
        return self._send(404, {"error": "not_found"})

    def do_POST(self):
        p = self.path.split("?")[0]
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        if p == "/api/upload":
            # Browser sends raw video bytes; filename/mime via headers.
            filename = self.headers.get("X-Filename", "video.mp4")
            mime = self.headers.get("Content-Type", "video/mp4")
            body, ctype = build_multipart(PURPOSE, filename, mime, raw)
            return self._send(*api("POST", "/files", body, ctype))
        try:
            payload = json.loads(raw) if raw else {}
        except Exception:
            return self._send(400, {"error": "bad_json"})
        if p == "/api/translations":
            file_id = payload.get("file_id")
            if not file_id:
                return self._send(400, {"error": "file_id_required"})
            body = {"input": {"file_id": file_id},
                    "model": payload.get("model", "iris.5.glance"),
                    "response_format": "srt"}
            return self._send(*api("POST", "/sign/translations", body))
        if p == "/api/feedback":
            sid = payload.get("segment_id")
            rating = {"positive": "good", "negative": "bad"}.get(
                payload.get("rating"), payload.get("rating"))
            if not sid or rating not in ("good", "bad"):
                return self._send(400, {"error": "segment_id_and_rating_good_or_bad_required"})
            body = {"segment_id": sid, "rating": rating,
                    "correction": payload.get("correction") or payload.get("corrected_text"),
                    "comment": payload.get("comment")}
            return self._send(*api("POST", "/feedback",
                                   {k: v for k, v in body.items() if v is not None}))
        return self._send(404, {"error": "not_found"})

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8765"))
    print(f"SignCaption on http://127.0.0.1:{port} key_configured={bool(KEY)} base={BASE}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
