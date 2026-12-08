# Watch Me Work evaluation

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 4 — Watch Me Work | `feature/watch-me-work` | 5.4.2 | Run on Sat 5 Dec 2026 (video, sandbox, harness); model step accuracy pending an API key |

What was measured, how, and how far the numbers can be trusted. Re-run with:

```bash
cd apps/api
.venv/Scripts/python.exe -m app.modules.wmw.tests.eval.run_eval              # mock analysis
LLM_MODE=live .venv/Scripts/python.exe -m app.modules.wmw.tests.eval.run_eval # with a model key
```

The script prints the tables below and writes `apps/api/app/modules/wmw/tests/eval/results.json`.
`tests/test_eval.py` keeps the video numbers as a regression gate in CI.

## Summary

| Measure | Result | Trust |
|---|---|---|
| Loop detection, 10 synthetic routines | **10/10** correct (loop length and full repetitions) | Synthetic; tuned on the same set (see below) |
| Step boundaries, 10 synthetic routines | mean **F1 1.00** (±1 s) | Same |
| Demo B recording (5:02, 66 labelled steps) | 66/66 boundaries, loop **6×11**, 27.5 s per repetition | Synthetic recording, labelled before analysis |
| Analysis step accuracy, 7 input combinations | 6/6 steps for C1–C7 | **Mock fixtures — checks the harness, not a model** |
| Script success, Demo B (10 invoices) | v1 **passed 9/10 rows**; after one repair **10/10** | Real Docker sandbox run, one task |
| Sandbox security | **39/39** tests pass with Docker | Real container |
| Web form, dry run (WBS 4.6.3, 8 CSV orders) | **8/8 rows** filled and read back; unexpected page stopped at row 3 with a screenshot; submit blocked | Real `talia-sandbox-web` run, fixture script ([sandbox/web/README.md](../sandbox/web/README.md)) |

## 1. Video pipeline: steps and loops

**Data.** Ten routine recordings rendered by `tests/eval/routines.py` (640×360, 2 fps, 30 s to
2 min each). Every step is a distinct application screen; steps repeat as a loop. Labels (step
start/end, loop length, full repetitions, seconds per repetition) come from the same
specification and are written to `<id>.labels.json` **before** the scan runs. The set covers
what real recordings contain:

| Routine | What it tests |
|---|---|
| r01_invoice_entry | 6-step loop × 5 across three apps |
| r02_leave_requests | intro on the desktop before the routine; three steps in one app |
| r03_web_form | typing inside a step |
| r04_two_step | shortest loop (2 steps) × 12 |
| r05_long_loop | longest loop (8 steps) × 3, an app used twice per loop |
| r06_menus | a menu flashes for 0.5 s before every step |
| r07_uneven | step durations vary ±1.2 s between iterations |
| r08_partial_tail | intro + an unfinished last iteration |
| r09_noisy | pixel noise (±8) and typing |
| r10_no_loop | one-off task: no loop must be reported |

Every recording also has a blinking caret and a moving mouse pointer, which must never split a step.

**Scoring.** A predicted screen change matches a labelled step start when within ±1 s
(one-to-one greedy) → precision, recall, F1. A loop is correct when its length and number of
full repetitions both equal the labels; for r10 it is correct when no loop is reported.

**Results.**

| Routine | Steps | Segments | Boundary P | R | F1 | Loop expected | Found | Correct | s/rep error |
|---|---|---|---|---|---|---|---|---|---|
| r01_invoice_entry | 30 | 30 | 1.0 | 1.0 | 1.0 | 6×5 | 6×5 | yes | 0.0 |
| r02_leave_requests | 25 | 25 | 1.0 | 1.0 | 1.0 | 4×6 | 4×6 | yes | 0.0 |
| r03_web_form | 20 | 20 | 1.0 | 1.0 | 1.0 | 5×4 | 5×4 | yes | 0.0 |
| r04_two_step | 24 | 24 | 1.0 | 1.0 | 1.0 | 2×12 | 2×12 | yes | 0.0 |
| r05_long_loop | 24 | 24 | 1.0 | 1.0 | 1.0 | 8×3 | 8×3 | yes | 0.0 |
| r06_menus | 18 | 18 | 1.0 | 1.0 | 1.0 | 3×6 | 3×6 | yes | 0.0 |
| r07_uneven | 20 | 20 | 1.0 | 1.0 | 1.0 | 4×5 | 4×5 | yes | 0.019 |
| r08_partial_tail | 18 | 18 | 1.0 | 1.0 | 1.0 | 3×5 | 3×5 | yes | 0.0 |
| r09_noisy | 18 | 18 | 1.0 | 1.0 | 1.0 | 3×6 | 3×6 | yes | 0.0 |
| r10_no_loop | 6 | 6 | 1.0 | 1.0 | 1.0 | none | none | yes | — |
| demo_b_recording | 66 | 66 | 1.0 | 1.0 | 1.0 | 6×11 | 6×11 | yes | 0.0 |

