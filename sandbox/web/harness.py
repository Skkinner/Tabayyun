"""Web sandbox harness (WBS 4.6.3). Owner: Member 4 — security review: Member 1.

Runs inside the talia-sandbox-web container (no network: only loopback exists):

1. serves the demo form from /site on 127.0.0.1:8080 in a background thread;
2. runs the generated script (/work/script.py, already static-checked on the host);
3. enforces dry-run on the server side: unless WMW_SUBMIT=1 (set only after the user approved
   the automation), any POST to /submit is refused and the run fails — a script cannot submit
   by mistake even if it was written to.

WMW_FORM_VARIANT=unexpected shows a "Session expired" page from the 3rd form load, to check
that scripts stop at the first unexpected screen.

This file is trusted code baked into the image; generated scripts may not import http, socket,
threading or runpy themselves (static checks).
"""

from __future__ import annotations

import os
import runpy
import sys
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SITE = Path("/site")
HOST, PORT = "127.0.0.1", 8080
SUBMIT_ALLOWED = os.environ.get("WMW_SUBMIT") == "1"
VARIANT = os.environ.get("WMW_FORM_VARIANT", "normal")
EXPIRED_FROM = 3  # form load number that shows the unexpected page in the "unexpected" variant

state = {"form_loads": 0, "blocked_submits": 0, "submits": 0}


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, ctype: str = "text/html; charset=utf-8") -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 (http.server API)
        if self.path.split("?")[0] in ("/", "/form"):
            state["form_loads"] += 1
            page = "form.html"
            if VARIANT == "unexpected" and state["form_loads"] >= EXPIRED_FROM:
                page = "expired.html"
            self._send(200, (SITE / page).read_bytes())
        else:
            self._send(404, b"<h1>Not found</h1>")

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(min(length, 100_000))
        if self.path == "/submit" and SUBMIT_ALLOWED:
            state["submits"] += 1
            self._send(200, b"<h1>Order saved</h1>")
            return
        state["blocked_submits"] += 1
        self._send(403, b"<h1>Blocked: dry run</h1><p>Submitting needs the user's approval.</p>")

    def log_message(self, *args: object) -> None:  # keep the run log for the script's output
        return


def main() -> int:
    script = sys.argv[1] if len(sys.argv) > 1 else "/work/script.py"
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    mode = "submit allowed" if SUBMIT_ALLOWED else "dry run"
    print(f"Demo form ready on http://{HOST}:{PORT}/form ({mode})")
    code = 0
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as e:  # the script may stop itself (unexpected page)
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    except Exception:  # report like a normal script failure, then still enforce dry run
        traceback.print_exc()
        code = 1
    finally:
        server.shutdown()
    if state["blocked_submits"]:
        print(f"SUBMIT BLOCKED: the script tried to submit {state['blocked_submits']} time(s) in dry run")
        return 3
    if state["submits"]:
        print(f"Submitted {state['submits']} form(s) (approved)")
    return code


if __name__ == "__main__":
    sys.exit(main())
