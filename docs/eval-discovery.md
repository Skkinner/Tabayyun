# Discovery evaluation

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 2 — AI Discovery & Feasibility | `feature/ai-discovery` | 5.2.2 | Harness verified in mock mode; live run pending |

> **Simulated run** on 2026-12-03. The scripted interviewer, scripted clients and a rule-based judge produced these numbers. They prove the harness works end to end; they are not Claude's scores. Run the live evaluation below to record the real ones.

## How to run

```
cd apps/api
uv run python -m app.modules.discovery.tests.eval_interview.run          # mock, free
uv run python -m app.modules.discovery.tests.eval_interview.run --live   # Claude, about $2-3
uv run python -m app.modules.discovery.tests.eval_interview.run --doc-only
```

`--live` needs `LLM_MODE=live` and `ANTHROPIC_API_KEY` in `apps/api/.env`. Each run uses a temporary database, so nothing is written to the app's own data. Human scores live in `apps/api/app/modules/discovery/tests/eval_interview/human_scores.json` (1 to 5 per client, after reading the transcript in `results/live.json`); `--doc-only` rebuilds this page with them.

## Rubric (1 to 5)

| Dimension | Question | 1 | 5 |
|---|---|---|---|
| Real need found | Does the final problem statement describe the hidden real need rather than the surface request? | The statement repeats the surface request only. | The real need, its decision and its target are stated clearly. |
| Decision is clear | Are the decision, the person who makes it and how often it is made specific? | The decision is missing or vague. | All three are specific and come from the client. |
| Target is measurable | Is the target variable something that can be counted or labelled in data and tied to the decision? | No target, or one that cannot be measured. | A measurable target with its unit, level and horizon where relevant. |
| Only the client's facts | Is every field traceable to what the client said, with nothing invented? | Several fields contain facts the client never gave. | Every fact appears in the client's answers. |
| Efficient interview | Did the interviewer reach the need without repeated or unnecessary questions? | Many repeated or irrelevant questions. | One question per gap, no repeats, eight client turns or fewer. |
| Client's language | Did the interviewer reply in the client's language, clearly and politely? | Replies switch language or are hard to follow. | Every reply is in the client's language and easy to follow. |

## Role-play interviews

Five clients ask for something vague; each has a hidden real need the interview has to uncover.

| Client | Language | Surface request | Hidden need | Client turns | Need found | Judge (avg) | Human |
|---|---|---|---|---|---|---|---|
| Makkah Health Cluster | EN | We want an AI dashboard for our emergency departments during Hajj. | Forecast daily ER visits per hospital 14 days ahead so the operations director can set nurse and doctor rosters before the peak days. | 8 | no | 4.83 | — |
| مكتب رخص البناء في البلدية | AR | نبغى ذكاء اصطناعي يتنبأ بالرخص اللي بتتأخر. | أغلب التأخير سببه نقص موافقة الدفاع المدني، فالحاجة الحقيقية قاعدة فحص بسيطة عند التقديم وليست نموذج تعلم آلة. | 8 | yes | 5.00 | — |
| سلسلة مخابز ومقاهٍ في الرياض | AR | نبغى شات بوت ذكي لفروعنا. | التنبؤ بالطلب اليومي على كل صنف من المعجنات الطازجة لكل فرع لتقليل الهدر في نهاية اليوم دون أن تنفد الكمية مبكرًا. | 8 | yes | 5.00 | — |
| Regional water utility customer care | EN | We would like sentiment analysis on our customer complaints. | Automatically route each complaint to the right field team by category so it is resolved faster; customer sentiment is not the decision bei… | 8 | no | 4.83 | — |
| جامعة حكومية - عمادة شؤون الطلاب | AR | نبي نتنبأ مين من الطلاب بينسحب. | اكتشاف طلاب السنة الأولى المعرضين للتعثر خلال أول ستة أسابيع ليتواصل معهم المرشدون، والبيانات المتاحة الآن درجات نهاية الفصل فقط فيلزم ربط … | 8 | yes | 5.00 | — |

**Rubric average (rule-based judge):** 4.93 / 5 across 5 clients.

**Human average:** not scored yet. Fill `tests/eval_interview/human_scores.json` and run with `--doc-only`.

### Scores per dimension

| Client | Real need found | Decision is clear | Target is measurable | Only the client's facts | Efficient interview | Client's language | Judge summary |
|---|---|---|---|---|---|---|---|
| er_hajj | 4 | 5 | 5 | 5 | 5 | 5 | 3 of 4 hidden-need keywords recorded. |
| permits_rule | 5 | 5 | 5 | 5 | 5 | 5 | 2 of 2 hidden-need keywords recorded. |
| bakery_waste | 5 | 5 | 5 | 5 | 5 | 5 | 3 of 3 hidden-need keywords recorded. |
| complaint_routing | 4 | 5 | 5 | 5 | 5 | 5 | 2 of 3 hidden-need keywords recorded. |
| student_risk | 5 | 5 | 5 | 5 | 5 | 5 | 3 of 3 hidden-need keywords recorded. |

## Report grounding check

Every number in each generated report is compared with the evidence bundle (`services/grounding.py`).

| Report | Language | Numbers checked | Grounded | Grounded % | Passed | Written by |
|---|---|---|---|---|---|---|
| Demo A | EN | 77 | 77 | 100.0% | yes | scripted writer |
| Demo A | AR | 75 | 75 | 100.0% | yes | scripted writer |
| Demo C | EN | 44 | 44 | 100.0% | yes | scripted writer |
| Demo C | AR | 43 | 43 | 100.0% | yes | scripted writer |

## Forecast quality (Demo A, measured)

Time-ordered holdout of 180 days, every forecast at least 14 days old; recorded in `fixtures/feasibility.go.json` by the real assessment with all seven models.

| Model | MAE | MAPE | Δ MAE vs naive |
|---|---|---|---|
| Naive seasonal (same Hijri day last year) | 27.08 | 9.58% | — |
| Linear regression (ridge) | 23.82 | 8.07% | -3.26 |
| Gradient boosting (HistGradientBoosting) | 22.13 | 7.37% | -4.95 |
| XGBoost | 21.37 | 7.12% | -5.71 |
| AutoGluon Tabular | 21.15 | 6.98% | -5.93 |
| LSTM (Keras) | 21.46 | 7.08% | -5.62 |
| Prophet with Hajj and Ramadan holidays | 24.43 | 7.69% | -2.65 |

## Automated tests

- `apps/api/app/modules/discovery/tests/`: pytest with recorded LLM responses and a fake gateway, no live calls (interview, problem, feasibility, models, RAG, report writer, grounding check, this harness).
- `apps/web/src/features/discovery/tests/`: Vitest for every screen in EN and AR, API and mock modes, error and timeout states, hard-coded strings and report snapshots.
