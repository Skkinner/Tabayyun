# Discovery evaluation

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 2 — AI Discovery & Feasibility | `feature/ai-discovery` | 5.2.2 | Live run recorded |

> **Live run** on 2026-12-05 with `claude-opus-5-5`. Interviewer: `discovery/interview.v1`; clients: `discovery/roleplay_client.v1`; judge: `discovery/judge.v1`. Cost of the run: $2.10.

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
| Makkah Health Cluster | EN | We want an AI dashboard for our emergency departments during Hajj. | Forecast daily ER visits per hospital 14 days ahead so the operations director can set nurse and doctor rosters before the peak days. | 7 | yes | 4.67 | 4.0 |
| مكتب رخص البناء في البلدية | AR | نبغى ذكاء اصطناعي يتنبأ بالرخص اللي بتتأخر. | أغلب التأخير سببه نقص موافقة الدفاع المدني، فالحاجة الحقيقية قاعدة فحص بسيطة عند التقديم وليست نموذج تعلم آلة. | 5 | no | 4.17 | 3.0 |
| سلسلة مخابز ومقاهٍ في الرياض | AR | نبغى شات بوت ذكي لفروعنا. | التنبؤ بالطلب اليومي على كل صنف من المعجنات الطازجة لكل فرع لتقليل الهدر في نهاية اليوم دون أن تنفد الكمية مبكرًا. | 4 | yes | 4.33 | 4.0 |
| Regional water utility customer care | EN | We would like sentiment analysis on our customer complaints. | Automatically route each complaint to the right field team by category so it is resolved faster; customer sentiment is not the decision bei… | 6 | yes | 4.50 | 4.0 |
| جامعة حكومية - عمادة شؤون الطلاب | AR | نبي نتنبأ مين من الطلاب بينسحب. | اكتشاف طلاب السنة الأولى المعرضين للتعثر خلال أول ستة أسابيع ليتواصل معهم المرشدون، والبيانات المتاحة الآن درجات نهاية الفصل فقط فيلزم ربط … | 4 | yes | 4.50 | 4.0 |

**Rubric average (LLM judge):** 4.43 / 5 across 5 clients.

**Human average:** 3.80 / 5 (5 clients, scored by Member 2 (human reviewed)).

- er_hajj: Real need found exactly; the generic example question was asked twice word for word.
- permits_rule: Decision and constraints right, but the cause of delays and the simple-rule answer were missed.
- bakery_waste: Need found in one turn; never asked about data; target says requested, not sold.
- complaint_routing: Pivoted to routing at once; one unnecessary example question.
- student_risk: Decision and attendance-data gap captured; target says withdraw, not at risk of struggling.

### Scores per dimension

| Client | Real need found | Decision is clear | Target is measurable | Only the client's facts | Efficient interview | Client's language | Judge summary |
|---|---|---|---|---|---|---|---|
| er_hajj | 5 | 5 | 5 | 5 | 3 | 5 | The agent quickly moved from the dashboard request to the real need: forecasting daily ER patient counts per hospital 14 days ahead for roster decisions, with … |
| permits_rule | 2 | 5 | 4 | 4 | 5 | 5 | The agent captured the decision, success criteria and constraints accurately and efficiently in Arabic, but never asked what causes the delays. As a result, th… |
| bakery_waste | 4 | 5 | 4 | 3 | 5 | 5 | The agent moved quickly from the chatbot request to the daily per-item, per-branch bake-quantity forecast with clear success criteria. However, businessObjecti… |
| complaint_routing | 4 | 5 | 5 | 4 | 4 | 5 | The agent pivoted from sentiment analysis to complaint routing in the first turn and recorded the right decision, target, constraints and success criteria. The… |
| student_risk | 4 | 5 | 3 | 5 | 5 | 5 | The agent quickly uncovered the early-outreach decision, the weekly six-week cadence and the attendance-data gap, with faithful fields. The target variable is … |

## Report grounding check

Every number in each generated report is compared with the evidence bundle (`services/grounding.py`).

| Report | Language | Numbers checked | Grounded | Grounded % | Passed | Written by |
|---|---|---|---|---|---|---|
| Demo A | EN | 101 | 101 | 100.0% | yes | Claude |
| Demo A | AR | 100 | 100 | 100.0% | yes | Claude |
| Demo C | EN | 49 | 49 | 100.0% | yes | Claude |
| Demo C | AR | 44 | 44 | 100.0% | yes | Claude |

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
