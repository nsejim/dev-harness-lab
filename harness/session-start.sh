#!/bin/sh
# SessionStart hook (spec 0001, D11): start the Docker daemon in Claude Code
# web sessions, so `bin/vv run` uses the same image as CI. Does nothing
# elsewhere (e.g. on a Mac, where Docker Desktop runs its own daemon).
# Never fails the session: if dockerd will not start, bin/vv uses python3.

[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0
docker info >/dev/null 2>&1 && { echo "harness: Docker already running"; exit 0; }
command -v dockerd >/dev/null 2>&1 || { echo "harness: no dockerd here; bin/vv will use python3"; exit 0; }

SUDO=""
[ "$(id -u)" = "0" ] || SUDO="sudo -n"
# setsid detaches dockerd so it outlives this hook's process.
if command -v setsid >/dev/null 2>&1; then
  $SUDO setsid dockerd >/tmp/dockerd.log 2>&1 < /dev/null &
else
  $SUDO nohup dockerd >/tmp/dockerd.log 2>&1 < /dev/null &
fi

i=0
while [ $i -lt 20 ]; do
  if docker info >/dev/null 2>&1; then
    echo "harness: Docker daemon started in ${i} s; bin/vv run will use the lab image"
    exit 0
  fi
  i=$((i + 1)); sleep 1
done
echo "harness: dockerd did not start within 20 s (see /tmp/dockerd.log); bin/vv will use python3"
exit 0
