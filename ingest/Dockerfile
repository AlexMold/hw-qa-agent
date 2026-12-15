FROM mcr.microsoft.com/playwright/python:v1.49.0-jammy

WORKDIR /app

# The base image ships the browsers (/ms-playwright) but not the pip package.
# Install before COPY so code changes reuse the layer cache.
RUN pip install --no-cache-dir numpy httpx playwright==1.49.0

COPY ingest ./ingest
COPY corpus ./corpus

# Live crawl of help.taxdome.com through a real Chromium session (R1.S2).
# Headless gets the Cloudflare challenge (Q13); headed under xvfb can pass it.
# xvfb-run must NEVER be PID 1 (it starts Xvfb but never execs python): use
# --init (tini as PID 1) AND sh -c with an explicit process timeout:
#   docker run --rm --init -e INGEST_HEADLESS=0 taxdome-ingest \
#     sh -c "timeout 300 xvfb-run -a python -m ingest --source=live"
# Or use ingest/run_live_docker.sh, which encodes both mitigations.
CMD ["python", "-m", "ingest", "--source=live"]
