"""API contract test: start engine/api.py on a free local port, call every
operation in engine/openapi.json, validate each response against it, and check
that /decide agrees with the engine on every case."""

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

from engine.affordability import decide
from engine.api import make_server
from harness.schema import validate

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "engine" / "openapi.json").read_text())


def _schema(path, method, status):
    op = SPEC["paths"][path][method]
    return op["responses"][str(status)]["content"]["application/json"]["schema"]


def _call(base, method, path, body=None, raw=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(base + path, data=data, method=method.upper())
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            text = r.read()
            return r.status, dict(r.headers), (json.loads(text) if text else None)
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), json.loads(e.read() or b"null")


def run(cases):
    """Return (per_case: {id: [gaps]}, checks: [(name, ok, detail)])."""
    httpd = make_server("127.0.0.1", 0)
    httpd.quiet = True
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    exercised, checks, per_case = set(), [], {}

    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    try:
        status, _, body = _call(base, "get", "/health")
        exercised.add(("/health", "get"))
        problems = validate(body, _schema("/health", "get", 200), SPEC) if status == 200 else [f"status {status}"]
        check("GET /health → 200 Health", not problems, "; ".join(problems))

        status, _, body = _call(base, "get", "/cases")
        exercised.add(("/cases", "get"))
        problems = validate(body, _schema("/cases", "get", 200), SPEC) if status == 200 else [f"status {status}"]
        every = sorted(f.stem for f in (ROOT / "cases").glob("*.json"))  # all of cases/, even for --case
        if not problems and sorted(c["id"] for c in body) != every:
            problems.append("case ids differ from cases/")
        check("GET /cases → 200 Case[] = cases/", not problems, "; ".join(problems))

        exercised.add(("/decide", "post"))
        for case in cases:
            status, _, body = _call(base, "post", "/decide", case["input"])
            gaps = validate(body, _schema("/decide", "post", 200), SPEC) if status == 200 else [f"status {status}"]
            if not gaps:
                engine = decide(case["input"])
                for key in ("decision", "ratio", "reasons"):
                    if body[key] != engine[key]:
                        gaps.append(f"{key} {body[key]} ≠ engine {engine[key]}")
            per_case[case["id"]] = gaps

        status, _, body = _call(base, "post", "/decide", {"monthly_income": 1000})
        problems = validate(body, _schema("/decide", "post", 400), SPEC) if status == 400 else [f"status {status}"]
        check("POST /decide missing field → 400 Error", not problems, "; ".join(problems))

        status, _, body = _call(base, "post", "/decide", raw=b"{not json")
        problems = validate(body, _schema("/decide", "post", 400), SPEC) if status == 400 else [f"status {status}"]
        check("POST /decide bad JSON → 400 Error", not problems, "; ".join(problems))

        status, headers, _ = _call(base, "options", "/decide")
        cors = {k.lower(): v for k, v in headers.items()}.get("access-control-allow-origin")
        check("OPTIONS /decide → 204 CORS *", status == 204 and cors == "*", f"status {status}, origin {cors}")

        declared = {(p, m) for p, ops in SPEC["paths"].items() for m in ops}
        missing = sorted(declared - exercised)
        check("every OpenAPI operation exercised", not missing, f"untested: {missing}" if missing else "")
    finally:
        httpd.shutdown()
        httpd.server_close()
    return per_case, checks
