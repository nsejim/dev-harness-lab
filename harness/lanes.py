"""Lane check: the branch prefix decides which paths a change may touch.

Then the sign-off check (spec 0004 W2): a change to the answer key needs a
matching sign-off, whatever the lane.
"""

import json
import subprocess
from fnmatch import fnmatchcase
from pathlib import Path

DEFAULT_MAP = Path(__file__).parent / "lanes.json"
MAP = json.loads(DEFAULT_MAP.read_text())


def match(path: str, pattern: str) -> bool:
    """A pattern ending in "/" is a folder prefix; anything else is a glob
    (fnmatch: "*" also crosses "/"). "*" alone matches every path."""
    if pattern.endswith("/"):
        return path.startswith(pattern)
    return fnmatchcase(path, pattern)


def allowed(branch: str, path: str, lane_map=None):
    """Return (lane name, True/False) for one changed path.

    A lane lists the branch prefixes it covers, the path patterns it may change,
    and optionally patterns it may never change ("except").
    """
    for lane in (lane_map or MAP)["lanes"]:
        if any(branch.startswith(p) for p in lane["branches"]):
            ok = any(match(path, p) for p in lane["paths"])
            if any(match(path, p) for p in lane.get("except", [])):
                ok = False
            return lane["name"], ok
    return None, False


def changed_files(base: str):
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"],
                         capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if line]


def main(branch: str, base: str, map_path=None) -> int:
    from harness import signoff  # here, so `vv lanes` stays importable alone

    lane_map = json.loads(Path(map_path).read_text()) if map_path else MAP
    files = changed_files(base)
    lane, _ = allowed(branch, "", lane_map)
    bad = [f for f in files if not allowed(branch, f, lane_map)[1]]
    status = 0
    if lane is None:
        print(f"lanes: ❌ branch '{branch}' matches no lane; "
              f"allowed prefixes: {[p for l in lane_map['lanes'] for p in l['branches']]}")
        return 1
    if bad:
        print(f"lanes: ❌ '{branch}' ({lane} lane) may not change:")
        for f in bad:
            print(f"  - {f}")
        status = 1
    else:
        print(f"lanes: ✅ '{branch}' ({lane} lane), {len(files)} file(s) in lane")
    problems, truth = signoff.check(files, lane_map)
    if problems:
        print(f"signoff: ❌ {len(problems)} problem(s):")
        for p in problems:
            print(f"  - {p}")
        status = 1
    else:
        print(f"signoff: ✅ {len(truth)} answer-key file(s) changed, all signed")
    return status
