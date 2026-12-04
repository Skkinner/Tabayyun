# Open questions, inconsistencies and ambiguities

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 1.1.1 | Skeleton documentation — implementation not started |

Found while turning the plan into the repository skeleton. They are documented, not silently resolved. Resolve at kickoff or via a `contracts` / `integration-request` PR.

## Q01. RESOLVED — DataOrigin "ai" missing from the TypeScript contract

- **Where:** Section 16: contracts/common.ts vs apps/api/app/schemas/common.py
- **Issue:** TS DataOrigin is 'simulated' | 'computed' | 'user'; the Pydantic mirror adds "ai" (live Claude output), and the UI must show "AI-generated" for it.
- **Suggested handling (needs owner decision):** Decided by M1 and applied to the skeleton on Tue 1 Dec 2026: Add 'ai' to the TS union before the 13:00 freeze (additive). Affected owners confirm when reviewing the contracts PR.
- **Owner to decide:** M1 (contracts) with M2, M4

## Q02. RESOLVED — ModelEvaluation enum and "illustrative" flag conflict with measured models

- **Where:** contracts/feasibility.ts; WBS 2.5.2, 2.5.4; page spec P11
- **Issue:** ModelEvaluation.model allows only naive_seasonal, rule_based, linear_regression, gradient_boosting and has illustrative: true, while 2.5.2/2.5.4 require measured XGBoost, AutoGluon, LSTM, Prophet results "measured, not illustrative". P11 acceptance says "metrics labeled Illustrative".
- **Suggested handling (needs owner decision):** Decided by M1 and applied to the skeleton on Tue 1 Dec 2026: Additive contract change: extend the model enum and make illustrative a boolean; label measured metrics as measured in the UI. Affected owners confirm when reviewing the contracts PR.
- **Owner to decide:** M2 with M1

## Q03. RESOLVED — Sandbox: simulated vs real execution

- **Where:** Page spec P17 ("Simulated sandbox · code is not executed", "Never executes code"); contract AutomationTestResult.simulated: true; WBS 4.6.1 (real Docker run), objective O2 ("real sandbox run")
- **Issue:** The page spec and contract describe a simulated run, while the WBS and objectives require a real locked-down Docker run.
- **Suggested handling (needs owner decision):** Decided by M1 and applied to the skeleton on Tue 1 Dec 2026: Treat the WBS as authoritative: real run in live mode, simulated in mock mode; change simulated to boolean (additive) and update P17 banner text. Affected owners confirm when reviewing the contracts PR.
- **Owner to decide:** M4 with M1

## Q04. File storage scheduled later than its consumers expect

- **Where:** WBS 1.2.3 (Sat 5 Dec) vs dependency matrix (D3) and integration plan release 0.3 (D3 18:00)
- **Issue:** Data uploads (3.3.1) and WMW inputs (4.3.2) expect core storage on Day 3.
- **Suggested handling (needs owner decision):** Keep the same function signatures in module stubs (temp folder) — no blocker — and decide at kickoff whether 1.2.3 moves to Day 3.
- **Owner to decide:** M1

## Q05. API client scheduled on Friday

- **Where:** WBS 1.3.3 (Fri 4 Dec) vs modules starting in mock mode on Day 1
- **Issue:** Pages need the mock|api switch earlier than Day 4.
- **Suggested handling (needs owner decision):** Ship a minimal lib/api.ts signature in release 0.1 and complete it on Day 4.
- **Owner to decide:** M1

## Q06. "SQLite volume backup" in deployment task

- **Where:** WBS 5.5.1
- **Issue:** The stack uses PostgreSQL 16 (SQLite only in unit tests).
- **Suggested handling (needs owner decision):** Read as "database volume backup" (pg_dump of the PostgreSQL volume).
- **Owner to decide:** M1

## Q07. Per-module data-source variable names

- **Where:** Section 04 layers: NEXT_PUBLIC_DATA_SOURCE=mock|api per module
- **Issue:** One variable name is given but switching is per module.
- **Suggested handling (needs owner decision):** Decide names (e.g. one variable per module or a comma list) in lib/api.ts and .env.example.
- **Owner to decide:** M1
- **Decision (M1, Fri 4 Dec, WBS 1.3.3):** `NEXT_PUBLIC_DATA_SOURCE_PLATFORM | _DISCOVERY | _DATA | _WMW` override `NEXT_PUBLIC_DATA_SOURCE`; unset or invalid values fall back to it, then to `mock`. Read with `dataSource(module)` from `apps/web/src/lib/api.ts`; base URL is `NEXT_PUBLIC_API_BASE_URL`. **Resolved.**

