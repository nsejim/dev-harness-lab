"""Lane check: the branch prefix decides which paths a change may touch."""

import json
import subprocess
from pathlib import Path

DEFAULT_MAP = Path(__file__).parent / "lanes.json"
MAP = json.loads(DEFAULT_MAP.read_text())


def allowed(branch: str, path: str, lane_map=None):
    """Return (lane name, True/False) for one changed path.

    A lane lists the branch prefixes it covers, the path prefixes it may change
    ("*" for any), and optionally path prefixes it may never change ("except").
    """
    for lane in (lane_map or MAP)["lanes"]:
        if any(branch.startswith(p) for p in lane["branches"]):
            ok = lane["paths"] == ["*"] or any(path.startswith(p) for p in lane["paths"])
            if any(path.startswith(p) for p in lane.get("except", [])):
                ok = False
            return lane["name"], ok
    return None, False


def changed_files(base: str):
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"],
                         capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if line]


def main(branch: str, base: str, map_path=None) -> int:
    lane_map = json.loads(Path(map_path).read_text()) if map_path else MAP
    files = changed_files(base)
    lane, _ = allowed(branch, "", lane_map)
    bad = [f for f in files if not allowed(branch, f, lane_map)[1]]
    if lane is None:
        print(f"lanes: ❌ branch '{branch}' matches no lane; "
              f"allowed prefixes: {[p for l in lane_map['lanes'] for p in l['branches']]}")
        return 1
    if bad:
        print(f"lanes: ❌ '{branch}' ({lane} lane) may not change:")
        for f in bad:
            print(f"  - {f}")
        return 1
    print(f"lanes: ✅ '{branch}' ({lane} lane), {len(files)} file(s) in lane")
    return 0
