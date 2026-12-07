"""Limits and settings (spec 0006 §5.1, X1): the numbers the engine reads are
signed by the people who answer for them.

    studio/<org>/limits.json      the organisation's limits, signed by its policy owner
    studio/<pack>/settings.json   an expert's own settings, inside those limits

An expert's pack names its organisation in pack.json ("within"). Each of its
settings must be a limit the organisation set, and may be stricter than that
limit, never looser (spec 0006 F2). Both files carry a reason (F7).

The engine does not read these files yet: that is X2, a builder's change.
"""

import json
from pathlib import Path

from harness.schema import validate

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).parent / "limits"

LIMITS_SCHEMA = {
    "type": "object", "required": ["limits", "reason"],
    "properties": {"limits": {"type": "object"}, "reason": {"type": "string"}},
}
LIMIT_SCHEMA = {
    "type": "object", "required": ["value", "stricter", "what"],
    "properties": {"value": {"type": "number"}, "stricter": {"type": "string", "enum": ["lower", "higher"]},
                   "what": {"type": "string"}},
}
SETTINGS_SCHEMA = {
    "type": "object", "required": ["settings", "reason"],
    "properties": {"settings": {"type": "object"}, "reason": {"type": "string"}},
}


def show(key, v):
    """A ratio reads as a percentage; anything else as it is."""
    return f"{v:.2%}".replace(".00%", "%") if key.endswith("ratio") else f"{v:g}"


def _load(path, schema, problems, rel):
    try:
        doc = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        problems.append(f"{rel} is not JSON ({e})")
        return None
    gaps = validate(doc, schema)
    if gaps:
        problems.append(f"{rel}: {'; '.join(gaps)}")
        return None
    if not doc["reason"].strip():
        problems.append(f"{rel} gives no reason: every limit and setting says why (spec 0006 F7)")
        return None
    return doc


def organisation_limits(root=ROOT):
    """({org: {key: limit}}, problems) for every studio/*/limits.json under root."""
    out, problems = {}, []
    for path in sorted((root / "studio").glob("*/limits.json")):
        rel = path.relative_to(root).as_posix()
        doc = _load(path, LIMITS_SCHEMA, problems, rel)
        if doc is None:
            continue
        good = {}
        for key, lim in doc["limits"].items():
            gaps = validate(lim, LIMIT_SCHEMA)
            if gaps:
                problems.append(f"{rel}: limit {key}: {'; '.join(gaps)}")
            else:
                good[key] = lim
        out[path.parent.name] = good
    return out, problems


def check(root=ROOT):
    """Return (ok, lines): every expert setting is a known limit, and not looser."""
    orgs, problems = organisation_limits(root)
    lines = []
    for org, lims in orgs.items():
        lines.append(f"organisation {org}: " + ", ".join(
            f"{k} {show(k, v['value'])} ({'at most' if v['stricter'] == 'lower' else 'at least'})"
            for k, v in lims.items()) if lims else f"organisation {org}: no limits")
    for pdir in sorted(p for p in (root / "studio").glob("*/") if p.is_dir()):
        name, pack_file, settings_file = pdir.name, pdir / "pack.json", pdir / "settings.json"
        within = None
        if pack_file.exists():
            try:
                within = json.loads(pack_file.read_text()).get("within")
            except (json.JSONDecodeError, AttributeError):
                within = None  # the readiness check reports a broken pack.json
        if within is not None and within not in orgs:
            problems.append(f"pack {name} sits within “{within}”, which has no signed limits "
                            f"(studio/{within}/limits.json)")
        if not settings_file.exists():
            continue
        rel = settings_file.relative_to(root).as_posix()
        doc = _load(settings_file, SETTINGS_SCHEMA, problems, rel)
        if doc is None:
            continue
        if within is None:
            problems.append(f"{rel}: pack {name} does not say which organisation it sits within "
                            "(\"within\" in pack.json), so its settings cannot be checked against any limit")
            continue
        if within not in orgs:
            continue  # already reported above
        held = []
        for key, v in doc["settings"].items():
            lim = orgs[within].get(key)
            if lim is None:
                problems.append(f"{rel}: {key} is not a limit the organisation {within} has set, "
                                "so an expert cannot set it")
            elif not isinstance(v, (int, float)) or isinstance(v, bool):
                problems.append(f"{rel}: {key} is not a number")
            elif (v > lim["value"]) if lim["stricter"] == "lower" else (v < lim["value"]):
                problems.append(f"{name} sets {key} {show(key, v)}; the organisation's limit ({within}) is "
                                f"{show(key, lim['value'])}. An expert may be stricter, never looser.")
            else:
                held.append(f"{key} {show(key, v)} (the organisation's limit is {show(key, lim['value'])})")
        if held:
            lines.append(f"pack {name}: own settings within {within}: " + ", ".join(held))
    lines += [f"❌ {p}" for p in problems]
    if not lines:
        lines.append("no limits or settings signed yet (spec 0006 X3)")
    return not problems, lines


def replay():
    """Replay the fixtures in harness/limits/: each must come out as it says.
    Return (ok, lines): ok is False when the check itself is broken."""
    ok, lines = True, []
    for fx in json.loads((HERE / "replays.json").read_text()):
        good_run, out = check(HERE / fx["root"])
        got = "pass" if good_run else "red"
        said = fx.get("says", "")
        good = got == fx["must"] and (not said or any(said in l for l in out))
        ok &= good
        first = next((l for l in out if l.startswith("❌")), "")
        lines.append(f"{'✅' if good else '❌'} {fx['name']}: {got} (must be {fx['must']})"
                     + (f": {first[2:]}" if first else ""))
    return ok, lines
