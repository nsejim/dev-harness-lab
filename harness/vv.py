"""vv: score the cases. Same command in a session and in CI.

    vv run                 all cases: engine + agent evaluation
    vv run --case <id>     one case
    vv site [--sha S --repo R --run ID]
                           score, then build the Pages site in out/site/
    vv serve [--port 8000]
                           run the engine API (contract: engine/openapi.json)
    vv bake --out DIR      write DIR/mock/cases.json and DIR/mock/decisions.json
                           from the engine, for the published UI (spec D8)
    vv pack                check that every signed pack in studio/ is ready (spec 0004 §5.9),
                           and that expert settings stay within the organisation's limits (0006)
    vv mocks --cases F --decisions F
                           check a UI's mock data against the contract and the engine
    vv lanes <branch> [base-ref] [--map lanes.json]
                           check that the changes on this branch stay in its lane,
                           and that every answer-key change is signed (spec 0004)
    vv sign --pack P --by NAME [--role ROLE] [--accepted] FILE...
                           record FILE... as signed in studio/P/signoff.json
                           (signoff.<role>.json for a role of an organisation pack)
    vv import FILE [--submitted-by NAME]
                           write and sign a change the expert signed in the studio
                           (spec 0006 X4); pushing the branch stays a person's act
    vv interview --persona DIR --pack FILE
                           check a pack an interviewer produced from a scripted
                           persona (spec 0004 §5.12); vv run replays the fixtures
"""

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.affordability import decide  # noqa: E402
from harness import contract, interviewer, lanes, limits, pack, site  # noqa: E402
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


def score_engine(case, why=None):
    """Score the engine. `why`, if given, collects each gap in plain words (B3)."""
    exp = case["expected"]
    got = decide(case["input"])
    gaps, why = [], why if why is not None else []
    if got["decision"] != exp["decision"]:
        gaps.append(f"decision {got['decision']} ≠ {exp['decision']}")
        why.append(f"the engine decided “{got['decision']}”, you said “{exp['decision']}”")
    if exp["ratio"] is None or got["ratio"] is None:
        if exp["ratio"] != got["ratio"]:
            gaps.append(f"ratio {got['ratio']} ≠ {exp['ratio']}")
            why.append(f"the engine's share of income is {got['ratio']}, you said {exp['ratio']}")
    elif abs(got["ratio"] - exp["ratio"]) > 1e-4:
        gaps.append(f"ratio {got['ratio'] - exp['ratio']:+.4f}")
        why.append(f"the engine's share of income is {got['ratio']:.2%}, you said {exp['ratio']:.2%}")
    if got["reasons"] != exp["reasons"]:
        gaps.append(f"reasons {got['reasons']} ≠ {exp['reasons']}")
        why.append(f"the engine gave the reasons {got['reasons']}, you said {exp['reasons']}")
    return got, gaps


def score_agent(case, engine_result, schema, why=None):
    """Score the skill against the case. Every rule here comes from the signed
    pack: the output schema, the case's expected answer and its must_not_say.
    (The text no longer has to repeat the reason codes: that rule was in this
    scorer, not in the pack; spec 0004 §4.12, owner's decision (a).)"""
    out = explain(case["input"], engine_result)
    gaps, why = validate(out, schema), why if why is not None else []
    if gaps:
        why.append("the answer is not in the agreed format (" + "; ".join(gaps) + ")")
    else:
        if out["decision"] != case["expected"]["decision"]:
            gaps.append(f"says {out['decision']}")
            why.append(f"the AI gave the decision “{out['decision']}”, you said “{case['expected']['decision']}”")
        if out["reasons"] != case["expected"]["reasons"]:
            gaps.append("reasons changed")
            why.append(f"the AI gave the reasons {out['reasons']}, you said {case['expected']['reasons']}")
        said = [w for w in case["expected"].get("must_not_say", []) if w.lower() in out["text"].lower()]
        if said:
            gaps.append(f"says {said}")
            why.append("the AI says " + ", ".join(f"“{w}”" for w in said) + ", which you said it must never say")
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
        e_why, a_why = [], []
        got, e_gaps = score_engine(case, e_why)
        said, a_gaps = score_agent(case, got, schema, a_why)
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
            "said": said.get("text", ""),
            "why": e_why + a_why,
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
    iv_ok, iv_lines = interviewer.replay() if case_id is None else (True, [])
    lim_ok, lim_lines = limits.check() if case_id is None else (True, [])
    lfx_ok, lfx_lines = limits.replay() if case_id is None else (True, [])
    ok = engine_ok and agent_ok and api_ok and harm_ok and pack_ok and iv_ok and lim_ok and lfx_ok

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
        "interviewer_ok": iv_ok,
        "interviewer": iv_lines,
        "limits_ok": lim_ok and lfx_ok,
        "limits": lim_lines,
        "limits_fixtures": lfx_lines,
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
        lines += ["", "Interviewer tests (spec 0004 §5.12: a faithful pack passes, a pack that "
                  "loses, inserts or anchors is red):", ""] + [f"    {l}" for l in iv_lines]
        lines += ["", "Limits and settings (spec 0006 §5.1: an expert may be stricter than the "
                  "organisation, never looser):", ""] + [f"    {l}" for l in lim_lines] + \
                 ["", "    Fixtures of the check itself:"] + [f"    {l}" for l in lfx_lines]
    md = "\n".join(lines) + "\n"

    OUT.mkdir(exist_ok=True)
    (OUT / "results.md").write_text(results_md(rows, cases, ok))
    (OUT / "scores.json").write_text(json.dumps(summary, indent=2) + "\n")
    (OUT / "scores.md").write_text(md)
    print(md)
    return 0 if ok else 1


