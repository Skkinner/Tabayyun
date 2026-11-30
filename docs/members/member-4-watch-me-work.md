# Member 4 — Watch Me Work

**Role:** Watch Me Work (full stack)  
**Branch:** `feature/watch-me-work`  
**Sprint:** Tue 1 Dec – Mon 7 Dec 2026 (Fri 4 Dec half day)  
**Planned effort:** 48 h P0 + 8 h P1 (capacity ≈ 48 h)

## Responsibilities

Workflow analysis agent (text + vision on screenshots), video keyframe pipeline (OpenCV), repetition detection, opportunity estimate, script generation, Docker sandbox runner; plus the 7 Watch Me Work pages and their API endpoints.

## Owned directories

- `apps/web/src/app/automations/**`
- `apps/web/src/features/watch-me-work/**`
- `apps/api/app/modules/wmw/** (router, schemas, agents, services, vision, prompts, fixtures, tests, public.py)`
- `sandbox/** (M1 security review)`
- `apps/api/data/demo_b/**`
- `apps/api/bench/gui/** (P1)`
- `docs/{eval-wmw,gui-benchmarks}.md`

Exact file list (129 files): see [file-ownership.md](../file-ownership.md#per-file-list).

## WBS tasks

| ID | Task | Priority | Scheduled | Hours | Deliverable |
|---|---|---|---|---|---|
| 4.1.1 | Watch Me Work fixtures (Demo B) | P0 | Tue 1 Dec 2026 (Day 1) | 2 | Fixtures + test assets |
| 4.1.2 | Routes, router and schemas skeleton | P0 | Tue 1 Dec 2026 (Day 1) | 1 | Skeleton front + back |
| 4.2.1 | Workspace and create workflow (front + back) | P0 | Tue 1 Dec 2026 (Day 1) | 2.5 | Workspace |
| 4.4.1 | Workflow analysis agent: text + screenshots | P0 | Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2) | 5 | POST /workflows/{id}/analyze |
| 4.3.1 | Input studio UI | P0 | Wed 2 Dec – Thu 3 Dec 2026 (Days 2–3) | 5.5 | /input |
| 4.3.2 | Input upload API | P0 | Wed 2 Dec 2026 (Day 2) | 1.5 | POST /workflows/{id}/inputs |
| 4.4.2 | Video pipeline and repetition detection | P0 | Thu 3 Dec 2026 (Day 3) | 4 | Video analysis |
| 4.4.4 | UI element detection: OmniParser (YOLO) | P0 | Wed 2 Dec – Sat 5 Dec 2026 (Days 2–5) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 3.5 | UI detector service |
| 4.4.3 | Workflow analysis UI | P0 | Fri 4 Dec – Sat 5 Dec 2026 (Days 4–5) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 4.5 | /analysis |
| 4.5.1 | Opportunities and time-saving calculator | P0 | Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6) | 2.5 | /opportunities + endpoint |
| 4.6.1 | Script generation and Docker sandbox runner | P0 | Wed 2 Dec – Sun 6 Dec 2026 (Days 2–6) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 4.5 | POST /scripts/{id}/test |
| 4.6.3 | Web-form automation with Playwright | P0 | Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6) | 3 | Web automation path |
| 4.6.4 | E2B hosted sandbox option | P1 | Sun 6 Dec 2026 (Day 6) | 1.5 | Sandbox provider switch |
| 4.6.5 | Desktop automation with pyautogui (local only) | P1 | Sun 6 Dec 2026 (Day 6) | 1 | Desktop script option |
| 4.6.2 | Automation lab and results UI | P0 | Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6) | 3 | /test, /results |
| 4.8.1 | Screenshot annotations | P1 | Sat 5 Dec 2026 (Day 5) | 1.5 | Annotation tool |
| 5.4.1 | Watch Me Work states and Arabic pass | P0 | Sun 6 Dec 2026 (Day 6) | 1 | Complete states |
| 5.4.2 | Watch Me Work tests and AI evaluation | P0 | Sun 6 Dec 2026 (Day 6) | 2 | Eval report |
| 5.4.5 | GUI benchmarks (subsets) | P1 | Sun 6 Dec 2026 (Day 6) | 4 | docs/gui-benchmarks.md |
| 5.4.3 | Watch Me Work integration fixes | P0 | Mon 7 Dec 2026 (Day 7) | 1 | Bugs closed |
| 5.4.4 | Watch Me Work regression and README | P0 | Mon 7 Dec 2026 (Day 7) | 1.5 | Module README |

