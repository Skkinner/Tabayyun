# Tali'a web sandbox (WBS 4.6.3) — owner: Member 4, security review: Member 1.
#
# Same rules as sandbox/Dockerfile (no network, non-root, no pip at runtime, read-only root;
# limits are set by `docker run` in apps/api/app/modules/wmw/services/sandbox.py) plus headless
# Chromium and Playwright for web-form scripts. The only site is the demo form served by
# harness.py on 127.0.0.1 inside the container.
#
#   docker build -t talia-sandbox-web:dev -f sandbox/web/Dockerfile sandbox
# bookworm: the Debian release Playwright 1.49 supports for --with-deps
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    HOME=/tmp

RUN pip install "playwright==1.49.*" \
    && playwright install --with-deps --only-shell chromium \
    && rm -rf /var/lib/apt/lists/* \
    # no package manager at runtime
    && pip uninstall -y pip setuptools wheel \
    && rm -rf /root/.cache \
    && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin runner \
    && mkdir -p /in /out /work \
    && chown runner:runner /out

COPY web/demo-form/ /site/
COPY web/harness.py /opt/harness.py

USER runner
WORKDIR /out

ENTRYPOINT ["python", "-I", "/opt/harness.py", "/work/script.py"]
