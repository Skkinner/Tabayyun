# Testing strategy

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.1.2 | Skeleton documentation — implementation not started |

## Levels

| Level | Tool | Location |
|---|---|---|
| Frontend unit/component | Vitest + Testing Library | `apps/web/src/features/*/tests/` |
| Frontend E2E smoke (optional) | Playwright | `apps/web/e2e/` |
| Backend core | pytest + TestClient | `apps/api/tests/core/` |
| Backend modules | pytest (recorded LLM responses, SQLite) | `apps/api/app/modules/*/tests/` |
| Benchmark / evals | CLI + recorded results | `apps/api/bench/`, `docs/eval-*.md` |

CI runs in `LLM_MODE=mock` — no live LLM calls. Live smoke calls are manual and budget-approved.

## Common checklist (every member)

- [ ] Components render without console errors
- [ ] Navigation and back links work
- [ ] Form validation messages (AR/EN)
- [ ] Loading states (incl. long AI calls)
- [ ] Empty states
- [ ] Error handling with retry (API and LLM errors)
- [ ] File upload validation (type, size, count)
- [ ] Mock mode and live mode both work
- [ ] State persists after reload (database)
- [ ] Arabic translation complete
- [ ] RTL layout correct
- [ ] Desktop 1280 px
- [ ] Tablet 768 px and mobile 375 px usable
- [ ] Keyboard-only use, visible focus
- [ ] Color contrast AA
- [ ] tsc --noEmit and frontend lint pass
- [ ] ruff and pytest pass
- [ ] No API key or secret in the web bundle
- [ ] pnpm build and docker compose build pass
- [ ] Module isolation (no imports from other modules’ internals)

## Feature-specific test cases

### Member 1 — Fahad

- [ ] Open / → Enter Workspace → dashboard with no login prompt
- [ ] Create project, reload, resume at saved stage (from DB)
- [ ] Rename, archive, delete (with confirm) persist
- [ ] LLM gateway returns validated model; MOCK mode works without key
- [ ] SSE: event emitted by a module appears in the drawer within 1 s
- [ ] Upload rejects wrong type/size; files not publicly reachable
- [ ] Language switch flips dir and persists

### Member 2 — AI Discovery & Feasibility

- [ ] Interview reaches the real need for Demo A in ≤ 8 turns (live)
- [ ] Vague answer triggers clarification
- [ ] Arabic-only interview works
- [ ] Edited problem after approval creates v2 and flags later stages
- [ ] No-Go (Demo C) and needs-more-data paths
- [ ] Baseline models: time split, measured MAE/MAPE vs naive
- [ ] LSTM and Prophet evaluated on the same holdout
- [ ] RAG: top-3 relevant for 10 test questions
- [ ] Report has no numbers that are not in the inputs
- [ ] Role-play eval: 5 clients scored with rubric
- [ ] Go/No-Go accuracy on 10 mixed cases
- [ ] Time-saved study recorded

### Member 3 — Data Intelligence

- [ ] Rules library ≥ 40 unit tests incl. Arabic text
- [ ] Profiling finds all 8 Saudi issue types in Demo A
- [ ] Rejected cleaning operation keeps original and is absent from script
- [ ] Generated pandas script reproduces the cleaned file
- [ ] Ambiguous match must be decided before continue
- [ ] Original file unchanged after cleaning
- [ ] Hijri fiscal period "Q3 1445" converts to correct Gregorian dates
- [ ] Presidio masks national ID / Iqama and +9665 numbers
- [ ] Scanned PDF page becomes a dataset via OCR
- [ ] Splink and RapidFuzz agree on Demo A matches
- [ ] Benchmark runs with one command; rules-off and ydata-profiling baselines included

### Member 4 — Watch Me Work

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

## Definition of done

- The feature works end to end: page → API → service/agent → database, in live mode.
- MOCK mode still works (for tests and as a demo fallback).
- TypeScript and Python type-check; frontend lint and ruff pass.
- Frontend tests and pytest pass; AI features have their evaluation recorded.
- Loading, empty and error states are handled, including slow or failed LLM calls.
- It follows the design system (tokens, shared components, spacing).
- English and Arabic strings exist for every mandatory screen; RTL checked.
- AI outputs show the AI-generated badge; mock outputs show Simulated; no invented numbers.
- No secrets in code or the web bundle; personal data masked before any LLM call.
- Code is committed to the owner's feature branch; no edits outside owned folders.
- Module README updated (endpoints, prompts, fixtures, how to test, eval results).
- The task's acceptance criteria are satisfied.

