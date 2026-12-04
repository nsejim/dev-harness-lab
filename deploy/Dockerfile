# The lab image: Python stdlib only, multi-arch base (arm64 Mac, amd64 CI).
# Builds offline (no apt, no pip): Claude Code web build containers have no
# DNS (spec §4.13). Git-based steps (`vv lanes`) run on the host instead.
FROM python:3.12-slim
WORKDIR /lab
COPY . /lab
ENTRYPOINT ["python3", "/lab/harness/vv.py"]