## Recommended implementation order

1. **4.2.1** Workspace and create workflow (front + back) (P0, Tue 1 Dec)
2. **4.1.2** Routes, router and schemas skeleton (P0, Tue 1 Dec)
3. **4.1.1** Watch Me Work fixtures (Demo B) (P0, Tue 1 Dec)
4. **4.4.1** Workflow analysis agent: text + screenshots (P0, Tue 1 Dec → Wed 2 Dec)
5. **4.3.2** Input upload API (P0, Wed 2 Dec)
6. **4.3.1** Input studio UI (P0, Wed 2 Dec → Thu 3 Dec)
7. **4.4.4** UI element detection: OmniParser (YOLO) (P0, Wed 2 Dec → Sat 5 Dec)
8. **4.6.1** Script generation and Docker sandbox runner (P0, Wed 2 Dec → Sun 6 Dec)
9. **4.4.2** Video pipeline and repetition detection (P0, Thu 3 Dec)
10. **4.4.3** Workflow analysis UI (P0, Fri 4 Dec → Sat 5 Dec)
11. **4.8.1** Screenshot annotations (P1, Sat 5 Dec)
12. **4.6.2** Automation lab and results UI (P0, Sat 5 Dec → Sun 6 Dec)
13. **4.6.3** Web-form automation with Playwright (P0, Sat 5 Dec → Sun 6 Dec)
14. **4.5.1** Opportunities and time-saving calculator (P0, Sat 5 Dec → Sun 6 Dec)
15. **5.4.2** Watch Me Work tests and AI evaluation (P0, Sun 6 Dec)
16. **5.4.1** Watch Me Work states and Arabic pass (P0, Sun 6 Dec)
17. **5.4.5** GUI benchmarks (subsets) (P1, Sun 6 Dec)
18. **4.6.5** Desktop automation with pyautogui (local only) (P1, Sun 6 Dec)
19. **4.6.4** E2B hosted sandbox option (P1, Sun 6 Dec)
20. **5.4.4** Watch Me Work regression and README (P0, Mon 7 Dec)
21. **5.4.3** Watch Me Work integration fixes (P0, Mon 7 Dec)

## Daily plan

### Day 1 — Tue 1 Dec

Team objective: Kickoff and module initialization.

- [ ] 4.1.1 Watch Me Work fixtures (Demo B) — ~2 h → Fixtures + test assets
- [ ] 4.1.2 Routes, router and schemas skeleton — ~1 h → Skeleton front + back
- [ ] 4.2.1 Workspace and create workflow (front + back) — ~2.5 h → Workspace
- [ ] 4.4.1 Workflow analysis agent: text + screenshots — ~2.5 h → POST /workflows/{id}/analyze

### Day 2 — Wed 2 Dec

Team objective: Core implementation.

- [ ] 4.4.1 Workflow analysis agent: text + screenshots — ~2.5 h → POST /workflows/{id}/analyze
- [ ] 4.3.1 Input studio UI — ~2.8 h → /input
- [ ] 4.3.2 Input upload API — ~1.5 h → POST /workflows/{id}/inputs
- [ ] 4.4.4 UI element detection: OmniParser (YOLO) — ~0.9 h → UI detector service
- [ ] 4.6.1 Script generation and Docker sandbox runner — ~0.9 h → POST /scripts/{id}/test

### Day 3 — Thu 3 Dec

Team objective: Functional workflows.

- [ ] 4.3.1 Input studio UI — ~2.8 h → /input
- [ ] 4.4.2 Video pipeline and repetition detection — ~4 h → Video analysis
- [ ] 4.4.4 UI element detection: OmniParser (YOLO) — ~0.9 h → UI detector service
- [ ] 4.6.1 Script generation and Docker sandbox runner — ~0.9 h → POST /scripts/{id}/test

### Day 4 — Fri 4 Dec (half day, ~4 h, no meetings)

Team objective: Half working day (~4 h).

- [ ] 4.4.4 UI element detection: OmniParser (YOLO) — ~0.9 h → UI detector service
- [ ] 4.4.3 Workflow analysis UI — ~2.3 h → /analysis
- [ ] 4.6.1 Script generation and Docker sandbox runner — ~0.9 h → POST /scripts/{id}/test

