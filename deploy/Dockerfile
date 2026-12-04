# The lab image: Python stdlib only, multi-arch base (arm64 Mac, amd64 CI).
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/* \
 && git config --system --add safe.directory /lab
WORKDIR /lab
COPY . /lab
ENTRYPOINT ["python3", "/lab/harness/vv.py"]
