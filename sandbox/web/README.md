# Web sandbox (Playwright)

| Owner | Security review | WBS | Status |
|---|---|---|---|
| Member 4 — Watch Me Work | **Member 1 (required for `sandbox/**`)** | 4.6.3 | Implemented; waiting for the M1 review |

Runs generated web-form scripts with headless Chromium in a separate image, `talia-sandbox-web`.
The only site a script can open is the demo form (`demo-form/`). It is served inside the same
container, so the container still runs with no network.

```bash
docker build -t talia-sandbox-web:dev -f sandbox/web/Dockerfile sandbox   # ~1.2 GB
```

## How a run works

1. `services/static_checks.py` (web profile) runs on the host first. Imports must come from
   `sandbox/allowlist.txt` (`playwright` is web-only), and every URL in the script must start
   with `http://127.0.0.1:8080`.
2. `services/sandbox.py` (`web_config`) starts one fresh container with the same flags as the
   files sandbox:
   - `--network none`, read-only root, `cap-drop ALL`, `no-new-privileges`, non-root user, no pip;
   - `/in` and `/work` mounted read-only, only `/out` writable.

   Chromium needs more room, so the limits differ: 1 GB memory (no swap), 256 pids and a 60 s
   `timeout -s KILL`.
3. `harness.py` (baked into the image) serves the form on `127.0.0.1:8080` (loopback only) and
   then runs `/work/script.py`.
4. **Dry run is enforced by the server, not by the script.** Unless `WMW_SUBMIT=1`, any
   `POST /submit` gets a 403 and the run ends with exit code 3 (`SUBMIT BLOCKED`).
   `WMW_SUBMIT=1` is only set after the user approves the automation.
5. `WMW_FORM_VARIANT=unexpected` shows a "Session expired" page from the 3rd form load onwards.
   A correct script saves `/out/unexpected.png` and stops there.

`test_web_script` passes a run when `/out/filled.csv` (the values the script read back from the
form) equals the input CSV row for row.

## Files

| File | Purpose |
|---|---|
| `Dockerfile` | `python:3.12-slim-bookworm` + Playwright 1.49 + Chromium headless shell |
| `harness.py` | demo form server, dry-run guard, runs the script |
| `demo-form/form.html` | "New customer order" form (labelled fields) |
| `demo-form/expired.html` | the unexpected page |

Sample data: `apps/api/data/demo_b/web/orders.csv` has 8 orders, including Arabic names and notes.

## Tests

`apps/api/app/modules/wmw/tests/test_web_sandbox.py`. The container tests skip when the image is missing.

| Check | Result (5 Dec 2026, Docker Desktop) |
|---|---|
| Dry run fills all 8 CSV rows; read-back equals the CSV | pass (~6 s) |
| Unexpected page stops after row 2 with a PNG screenshot | pass |
| A script that clicks "Submit order" is blocked (403, exit 3) | pass |
| Submit works only with approval (`WMW_SUBMIT=1`) | pass |
| `https://example.com` cannot be reached even when static checks are bypassed | pass |
| External / other-port / `localhost` / `file:` / `javascript:` URLs rejected before Docker | pass |

## Points for the M1 review

- **Inside-container server:** the harness and the script share the container, so the script
  could in principle talk to the harness over loopback. The harness only serves two fixed HTML
  files. It is the only listener, and generated scripts cannot import `http`, `socket` or
  `threading`.
- **URL rule is a first line only:** it checks string literals, so a URL built by joining
  strings would pass it. The real barrier is `--network none`, and a test checks it by
  bypassing the static rule. JavaScript run through `page.evaluate` can only reach the same
  loopback server.
- **Larger limits:** 1 GB of memory and 256 pids, compared with 512 MB and 128 for the files
  image. Chromium needs them.
- **Base image:** Playwright 1.49 `--with-deps` does not support Debian trixie, so the image
  stays on bookworm.
- **Compose:** this image is not in compose yet. As with the files image, M1 decides how the API
  reaches Docker (D3).
