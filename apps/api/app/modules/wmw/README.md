# Watch Me Work module (backend)

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 4 — Watch Me Work | `feature/watch-me-work` | 5.4.4 | Final for integration (Mon 7 Dec 2026). Live model numbers wait on approval for the gateway key |

Watch Me Work learns a routine from what the user shows (a description, screenshots, a screen
recording, sample files), finds the steps that can be automated, writes a script, tests it in an
isolated Docker sandbox and asks the user to approve it. Nothing runs on the user's machine and
nothing is submitted without approval.

```
input → analysis (steps + evidence) → opportunities → script → sandbox test (repair once) → decision
```

## Run it

```bash
cd apps/api
python -m pytest app/modules/wmw/tests -p no:logging -o addopts=""   # ~265 tests; Docker tests skip without Docker
uvicorn app.modules.wmw.dev_app:app --port 8004                      # this module alone, LLM_MODE=mock
docker build -t talia-sandbox:dev sandbox                            # file scripts (from the repo root)
docker build -t talia-sandbox-web:dev -f sandbox/web/Dockerfile sandbox   # web-form scripts
python app/modules/wmw/fixtures/build_fixtures.py                    # regenerate fixtures (+ web mocks)
python data/demo_b/generate_assets.py --video                        # regenerate Demo B assets
```

`dev_app.py` is for working on this module alone. In the platform, M1 mounts `router` in
`app/main.py` under `/api`.

## Layout

| Path | What it holds |
|---|---|
| `router.py` | HTTP endpoints (below); envelope `{ok, data, origin}` / `{ok: false, error}` |
| `schemas.py` | Pydantic mirror of `contracts/watch-me-work.ts` (camelCase on the wire) |
| `agents/` | `analysis` (LangGraph: gate → text → screenshots → video → merge → repetition → conflicts), `opportunities`, `scriptgen` (+ repair), `webgen`, `desktopgen` |
| `services/` | `workflows` (status machine), `inputs` (uploads, recording deletion), `analyses`, `video` (OpenCV scan, loops), `keyframes`, `opportunities`, `scripts`, `lab`, `sandbox`, `static_checks`, `compare` (Excel, Hijri-aware), `repetition` |
| `vision/` | UI element detector (OmniParser v2, optional) and image preparation |
| `prompts/` | Versioned prompts, read through `app.core.llm.get_prompt` |
| `fixtures/` | Mock answers C1–C7 + insufficient, Demo B workflow, opportunity, script and runs |
| `stubs.py` | Module-local storage, events, approvals and DB until the core versions are wired in |
| `public.py` | What other modules may read (`/api/wmw/summary`) |

## Endpoints

All under `/api`. Every response says where its data came from (`origin`: `ai`, `computed`,
`simulated`, `fixture`).

| Method | Path | Does |
|---|---|---|
| GET / POST | `/workflows` | List (`?status=`) / create |
| GET / PATCH / DELETE | `/workflows/{id}` | Read / edit steps and details / delete with all its files |
| POST / GET | `/workflows/{id}/inputs` | Upload (multipart: `meta` + files) / read the input |
| POST | `/workflows/{id}/analyze` | Run the analysis; deletes the recording once steps are extracted |
| GET | `/workflows/{id}/analysis` | Latest analysis (steps, evidence, questions, conflicts) |
| GET | `/workflows/{id}/screenshots/{sid}` | An uploaded screenshot |
| GET | `/workflows/{id}/keyframes` | Key moments of the recording (≤ 30, start/end seconds) |
| GET | `/workflows/{id}/keyframes/{index}` | A key moment's blurred thumbnail (JPEG, `no-store`) |
| GET | `/workflows/{id}/opportunities` | Automation opportunities with savings |
| POST | `/workflows/{id}/script` | Generate the file or web script |
| POST | `/workflows/{id}/desktop-script` | Generate a desktop (pyautogui) script to run locally, never in the sandbox |
| POST | `/scripts/{sid}/test` | Run in the sandbox, repair once on failure |
| GET | `/workflows/{id}/lab` | Lab page state: scripts, runs, `stale` (`inputs_changed` / `reanalyzed`) |
| GET | `/scripts/{sid}` | One script version |
| POST | `/scripts/{sid}/decision` | Approve / reject (approve needs a passing, current run) |
| GET | `/wmw/summary` | Totals for the dashboard |

