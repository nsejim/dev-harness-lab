"""Sign-off check (spec 0004 W2): no change to the answer key without a sign-off.

The answer key ("truth") is the set of paths listed under "truth" in
lanes.json: cases, the skill's SKILL.md, threshold and output schema, and the
studio packs. A pull request that changes one of them must carry, in some
studio/<pack>/signoff.json, an item naming that path with the sha256 of the
file as it stands at the head of the pull request ("deleted" for a removal).
A sign-off for an older version of the file does not count.

    vv sign --pack P --by NAME [--role ROLE] [--accepted] FILE...
        record (or refresh) FILE... in studio/P/signoff.json, or, with a
        role, in studio/P/signoff.<role>.json: an organisation pack is signed
        once per role it names (spec 0006 F3, F8)
"""

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from harness.lanes import match
from harness.schema import validate

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).parent
SIGNOFF_SCHEMA = json.loads((HERE / "signoff.schema.json").read_text())
PACK_SCHEMA = json.loads((HERE / "pack.schema.json").read_text())
ORG_SCHEMA = json.loads((HERE / "org-pack.schema.json").read_text())  # spec 0006 §5.2


def digest(path: str) -> str:
    f = ROOT / path
    return hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else "deleted"


def load_signoffs():
    """Every studio/*/signoff.json at head: ({path: [sha256, ...]}, problems)."""
    signed, problems = {}, []
    for f in sorted((ROOT / "studio").glob("*/signoff*.json")):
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


def slug(role: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", role.lower()).strip("-")


def by_role(pack_dir: Path):
    """{role: sign-off} for the role sign-offs of one pack (signoff.<role>.json)."""
    out = {}
    for f in sorted(pack_dir.glob("signoff.*.json")):
        try:
            doc = json.loads(f.read_text())
        except json.JSONDecodeError:
            continue  # load_signoffs reports it
        if isinstance(doc, dict) and doc.get("role"):
            out[doc["role"]] = doc
    return out


def check(files, lane_map):
    """Return (problems, truth files changed) for the changed paths."""
    patterns = lane_map.get("truth", [])
    truth = [f for f in files if any(match(f, p) for p in patterns)]
    signed, problems = load_signoffs()
    for f in files:
        if match(f, "studio/*/pack.json") and (ROOT / f).exists():
            try:
                doc = json.loads((ROOT / f).read_text())
                org = isinstance(doc, dict) and doc.get("kind") == "organisation"
                gaps = validate(doc, ORG_SCHEMA if org else PACK_SCHEMA)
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


def sign(pack: str, by: str, files, how: str = "chosen", role: str = None, extra: dict = None) -> int:
    """Write or refresh studio/<pack>/signoff.json (signoff.<role>.json with a role)."""
    path = ROOT / "studio" / pack / (f"signoff.{slug(role)}.json" if role else "signoff.json")
    doc = json.loads(path.read_text()) if path.exists() else {"pack": pack, "items": []}
    if role:
        doc["role"] = role
    for i in doc["items"]:  # items signed before per-item records: keep their signer, not the new one
        if "by" not in i and doc.get("signed_by"):
            i["by"], i["at"] = doc["signed_by"], doc.get("signed_at", "")
    for k in ("reason", "submitted_by", "signed_in_studio_at"):  # a terminal signature is the signer's own
        doc.pop(k, None)
    doc.update(extra or {})  # vv import: the expert's reason, who submitted (spec 0006 F5, F7)
    doc["signed_by"] = by
    doc["signed_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = {i["path"]: i for i in doc["items"]}
    for f in files:
        rel = Path(f).resolve().relative_to(ROOT).as_posix() if Path(f).is_absolute() else f
        items[rel] = {"path": rel, "sha256": digest(rel), "how": how, "by": by, "at": doc["signed_at"]}
        if extra and extra.get("reason"):
            items[rel]["reason"] = extra["reason"]  # each item keeps who signed it, when and why
    doc["items"] = [items[k] for k in sorted(items)]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2) + "\n")
    print(f"sign: {len(files)} file(s) → {path.relative_to(ROOT)} (by {by}"
          + (f" as {role}" if role else "") + f", {how})")
    return 0
