# GUI benchmarks (subsets)

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 4 — Watch Me Work | `feature/watch-me-work` | 5.4.5 (P1) | Run on Sat 5 Dec 2026. GUI-World video scan measured; the model parts are waiting for an API key |

These tests check Watch Me Work on public data recorded by other people. Our own tests use
synthetic recordings (see [eval-wmw.md](eval-wmw.md)). Re-run with:

```bash
cd apps/api
python -m bench.gui.run_gui --suite guiworld             # no model needed (~10 min, 180 MB of video)
LLM_MODE=live python -m bench.gui.run_gui --suite all    # with the gateway key
```

Task ids are in `apps/api/bench/gui/subsets/`, scores per task in
`apps/api/bench/gui/results/`. Each subset was picked once with a fixed seed (545). The
datasets are downloaded to `~/.cache/talia-bench` and never committed. Only the data is
downloaded; no dataset code (such as OmniACT's `eval.py`) is run. Generated pyautogui code is
parsed, never executed.

## Summary

| Suite | Tasks | Metric | Score |
|---|---|---|---|
| GUI-World `software`, video scan: **product setting** (1 fps, screens ≥ 1 s) | 20 videos, 109 actions | actions found (recall) / changes that are actions (precision) / F1 | **0.37 / 0.69 / 0.48** |
| GUI-World, diagnostic: 2 fps, screens ≥ 1 s | same | same | 0.38 / 0.71 / 0.49 |
| GUI-World, diagnostic: 2 fps, screens ≥ 0.5 s | same | same | 0.58 / 0.61 / 0.59 |
| GUI-World, diagnostic: 2 fps, no short-screen rule | same | same | 0.83 / 0.33 / 0.47 |
| GUI-World step descriptions (analysis agent) | 20 videos | sub-goal match | pending: model key |
| VideoGUI middle-level planning | 10 sub-tasks | action-list F1 | pending: model key |
| OmniACT desktop, pyautogui | 20 tasks (test split) | sequence match, action score (simplified) | pending: model key (scorer self-check passes) |
| Mind2Web form flows | 10 tasks (train split) | action-list F1 | pending: model key |
| OSWorld | — | — | future work: needs virtual machines (P2) |

## 1. GUI-World: finding steps in real recordings

**Data.** [ONE-Lab/GUI-World](https://huggingface.co/datasets/ONE-Lab/GUI-World) (CC BY 4.0),
benchmark split, `software` part (desktop apps on Windows and macOS). The subset has 20
single-app videos with 3–12 labelled actions each, 8–33 s long. Each labelled keyframe is the
frame where the user acts (click, type, scroll), with a sub-goal such as "Enter the new project
name."

**Scoring.** We run the same video scan the product uses (`services/video.scan_video`, no
model). A labelled action is found when the scan starts a new screen between 1 s before and 2 s
after it. Matching is one-to-one, and the screen changes after the action, hence the uneven
window.

- **Recall:** the share of actions found.
- **Precision:** the share of screen changes that belong to an action.

**Result.** With the product setting, the scan finds **37 %** of the actions, and **69 %** of
the changes it reports are real actions.

| Video | App | s | Actions | Product: matched / changes | Diagnostic 2 fps, ≥ 0.5 s: matched / changes |
|---|---|---|---|---|---|
| software/155.mp4 | Notion | 17.0 | 6 | 3 / 4 | 6 / 8 |
| software/173.mp4 | Atom | 16.2 | 4 | 2 / 2 | 2 / 2 |
| software/181.mp4 | Android Studio | 9.9 | 3 | 2 / 3 | 2 / 3 |
| software/271.mp4 | Eclipse | 10.9 | 7 | 2 / 2 | 3 / 3 |
| software/272.mp4 | macOS System | 11.8 | 4 | 3 / 3 | 4 / 4 |
| software/281.mp4 | RStudio | 11.9 | 3 | 1 / 1 | 3 / 3 |
| software/282.mp4 | RStudio | 8.5 | 3 | 1 / 1 | 3 / 3 |
| software/342.mp4 | Logisim | 18.1 | 8 | 2 / 2 | 1 / 2 |
| software/351.mp4 | MATLAB | 31.3 | 3 | 1 / 6 | 2 / 12 |
| software/367.mp4 | Zoom | 11.2 | 6 | 2 / 2 | 4 / 4 |
| software/3206.mp4 | Kahoot! | 10.6 | 5 | 0 / 0 | 0 / 0 |
| software/3354.mp4 | Photoshop | 19.9 | 8 | 0 / 0 | 1 / 1 |
| software/3658.mp4 | Facebook | 20.0 | 6 | 4 / 4 | 5 / 7 |
| software/3705.mp4 | Scratch | 12.5 | 7 | 3 / 3 | 6 / 7 |
| software/3844.mp4 | Stellarium | 11.8 | 4 | 0 / 0 | 0 / 0 |
| software/4019.mp4 | MATLAB | 30.5 | 6 | 2 / 4 | 3 / 8 |
| software/4095.mp4 | Stack Overflow | 27.2 | 5 | 3 / 6 | 4 / 9 |
| software/4098.mp4 | SAP | 33.4 | 9 | 5 / 8 | 6 / 15 |
| software/4118.mp4 | GSMArena | 33.0 | 8 | 3 / 6 | 7 / 12 |
| software/4462.mp4 | Windows | 24.7 | 4 | 1 / 1 | 1 / 1 |

**Why so many are missed.** The diagnostic rows show the cause, and it is not the sampling rate:

1. **The short-screen rule** (a screen seen ≤ 1 s is a transition and joins the next one,
   added in 5.4.2 for flashing menus) hides most actions in these clips. Actions come quickly:
   the median gap between two labelled actions is 2.25 s, and 44 % of gaps are 2 s or less,
   so real steps look like transitions. Without the rule, recall rises to 0.83, but the
   scan then also reports animations and redraws (precision 0.33).
2. **Screens that never stand still.** In Kahoot!, Photoshop and Stellarium, the screen keeps
   moving (animations, a live canvas, a sky view), so every screen is short and the rule folds
   them all into one: 0 changes. Without the rule, the scan finds 16 of their 17 actions but
   reports 69 changes.
3. Sampling 2 fps instead of 1 fps barely helps (0.37 → 0.38).

**What we did not do.** The product setting was not changed. Picking a setting on these 20
videos would be tuning on the test set, and the routines Watch Me Work is built for (Demo B,
invoices: one screen per step for several seconds) behave differently from these short,
dense clips. The 0.5 s setting has the best F1 here (0.59); it should be checked on new
recordings before it is adopted. The analysis agent also reads the keyframes it gets plus the
user's text, so a missed screen change is not always a missed step. That part (step
descriptions vs sub-goals) needs the model key.

## 2. Model suites (ready, waiting for the key)

Each suite has its task ids, data loader, prompt, scorer and live path. With
`LLM_MODE=live`, the runner calls Claude through the gateway (`app.core.llm`). Without a key,
it records the task ids with status `pending`. It does not report mock fixtures as scores.

| Suite | Input to the model | Prompt | Scoring |
|---|---|---|---|
| [VideoGUI Mid-Plan](https://huggingface.co/datasets/VideoGUI/VideoGUI-Mid-Plan) | sub-task + screenshots before and after | `wmw/gui_plan.v1` | in-order word-overlap match of actions → F1. VideoGUI's own score uses a GPT-4 judge, so numbers are not comparable with the paper |
| [OmniACT](https://huggingface.co/datasets/Writer/omniact) (MIT) | screenshot + request | `wmw/gui_action.v1` | calls parsed with `ast`. Sequence match (same functions in order) and action score (click within 40 px, text and keys equal). Simplified: the official metric uses element boxes |
| [Mind2Web](https://huggingface.co/datasets/osunlp/Mind2Web) (CC BY 4.0) | website + task (no HTML) | `wmw/gui_webflow.v1` | operation equal and element + value word overlap → F1. A planning score, not Mind2Web's element accuracy |

**Caveats to keep when the numbers come in.**

- Mind2Web uses the train split because the test split is password-protected to keep it out of
  training data, so a model may have seen these tasks.
- VideoGUI states no licence, so only its ids and app names are stored in the repository.
- The OmniACT scorer was checked on the 20 gold scripts: each scores 1.0 against itself
  (`scorerSelfCheck: true`). A fake model run on cached data exercised every live path.

## Dependencies and ownership

- Reading the VideoGUI parquet file needs `pyarrow`. It is installed only in my local
  environment; adding a `bench` extra is an integration request for Member 1. Everything else
  uses existing dependencies (OpenCV for video).
- `bench/gui/**` is Member 4's under WBS 5.4.5. `bench/**` overall is Member 3's (open question
  Q10). Nothing outside `bench/gui/` was changed.
