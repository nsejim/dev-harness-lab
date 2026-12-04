"""Check a UI's mock data against the engine contract and the engine itself.

    vv mocks --cases public/mock/cases.json --decisions public/mock/decisions.json

- cases.json must be a Case[] (engine/openapi.json) with the same ids and
  inputs as cases/ here;
- decisions.json must map each case id to a DecideResponse whose decision,
  ratio and reasons equal the engine's for that case.
A UI that works in mock mode but not against the real API fails here.
"""

import json
from pathlib import Path

from engine.affordability import decide
from harness.schema import validate

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "engine" / "openapi.json").read_text())
SCHEMAS = SPEC["components"]["schemas"]


def check(cases_path, decisions_path):
    """Return a list of (check, ok, detail)."""
    results = []
    ref = {c["id"]: c for c in (json.loads(f.read_text()) for f in sorted((ROOT / "cases").glob("*.json")))}

    try:
        mock_cases = json.loads(Path(cases_path).read_text())
    except (OSError, json.JSONDecodeError) as e:
        return [(f"{cases_path} readable JSON", False, str(e))]
    problems = validate(mock_cases, {"type": "array", "items": {"$ref": "#/components/schemas/Case"}}, SPEC)
    results.append((f"{cases_path} is Case[] (openapi.json)", not problems, "; ".join(problems[:6])))
    if isinstance(mock_cases, list):
        got = {c.get("id"): c.get("input") for c in mock_cases if isinstance(c, dict)}
        diff = sorted(set(ref) ^ set(got))
        wrong = sorted(i for i in set(ref) & set(got) if got[i] != ref[i]["input"])
        detail = "; ".join(filter(None, [f"ids differ: {diff}" if diff else "", f"inputs differ: {wrong}" if wrong else ""]))
        results.append((f"{cases_path} = the reference cases", not detail, detail))

    try:
        mock_dec = json.loads(Path(decisions_path).read_text())
    except (OSError, json.JSONDecodeError) as e:
        return results + [(f"{decisions_path} readable JSON", False, str(e))]
    if not isinstance(mock_dec, dict):
        return results + [(f"{decisions_path} is an object keyed by case id", False, type(mock_dec).__name__)]
    problems = []
    for cid, value in mock_dec.items():
        problems += [p.replace("$", cid, 1) for p in validate(value, SCHEMAS["DecideResponse"], SPEC)]
    results.append((f"{decisions_path} values are DecideResponse", not problems, "; ".join(problems[:6])))
    gaps = []
    for cid, case in ref.items():
        value = mock_dec.get(cid)
        if not isinstance(value, dict):
            gaps.append(f"{cid} missing")
            continue
        engine = decide(case["input"])
        for key in ("decision", "ratio", "reasons"):
            if value.get(key) != engine[key]:
                gaps.append(f"{cid}.{key} {value.get(key)} ≠ engine {engine[key]}")
    results.append((f"{decisions_path} = engine answers", not gaps, "; ".join(gaps[:6])))
    return results


def main(cases_path, decisions_path):
    results = check(cases_path, decisions_path)
    for name, ok, detail in results:
        print(f"mocks: {'✅' if ok else '❌'} {name}" + (f": {detail}" if detail and not ok else ""))
    return 0 if all(r[1] for r in results) else 1