### Day 5 — Sat 5 Dec

Team objective: Completion and refinement.

- [ ] 4.4.4 UI element detection: OmniParser (YOLO) — ~0.9 h → UI detector service
- [ ] 4.4.3 Workflow analysis UI — ~2.3 h → /analysis
- [ ] 4.5.1 Opportunities and time-saving calculator — ~1.3 h → /opportunities + endpoint
- [ ] 4.6.1 Script generation and Docker sandbox runner — ~0.9 h → POST /scripts/{id}/test
- [ ] 4.6.3 Web-form automation with Playwright — ~1.5 h → Web automation path
- [ ] 4.6.2 Automation lab and results UI — ~1.5 h → /test, /results
- [ ] 4.8.1 Screenshot annotations — ~1.5 h → Annotation tool

### Day 6 — Sun 6 Dec

Team objective: Integration, benchmark and QA (main milestone).

- [ ] 4.5.1 Opportunities and time-saving calculator — ~1.3 h → /opportunities + endpoint
- [ ] 4.6.1 Script generation and Docker sandbox runner — ~0.9 h → POST /scripts/{id}/test
- [ ] 4.6.3 Web-form automation with Playwright — ~1.5 h → Web automation path
- [ ] 4.6.4 E2B hosted sandbox option — ~1.5 h → Sandbox provider switch
- [ ] 4.6.5 Desktop automation with pyautogui (local only) — ~1 h → Desktop script option
- [ ] 4.6.2 Automation lab and results UI — ~1.5 h → /test, /results
- [ ] 5.4.1 Watch Me Work states and Arabic pass — ~1 h → Complete states
- [ ] 5.4.2 Watch Me Work tests and AI evaluation — ~2 h → Eval report
- [ ] 5.4.5 GUI benchmarks (subsets) — ~4 h → docs/gui-benchmarks.md

### Day 7 — Mon 7 Dec

Team objective: Final delivery.

- [ ] 5.4.3 Watch Me Work integration fixes — ~1 h → Bugs closed
- [ ] 5.4.4 Watch Me Work regression and README — ~1.5 h → Module README

## Required technologies

- LangGraph, Claude vision via the gateway
- OpenCV (headless), PySceneDetect, OmniParser (YOLO)
- pdfplumber, openpyxl, pandas, Playwright, Docker sandbox (E2B P1, pyautogui P1)
- Next.js frontend stack

## Dependencies and mock-mode strategy

Fully independent of M2/M3. LLM_MODE=mock with one analysis fixture per combination C1–C7; `modules/wmw/stubs.py` for llm/storage/events/approvals; sandbox image built and tested locally from Day 2; M1 adds it to Compose on D3.

| Dependency | Direction | Ready | Workaround |
|---|---|---|---|
| Monorepo scaffold (1.1.2) | M1 → all | D1 11:00 | Members write rules, fixtures and prompts in plain files and drop them in after the push. |
| Contracts v1 TS + Pydantic (1.1.3) | M1 → all | D1 13:00 | Draft shared at 09:30; module Pydantic models are written by each owner from the TS spec. |
| Design tokens, ModuleShell, i18n (1.1.4) | M1 → all | D1 | Plain wrapper and Tailwind defaults until then. |
| LLM gateway (1.2.2) | M1 → M2, M4 | D2 18:00 | Agents are written against llm.complete_structured(); a local stub returning fixtures is used on D1–D2. |
| Projects API (1.2.1) | M1 → all | D2 | Frontends use the in-memory adapter; backends accept project_id without checking. |
| File storage (1.2.3) | M1 → M3, M4 | D3 | Temp folder until then; same function signature. |
| Events + approvals (1.2.4) | M1 → M2, M3, M4 | D3 | events.emit() stub from D1; approvals stored locally until the API lands. |
| Shared components (1.3.2) | M1 → M2, M3, M4 | D3 | shadcn primitives or local component; swap later. |
| Sandbox container in Compose | M4 → M1 (deploy) | D3 | M4 owns the image; M1 includes it in compose files. |
| Module summaries for dashboard | M2, M3, M4 → M1 | D6 | Dashboard fixture until merge. |
| Watch Me Work | — | — | No dependency on Discovery or Data at any point. |

## Acceptance criteria

