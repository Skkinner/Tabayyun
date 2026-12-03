# features/discovery

Frontend half of the Member 2 slice. Pages in `src/app/projects/...` stay thin and import only from `index.ts`.

## Structure

- `components/new-project/`: `NewProjectForm` (validation EN/AR), `DemoPrefillButton`, `NewProjectScreen` (wires the form to `useCreateProject` and opens the interview).
- `components/interview/`: `ChatPanel`, `SuggestedAnswers`, `InterviewProgress`, `LiveProblemPanel`, `MissingInfoList`, `InterviewScreen` (wires them to `useInterview`).
- `components/problem/`:
  - `EditableField`: inline edit with save/cancel.
  - `ListEditor`.
  - `ProblemStatementEditor`.
  - `ProblemApprovalGate`.
  - `VersionBadge`.
  - `ProblemScreen`: wires them to `useProblemStatement` and confirms before creating a new version after approval.
- `components/feasibility/` (2.5.3): `FeasibilityScreen` composes `DecisionCard`, `ReadinessChecklist` (six criteria with notes), `RuleAlternativeCard` (always visible), `ModelComparisonChart` (Recharts bars, mirrored in Arabic), `MetricsTable` (MAE/MAPE or F1 with the difference from the baseline), `NextSteps` (limitations, including the demand-vs-staffing caveat, and next steps) and `ScenarioSwitch` (mock mode only). In API mode the page shows a "Run again" button, a loading message for the first model run, and an "approve the problem statement first" state.
- `components/report/ReportPreview.tsx`: fixture preview so the route works (2.1.2). The other report files are placeholders for 2.6.2.
- `lib/model-metrics.ts`: turns `ModelEvaluation[]` into one row per model and marks the baseline and the best model.
- `components/shared/`: `AiBadge`, loading/empty/error blocks and class names. Swap for M1's shared components after release 0.3.
- `hooks/`:
  - `useInterview`, `useProblemStatement`, `useFeasibility`, `useReport`: return `{ data, status, error, actions }` and ignore late results after unmount. `useFeasibility` sends the page language, re-runs with `refresh`, switches mock scenarios and marks the feasibility stage done.
  - `useProject`, `useCreateProject`.
- `services/`:
  - `discovery.service.ts`: interface and the mock/api switch.
  - `discovery.api.ts`: calls the backend.
  - `discovery.mock.ts`: runs `scripted-interviewer.ts` in the browser.
  - All three return `ApiResponse` envelopes and never throw.
  - `project-repository.ts` is used until M1's `lib/project-repository.ts` exists.
- `store/interview.store.ts`: Zustand session state (messages, draft problem, progress, highlighted fields). Reset on every visit.
- `lib/`: field rules, project stage changes, date formatting.
- `mocks/`: typed imports of the shared JSON fixtures.
- `messages/`: `discovery` namespace, identical keys in `en.json` and `ar.json`.

## Configuration

```
NEXT_PUBLIC_DATA_SOURCE_DISCOVERY=mock|api   (falls back to NEXT_PUBLIC_DATA_SOURCE, default mock)
NEXT_PUBLIC_DATA_SOURCE_PLATFORM=mock|api    (project repository)
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

Variable names will follow M1's decision on open question Q07.

## Tests

```
pnpm vitest run src/features/discovery
```

Industry options on /projects/new (Q28, owner M2): healthcare, government, finance, retail, energy, education, transport, other.
