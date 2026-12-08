# Watch Me Work evaluation (WBS 5.4.2)

Owner: Member 4. Results and their limits: [docs/eval-wmw.md](../../../../../../../docs/eval-wmw.md).

| File | What it does |
|---|---|
| `routines.py` | 10 synthetic routine recordings + labels (written before any scan) |
| `scoring.py` | boundary P/R/F1 (±1 s), loop check, step accuracy (app + word overlap, order), helpers |
| `run_eval.py` | runs video, analysis (7 combinations) and sandbox script parts; prints tables; writes `results.json` |
| `../test_eval.py` | unit tests for the scoring + the video numbers as a CI regression gate |

```bash
cd apps/api
.venv/Scripts/python.exe -m app.modules.wmw.tests.eval.run_eval              # mock analysis
LLM_MODE=live .venv/Scripts/python.exe -m app.modules.wmw.tests.eval.run_eval # with a model key
```

## Labelling guide

- One label per step: the application on screen and what the user does, in a short sentence
  starting with a verb ("Copy the invoice number").
- A step starts at the first frame of its screen and ends when the next step's screen appears.
- Loops are counted only when every step of the iteration is present; an unfinished last
  iteration is labelled `loop = -1`; anything before the routine is `loop = 0`.
- Labels are written before the agent or the video pipeline runs, and never edited after
  seeing the output.

## Scoring

- **Boundaries:** predicted screen changes vs labelled step starts, one-to-one within ±1 s.
- **Loop:** correct when loop length and full repetitions both match (no loop for one-off tasks).
- **Steps:** a predicted step matches a labelled one when the application matches and the
  descriptions share ≥ 30 % of their words (stop words removed; Arabic supported).
- **Script success:** the sandbox run passes (≥ 90 % of expected rows match), before and after
  the single automatic repair.
