"""Lane check: the branch prefix decides which paths a change may touch."""

import json
import subprocess
from pathlib import Path

MAP = json.loads((Path(__file__).parent / "lanes.json").read_text())


def allowed(branch: str, path: str):
    """Return (lane name, True/False) for one changed path."""
    for lane in MAP["lanes"]:
        if any(branch.startswith(p) for p in lane["branches"]):
            ok = lane["paths"] == ["*"] or any(path.startswith(p) for p in lane["paths"])
            return lane["name"], ok
    return None, False


def changed_files(base: str):
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"],
                         capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if line]


def main(branch: str, base: str) -> int:
    files = changed_files(base)
    lane = None
    bad = []
    for f in files:
        lane, ok = allowed(branch, f)
        if not ok:
            bad.append(f)
    if lane is None and files:
        print(f"lanes: ❌ branch '{branch}' matches no lane; "
              f"allowed prefixes: {[p for l in MAP['lanes'] for p in l['branches']]}")
        return 1
    if bad:
        print(f"lanes: ❌ '{branch}' ({lane} lane) may not change:")
        for f in bad:
            print(f"  - {f}")
        return 1
    print(f"lanes: ✅ '{branch}' ({lane} lane), {len(files)} file(s) in lane")
    return 0