Errors use the shared `ErrorCode`s: `VALIDATION`, `UNSUPPORTED_FILE`, `FILE_TOO_LARGE`,
`UPLOAD_FAILED`, `NOT_FOUND`, `INSUFFICIENT_DATA`, `MISSING_TARGET`, `SANDBOX_FAILED`, `UNKNOWN`.

Workflow status: `draft → input_ready → analyzing → analyzed | needs_info | not_feasible →
automation_proposed → testing → approved | rejected`. New inputs move `automation_proposed` and
`testing` back to `input_ready`; `approved` is final. A test, decision or new script is refused
while the lab is `stale`.

## Privacy

* The screen recording is deleted as soon as its steps are extracted (an event records it). Its
  descriptor (name, size, duration) stays so evidence timestamps still make sense.
* Only **blurred** keyframe thumbnails are kept (WBS 4.3.2): the whole image is shrunk to 24 px
  and blurred, so IDs, phone numbers or names can't be read. They go with the workflow.
* The browser plays the recording from its own memory on the analysis page; after a reload it
  says the recording was deleted.
* Files are stored under random ids, never the user's file name. After an API restart they are
  found on disk by id (the id is checked, so it can't point outside the storage folder).

## Prompts

| Prompt | Used by | Effort |
|---|---|---|
| `analysis.v1` | analysis agent: steps from text, screenshots and video evidence | medium |
| `vision.v1` | analysis agent: one screenshot or keyframe (with UI boxes when OmniParser is present) | medium |
| `opportunities.v1` | opportunity ranking and advice | medium |
| `scriptgen.v1` / `scriptgen_repair.v1` | file scripts (pdfplumber, openpyxl, pandas) and the single repair | high |
| `webgen.v1` | Playwright web-form scripts | high |
| `desktopgen.v1` | pyautogui scripts for desktop-only apps (local run only) | high |
| `gui_plan.v1`, `gui_action.v1`, `gui_webflow.v1` | GUI benchmarks only (`bench/gui`) | — |

In `LLM_MODE=mock` (or without a key) the gateway serves the fixtures and responses are marked
`simulated`. Pre-trained models only; no fine-tuning, no `trust_remote_code`.

## Sandbox

Generated code never runs in the browser or the API process.

1. **Static check first** (`services/static_checks.py`): imports must be in
   [`sandbox/allowlist.txt`](../../../../../sandbox/allowlist.txt) for the profile (`files` or
   `web`); `eval`, `exec`, `__import__`, `compile`, `getattr`, `globals` and escape attributes are
   refused; paths outside `/in` and `/out` are refused; the web profile only opens the demo form.
   A refused script never starts a container.
2. **Container** (`services/sandbox.py`):

| Limit | Files (`talia-sandbox`) | Web (`talia-sandbox-web`) |
|---|---|---|
| Network | `--network none` | `--network none` (demo form served inside the container) |
| Memory / swap | 512 MB / 512 MB | 1 GB |
| CPU / processes | 1 CPU, 128 pids | 1 CPU, 256 pids |
| Time | 30 s (`timeout -s KILL`) | 60 s |
| Filesystem | read-only root; `/in` and `/work` read-only; only `/out` writable | same |
| Privileges | non-root (uid 10001), no pip, `cap-drop ALL`, `no-new-privileges`, `--pull never` | same; submit blocked unless approved (`WMW_SUBMIT=1`) |

A run passes when ≥ 90 % of rows match the expected Excel (key column, Hijri dates normalised).
On failure the script is repaired once and run again. Without Docker (or `WMW_SANDBOX=off`) the
lab shows a fixture run marked `simulated`. E2B (`services/sandbox_e2b.py`, WBS 4.6.4, P1) is
not implemented.

## Environment

| Variable | Default | Meaning |
|---|---|---|
| `LLM_MODE` | `mock` | `live` uses the gateway key (M1's `app.core.llm`) |
| `WMW_DB_URL` | sqlite in the temp folder | Module DB until the core DB is wired in |
| `WMW_STORAGE_DIR` | `<temp>/talia-wmw-storage` | Uploaded files and thumbnails |
| `WMW_SANDBOX` | `auto` | `off` = never call Docker (simulated runs) |
| `WMW_DOCKER_BIN` | `docker` | Docker CLI |
| `WMW_SANDBOX_IMAGE` | `talia-sandbox:dev` | File-script image |
| `WMW_SANDBOX_WEB_IMAGE` | `talia-sandbox-web:dev` | Web-form image |
| `WMW_UI_DETECTOR` | `auto` | `off` = vision prompt without UI boxes |
| `WMW_OMNIPARSER_DIR` | `~/.cache/talia/omniparser-v2` | OmniParser v2 weights (never committed) |

`WMW_SUBMIT` and `WMW_FORM_VARIANT` are set by the API inside the web container only.

## Evaluation

Full tables in [docs/eval-wmw.md](../../../../../docs/eval-wmw.md) and
[docs/gui-benchmarks.md](../../../../../docs/gui-benchmarks.md).

| Measure | Result | Note |
|---|---|---|
| Loop detection, 10 synthetic routines | 10/10 | synthetic |
| Step boundaries, 10 routines + Demo B recording | F1 1.00 (±1 s); Demo B 66/66, loop 6×11 | synthetic |
| Analysis step accuracy C1–C7 | 6/6 per combination | **mock fixtures**: checks the harness; live run pending approval |
| Demo B script, 10 invoices | v1 9/10 rows (pass), after one repair 10/10 | real Docker run |
| Web form dry run, 8 CSV orders | 8/8 filled; unexpected page stops with a screenshot; submit blocked | real Docker run |
| Sandbox security | all pass with Docker (network, timeout, memory, read-only, non-root, allow-list) | `tests/test_sandbox_security.py` |
| GUI-World video scan (20 videos) | recall 0.37 / precision 0.69 / F1 0.48 | public data, no model |

## Tests

| File | Covers |
|---|---|
| `test_inputs.py` | upload types and sizes, combinations, recording deleted after analysis (also after a restart) |
| `test_sandbox_run.py` | Demo B ≥ 9/10 rows, script errors, Docker missing |
| `test_sandbox_security.py` | allow-list before running, isolation flags, network, timeout, memory, read-only, non-root |
| `test_webgen.py` | web script generation, URL rule, dry run, unexpected page, submit after approval |
| `test_keyframes.py` | blurred thumbnails, kept after the recording is deleted, removed with the workflow |
| others | analysis graph, video, repetition, opportunities, script generation and repair, lab staleness, events |

Container tests are marked `needs_docker` / `needs_web_docker` and skip with a reason in CI
without Docker.

## Demo B regression checklist

Run before a release, with Docker running and `LLM_MODE=mock`:

- [ ] `pytest app/modules/wmw/tests`: all pass, nothing skipped
- [ ] New workflow → text + 5 screenshots + recording (`data/demo_b`) → **Analyze** enabled
- [ ] Analysis: progress bar moves; 6 steps with evidence; key moments are blurred; clicking one seeks the player and selects its step
- [ ] Reload the analysis page: "recording deleted" note, key moments still shown, no new analysis started
- [ ] Opportunities: invoice entry proposed with weekly hours saved
- [ ] Lab: upload the 10 invoices + `expected.xlsx` → **Test** → real run (not simulated), ≥ 9/10 rows
- [ ] Change the inputs → lab shows "out of date"; Test and Approve are blocked until re-analysed
- [ ] Approve → status approved; results page shows manual vs automated time
- [ ] Web form: dry run fills 8/8 rows, submit blocked
- [ ] Arabic: every page in RTL, times and code LTR
- [ ] Delete the workflow → its files and thumbnails are gone (404)

## Ownership

Owned by Member 4 (`feature/watch-me-work`). Watch Me Work does not import Discovery or Data.
Shared files (contracts, core, components, dependencies, compose, `main.py`) are changed by M1;
`sandbox/**` changes need an M1 security review.
