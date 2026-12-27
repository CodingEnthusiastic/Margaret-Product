"""Run with python3 server.py. Local-only prototype server."""
import json
import mimetypes
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from margaret.engine import Session, respond, feedback

ROOT = Path(__file__).resolve().parent / "web"
SESSIONS = {}
LOCK = threading.Lock()
TTL = 3600


class Handler(BaseHTTPRequestHandler):
    def send(self, status, data, content_type="application/json"):
        body = json.dumps(data).encode() if content_type == "application/json" else data
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        files = {"/": "index.html", "/app.js": "app.js", "/style.css": "style.css", "/portrait.svg": "portrait.svg"}
        if path not in files:
            return self.send(404, {"error": "Not found"})
        file = ROOT / files[path]
        return self.send(200, file.read_bytes(), mimetypes.guess_type(file.name)[0] or "application/octet-stream")

    def do_POST(self):
        # Reject cross-origin browser requests to this local service.
        origin = self.headers.get("Origin")
        if origin and urlparse(origin).netloc != self.headers.get("Host"):
            return self.send(403, {"error": "Origin rejected"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Expected an object")
            with LOCK:
                now = time.time()
                for key in list(SESSIONS):
                    if now - SESSIONS[key][1] > TTL:
                        del SESSIONS[key]
                if self.path == "/api/session":
                    if len(SESSIONS) >= 500:
                        raise ValueError("Session capacity reached")
                    token = secrets.token_urlsafe(24)
                    state = Session()
                    SESSIONS[token] = (state, now)
                else:
                    token = data.get("session")
                    if not isinstance(token, str) or token not in SESSIONS:
                        return self.send(404, {"error": "Session expired. Start again."})
                    state = SESSIONS[token][0]
                    SESSIONS[token] = (state, now)
                    if self.path == "/api/turn":
                        if not isinstance(data.get("text"), str):
                            raise ValueError("Text is required")
                        if len(state.history) >= 200:
                            raise ValueError("Session turn limit reached")
                        respond(state, data["text"])
                    elif self.path == "/api/pause":
                        state.status = "trainer"
                    elif self.path == "/api/end":
                        if state.status == "active":
                            state.status = "completed"
                    else:
                        return self.send(404, {"error": "Not found"})
                result = {"session": token, "state": state.export()}
                if state.status != "active":
                    result["feedback"] = feedback(state)
                    del SESSIONS[token]
            return self.send(200, result)
        except (ValueError, json.JSONDecodeError) as exc:
            return self.send(400, {"error": str(exc)})

    def log_message(self, fmt, *args):
        pass  # Avoid logging session content or identifiers.


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", "8000"))
    print(f"Margaret practice studio: http://127.0.0.1:{port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
