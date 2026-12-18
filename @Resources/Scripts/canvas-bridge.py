# canvas-bridge.py - Lumosea local bridge (legacy internal name: TwinCores).
# Spicetify extension (canvas-bridge.js) POSTs the current track's
# Canvas video URL here; the Art widget's stage page (stage.html,
# served through the WebView2 virtual host) polls GET /canvas.
# Single-instance: if the port is taken the process exits silently.
import json
import os
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8795

# Round 16: canvases now also live on the GraphQL Pathfinder API (the
# web player's route). canvaz-cache is per-RELEASE, so a song's other
# track entries can carry the canvas while the playing one does not.
# The Spicetify extension cannot reach these endpoints (client CSP),
# so it hands us the track URI + its Bearer token and we resolve here.
PATHFINDER = "https://api-partner.spotify.com/pathfinder/v2/query"
CANVAS_HASH = "575138ab27cd5c1b3e54da54d0a7cc8d85485402de26340c2145f0f6bb5e7a9f"
CLIENT_TOKEN_URL = "https://clienttoken.spotify.com/v1/clienttoken"
WEB_PLAYER_CLIENT_ID = "d8a5ed958d274c2e8ee717e6a4b0971d"
_CT = {"token": "", "exp": 0.0}


def get_client_token():
    if _CT["token"] and time.time() < _CT["exp"]:
        return _CT["token"]
    body = json.dumps({
        "client_data": {
            "client_version": "1.2.42.432.g3121",
            "client_id": WEB_PLAYER_CLIENT_ID,
            "js_sdk_data": {
                "device_brand": "Apple",
                "device_model": "MacBookPro",
                "os": "Mac OS",
                "os_version": "10.15.7",
                "device_id": os.urandom(16).hex(),
                "device_type": "computer",
            },
        }
    }).encode("utf-8")
    req = urllib.request.Request(CLIENT_TOKEN_URL, data=body, headers={
        "Accept": "application/json",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=10) as r:
        j = json.loads(r.read().decode("utf-8"))
    granted = (j.get("granted_token") or {})
    tok = granted.get("token") or ""
    if not tok:
        raise RuntimeError("no granted_token in clienttoken response")
    ttl = max(60, int(granted.get("expires_after_seconds", 300)) - 60)
    _CT["token"] = tok
    _CT["exp"] = time.time() + ttl
    return tok


def resolve_pathfinder(track_uri, bearer):
    ct = get_client_token()
    body = json.dumps({
        "operationName": "canvas",
        "variables": {"trackUri": track_uri},
        "extensions": {"persistedQuery": {"version": 1, "sha256Hash": CANVAS_HASH}},
    }).encode("utf-8")
    req = urllib.request.Request(PATHFINDER, data=body, headers={
        "Authorization": "Bearer " + bearer,
        "client-token": ct,
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=10) as r:
        j = json.loads(r.read().decode("utf-8"))
    canvas = ((j.get("data") or {}).get("trackUnion") or {}).get("canvas") or {}
    return canvas.get("url") or ""
HERE = os.path.dirname(os.path.abspath(__file__))
MIRROR = os.path.join(os.path.dirname(HERE), "Data", "canvas-state.json")

STATE = {"url": "", "track": "", "title": "", "updated": 0}
LOCK = threading.Lock()
LOGFILE = os.path.join(os.path.dirname(HERE), "Data", "canvas-log.txt")
LOGLOCK = threading.Lock()


def append_log(entry):
    """Round 14 telemetry: one JSON line per event, for debugging the canvas pipeline."""
    try:
        entry["t"] = time.strftime("%H:%M:%S")
        line = json.dumps(entry) + "\n"
        with LOGLOCK:
            with open(LOGFILE, "a", encoding="utf-8") as f:
                f.write(line)
    except Exception:
        pass


def save_mirror():
    try:
        with LOCK:
            snap = dict(STATE)
        with open(MIRROR, "w", encoding="utf-8") as f:
            json.dump(snap, f)
    except Exception:
        pass


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, code, payload, ctype="application/json"):
        body = payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        if self.path.startswith("/canvas"):
            with LOCK:
                snap = dict(STATE)
            self._send(200, snap)
        elif self.path.startswith("/ping"):
            self._send(200, {"ok": True})
        elif self.path.startswith("/log"):
            self._send(200, {"ok": True})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            data = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            self._send(400, {"error": "bad json"})
            return
        if self.path.startswith("/canvas"):
            with LOCK:
                for k in ("url", "track", "title"):
                    if k in data:
                        STATE[k] = str(data.get(k) or "")
                STATE["updated"] = time.time()
            save_mirror()
            self._send(200, {"ok": True})
        elif self.path.startswith("/resolve"):
            track = str(data.get("track") or "")
            bearer = str(data.get("token") or "")
            url = ""
            try:
                if track and bearer:
                    url = resolve_pathfinder(track, bearer)
            except Exception as e:
                append_log({"src": "bridge", "ev": "resolve-fail",
                            "err": str(e)[:200], "track": track})
            append_log({"src": "bridge", "ev": "resolve",
                        "track": track, "url": url[:120]})
            self._send(200, {"url": url})
        elif self.path.startswith("/log"):
            append_log(data)
            self._send(200, {"ok": True})
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        pass  # pythonw: stay silent


def already_running():
    # Windows footgun: HTTPServer sets allow_reuse_address, which on
    # Windows lets MULTIPLE processes bind the same port silently -
    # zombie bridges answered requests with months-old code. Probe the
    # port first; only bind if nobody answers.
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/ping" % PORT, timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def main():
    if already_running():
        sys.exit(0)  # another instance already owns the port
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(0)  # another instance already owns the port
    srv.serve_forever()


if __name__ == "__main__":
    main()
