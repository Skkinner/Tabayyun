# QA — Tabayyun UI redesign

Mon 7 Dec 2026 · branch `feature/tabayyun-ui-design`. Mock mode unless noted.

| Check | Result | Notes |
|---|---|---|
| Typecheck, lint | Pass | `pnpm typecheck && pnpm lint` |
| Unit tests | Pass (no new failures) | 576/579. The 3 failures are the ones recorded in [audit.md](audit.md) before the redesign (`interview.test.tsx`). They are timing-sensitive: one run showed 2. |
| Production build | Pass | `pnpm build` |
| Every route, EN and AR, light and dark | Pass | 20 routes. Screenshots: EN light at 1280 and 375 px for all routes, AR dark at 1280 px for landing, dashboard and interview, AR dark at 375 px measured. |
| No page-level horizontal scroll at 1280 / 1024 / 768 / 375 | Pass | 143/143 checks (`screenshots/after/report.txt`). The first run found 6 failures, on `/automations` and integration at 375 and 768 px: a table's sr-only header text escaped its scroll container. Fixed in `globals.css`. |
| Keyboard focus visible: shell, form, dialog | Pass | Sidebar link, New project input, and the Delete project dialog all show a focus ring. |
| Reduced motion | Pass | With `prefers-reduced-motion: reduce`, the main content animation duration is 0.01 ms. |
| Old palette removed | Pass | `grep -ri "0E6B5A\|5CC9B0\|DCEFE9" apps/web/src` → nothing |
| Report print (EN, AR) | Pass | A4 PDF, 5 pages each. Prints white with Ink text in every theme, with the brand dividers and no sidebar. |
| Demo A (mock) | Pass | Every page in the path loads. An interview turn adds the user and agent messages. The report switches to Arabic (RTL). |
| Demo B (mock) | Pass | WMW input, analysis (6 steps, conflict warning shown), lab and results all load. |
| Demo C (mock) | Pass | The feasibility scenario switch shows No-Go, Needs more data and Go. |
| API mode | Pass | Production build plus local API (`LLM_MODE=mock`). The dashboard loads, a project is created, and one interview turn works. 13 API calls, all 2xx, no page errors. The web app must run on port 3000, because the API's `CORS_ORIGINS` only allows that origin. |
| No backend or logic changes | Pass | `git diff --stat 3dbb51f..HEAD -- apps/api apps/web/src/contracts apps/web/src/lib '*services*' '*hooks*' '*store*' '*mocks*' '**/package.json' pnpm-lock.yaml` → empty |
| Contrast | Pass | All token text pairs pass WCAG AA (`styles/tests/tokens.test.ts`) |