def results_md(rows, cases, ok):
    """B3: every disagreement in plain words, for the expert (spec 0004 §5.2, screen 8)."""
    meta, never = pack.case_meta(), pack.never_lines()
    by_id = {c["id"]: c for c in cases}
    rows = [r for r in rows if r["why"]]
    lines = ["# Results, in plain words", ""]
    if not rows:
        lines += ["The AI and your answer key agree on every case. Nothing to decide.", ""]
        return "\n".join(lines)
    lines += [f"{len(rows)} case(s) where the AI and your answer key disagree. "
              "For each one, decide who is wrong.", ""]
    for r in rows:
        c, m = by_id[r["case"]], meta.get(r["case"], {})
        exp, inp = c["expected"], c["input"]
        lines += [f"## {r['case']}" + (f" · {r['kind']}" if r["kind"] != "—" else "")
                  + (" · waiting for a builder" if r["waiting"] else ""), ""]
        income = inp.get("monthly_income")
        lines.append(f"**The situation:** income {income if income is not None else 'not given'}, "
                     f"debts {inp['monthly_debts']}, new payment {inp['new_loan_payment']} (per month).")
        rule = f"“{exp['decision']}”" + (f", share of income {exp['ratio']:.2%}" if exp["ratio"] is not None else "")
        lines.append(f"**You said:** {rule}.")
        for n in m.get("never", []):
            if n in never:
                lines.append(f"**And never:** {never[n]}")
        lines.append(f"**The AI said:** “{r['said']}”" if r["said"] else "**The AI said:** nothing usable.")
        lines.append("**Why they disagree:** " + "; ".join(r["why"]) + ".")
        if r["waiting"]:
            lines.append(f"**Already decided:** the AI is wrong; a builder owes this: {r['waiting']}.")
        else:
            lines += ["", "**Your decision:**",
                      "- *The AI is wrong*: this becomes a task for a builder (mark the case waiting).",
                      "- *My case is wrong*: correct the case and sign it again."]
        lines.append("")
    # a hard line break after each "**Label:**" line, so markdown keeps them apart
    return "\n".join(l + "  " if l.startswith("**") else l for l in lines)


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
    sg.add_argument("--role", help="sign for a role of an organisation pack (spec 0006)")
    sg.add_argument("--accepted", action="store_true",
                    help="accepted as suggested, rather than chosen")
    sg.add_argument("files", nargs="+")
    sub.add_parser("pack")
    mp = sub.add_parser("mocks")
    mp.add_argument("--cases", required=True)
    mp.add_argument("--decisions", required=True)
    im = sub.add_parser("import")
    im.add_argument("file")
    im.add_argument("--submitted-by", help="who submits it (default: git user.name)")
    xp = sub.add_parser("impact")
    xp.add_argument("--base", default="origin/main", help="the version to compare with (default origin/main)")
    xp.add_argument("--append", help="also append the report to this file (CI: out/scores.md)")
    ip = sub.add_parser("interview")
    ip.add_argument("--persona", required=True)
    ip.add_argument("--pack", required=True)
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
        return signoff.sign(a.pack, a.by, a.files, "accepted" if a.accepted else "chosen", a.role)
    if a.cmd == "pack":
        return pack.main()
    if a.cmd == "import":
        from harness import importer
        return importer.main(a.file, a.submitted_by)
    if a.cmd == "impact":
        from harness import impact
        return impact.main(a.base, a.append)
    if a.cmd == "interview":
        return interviewer.main(a.persona, a.pack)
    if a.cmd == "mocks":
        from harness import mocks
        return mocks.main(a.cases, a.decisions)
    return lanes.main(a.branch, a.base, a.map)


if __name__ == "__main__":
    sys.exit(main())
