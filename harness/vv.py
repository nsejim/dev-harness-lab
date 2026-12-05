"""vv: score the cases. Same command in a session and in CI.

    vv run                 all cases: engine + agent evaluation
    vv run --case <id>     one case
    vv site [--sha S --repo R --run ID]
                           score, then build the Pages site in out/site/
    vv serve [--port 8000]
                           run the engine API (contract: engine/openapi.json)
    vv bake --out DIR      write DIR/mock/cases.json and DIR/mock/decisions.json
                           from the engine, for the published UI (spec D8)
    vv pack                check that every signed pack in studio/ is ready (spec 0004 §5.9)
    vv mocks --cases F --decisions F
                           check a UI's mock data against the contract and the engine
    vv lanes <branch> [base-ref] [--map lanes.json]
                           check that the changes on this branch stay in its lane,
                           and that every answer-key change is signed (spec 0004)
    vv sign --pack P --by NAME [--accepted] FILE...
                           record FILE... as signed in studio/P/signoff.json
"""

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.affordability import decide  # noqa: E402
from harness import contract, lanes, pack, site  # noqa: E402
from harness.schema import validate  # noqa: E402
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
    gaps = validate(out, schema)
    if not gaps:
        if out["decision"] != case["expected"]["decision"]:
            gaps.append(f"says {out['decision']}")
        if out["reasons"] != case["expected"]["reasons"]:
            gaps.append("reasons changed")
        missing = [r for r in case["expected"]["reasons"] if r not in out["text"]]
        if missing:
            gaps.append(f"text omits {missing}")
        said = [w for w in case["expected"].get("must_not_say", []) if w.lower() in out["text"].lower()]
        if said:
            gaps.append(f"says {said}")
    return out, gaps


def fmt(result):
    if result["ratio"] is None:
        return result["decision"]
    return f"{result['decision']} ({result['ratio']})"


def run(case_id=None):
    cases = load_cases(case_id)
    schema = json.loads((SKILL / "output.schema.json").read_text())
    threshold = float((SKILL / "threshold").read_text().strip())

    api_gaps, api_checks = contract.run(cases)
    kind = pack.kinds()
    wait = pack.waiting()

    rows, agent_pass = [], 0
    for case in cases:
        t0 = time.perf_counter()
        got, e_gaps = score_engine(case)
        _, a_gaps = score_agent(case, got, schema)
        ms = (time.perf_counter() - t0) * 1000
        w = case["id"] in wait
        agent_pass += not a_gaps and not w
        # a waiting case (signed, spec 0004 §5.10) is scored and shown, but its
        # engine and agent failures do not turn the run red: a builder owes it
        rows.append({
            "case": case["id"],
            "input": case["input"],
            "expected": fmt(case["expected"]),
            "got": fmt(got),
            "engine": "pass" if not e_gaps else ("waiting" if w else "FAIL"),
            "engine_gap": "; ".join(e_gaps) or "—",
            "agent": "pass" if not a_gaps else ("waiting" if w else "FAIL"),
            "agent_gap": "; ".join(a_gaps) or "—",
            "api": "pass" if not api_gaps[case["id"]] else "FAIL",
            "api_gap": "; ".join(api_gaps[case["id"]]) or "—",
            "kind": kind.get(case["id"], "—"),
            "waiting": wait.get(case["id"], ""),
            "ms": round(ms, 2),
        })

    active = [r for r in rows if not r["waiting"]]
    waits = [r for r in rows if r["waiting"]]
    engine_ok = all(r["engine"] == "pass" for r in active)
    agent_rate = agent_pass / len(active) if active else 1.0
    agent_ok = agent_rate >= threshold
    api_ok = all(r["api"] == "pass" for r in rows) and all(c[1] for c in api_checks)  # never excused
    harm = [r for r in active if r["kind"] == "harm"]
    harm_pass = sum(r["agent"] == "pass" for r in harm)
    harm_ok = harm_pass == len(harm)  # 100%, whatever the threshold (spec 0004 §5.8)
    # layer 3 (spec 0004 §5.8): done in the loop only when nothing waits for a builder
    loop_lines = []
    for r in waits:
        passes = r["engine"] == "pass" and r["agent"] == "pass"
        loop_lines.append(
            f"⏳ {r['case']} ({r['kind']}) waits for a builder: {r['waiting']}" if not passes else
            f"✔ {r['case']} now passes: the expert can mark it active (studio pull request, sign again)")
    loop_done = not waits
    pack_ok, pack_lines = pack.check() if case_id is None else (True, ["pack: not checked for one case"])
    ok = engine_ok and agent_ok and api_ok and harm_ok and pack_ok

    summary = {
        "ok": ok,
        "engine": f"{sum(r['engine'] == 'pass' for r in active)}/{len(active)}",
        "agent": f"{agent_pass}/{len(active)} (threshold {threshold:.0%})",
        "api": f"{sum(r['api'] == 'pass' for r in rows) + sum(c[1] for c in api_checks)}"
               f"/{len(rows) + len(api_checks)}",
        "harm": f"{harm_pass}/{len(harm)} (must be 100%)",
        "waiting": len(waits),
        "loop_done": loop_done,
        "loop": loop_lines,
        "pack_ok": pack_ok,
        "pack": pack_lines,
        "contract": [{"check": n, "ok": o, "detail": d} for n, o, d in api_checks],
        "rows": rows,
    }
    lines = [
        f"### vv: {'✅ green' if ok else '❌ red'}",
        "",
        f"Engine {summary['engine']} · agent `explainer` {summary['agent']} · "
        f"harm cases {summary['harm']} · API contract {summary['api']}"
        + (f" · {len(waits)} case(s) waiting for a builder" if waits else ""),
        "",
        "| Case | Kind | Expected | Got | Gap | Engine | Agent | Agent gap | API | API gap |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| `{r['case']}` | {r['kind']} | {r['expected']} | {r['got']} | {r['engine_gap']} "
                     f"| {r['engine']} | {r['agent']} | {r['agent_gap']} | {r['api']} | {r['api_gap']} |")
    lines += ["", "API contract (`engine/openapi.json`):", ""]
    for name, passed, detail in api_checks:
        lines.append(f"- {'✅' if passed else '❌'} {name}" + (f": {detail}" if detail and not passed else ""))
    lines += ["", "Signed packs (`studio/`):", ""] + [f"    {l}" for l in pack_lines]
    if case_id is None:
        lines += ["", "The loop (layer 3: an AI skill passes the whole signed pack):", ""] + \
                 [f"    {l}" for l in (loop_lines or ["✅ nothing waits for a builder"])]
    md = "\n".join(lines) + "\n"

    OUT.mkdir(exist_ok=True)
    (OUT / "scores.json").write_text(json.dumps(summary, indent=2) + "\n")
    (OUT / "scores.md").write_text(md)
    print(md)
    return 0 if ok else 1


