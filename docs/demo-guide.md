# Demo guide

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.5.2 | Skeleton documentation — implementation not started |

Inputs are fixtures the team creates; outputs (metrics, steps, savings) are computed live. Numbers below are the expected shape, not results.

## Demo A · Hajj emergency department planning (M2 + M3)

- Initial request: "We want a dashboard to manage emergency departments during Hajj."
- Discovered need: forecast ER visits per hospital per shift 14 days ahead during Hajj, to support staffing decisions.
- Important distinction: Tali'a forecasts patient demand. Turning demand into a staffing number needs validated staffing rules the client must supply — the report lists this as missing information.
- Datasets (M3): `er_visits_raw.csv` (3,412 rows), `hospital_directory.csv` (46 hospitals), `hajj_stats.csv` (5 seasons 1441–1445), `staff_shifts.csv`.
- Messy examples: Hijri date `1445/12/09`; Arabic region + Arabic-Indic digits `مكة المكرمة` / `١٣٠٢`; day-first `16/6/2024` with `Makka`, `KAH - Makkah`, `-`; aggregate row `المجموع`; possible duplicate; ambiguous `0` staff.
- Expected: naive seasonal vs linear vs gradient boosting MAE on a time-ordered holdout → Go for demand forecasting if the best model clearly beats naive; staffing stays rule-based.
- Path: landing → dashboard → new project → interview → problem approval → data → quality → cleaning → integration → feasibility → report (EN and AR).

## Demo B · invoice processing automation (M4)

- Task: "Every day, an employee receives PDF invoices and manually copies the invoice date, invoice number, and total amount into Excel."
- Text only: tools Outlook, Adobe Reader, Excel; 120 invoices/day; ~25 s each.
- Screenshots (5): Outlook attachment list · invoice PDF open · invoice number selected · Excel row 17 · Excel with pasted total.
- Recording: `invoice_routine.mp4`, 5:02, 1920×1080, 14 keyframes, 11 repeats of a 6-step loop.
- Combined: text says 120/day; recording shows 11 in 5 min → conflict warning.
- Calculator: 25 s × 120 × 5 days ÷ 3600 = 4.17 h/week manual (estimate).
- Sandbox: script runs on 10 sample invoices; output compared with expected Excel (target ≥ 9/10 rows); one automatic repair attempt.
- Run all 7 input combinations C1–C7.

## Demo C · AI No-Go (M2)

- Client: municipal permits office. Request: "Use AI to predict which building permits will be delayed."
- Findings: 4 months of history (≈ 380 permits); delays caused almost entirely by a fixed rule (missing civil-defense approval → 21-day hold); no "delayed" target column.
- Decision: No-Go for ML now. Recommend (1) a deterministic rule flagging permits missing civil-defense approval, (2) an automation emailing the applicant, (3) collect 12+ months with a defined delayed field, then reassess.
- A second variant returns Needs more data.

## Fallback

If a live service fails during the demo, switch that module to MOCK mode (outputs labelled Simulated) or recorded responses (risks R04, R11).

