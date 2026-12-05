# Interview role-play evaluation (WBS 5.2.2)

Five role-play clients ask for something vague and hide a real need. The Discovery interview has to uncover it; a judge then scores the result on six dimensions (1 to 5), and a human scores the same transcripts. Results go to `docs/eval-discovery.md`.

| File | What it holds |
|---|---|
| `clients.json` | The 5 clients: language, project, persona, surface request, hidden need, hidden-need keywords and the facts they can give (one per interview topic). |
| `rubric.json` | The six rubric dimensions with what a 1 and a 5 look like. |
| `human_scores.json` | Your 1 to 5 score and a note per client. Fill it after reading the transcripts. |
| `run.py` | The runner. |
| `results/mock.json`, `results/live.json` | The last run in each mode, with full transcripts and scores. |

## Run

```
cd apps/api
uv run python -m app.modules.discovery.tests.eval_interview.run          # mock: scripted interviewer, scripted clients, rule-based judge
uv run python -m app.modules.discovery.tests.eval_interview.run --live   # Claude interviews, Claude plays the clients, Claude judges
uv run python -m app.modules.discovery.tests.eval_interview.run --doc-only
```

- `--live` needs `LLM_MODE=live` and `ANTHROPIC_API_KEY` in `apps/api/.env` (budget about $2-3: roughly 90 short calls plus 4 report drafts).
- `--clients=er_hajj,bakery_waste` runs only those clients; `--skip-reports` skips the report grounding pass.
- Every run uses a temporary database, so the app's own data is untouched.

## Human scoring

1. Open `results/live.json` and read each client's `transcript` and final `problem`.
2. Compare them with the client's `hiddenNeed` and the rubric.
3. Put one overall score (1 to 5) and a short note per client in `human_scores.json`, and your name in `scorer`.
4. Run `--doc-only` to rebuild `docs/eval-discovery.md` with the human average next to the judge's.

Prompts used now: `discovery/interview_turn.v1` (interviewer), `discovery/roleplay_client.v1` (clients), `discovery/judge.v2` (judge). Each run records its prompt versions in the results file; the first live run used `interview.v1` and `judge.v1`.
