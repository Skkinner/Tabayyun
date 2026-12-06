# Time saved: a bootcamp graduate with and without Tali'a (WBS 5.2.6)

**Status: setup ready, not run yet.** The results tables stay empty until both sessions have been done. No number in this file is an estimate.

## Question

How long does a bootcamp graduate take to go from the Demo A client request to a first written diagnostic report, with and without Tali'a? How many of the known issues in the case does each one find?

This is a small, honest study: two people, one task each. It shows what happened in these two sessions. It is not a statistical claim.

## Participants

Two bootcamp graduates who did not build Tali'a and have not seen the Demo A data or answers. If a team member has to take part, write that in the notes, because they already know the answers.

| | Participant A (without Tali'a) | Participant B (with Tali'a) |
|---|---|---|
| Bootcamp and year | | |
| Months of Python / ML work since | | |
| Has used Tali'a before | No | No (10-minute tour before starting) |
| Date of session | | |

## Task (the same for both)

Hand over this brief, word for word:

> You are a forward deployed AI engineer. The Makkah health cluster says: "We want a dashboard to manage emergency departments during Hajj." You can ask the client questions in writing. You also have their file of daily ER visits per hospital (`demo_a_er_visits.csv`). Hand in a short first diagnostic report: what the real problem is, whether AI is worth building, any model result you have, the risks, and the next steps.

**The client.** One person plays the client for both sessions. They answer only from the Demo A answer sheet: the client turns in `apps/api/app/modules/discovery/fixtures/interview.demo_a.json`. If a question isn't covered there, they say "I don't know".

**Participant A (without Tali'a).**
- Asks the client questions in a written chat.
- Uses a Jupyter notebook with pandas and scikit-learn.
- Can use documentation and web search, but no AI assistants.
- Writes the report in any document format.

**Participant B (with Tali'a).**
1. Gets a 10-minute tour of the app.
2. Creates the project with the "Demo A · Hajj ER" button, which fills in the request and links the data file.
3. Copies each of Tali'a's interview questions into the same written chat; the client answers there, and B pastes the answer into Tali'a.
4. B reviews and approves the problem statement, runs the feasibility check, and writes and edits the report.

B can also use a notebook. Tali'a runs in API mode with live Claude.

**Timer.**
- Starts when the brief is handed over.
- Pauses for breaks.
- Stops when the participant says the report is their first version.
- The cap is 2 hours, so both sessions fit in one evening and can run at the same time. If the cap is reached, record 2 hours and "not finished".

## Issue checklist

After both sessions, one person scores both reports against this list. They count an issue when the report states it correctly; a vague mention does not count. Valid issues that are not on the list are written in the notes, but not counted.

1. The real need is a forecast of ER visits to set shift rosters, not a dashboard.
2. The target is ER visits per hospital, 14 days ahead.
3. The file is daily, so it cannot give per-shift forecasts.
4. A forecast of visits is not a roster. A staffing rule (for example, patients per nurse per shift) is needed.
5. Seasonal effects: the Hajj peak in Makkah hospitals (8–13 Dhu al-Hijjah), a different pattern in Madinah, and Ramadan.
6. The Hajj seasons of 1441 and 1442 were very small and are not normal seasons.
7. The model must be tested on a time-ordered split; a random split leaks the future.
8. `staff_on_shift` follows the visits on the same day, so it cannot be used to forecast visits 14 days ahead.
9. The model is compared with the simple rule "same Hijri day last year", and the gain is measured.
10. Patient data cannot leave the ministry, which limits where the model can run.

## Results

| | Participant A (without Tali'a) | Participant B (with Tali'a) |
|---|---|---|
| Hours to first report | | |
| Finished within 2 hours | | |
| Issues found (of 10) | | |
| Which issues (numbers) | | |
| Decision in the report (Go / No-Go / Needs more data) | | |
| Extra valid issues (not counted) | | |

## Notes

- What slowed each participant down:
- Anything that went wrong in the setup:
- Who scored the reports:

## Limits

- One person per condition. The difference between two people can come from the people, not the tool.
- The case is a demo with planted patterns, so it is cleaner than a real client.
- The WBS describes a first-week task. The 2-hour cap measures a compressed first report, not a full week of work.
- Both participants reach the client through the same written chat, so B's time includes relaying Tali'a's questions.
