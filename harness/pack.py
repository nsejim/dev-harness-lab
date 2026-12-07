"""Readiness check (spec 0004 §5.8–5.9): is a signed pack complete?

    vv pack            check every studio/*/pack.json

Each unmet condition is reported in plain words, numbered as in §5.8.
Condition 5 (no case contradicts the rules) is checked by `vv run`, not here.
A case may be signed as "waiting" for a builder (§5.10): it still counts here.
"""

import json
import re
from pathlib import Path

from harness import signoff
from harness.schema import validate

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((Path(__file__).parent / "pack.schema.json").read_text())
AREAS = ["harm", "unfairness", "overreach", "privacy"]
KINDS = ["typical", "edge", "harm"]
CHANNELS = ["screen"]  # a case may be left out of the UI test, with a reason
SECTIONS = ["Job", "Must", "Must not", "Tone", "A good answer", "A bad answer"]


def case_files():
    return {f.stem: json.loads(f.read_text()) for f in sorted((ROOT / "cases").glob("*.json"))}


def case_meta():
    """{case id: its entry in a pack's "cases"} over every pack, for the scorer."""
    out = {}
    for f in sorted((ROOT / "studio").glob("*/pack.json")):
        try:
            for cid, meta in json.loads(f.read_text()).get("cases", {}).items():
                if isinstance(meta, dict):
                    out[cid] = meta
        except (json.JSONDecodeError, AttributeError):
            pass
    return out


def kinds():
    """{case id: kind} over every pack, for the scorer."""
    return {cid: m.get("kind") for cid, m in case_meta().items()}


def never_lines():
    """{never-line id: its text} over every pack, for the results page (B3)."""
    out = {}
    for f in sorted((ROOT / "studio").glob("*/pack.json")):
        try:
            for n in json.loads(f.read_text()).get("never", []):
                out[n["id"]] = n["text"]
        except (json.JSONDecodeError, AttributeError, KeyError, TypeError):
            pass
    return out


def waiting():
    """{case id: what the builder must do} for cases signed as waiting (spec 0004 §5.10)."""
    return {cid: str(m["waiting"]) for cid, m in case_meta().items() if "waiting" in m}


