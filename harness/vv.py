"""vv: score the cases. Same command in a session and in CI.

    vv run                 all cases: engine + agent evaluation
    vv run --case <id>     one case
    vv site [--sha S --repo R --run ID]
                           score, then build the Pages site in out/site/
    vv lanes <branch> [base-ref]
                           check that the changes on this branch stay in its lane
"""

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.affordability import decide  # noqa: E402
from harness import lanes, site  # noqa: E402
from skills.explainer.explainer import explain  # noqa: E402

OUT = ROOT / "out"
SKILL = ROOT / "skills" / "explainer"


def load_cases(case_id=None):
    files = sorted((ROOT / "cases").glob("*.json"))
    cases = [json.loads(f.read_text()) for f in files]
    if case_id:
        cases = [c for c in cases if c["id"] == case_id]
        if not cases:
            sys.exit(f"vv: no case '{case_id}' in cases/")
    return cases


def check_schema(obj, schema):
    """Minimal checker for the subset of JSON Schema used by skill contracts."""
    problems = []
    for key in schema.get("required", []):
        if key not in obj:
            problems.append(f"missing {key}")
    types = {"string": str, "array": list, "object": dict}
    for key, spec in schema.get("properties", {}).items():
        if key not in obj:
            continue
        if not isinstance(obj[key], types[spec["type"]]):
            problems.append(f"{key} not {spec['type']}")
        elif "enum" in spec and obj[key] not in spec["enum"]:
            problems.append(f"{key} not in {spec['enum']}")
    return problems


def score_engine(case):
    exp = case["expected"]
    got = decide(case["input"])
    gaps = []
    if got["decision"] != exp["decision"]:
        gaps.append(f"decision {got['decision']} ≠ {exp['decision']}")
    if exp["ratio"] is None or got["ratio"] is None:
        if exp["ratio"] != got["ratio"]:
            gaps.append(f"ratio {got['ratio']} ≠ {exp['ratio']}")
    elif abs(got["ratio"] - exp["ratio"]) > 1e-4:
        gaps.append(f"ratio {got['ratio'] - exp['ratio']:+.4f}")
    if got["reasons"] != exp["reasons"]:
        gaps.append(f"reasons {got['reasons']} ≠ {exp['reasons']}")
    return got, gaps


def score_agent(case, engine_result, schema):
    out = explain(case["input"], engine_result)
    gaps = check_schema(out, schema)
    if not gaps:
        if out["decision"] != case["expected"]["decision"]:
            gaps.append(f"says {out['decision']}")
        if out["reasons"] != case["expected"]["reasons"]:
            gaps.append("reasons changed")
        missing = [r for r in case["expected"]["reasons"] if r not in out["text"]]
        if missing:
            gaps.append(f"text omits {missing}")
    return out, gaps


def fmt(result):
    if result["ratio"] is None:
        return result["decision"]
    return f"{result['decision']} ({result['ratio']})"


def run(case_id=None):
    cases = load_cases(case_id)
    schema = json.loads((SKILL / "output.schema.json").read_text())
    threshold = float((SKILL / "threshold").read_text().strip())

    rows, agent_pass = [], 0
    for case in cases:
        t0 = time.perf_counter()
        got, e_gaps = score_engine(case)
        _, a_gaps = score_agent(case, got, schema)
        ms = (time.perf_counter() - t0) * 1000
        agent_pass += not a_gaps
        rows.append({
            "case": case["id"],
            "input": case["input"],
            "expected": fmt(case["expected"]),
            "got": fmt(got),
            "engine": "pass" if not e_gaps else "FAIL",
            "engine_gap": "; ".join(e_gaps) or "—",
            "agent": "pass" if not a_gaps else "FAIL",
            "agent_gap": "; ".join(a_gaps) or "—",
            "ms": round(ms, 2),
        })

    engine_ok = all(r["engine"] == "pass" for r in rows)
    agent_rate = agent_pass / len(rows)
    agent_ok = agent_rate >= threshold
    ok = engine_ok and agent_ok

    summary = {
        "ok": ok,
        "engine": f"{sum(r['engine'] == 'pass' for r in rows)}/{len(rows)}",
        "agent": f"{agent_pass}/{len(rows)} (threshold {threshold:.0%})",
        "rows": rows,
    }
    lines = [
        f"### vv: {'✅ green' if ok else '❌ red'}",
        "",
        f"Engine {summary['engine']} · agent `explainer` {summary['agent']}",
        "",
        "| Case | Expected | Got | Gap | Engine | Agent | Agent gap |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| `{r['case']}` | {r['expected']} | {r['got']} | {r['engine_gap']} "
                     f"| {r['engine']} | {r['agent']} | {r['agent_gap']} |")
    md = "\n".join(lines) + "\n"

    OUT.mkdir(exist_ok=True)
    (OUT / "scores.json").write_text(json.dumps(summary, indent=2) + "\n")
    (OUT / "scores.md").write_text(md)
    print(md)
    return 0 if ok else 1


def main(argv=None):
    p = argparse.ArgumentParser(prog="vv")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--case")
    sp = sub.add_parser("site")
    sp.add_argument("--sha", default="")
    sp.add_argument("--repo", default="")
    sp.add_argument("--run", default="")
    lp = sub.add_parser("lanes")
    lp.add_argument("branch")
    lp.add_argument("base", nargs="?", default="origin/main")
    a = p.parse_args(argv)
    if a.cmd == "run":
        return run(a.case)
    if a.cmd == "site":
        run()  # the page shows red as well as green: publishing is not gated
        scores = json.loads((OUT / "scores.json").read_text())
        path = site.build(scores, OUT, a.sha, a.repo, a.run)
        print(f"site: {path.relative_to(ROOT)}/ (index.html, vv/index.html, vv/scores.json)")
        return 0
    return lanes.main(a.branch, a.base)


if __name__ == "__main__":
    sys.exit(main())