## Q08. Module summary endpoint paths

- **Where:** Section 16: GET /api/<module>/summary
- **Issue:** Module path segments are not named (discovery | data | wmw?) and are not in the endpoint table.
- **Suggested handling (needs owner decision):** Confirm the three paths in docs/api-contracts.md on Day 1.
- **Owner to decide:** M1 with M2–M4

## Q09. "8 Saudi issue types" vs 10 IssueType values

- **Where:** WBS 3.2.2 acceptance and feature tests vs contracts/data.ts IssueType
- **Issue:** IssueType has 10 values (incl. duplicate, type_mismatch); acceptance refers to 8 Saudi-specific types.
- **Suggested handling (needs owner decision):** List the 8 Saudi types explicitly in modules/data/README.md (likely excluding duplicate and type_mismatch).
- **Owner to decide:** M3

## Q10. bench/** ownership overlaps

- **Where:** Ownership matrix (bench/** → M3) vs WBS 5.2.7 (bench/public → M2) and 5.4.5 (bench/gui → M4)
- **Issue:** Three members would write under one owned folder.
- **Suggested handling (needs owner decision):** Sub-folder ownership in CODEOWNERS (bench/public → M2, bench/gui → M4); confirm at kickoff.
- **Owner to decide:** M1

## Q11. docs/** ownership vs module evaluation documents

- **Where:** Ownership matrix (docs/** → M1) vs WBS tasks assigning docs/eval-*.md, benchmark.md, error-inventory.md, time-saved.md, public-benchmarks.md, gui-benchmarks.md to module owners
- **Issue:** Two owners for those files.
- **Suggested handling (needs owner decision):** Assigned to the WBS owner per file (see file-ownership.md); M1 still merges.
- **Owner to decide:** M1

## Q12. Screenshot gallery and video player: shared or module component?

- **Where:** Section 12 component library (owned by M1) lists "Screenshot gallery" and "Video player"; WBS 4.3.1/4.4.3 put them in features/watch-me-work
- **Issue:** Ambiguous owner.
- **Suggested handling (needs owner decision):** Placed in features/watch-me-work (M4) following the WBS file list; promote to components/shared later if another module needs them.
- **Owner to decide:** M1 and M4

## Q13. docs/ownership.md vs docs/file-ownership.md

- **Where:** WBS 1.1.1 file docs/ownership.md; repository brief requests docs/file-ownership.md
- **Issue:** Two names for related content.
- **Suggested handling (needs owner decision):** Both exist: ownership.md is the kickoff sign-off sheet; file-ownership.md is the full matrix.
- **Owner to decide:** M1

## Q14. No API endpoint for /automations/[id]/results

- **Where:** Page spec P18; endpoint table section 16
- **Issue:** The results page needs stored test result, opportunity and approval history but no endpoint is listed.
- **Suggested handling (needs owner decision):** Reuse GET /api/workflows/{id} (extended) or add GET /api/workflows/{id}/results (additive).
- **Owner to decide:** M4

## Q15. Bare /projects/[id] and /automations/[id] routes

- **Where:** Sitemap (section 06)
- **Issue:** No page is defined for the bare id routes; "Continue" resumes currentStage.
- **Suggested handling (needs owner decision):** Do not create pages; optionally redirect to the current stage/step (decide with M1).
- **Owner to decide:** M1, M4

## Q16. How the API dispatches heavy jobs to the worker image

- **Where:** WBS 1.1.2 ("separate worker image"); background tasks in section 13.2
- **Issue:** No queue or dispatch mechanism is specified for OCR, AutoGluon, LSTM, OmniParser and ydata-profiling jobs.
- **Suggested handling (needs owner decision):** Decide on Day 1 (e.g. the worker image as the API image variant, or a simple job table polled by the worker).
- **Owner to decide:** M1 with M2–M4

## Q17. Starting sandbox containers from the API

- **Where:** WBS 4.6.1, compose (1.1.2), security review by M1
- **Issue:** Running containers from the API container requires Docker socket access or a runner service — security-sensitive and unspecified.
- **Suggested handling (needs owner decision):** Design in the M1 security review; document in sandbox/README.md.
- **Owner to decide:** M1 and M4

## Q18. Playwright in a no-network sandbox

- **Where:** WBS 4.6.3 vs sandbox limits (no network)
- **Issue:** The local demo form must be reachable while the container has no network.
- **Suggested handling (needs owner decision):** Serve the demo form inside the same container on loopback.
- **Owner to decide:** M4

## Q19. Owner of the in-memory ProjectRepository adapter

- **Where:** contracts/project.ts comment ("M2/M3 use an in-memory adapter until M1's store lands")
- **Issue:** Owner not stated.
- **Suggested handling (needs owner decision):** Placed in apps/web/src/lib/project-repository.ts (M1, shared).
- **Owner to decide:** M1

## Q20. Member names and GitHub handles

- **Where:** Section 01 team list; CODEOWNERS
- **Issue:** Only Member 1 (Fahad) is named; GitHub usernames are not given.
- **Suggested handling (needs owner decision):** Use "Member 2/3/4" and commented CODEOWNERS placeholders until the team provides handles.
- **Owner to decide:** M1

## Q21. Settings: reset local data scope

- **Where:** Page spec PS ("Reset local demo data") vs WBS 1.3.6 ("delete local preferences; link to delete project data via the projects page")
- **Issue:** Unclear whether reset touches server-side demo data.
- **Suggested handling (needs owner decision):** Reset only local preferences; server data deletion stays on /projects.
- **Owner to decide:** M1

## Q22. WBS id 4.8.1 inside group 4.3

- **Where:** WBS data (task 4.8.1 has group 4.3)
- **Issue:** Numbering does not follow its group.
- **Suggested handling (needs owner decision):** Keep the original id unchanged for traceability.
- **Owner to decide:** M4

## Q23. Workflow.status "needs_info" already present

- **Where:** contracts/watch-me-work.ts vs commit example "chore(contracts): add needs_info to Workflow status (v1.1)"
- **Issue:** The example change is already in v1.
- **Suggested handling (needs owner decision):** Treat the commit line as an example only.
- **Owner to decide:** M1

## Q24. Idea vs WBS: number of recorded routine tasks for the Watch Me Work eval

- **Where:** talia-idea.html benchmark ("Record 20 routine tasks") vs WBS 5.4.2 and section 13.4 ("10 recorded routine tasks")
- **Issue:** The WBS reduced the count for the 7-day sprint.
- **Suggested handling (needs owner decision):** Follow the WBS (10); record 20 later if time allows and note it in docs/eval-wmw.md.
- **Owner to decide:** M4

## Q25. Idea vs WBS: RAG over the client's own documents

- **Where:** talia-idea.html bootcamp table (8-7 RAG: "NDMO standards and the client's own documents") vs WBS 2.6.0 (governance documents only)
- **Issue:** Client-document RAG is not scheduled.
- **Suggested handling (needs owner decision):** Keep governance-only RAG for the sprint; treat client documents as P1/P2 (would need upload + PII masking).
- **Owner to decide:** M2

## Q26. Idea vs WBS: profiling and cleaning as LangGraph agents running code in a sandbox

- **Where:** talia-idea.html 10-week plan (week 3) vs WBS section 13.3 ("Deterministic Python … no LLM") and 26 balancing actions
- **Issue:** The WBS deliberately made profiling, cleaning and matching deterministic so they stay testable.
- **Suggested handling (needs owner decision):** Follow the WBS; UI still shows them as Profiling/Cleaning/Matching agents through AgentEvents.
- **Owner to decide:** M3

## Q27. Idea vs WBS: PaddleOCR in the Watch Me Work stack

- **Where:** talia-idea.html Watch Me Work stack lists PaddleOCR; WBS Watch Me Work stack (section 02 coverage row) lists OmniParser + vision model only
- **Issue:** On-screen text reading is not assigned an OCR tool explicitly.
- **Suggested handling (needs owner decision):** Use OmniParser's OCR step (PaddleOCR) in vision/ui_detector.py, reusing the worker image install.
- **Owner to decide:** M4

## Q28. Unspecified model and package details

- **Where:** WBS 1.2.2 (Ollama models), 1.1.2 (Tailwind version), 3.2.1 (CAMeL Tools data download), industry list on /projects/new
- **Issue:** Exact Ollama model names, Tailwind major version (config file style), CAMeL data package download step and the full industry option list are not given.
- **Suggested handling (needs owner decision):** Decide on Day 1 and record in the relevant README.
- **Owner to decide:** M1 (models, Tailwind), M3 (CAMeL), M2 (industries)

