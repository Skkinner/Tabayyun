# Discovery fixtures

Single source for MOCK mode and tests. A copy lives in `apps/web/src/features/discovery/mocks/fixtures/`. Run `python -m app.modules.discovery.sync_fixtures` after any change; a pytest test fails if the copies differ.

| File | Type | Used by |
|---|---|---|
| `interview_script.json` | question plan EN/AR, Demo A/C suggested answers, vague markers, AI-task keywords, recommendations | scripted interviewer (Python and TypeScript) |
| `interview.demo_a.json`, `interview.demo_c.json` | recorded transcript (EN): InterviewMessage[] plus the final ProblemStatement | tests, web mocks |
| `interview.demo_a.ar.json`, `interview.demo_c.ar.json` | the same in Arabic | tests, web mocks |
| `problem.demo_a.json`, `problem.demo_c.json` | ProblemStatement | tests, web mocks |
| `feasibility.go.json`, `feasibility.no_go.json`, `feasibility.needs_more_data.json` | FeasibilityResult | feasibility route until 2.5.1 |
| `report.en.json`, `report.ar.json` | DiagnosticReport (Demo A) | report route until 2.6.1 |
| `report.demo_c.en.json` | DiagnosticReport (Demo C, No-Go) | report route until 2.6.1 |
| `projects.json` | Demo A and Demo C projects | in-memory project repository |
| `new_project_prefill.json` | Demo A/C form values EN/AR | /projects/new prefill buttons |
| `summary.json` | ModuleSummary | dashboard mock |
| `llm/interview.json` | recorded Claude answers for route discovery/interview (Demo A, with one vague answer and one invented field) | pytest, stub replay |
| `llm/interview_summary.json` | recorded Claude summary | pytest, stub replay |

The transcripts are re-recorded from the scripted engine. All data is synthetic.
