"""Import a signed change from the studio (spec 0006 X4).

    vv import FILE [--submitted-by NAME]

FILE is what the studio's change mode downloads after the expert signs:
{"kind": "change", "pack", "base": {"version"}, "reason", "files": {path: content},
 "provenance": {path: "chosen" | "accepted"}, "signed": {"by", "at"}, ...}.

The importer writes each file, then signs it in studio/<pack>/signoff.json under
the expert's name, as chosen or accepted, with the reason and who submitted it
(spec 0006 F5, F7). It refuses a change made against a pack that has changed
since the studio page was published. Pushing the branch stays a person's act.
"""

import json
import subprocess
from pathlib import Path

from harness import signoff
from harness.lanes import MAP, allowed

ROOT = Path(__file__).resolve().parent.parent


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def problems_with(bundle, pack_dir_exists):
    out = []
    if bundle.get("kind") != "change":
        out.append("this is not a change from the studio's change mode (\"kind\": \"change\")")
        return out
    for k in ("pack", "files", "provenance", "base"):
        if k not in bundle:
            out.append(f"the file has no “{k}”")
    if not (bundle.get("signed") or {}).get("by", "").strip():
        out.append("the expert has not signed this change in the studio")
    if not str(bundle.get("reason", "")).strip():
        out.append("the change gives no reason (spec 0006 F7)")
    if out:
        return out
    if not pack_dir_exists:
        out.append(f"studio/{bundle['pack']} does not exist here")
    for path in bundle["files"]:
        lane, ok = allowed(f"studio/{bundle['pack']}", path, MAP)
        if not ok or ".." in Path(path).parts:
            out.append(f"{path} is outside the studio lane: a studio change cannot write it")
        if path not in bundle["provenance"] or bundle["provenance"][path] not in ("chosen", "accepted"):
            out.append(f"{path} has no chosen or accepted mark")
    return out


def main(file, submitted_by=None):
    bundle = json.loads(Path(file).read_text())
    pack = bundle.get("pack", "")
    problems = problems_with(bundle, (ROOT / "studio" / pack).is_dir())
    base = (bundle.get("base") or {}).get("version", "")
    if not problems and base:
        if _git("cat-file", "-e", f"{base}^{{commit}}").returncode != 0:
            problems.append(f"the version the studio page was baked from ({base}) is not in this checkout: git fetch")
        else:
            touched = sorted({str(Path(p).parent) if p.startswith("studio/") else p for p in bundle["files"]})
            moved = _git("diff", "--name-only", base, "HEAD", "--", *touched).stdout.split()
            if moved:
                problems.append(f"the signed pack changed since the studio page was baked from {base} "
                                f"({', '.join(moved)}): republish the page, and the expert redoes the change on it")
    if problems:
        print(f"import: ❌ not imported, {len(problems)} problem(s):")
        for p in problems:
            print(f"  - {p}")
        return 1
    if not submitted_by:
        submitted_by = _git("config", "user.name").stdout.strip() or "unknown"
    by = bundle["signed"]["by"].strip()
    for path, content in bundle["files"].items():
        f = ROOT / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content if isinstance(content, str) else json.dumps(content, indent=2, ensure_ascii=False) + "\n")
    extra = {"reason": bundle["reason"].strip(), "submitted_by": submitted_by,
             "signed_in_studio_at": bundle["signed"].get("at", "")}
    for how in ("chosen", "accepted"):
        files = [p for p, h in bundle["provenance"].items() if h == how and p in bundle["files"]]
        if files:
            signoff.sign(pack, by, files, how, extra=extra)
    notes = bundle.get("other_changes_noted") or []
    print(f"import: ✅ {len(bundle['files'])} file(s) written and signed for {by}, submitted by {submitted_by}")
    print(f"  reason: {bundle['reason'].strip()}")
    for n in notes:
        print(f"  noted, not made: {n}")
    print("Next: bin/vv run, then put it on a studio branch, e.g.\n"
          f"  git switch -c studio/{pack}-change && git add -A studio cases && "
          f"git commit -m \"studio: {pack}, a signed change\" && git push -u origin HEAD")
    return 0
