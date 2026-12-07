# Tali'a sandbox image for generated automation scripts (WBS 4.6.1).
# Owner: Member 4 · security review: Member 1.
#
# Isolation is enforced by the runner (apps/api/app/modules/wmw/services/sandbox.py), not here:
#   docker run --rm --network none --memory 512m --cpus 1 --pids-limit 64 \
#     --read-only --tmpfs /tmp:size=64m --cap-drop ALL --security-opt no-new-privileges \
#     -v <inputs>:/in:ro -v <outdir>:/out -v <script>:/work/script.py:ro talia-sandbox
# and killed after 30 s.
#
# Third-party packages must match sandbox/allowlist.txt. Chromium for Playwright (web profile)
# lives in a separate image under sandbox/web/ to keep this one small.

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MPLCONFIGDIR=/tmp \
    HOME=/tmp

RUN pip install "pdfplumber==0.11.*" "openpyxl==3.1.*" "pandas==2.2.*" \
    # no package manager at runtime
    && pip uninstall -y pip setuptools wheel \
    && rm -rf /root/.cache \
    && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin runner \
    && mkdir -p /in /out /work \
    && chown runner:runner /out

USER runner
WORKDIR /out

ENTRYPOINT ["python", "-I", "/work/script.py"]
