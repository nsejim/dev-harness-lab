"""HTTP API for the invented engine. Stdlib only. Contract: engine/openapi.json.

    GET  /health   → {status, max_ratio}
    GET  /cases    → the reference cases
    POST /decide   → {decision, ratio, reasons, explanation}

CORS is open (*) so a browser UI on another origin can call it.
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.affordability import RULES, decide  # noqa: E402
from skills.explainer.explainer import explain  # noqa: E402

NUMBERS = (int, float)


def load_cases():
    return [json.loads(f.read_text()) for f in sorted((ROOT / "cases").glob("*.json"))]


def validate(body):
    """Return an error message, or None if the body is a valid DecideRequest."""
    if not isinstance(body, dict):
        return "body must be a JSON object"
    for key in ("monthly_debts", "new_loan_payment"):
        if key not in body:
            return f"{key} is required"
        if not isinstance(body[key], NUMBERS) or isinstance(body[key], bool):
            return f"{key} must be a number"
    income = body.get("monthly_income")
    if income is not None and (not isinstance(income, NUMBERS) or isinstance(income, bool)):
        return "monthly_income must be a number or null"
    return None


def handle_decide(body):
    """(status, payload) for a POST /decide body. Shared by the server and the contract test."""
    err = validate(body)
    if err:
        return 400, {"error": err}
    result = decide(body)
    return 200, dict(result, explanation=explain(body, result)["text"])


class Handler(BaseHTTPRequestHandler):
    server_version = "dev-harness-lab"

    def _send(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):  # CORS preflight
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "600")
        self.end_headers()

    def do_GET(self):
        if self.path == "/health":
            return self._send(200, {"status": "ok", "max_ratio": RULES["max_ratio"]})
        if self.path == "/cases":
            return self._send(200, load_cases())
        return self._send(404, {"error": f"no route GET {self.path}"})

    def do_POST(self):
        if self.path != "/decide":
            return self._send(404, {"error": f"no route POST {self.path}"})
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"null")
        except json.JSONDecodeError:
            return self._send(400, {"error": "body is not valid JSON"})
        return self._send(*handle_decide(body))

    def log_message(self, fmt, *args):
        if getattr(self.server, "quiet", False):
            return
        sys.stderr.write(f"api: {fmt % args}\n")


def make_server(host="0.0.0.0", port=8000):
    return ThreadingHTTPServer((host, port), Handler)


def serve(host="0.0.0.0", port=8000):
    httpd = make_server(host, port)
    print(f"api: listening on http://{host}:{port} (health, cases, decide)", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
