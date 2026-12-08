# End-to-end QA log

| Owner | WBS | Status |
|---|---|---|
| Member 1 (Fahad) | 5.1.2 | Filled in on 9 Dec 2026 |

**Setup:** the production Docker Compose stack on the team lead's laptop, with the live Claude model. It is not a
server. Pages were also opened through the Vercel site and a Cloudflare tunnel. All demo data is synthetic.

## Demo results

| Demo | Language | Run | Result |
|---|---|---|---|
| A: Hajj emergency visits | English | 8 Dec, live | Interview to approved report. **Go**: average error 91.9 visits against 127.97 for the baseline |
| A: Hajj emergency visits | Arabic | 8 Dec, live, filmed | Same decision and numbers. Data quality 91 → 99.8, 16 hospital names linked, all 107 report numbers match the evidence |
| B: invoices to Excel | English | 7 Dec, live analysis | Text, 5 screenshots and a recording, to an approved script. **The script test was simulated** |
| B: invoices to Excel | Arabic | 8 Dec, live analysis, filmed | Same inputs, loop found 11 times. Nine steps came back in English and were translated by hand (bug 7). **The script test was simulated** |
| C: building permits | Arabic | 8 and 9 Dec, live | Interview to written report. **No-Go**: a simple rule explains all 119 permits on hold. All 63 report numbers match |
| C: building permits | English | 8 and 9 Dec, live | Feasibility and report only, from the Arabic interview. **No-Go**. All 60 report numbers match |

The English interview for Demo C was not run with the live model.

## Other checks

| Check | Result |
|---|---|
| Main pages, English on desktop and Arabic at phone width, on the laptop and on Vercel | All load, no errors, nothing wider than the screen |
| Dashboard tiles | Show the real projects, reviews and workflows |
| Agent activity drawer scopes | Automated tests only, not checked by hand |
| Keys and `.env` files in the Git history | None found |
| Report time | 155 s (Demo A) and 109 s (Demo C) for both languages |

## Bugs

P0 blocks a demo, P1 gives a wrong or confusing result, P2 is minor. No P0 bug is open.

| # | Found | Demo | Language | Description | Severity | Owner | Status |
|---|---|---|---|---|---|---|---|
| 1 | 8 Dec | C | Both | "Skip this step" failed for files without a hospital column | P0 | M3 | Fixed, #19 |
| 2 | 8 Dec | A | Both | Writing the report trained the models again for each language | P1 | M2 | Fixed, #19 |
| 3 | 8 Dec | A | Both | Clicking again started a second paid report | P1 | M2 | Fixed, #19 |
| 4 | 8 Dec | All | Both | The home page said work stays in the browser | P1 | M1 | Fixed, #21 |
| 5 | 8 Dec | All | English | README: wrong folder name after cloning | P1 | M1 | Fixed, #21 |
| 6 | 8 Dec | C | Both | After an API restart, feasibility uses the demo file instead of an uploaded file that needed no cleaning, until the cleaning page is opened | P1 | M3 | Open |
| 7 | 8 Dec | B | Arabic | Steps found in screenshots and recordings are written in English | P1 | M4 | Open |
| 8 | 8 Dec | B | Arabic | The message about conflicting inputs is in English | P2 | M4 | Open |
| 9 | 8 Dec | A | Both | The feasibility page shows the old product name. In Arabic, three notes are in English | P2 | M2 | Open |
| 10 | 8 Dec | A | Arabic | When training is very slow (12 minutes on low battery), the feasibility page shows an error. Reloading shows the saved result | P2 | M2 | Open |
| 11 | 8 Dec | All | Both | Live activity does not update through a Cloudflare quick tunnel | P2 | M1 | Known limit; works on the laptop |
| 12 | 8 Dec | None | None | Two "newest first" tests sometimes fail on Windows; they pass in CI | P2 | M1 | Open |
