#!/usr/bin/env python3
"""SignBridge local proxy.

Serves index.html + assets, and proxies live Sign-Speak calls so the API key
never reaches the browser. In Fahriz's environment the key lives in Muse's
Secure Vault and is injected via the surrogate helper; on a normal server,
set SIGN_SPEAK_API_KEY in the environment instead.

Run:  python3 server.py [port]     (default 8765)
"""
import json, os, sys, time, urllib.request, urllib.error
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://api.sign-speak.com"

try:  # Muse Secure Vault surrogate route (key never visible here)
    sys.path.insert(0, "/home/hatch/workspace/custom-connectors/custom.sign-speak/bin")
    from sign_speak import call as _vault_call
    def api(method, path, body=None):
        return _vault_call(method, path, body)
    LIVE = True
except Exception:
    KEY = os.environ.get("SIGN_SPEAK_API_KEY", "")
    LIVE = bool(KEY)
    def api(method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(BASE + path, data=data, method=method,
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + KEY})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")[:2000]
            try: return e.code, json.loads(raw)
            except Exception: return e.code, {"error": raw}

def poll(kind, job_id, timeout=180):
    deadline = time.time() + timeout
    while time.time() < deadline:
        status, job = api("GET", f"/v1/sign/{kind}/{job_id}")
        if job.get("status") in ("completed", "failed", "canceled"):
            return status, job
        time.sleep(3)
    return 504, {"error": "timed out waiting for job"}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=HERE, **kw)

    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            return self._json(200, {"live": LIVE})
        return super().do_GET()

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return self._json(400, {"error": "bad json"})
        if not LIVE:
            return self._json(503, {"error": "no API key configured on server"})
        if self.path == "/api/translate":
            status, job = api("POST", "/v1/sign/translations", {
                "model": "iris.5.glance",
                "input": {"data": req["data"], "mime_type": req.get("mime_type", "video/mp4")}})
            if status != 202:
                return self._json(status, {"error": json.dumps(job)[:500]})
            status, job = poll("translations", job["id"])
            return self._json(200 if job.get("status") == "completed" else 502, job)
        if self.path == "/api/generate":
            status, job = api("POST", "/v1/sign/generations", {
                "model": "slg.3.md", "avatar": req.get("avatar", "default-female"),
                "input": {"text": req["text"][:1000]}})
            if status != 202:
                return self._json(status, {"error": json.dumps(job)[:500]})
            status, job = poll("generations", job["id"])
            return self._json(200 if job.get("status") == "completed" else 502, job)
        return self._json(404, {"error": "not found"})

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"SignBridge on http://127.0.0.1:{port}  live={LIVE}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