Each scan takes about 1–2 s for these clips and 15 s for the 5-minute Demo B recording (laptop CPU).

**What the evaluation changed.** The first run scored **8/10** loops (mean F1 0.957):

- *r03 typing* — the line of typed text grew past the change threshold, so one step became
  two (loop found 6×4 instead of 5×4).
- *r06 menus* — each half-second menu was sampled once and kept as its own step (35 segments
  instead of 18; loop 6×5 instead of 3×6).

Two changes in `services/video.py` fixed both without breaking the existing tests (a small
highlight is still a new step, as in Demo B "invoice number selected"):

1. A new screen starts on a **jump** between two consecutive samples (> 0.3 % of pixels); a
   gradual change (typing, slow scrolling) splits a step only after it drifts > 5 % from the
   step's first frame.
2. A screen seen for one sample (≤ 1 s) is a transition and joins the screen after it.

**Limits.** The fixes were made on the same ten routines, so 10/10 is not an independent
estimate. The recordings are synthetic: flat colours, no real fonts, no window animations,
no notifications. A step shorter than 1 s cannot be seen at 1 fps sampling. Before relying on
these numbers, record a few real routines (WBS 5.4.5 uses GUI-World / VideoGUI subsets).
On 20 real GUI-World desktop recordings the same scan finds only 37 % of labelled actions, mostly
because of the short-screen rule; see [gui-benchmarks.md](gui-benchmarks.md).

## 2. Analysis step accuracy (7 input combinations)

**Data.** Demo B: `task.txt`, the five screenshots and the recording; truth = the 6 labelled
steps of loop 1 in `invoice_routine.labels.json`.

**Scoring.** A predicted step matches a labelled step when the application matches and the
descriptions share enough words (Jaccard ≥ 0.3, Arabic included) → precision, recall, F1, plus
the share of matched steps in the right order.

**Results (mode = mock).** C1–C7 all 6/6, F1 1.0, in order 1.0.

These numbers score the **mock fixtures** (no model key on this machine), so they only show
that the harness, the 7 combinations and the scoring work end to end. The real number needs
`LLM_MODE=live` with the gateway key (team lead's decision); the same command then calls
Claude with the real screenshots and keyframes. The UI detector comparison (with/without
OmniParser marks, WBS 4.4.2) runs the same way with `WMW_UI_DETECTOR=auto`.

## 3. Script success

The Demo B scripts (version 1 from `scriptgen`, version 2 from `scriptgen_repair`) ran in the
real `talia-sandbox:dev` container on the 10 invoice PDFs and were compared with `expected.xlsx`:

| Version | Status | Rows compared | Mismatches | Script time |
|---|---|---|---|---|
| v1 | passed (≥ 9/10 rule) | 10 | 1 | ~4 s |
| v2 (one repair) | passed | 10 | 0 | ~3 s |

Success rate: **1/1 tasks** first try (9/10 rows), **10/10 rows after one repair**. One task is
not a rate; the scripts are the fixture outputs of the prompts. With a model key, re-run to
measure the live script generator; more tasks come from the OmniACT subset (WBS 5.4.5).

## 4. Sandbox security

`tests/test_sandbox_run.py`, `tests/test_sandbox_security.py` and `tests/test_static_checks.py` with Docker available (none skipped):
**39 passed**.

| Security test | Result |
|---|---|
| Network blocked (`--network none`; a socket connect fails) | pass |
| Timeout (an infinite loop is killed: 3 s limit in the test; the run command uses `timeout -s KILL 30`) | pass |
| Forbidden import rejected before running (os, subprocess, socket, urllib, importlib, sys, pyautogui in the files profile, relative imports) | pass |
| Forbidden calls (eval, exec, `__import__`, compile, getattr, globals) and escape attributes (`__subclasses__`, `__globals__`, `__builtins__`) | pass |
| Paths outside `/in` and `/out` rejected | pass |
| Memory limit (a 900 MB allocation never succeeds under the 512 MB cap) | pass |
| Inputs and root filesystem read-only | pass |
| Runs as non-root, pip not available | pass |
| Isolation flags present (memory and swap 512 MB, 1 CPU, read-only root, cap-drop ALL, no-new-privileges, `--pull never`; only `/out` writable) | pass |

## 5. Input combinations

`tests/test_analysis_combos.py` covers all 7 combinations (C1 text … C7 text + screenshots +
video) and the insufficient-information case; the web tests render each combination on the
analysis page (`apps/web/src/features/watch-me-work/tests/analysis.test.tsx`).