- **4.1.1:** Assets contain no real personal data; expected Excel matches the PDFs.
- **4.1.2:** Routes reachable; OpenAPI shows endpoints.
- **4.2.1:** Workflows persist in DB; validation AR/EN.
- **4.4.1:** Demo B text-only and screenshots-only produce the 6 expected steps or a clarification; every step has evidence.
- **4.3.1:** All 7 combinations can be submitted; invalid files rejected with reason; object URLs revoked.
- **4.3.2:** Rejects bad types/sizes with ErrorCode; recording file removed after analysis (test).
- **4.4.2:** Demo B recording finds the 6-step loop and its repeat count (± 1); runs < 2 min for a 5-min video.
- **4.4.4:** Buttons and fields detected on Demo B screenshots; step accuracy compared with and without detector.
- **4.4.3:** Inferred steps need confirmation; edits saved through the API.
- **4.5.1:** Formula unit-tested (Demo B 4.17 h); estimates labeled until tested.
- **4.6.1:** Demo B script processes 10 invoices with ≥ 9/10 rows matching; forbidden imports rejected before running; never runs in the browser or the API process.
- **4.6.3:** Demo form filled from a CSV in dry-run; unexpected page stops the run with a screenshot.
- **4.6.4:** Same test passes on both providers.
- **4.6.5:** Script generated with a clear local-run warning.
- **4.6.2:** Measured duration shown separately from estimate.
- **4.8.1:** Annotations reach the analysis prompt.
- **5.4.1:** No hard-coded strings.
- **5.4.2:** Eval numbers recorded; security tests pass.
- **5.4.5:** Subset scores recorded with task ids.
- **5.4.3:** All P0 bugs assigned to M4 closed.
- **5.4.4:** README complete; Demo B passes on production.

## Testing checklist

- [ ] C1 text only
- [ ] C2 screenshots only
- [ ] C3 video only
- [ ] C4 text + screenshots
- [ ] C5 text + video
- [ ] C6 screenshots + video
- [ ] C7 all three (conflict warning)
- [ ] Insufficient information → clarification questions
- [ ] Video: loop and repeat count found (± 1)
- [ ] Script rejected when it imports a forbidden module
- [ ] Sandbox: network blocked and 30 s timeout enforced
- [ ] Script processes 10 invoices with ≥ 9/10 rows matching
- [ ] OmniParser boxes appear on Demo B screenshots
- [ ] Playwright dry-run fills the demo form and stops on an unexpected page
- [ ] Recording deleted after steps are extracted
- [ ] Step-accuracy eval on 10 recorded tasks

Plus the common checklist in [testing-strategy.md](../testing-strategy.md).

## Integration checklist

- [ ] Replace stubs with core services after releases 0.2 and 0.3.
- [ ] Hand the sandbox image to M1 for Compose (D3); M1 security review of sandbox/**.
- [ ] Expose `public.py` (get_module_summary) and `features/watch-me-work/index.ts` by D5 21:00.
- [ ] D6 12:30 merge: sandbox in compose; Demo B with all 7 combos and a real sandbox run.
- [ ] Fix own bugs (5.4.3); regression (5.4.4).

## Git and contribution

1. Work only on `feature/watch-me-work` (created by M1 from `develop` on Day 1).
2. Conventional Commits with your scope; push by 21:00 daily.
3. Draft PR to `develop` from Day 2 so CI runs; final squash-merge on Day 6.
4. Merge `develop` into your branch after each shared release (no rebase of shared history).
5. Never edit files outside your folders; shared changes go to M1 as `integration-request` PRs (contracts: label `contracts`).

## Definition of done

- [ ] The feature works end to end: page → API → service/agent → database, in live mode.
- [ ] MOCK mode still works (for tests and as a demo fallback).
- [ ] TypeScript and Python type-check; frontend lint and ruff pass.
- [ ] Frontend tests and pytest pass; AI features have their evaluation recorded.
- [ ] Loading, empty and error states are handled, including slow or failed LLM calls.
- [ ] It follows the design system (tokens, shared components, spacing).
- [ ] English and Arabic strings exist for every mandatory screen; RTL checked.
- [ ] AI outputs show the AI-generated badge; mock outputs show Simulated; no invented numbers.
- [ ] No secrets in code or the web bundle; personal data masked before any LLM call.
- [ ] Code is committed to the owner's feature branch; no edits outside owned folders.
- [ ] Module README updated (endpoints, prompts, fixtures, how to test, eval results).
- [ ] The task's acceptance criteria are satisfied.

