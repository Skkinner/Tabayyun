# UI audit (before redesign)

Mon 7 Dec 2026 · branch `feature/tabayyun-ui-design` after merging `origin/feature/deploy`. Screenshots in
`screenshots/before/` (1280 px, EN light; AR dark for landing, dashboard, interview; mock mode).

## Baseline
- typecheck: pass · lint: pass · tests: 526/529. The 3 failures were there before the redesign,
  all in `features/discovery/tests/interview.test.tsx` (Demo A run, resume after reload, retry on AI failure):
  one 5 s timeout and two text lookups failing. They fail before any UI change.

## Findings (all pages)
- Identity is the placeholder "Tali'a" in green; logo is a letter tile; display font is Bricolage
  (not in the brand guide).
- Sidebar: flat list with no grouping, and the active item is a pale green block. The sidebar background
  stops at the viewport height on long pages.
- Cards: same weight everywhere, with no card header convention, so the dashboard has little hierarchy.
- "Simulated" badges appear on every card, which is visually loud. They're required by the product,
  so they stay but get a quieter style.
- Primary green on pale green-grey reads as healthcare. The guide's Ink/Copper/Paper is not used.
- No brand graphic language (dots, baseline, divider, pattern).

## Per page
| Page | Finding |
|---|---|
| Landing | Generic hero; no logo; no pattern. |
| Dashboard | 4 metric cards, then lists; activity is a long flat list. |
| Projects, Settings | Functional; restyle with the shared components only. |
| New project, Problem | Long single-column forms; fine after the token change. |
| Interview | Agent and user bubbles are hard to tell apart; the send button is disabled-looking pale green. |
| Feasibility | Decision is shown by colour mainly; needs icon and label emphasis. |
| Report | Plain sections; a good place for the brand divider. |
| Data sources / Quality / Cleaning / Integration | Dense tables; state chips rely on colour. |
| Watch Me Work (all) | Workspace cards fine; analysis step list could use the baseline/dot language. |
| Agent drawer | Flat list; becomes a timeline. |

## Outside M5 scope (recorded, not changed)
- Old product name in mock fixtures, backend prompts and generated report/script text.
- The 3 failing interview tests above.
