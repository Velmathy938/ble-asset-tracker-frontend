import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class StubServer:
    """Tiny local HTTP server used as the 'backend' for AppTest. routes: {(method, path): (status, body|str)}."""

    def __init__(self):
        self.routes = {}
        outer = self

        class H(BaseHTTPRequestHandler):
            def _serve(self):
                path = self.path.split("?")[0]
                status, body = outer.routes.get((self.command, path), (404, {"error": {"code": "not_found", "message": "no route"}}))
                raw = body if isinstance(body, str) else json.dumps(body)
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(raw.encode())

            do_GET = do_POST = _serve

            def log_message(self, *a):
                pass

        self.httpd = HTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_port}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def set(self, method, path, status, body):
        self.routes[(method, path)] = (status, body)

    def close(self):
        self.httpd.shutdown()


@pytest.fixture
def stub():
    s = StubServer()
    yield s
    s.close()
