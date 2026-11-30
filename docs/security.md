# Security and privacy

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.5.1 | Skeleton documentation — implementation not started |

## By design

- **No authentication** (out of scope): no login, registration, password recovery, verification, auth middleware or auth database. The deployment is a private demo URL. No auth files exist in this repository.
- **Secrets:** the Anthropic API key lives only in `apps/api/.env` on the server; never in the repo, the web bundle or client requests (risk R05). CI runs a secret scan; spending limit set in the Anthropic Console.
- **Files:** stored under random names on a private volume; never served directly; deleted with the project.
- **Personal data:** Presidio + custom Saudi recognizers (national ID / Iqama, +9665 mobiles, emails, names) mask PII before any LLM call (PDPL, risk R06). Demo data is synthetic or public.
- **Recordings:** kept on the client's own servers (self-hosted deployment, private volume); Watch Me Work videos are deleted automatically after steps are extracted (keyframes kept, blurred); deletion logged.
- **Vision inputs:** resized to ≤ 1568 px and PII regions blurred before sending.
- **Generated code (risk R07):** allow-listed imports, AST static checks (no network, os.system, subprocess), Docker container with no network, 512 MB, 1 CPU, 30 s timeout, read-only inputs, output dir; never runs in the browser or API process. pyautogui scripts are never executed by the server. Playwright runs dry-run and never submits without approval.
- **Local model option:** `LLM_PROVIDER=ollama` for organisations whose data cannot leave their servers.

## Risk register (security-related)

| ID | Risk | Owner | Mitigation | Contingency |
|---|---|---|---|---|
| R03 | Hallucinated facts in interview or report | M2 | Fields only from user text; report built from stage JSON; automatic number-grounding check | Block report approval when the check fails |
| R05 | API key leaked | M1 | Key only in server .env; never in web bundle or repo; CI secret scan | Rotate key immediately |
| R06 | Personal data sent to the LLM | M3 | PII rules mask IDs/phones/emails before any LLM call; demo data synthetic; privacy notice in UI | Disable LLM features for files with unmasked PII |
| R07 | Generated script does something harmful | M4 | Allow-listed imports, static checks, container without network, read-only inputs, resource limits, timeout | Disable script run; show script only |

## Full risk register

| ID | Risk | Prob. | Impact | Owner | Mitigation | Contingency |
|---|---|---|---|---|---|---|
| R01 | Full-stack scope too ambitious for 6 working days | H | H | M1 | Vertical slices; P0/P1 split; mock mode keeps every page usable; P0 freeze Sat 21:00 | Drop P1; keep MOCK mode for any service not ready and label it Simulated |
| R02 | LLM output invalid or inconsistent | M | H | M1 | Structured outputs validated by Pydantic; low temperature-free prompts with examples; one retry then error | Show error with retry; fall back to rule-based path where one exists |
| R03 | Hallucinated facts in interview or report | M | H | M2 | Fields only from user text; report built from stage JSON; automatic number-grounding check | Block report approval when the check fails |
| R04 | API cost or rate limits during development and demo | M | M | M1 | Cost log per call; recorded responses in tests; MOCK mode by default in dev; set a spending limit in the Anthropic Console | Switch demo to recorded responses |
| R05 | API key leaked | L | H | M1 | Key only in server .env; never in web bundle or repo; CI secret scan | Rotate key immediately |
| R06 | Personal data sent to the LLM | M | H | M3 | PII rules mask IDs/phones/emails before any LLM call; demo data synthetic; privacy notice in UI | Disable LLM features for files with unmasked PII |
| R07 | Generated script does something harmful | L | H | M4 | Allow-listed imports, static checks, container without network, read-only inputs, resource limits, timeout | Disable script run; show script only |
| R08 | Video analysis too slow or poor | M | M | M4 | Keyframe cap 30; 1 fps; text/screenshots paths independent | Ask user to add screenshots; mark video steps inferred |
| R09 | Baseline model looks good because of leakage | M | M | M2 | Time-ordered split; naive seasonal baseline; peer review of features | Report the naive baseline and the caveat |
| R10 | Shared file conflicts | M | H | M1 | CODEOWNERS; disjoint folders in web and api; dependencies added D1 | M1 resolves; owner re-applies in own folder |
| R11 | Late integration surprises | M | H | M1 | Same contracts front/back; draft PRs from D2 with CI; staging deploy Sunday | Monday morning buffer; keep failing module in MOCK mode |
| R12 | Missing Arabic translations / wrong RTL | M | M | M2 | Keys with every string; RTL check in DoD | Sunday sweep per owner |
| R13 | Deployment failure (Docker, HTTPS, sandbox) | M | H | M1 | Staging Sunday; runbook; compose identical to local | Demo from a local machine with the tagged build |
| R14 | Member unavailable for a day | L | H | M1 | Daily pushes; module README current | Owner reprioritizes P0; leader reviews, does not take over files |
| R15 | Full idea scope fills capacity (P0 45–48 h vs 48 h incl. Friday half day) | H | M | M1 | Friday half day planned; daily hour tracking; P1 strictly after P0; heavy packages installed Day 1 | Move one item per member to P1 at the Saturday freeze |
| R16 | Heavy ML/OCR packages (TensorFlow, AutoGluon, PaddleOCR) slow builds or fail on Windows | M | M | M1 | Separate worker image; install and smoke-test on Day 1 in Docker, not on host Python | Run those jobs in Docker only; Prophet/XGBoost stay available |
| R17 | Local model (Ollama) quality lower than Claude | M | L | M1 | Same eval run on both providers and documented | Keep Claude as default; local mode shown as privacy option |

