"""Sign-off check (spec 0004 W2): no change to the answer key without a sign-off.

The answer key ("truth") is the set of paths listed under "truth" in
lanes.json: cases, the skill's SKILL.md, threshold and output schema, and the
studio packs. A pull request that changes one of them must carry, in some
studio/<pack>/signoff.json, an item naming that path with the sha256 of the
file as it stands at the head of the pull request ("deleted" for a removal).
A sign-off for an older version of the file does not count.

    vv sign --pack P --by NAME [--accepted] FILE...
        record (or refresh) FILE... in studio/P/signoff.json
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from harness.lanes import match
from harness.schema import validate

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).parent
SIGNOFF_SCHEMA = json.loads((HERE / "signoff.schema.json").read_text())
PACK_SCHEMA = json.loads((HERE / "pack.schema.json").read_text())


def digest(path: str) -> str:
    f = ROOT / path
    return hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else "deleted"


def load_signoffs():
    """Every studio/*/signoff.json at head: ({path: [sha256, ...]}, problems)."""
    signed, problems = {}, []
    for f in sorted((ROOT / "studio").glob("*/signoff.json")):
        rel = f.relative_to(ROOT).as_posix()
        try:
            doc = json.loads(f.read_text())
        except json.JSONDecodeError as e:
            problems.append(f"{rel}: not JSON ({e})")
            continue
        gaps = validate(doc, SIGNOFF_SCHEMA)
        if not gaps and not doc["signed_by"].strip():
            gaps.append("$.signed_by is empty")
        if gaps:
            problems.append(f"{rel}: {'; '.join(gaps)}")
            continue
        for item in doc["items"]:
            signed.setdefault(item["path"], []).append(item["sha256"])
    return signed, problems


def check(files, lane_map):
    """Return (problems, truth files changed) for the changed paths."""
    patterns = lane_map.get("truth", [])
    truth = [f for f in files if any(match(f, p) for p in patterns)]
    signed, problems = load_signoffs()
    for f in files:
        if match(f, "studio/*/pack.json") and (ROOT / f).exists():
            try:
                gaps = validate(json.loads((ROOT / f).read_text()), PACK_SCHEMA)
            except json.JSONDecodeError as e:
                gaps = [f"not JSON ({e})"]
            if gaps:
                problems.append(f"{f}: {'; '.join(gaps)}")
    for f in truth:
        want = digest(f)
        if f not in signed:
            problems.append(f"{f}: changed, no sign-off names it")
        elif want not in signed[f]:
            problems.append(f"{f}: signed, but not this version (sha256 {want[:12]}…)")
    return problems, truth


def sign(pack: str, by: str, files, how: str = "chosen") -> int:
    """Write or refresh studio/<pack>/signoff.json for these files."""
    path = ROOT / "studio" / pack / "signoff.json"
    doc = json.loads(path.read_text()) if path.exists() else {"pack": pack, "items": []}
    doc["signed_by"] = by
    doc["signed_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = {i["path"]: i for i in doc["items"]}
    for f in files:
        rel = Path(f).resolve().relative_to(ROOT).as_posix() if Path(f).is_absolute() else f
        items[rel] = {"path": rel, "sha256": digest(rel), "how": how}
    doc["items"] = [items[k] for k in sorted(items)]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2) + "\n")
    print(f"sign: {len(files)} file(s) → {path.relative_to(ROOT)} (by {by}, {how})")
    return 0