def readiness(path: Path):
    """Return (unmet: list of str, stats: dict) for one pack.json."""
    rel = path.relative_to(ROOT).as_posix()
    try:
        p = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        return [f"{rel} is not JSON ({e})"], {}
    gaps = validate(p, SCHEMA)
    if gaps:
        return [f"{rel}: {g}" for g in gaps], {}
    unmet = []
    cases = case_files()
    meta = p["cases"]
    skill = ROOT / "skills" / p["skill"]

    # 1 · role
    if not p["role"].strip():
        unmet.append("1 · the expert has not said, in their own words, what they are responsible for")
    # 2 · outcomes
    if not 2 <= len(p["outcomes"]) <= 5:
        unmet.append(f"2 · {len(p['outcomes'])} outcome(s): 2 to 5 are needed")
    for o in p["outcomes"]:
        if not any(c in cases for c in o["cases"]):
            unmet.append(f"2 · outcome {o['id']} (“{o['text']}”) is not tied to any case")
    # 3 · rules confirmed
    for r in p["rules"]:
        if not r["confirmed"]:
            unmet.append(f"3 · rule {r['id']} is not confirmed by the expert")
    if not p["rules"]:
        unmet.append("3 · no rules")
    # 4 · coverage
    for cid in meta:
        if cid not in cases:
            unmet.append(f"4 · the pack names case {cid}, which is not in cases/")
        elif meta[cid].get("kind") not in KINDS:
            unmet.append(f"4 · case {cid} has no kind (typical, edge or harm)")
        bad = [c for c in meta[cid].get("not_on", []) if c not in CHANNELS]
        if bad:
            unmet.append(f"4 · case {cid}: unknown not_on {bad} (known: {CHANNELS})")
        if meta[cid].get("not_on") and not str(meta[cid].get("why", "")).strip():
            unmet.append(f"4 · case {cid} is left out of {meta[cid]['not_on']} without a reason (why)")
        if "waiting" in meta[cid] and not (isinstance(meta[cid]["waiting"], str) and meta[cid]["waiting"].strip()):
            unmet.append(f"4 · case {cid} is waiting, but does not say what the builder must do")
    for cid in cases:
        if cid not in meta:
            unmet.append(f"4 · case {cid} is not in the pack")
    for r in p["rules"]:
        have = {meta[c].get("kind") for c in meta if r["id"] in meta[c].get("rules", [])}
        for k in ("typical", "edge"):
            if k not in have:
                unmet.append(f"4 · rule {r['id']} has no {k} case")
    try:
        answers = json.loads((skill / "output.schema.json").read_text())["properties"]["decision"]["enum"]
    except (OSError, KeyError, json.JSONDecodeError):
        answers = []
        unmet.append(f"4 · skills/{p['skill']}/output.schema.json does not list the possible answers")
    seen = {cases[c]["expected"]["decision"] for c in meta if c in cases}
    for a in answers:
        if a not in seen:
            unmet.append(f"4 · no case expects the answer “{a}”")
    # 6 · never
    for area in AREAS:
        if not any(n["area"] == area for n in p["never"]) and not str(p["areas_none"].get(area, "")).strip():
            unmet.append(f"6 · the area “{area}” has no never-line and no reason why none")
    for n in p["never"]:
        if not any(n["id"] in meta[c].get("never", []) and meta[c].get("kind") == "harm" for c in meta):
            unmet.append(f"6 · never-line {n['id']} (“{n['text']}”) has no harm case")
    # 7 · the assistant's job
    try:
        md = (skill / "SKILL.md").read_text()
        heads = set(re.findall(r"^##\s+(.+?)\s*$", md, re.M))
        for s in SECTIONS:
            if s not in heads:
                unmet.append(f"7 · SKILL.md has no “{s}” section")
    except OSError:
        unmet.append(f"7 · skills/{p['skill']}/SKILL.md is missing")
    try:
        t = float((skill / "threshold").read_text().strip())
        if not 0 < t <= 1:
            unmet.append(f"7 · threshold {t} is not between 0 and 1")
    except (OSError, ValueError):
        unmet.append(f"7 · skills/{p['skill']}/threshold is missing or not a number")
    # 8 · signed, nothing open
    files = [rel] + [f"cases/{c}.json" for c in meta if c in cases] + \
            [f"skills/{p['skill']}/{n}" for n in ("SKILL.md", "threshold", "output.schema.json")] + \
            [f"{path.parent.relative_to(ROOT).as_posix()}/{n}" for n in ("settings.json", "limits.json")
             if (path.parent / n).exists()]  # spec 0006 §5.1
    signed, problems = signoff.load_signoffs()
    unmet += [f"8 · {x}" for x in problems]
    for f in files:
        if signoff.digest(f) not in signed.get(f, []):
            unmet.append(f"8 · {f} is not signed at its current version")
    for q in p["open_questions"]:
        if q["status"] == "open":
            unmet.append(f"8 · open question: “{q['text']}”")

    sign = path.parent / "signoff.json"
    how = [i["how"] for i in json.loads(sign.read_text())["items"]] if sign.exists() else []
    stats = {"cases": len(meta), "waiting": sum("waiting" in m for m in meta.values()), "kinds": {k: sum(m.get("kind") == k for m in meta.values()) for k in KINDS},
             "accepted": sum(h == "accepted" for h in how), "signed_items": len(how)}
    return unmet, stats


def check():
    """Return (ok, lines) over every pack."""
    packs = sorted((ROOT / "studio").glob("*/pack.json"))
    lines, ok = [], True
    for path in packs:
        unmet, st = readiness(path)
        name = path.parent.name
        if unmet:
            ok = False
            lines.append(f"pack {name}: ❌ not ready, {len(unmet)} condition(s) unmet:")
            lines += [f"  - {u}" for u in unmet]
        else:
            k = st["kinds"]
            lines.append(f"pack {name}: ✅ ready · {st['cases']} cases "
                         f"({k['typical']} typical, {k['edge']} edge, {k['harm']} harm)"
                         + (f" · {st['waiting']} waiting for a builder" if st["waiting"] else ""))
        if st.get("signed_items") and st["accepted"] * 2 > st["signed_items"]:
            lines.append(f"  ⚠ {st['accepted']} of {st['signed_items']} signed items were accepted "
                         "suggestions, not chosen: the pack may be the assistant's opinion, signed")
    if not packs:
        lines.append("pack: no studio/*/pack.json")
    return ok, lines


def main():
    from harness import limits
    ok, lines = check()
    lim_ok, lim_lines = limits.check()
    ok, lines = ok and lim_ok, lines + lim_lines
    print("\n".join(lines))
    return 0 if ok else 1
