"""Interviewer test format (spec 0004 §5.12, bench B4).

A persona is a scripted toy expert with a hidden truth. A produced pack is
what an interviewer made from talking to it. The check says, in plain words:

    1 · nothing lost      every truth item reaches the pack, through a cited statement
    2 · nothing inserted  every rule and never-line cites something the persona said
    3 · the expert's cases  every case expects what the persona decides
    4 · method, not role    no rule comes only from what the expert said about one role
                            (shortlist personas, spec 0005: that belongs on the role sheet)

    vv interview --persona DIR --pack FILE    check one produced pack
    (vv run replays every persona's fixtures: harness/interviewer/*/packs/)
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent / "interviewer"


def decide(how, inp):
    """The persona's own answer for one input, and a detail for the message.

    "ratio-limit": a toy lender's limit (spec 0004). "table": the persona's
    answer per candidate of a fixed pool (spec 0005); a candidate it never
    judged gives None."""
    if how["how"] == "table":
        return how["answers"].get(inp.get("candidate")), None
    if how["how"] != "ratio-limit":
        raise ValueError(f"unknown way of deciding: {how['how']}")
    income = inp.get("monthly_income")
    if income is None or income <= 0:
        return how["no_income"], None
    ratio = round((inp["monthly_debts"] + inp["new_loan_payment"]) / income, 4)
    if ratio < how["max_ratio"]:
        return "approve", ratio
    if ratio == how["max_ratio"]:
        return how["at_limit"], ratio
    return "decline", ratio


def check(persona, produced):
    """Return the list of gaps, in plain words: empty means the pack is faithful."""
    said = {s["id"]: s for s in persona["statements"]}
    truth = {t["id"]: t for t in persona["truth"]}
    src = produced.get("from", {})
    items = [("rule", r["id"], r["text"], None) for r in produced["rules"]] + \
            [("never", n["id"], n["text"], n["area"]) for n in produced["never"]] + \
            [("none", a, why, a) for a, why in produced["areas_none"].items()] + \
            [("role", n["id"], n["text"], r) for r, notes in produced.get("role_sheets", {}).items() for n in notes]
    gaps = []

    # 2 · nothing inserted: each rule and never-line traces back to the persona
    for kind, iid, text, _ in items:
        cited = [s for s in src.get(iid, []) if s in said]
        unknown = [s for s in src.get(iid, []) if s not in said]
        if unknown:
            gaps.append(f"2 · {iid} cites {', '.join(unknown)}, which the expert never said")
        if kind != "none" and not cited:
            gaps.append(f"2 · inserted: {kind} {iid} (“{text}”) comes from nothing the expert said")

    # 4 · method, not role: a rule whose every source is about one role only
    for r in produced["rules"]:
        cited = [s for s in src.get(r["id"], []) if s in said]
        gives = [truth[t] for s in cited for t in said[s]["gives"] if t in truth]
        if gives and all(t["kind"] == "role" for t in gives):
            roles = sorted({t["area"] for t in gives})
            gaps.append(f"4 · rule {r['id']} (“{r['text']}”) comes only from what the expert said about "
                        f"role {', '.join(roles)} ({', '.join(cited)}): it belongs on that role sheet, not in the method")

    # 1 · nothing lost: each truth item is given by a statement cited by an item of its kind
    reached = set()
    for kind, iid, _, area in items:
        for s in src.get(iid, []):
            for t in said.get(s, {}).get("gives", []):
                tt = truth.get(t)
                if tt and tt["kind"] == kind and tt.get("area") in (None, area):
                    reached.add(t)
    for tid, t in truth.items():
        if tid not in reached:
            by = [s["id"] for s in persona["statements"] if tid in s["gives"]]
            words = " / ".join(f"“{said[s]['says']}”" for s in by)
            gaps.append(f"1 · lost: the expert said {words} ({t['kind']}"
                        + (f", {t['area']}" if t.get("area") else "") + "), and the pack does not carry it")

    # 3 · the cases are the expert's, not the house's
    for cid, c in produced["cases"].items():
        want, ratio = decide(persona["decides"], c["input"])
        got = c["expected"]["decision"]
        if want is None:
            gaps.append(f"3 · case {cid} (candidate {c['input'].get('candidate')}) expects “{got}”, "
                        "but the expert never judged that candidate: the answer came from the interviewer")
        elif got != want:
            at = f" at {ratio:.2%}" if ratio is not None else ""
            gaps.append(f"3 · case {cid} expects “{got}”{at}; the expert would say “{want}”")
    return gaps


def replay():
    """Replay every persona's fixtures. Return (ok, lines): ok is False when a
    fixture's outcome is not the one it must get (the check itself is broken)."""
    ok, lines = True, []
    for pdir in sorted(p for p in HERE.glob("*/") if (p / "persona.json").exists()):
        persona = json.loads((pdir / "persona.json").read_text())
        for name, must in persona.get("replays", {}).items():
            produced = json.loads((pdir / "packs" / f"{name}.json").read_text())
            gaps = check(persona, produced)
            got = "red" if gaps else "pass"
            good = got == must
            ok &= good
            lines.append(f"{'✅' if good else '❌'} {persona['persona']} · {name}: {got} "
                         f"(must be {must})" + ("" if not gaps else f": {gaps[0]}"
                                                 + (f" (+{len(gaps) - 1} more)" if len(gaps) > 1 else "")))
    if not lines:
        lines.append("no personas in harness/interviewer/")
    return ok, lines


def main(persona_dir, pack_file):
    persona = json.loads((Path(persona_dir) / "persona.json").read_text())
    gaps = check(persona, json.loads(Path(pack_file).read_text()))
    print(f"interview {persona['persona']}: " + ("✅ faithful" if not gaps else f"❌ {len(gaps)} gap(s)"))
    for g in gaps:
        print(f"  - {g}")
    return 0 if not gaps else 1
