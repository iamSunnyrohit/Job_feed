"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first. Stdlib only.

Run:  python server.py            (listens on $PORT or 8000)
Add &all=1 to include non-fresher posts.
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "jobs.json")
JOBS = load(DATA_PATH)


def handle(raw_path):
    """Return (status, payload) for a request path. Kept separate so it is testable."""
    parts = urlsplit(raw_path)
    if parts.path.rstrip("/") != "/jobs":
        return 404, {"error": "not found"}
    qs = parse_qs(parts.query)
    first = lambda name: (qs.get(name) or [None])[0]
    fresher_only = (first("all") or "").lower() not in ("1", "true", "yes")
    return 200, search(JOBS, city=first("city"), role_contains=first("q"), fresher_only=fresher_only)


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        status, payload = handle(self.path)
        self._send_json(status, payload)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://0.0.0.0:{port}/jobs")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()