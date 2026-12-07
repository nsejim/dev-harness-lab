"""What a change would do to recent traffic (spec 0006 §5.6, X8a).

    vv impact [--base REF]

Replays the invented traffic in harness/acceptance/traffic.json through the
engine twice: once with the limit signed at REF (default origin/main), once
with the limit in this checkout. It reports how many decisions flip, with
examples. It never turns a run red: it is what the expert looks at before
promoting a change (F9 (e)).
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import affordability  # noqa: E402

TRAFFIC = ROOT / "harness" / "acceptance" / "traffic.json"
OUT = ROOT / "out"


def _show(ref, path):
    r = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def limit_at(ref):
    """The limit the engine would use at REF: the expert's setting, never above the organisation's."""
    e = affordability.EXPERT
    pack = _show(ref, f"studio/{e}/pack.json")
    if pack is None:
        raise SystemExit(f"impact: {ref} has no studio/{e}/pack.json (git fetch?)")
    org = _show(ref, f"studio/{pack['within']}/limits.json") if pack.get("within") else None
    if org is None:  # before spec 0006 X2, the limit was in engine/rules.json
        return (_show(ref, "engine/rules.json") or {}).get("max_ratio")
    org = org["limits"]["max_ratio"]["value"]
    own = (_show(ref, f"studio/{e}/settings.json") or {}).get("settings", {}).get("max_ratio")
    return org if own is None else min(own, org)


def decide_with(max_ratio, row):
    saved = affordability.RULES
    affordability.RULES = {"max_ratio": max_ratio}
    try:
        return affordability.decide(row)["decision"]
    finally:
        affordability.RULES = saved


def compare(old, new, rows, examples=5):
    flips = {}
    same = 0
    for row in rows:
        a, b = decide_with(old, row), decide_with(new, row)
        if a == b:
            same += 1
        else:
            flips.setdefault(f"{a} → {b}", []).append(row)
    return {"before": old, "after": new, "total": len(rows), "unchanged": same,
            "flips": {k: {"count": len(v), "examples": v[:examples]} for k, v in sorted(flips.items())}}


def pct(x):
    return "none" if x is None else f"{round(x * 100, 2):g}%"


def lines(r, label):
    out = [f"Impact on recent traffic ({label}): limit {pct(r['before'])} → {pct(r['after'])}, "
           f"{r['total']} invented applicants (harness/acceptance/traffic.json)", ""]
    if not r["flips"]:
        out.append(f"    no decision changes: all {r['total']} stay the same")
        return out
    for k, v in r["flips"].items():
        share = v["count"] / r["total"]
        out.append(f"    {v['count']} of {r['total']} ({share:.1%}) {k}, for example:")
        for x in v["examples"]:
            ratio = (x["monthly_debts"] + x["new_loan_payment"]) / x["monthly_income"]
            out.append(f"      {x['id']}: earns {x['monthly_income']:,}, pays {x['monthly_debts']:,} "
                       f"+ {x['new_loan_payment']:,} new = {ratio:.1%}")
    out.append(f"    {r['unchanged']} unchanged")
    return out


def main(base="origin/main", append=None):
    rows = json.loads(TRAFFIC.read_text())["rows"]
    old, new = limit_at(base), affordability.load_rules()["max_ratio"]
    r = compare(old, new, rows)
    text = lines(r, f"{base} → this checkout")
    print("\n".join(text))
    OUT.mkdir(exist_ok=True)
    (OUT / "impact.json").write_text(json.dumps({"base": base, **r}, indent=1))
    if append:
        with open(append, "a") as f:
            f.write("\n```\n" + "\n".join(text) + "\n```\n")
    return 0