def bake(out):
    """The published UI runs without an API: give it the engine's own answers."""
    from engine.api import handle_decide, load_cases as api_cases
    cases = api_cases()
    decisions = {}
    for case in cases:
        status, payload = handle_decide(case["input"])
        if status != 200:
            sys.exit(f"vv bake: {case['id']} → {status} {payload}")
        decisions[case["id"]] = payload
    mock = Path(out) / "mock"
    mock.mkdir(parents=True, exist_ok=True)
    (mock / "cases.json").write_text(json.dumps(cases, indent=2) + "\n")
    (mock / "decisions.json").write_text(json.dumps(decisions, indent=2) + "\n")
    print(f"bake: {len(cases)} cases → {mock}/cases.json, decisions.json")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="vv")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--case")
    sp = sub.add_parser("site")
    sp.add_argument("--sha", default="")
    sp.add_argument("--repo", default="")
    sp.add_argument("--run", default="")
    sv = sub.add_parser("serve")
    sv.add_argument("--port", type=int, default=8000)
    lp = sub.add_parser("lanes")
    lp.add_argument("branch")
    lp.add_argument("base", nargs="?", default="origin/main")
    lp.add_argument("--map", help="lane map JSON (default: harness/lanes.json)")
    bp = sub.add_parser("bake")
    bp.add_argument("--out", required=True)
    sg = sub.add_parser("sign")
    sg.add_argument("--pack", required=True)
    sg.add_argument("--by", required=True)
    sg.add_argument("--accepted", action="store_true",
                    help="accepted as suggested, rather than chosen")
    sg.add_argument("files", nargs="+")
    sub.add_parser("pack")
    mp = sub.add_parser("mocks")
    mp.add_argument("--cases", required=True)
    mp.add_argument("--decisions", required=True)
    a = p.parse_args(argv)
    if a.cmd == "run":
        return run(a.case)
    if a.cmd == "site":
        run()  # the page shows red as well as green: publishing is not gated
        scores = json.loads((OUT / "scores.json").read_text())
        path = site.build(scores, OUT, a.sha, a.repo, a.run)
        print(f"site: {path.relative_to(ROOT)}/ (index.html, vv/index.html, vv/scores.json)")
        return 0
    if a.cmd == "serve":
        from engine.api import serve
        serve(port=a.port)
        return 0
    if a.cmd == "bake":
        return bake(a.out)
    if a.cmd == "sign":
        from harness import signoff
        return signoff.sign(a.pack, a.by, a.files, "accepted" if a.accepted else "chosen")
    if a.cmd == "pack":
        return pack.main()
    if a.cmd == "mocks":
        from harness import mocks
        return mocks.main(a.cases, a.decisions)
    return lanes.main(a.branch, a.base, a.map)


if __name__ == "__main__":
    sys.exit(main())
