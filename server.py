"""Serve frontend static files and GET /jobs?city=Pune&q=analyst -> JSON list.

Run:  python server.py            (listens on $PORT or 8000)
Add &all=1 to include non-fresher posts.
"""
import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "jobs.json")
JOBS = load(DATA_PATH)


def handle_jobs(raw_path):
    """Return (status, payload) for /jobs requests."""
    parts = urlsplit(raw_path)
    qs = parse_qs(parts.query)
    first = lambda name: (qs.get(name) or [None])[0]
    fresher_only = (first("all") or "").lower() not in ("1", "true", "yes")
    return 200, search(
        JOBS,
        city=first("city"),
        role_contains=first("q"),
        fresher_only=fresher_only,
    )


def resolve_static_file(url_path):
    """Safely map a URL path to a file inside BASE_DIR, or return None."""
    rel_path = "index.html" if url_path in ("", "/") else url_path.lstrip("/")
    full_path = os.path.abspath(os.path.join(BASE_DIR, rel_path))
    if full_path == BASE_DIR or not full_path.startswith(BASE_DIR + os.sep):
        return None
    if os.path.isfile(full_path):
        return full_path
    return None


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status, payload, head_only=False):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def _send_file(self, file_path, head_only=False):
        ctype, _ = mimetypes.guess_type(file_path)
        if not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype = f"{ctype}; charset=utf-8"

        with open(file_path, "rb") as f:
            data = f.read()

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        if not head_only:
            self.wfile.write(data)

    def _dispatch(self, head_only=False):
        parts = urlsplit(self.path)
        clean_path = parts.path.rstrip("/") or "/"

        if clean_path == "/jobs":
            status, payload = handle_jobs(self.path)
            self._send_json(status, payload, head_only=head_only)
            return

        file_path = resolve_static_file(parts.path)
        if file_path:
            self._send_file(file_path, head_only=head_only)
            return

        self._send_json(404, {"error": "not found"}, head_only=head_only)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        self._dispatch(head_only=False)

    def do_HEAD(self):
        self._dispatch(head_only=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://0.0.0.0:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()