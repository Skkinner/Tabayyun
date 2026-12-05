# data-intelligence (frontend · Member 3)

Pages: `/projects/[id]/data`, `/quality`, `/cleaning`, `/integration` (thin files in `src/app`).
Everything else lives here; other code imports only from `index.ts`.

- `services/` · `data.service.ts` picks `data.mock.ts` (fixtures, origin "simulated") or `data.api.ts`
  from the data-source switch `dataSource("data")` in `lib/api.ts` (env `NEXT_PUBLIC_DATA_SOURCE_DATA=api`). API calls go through `apiFetch` / `apiUpload` (base URL `NEXT_PUBLIC_API_BASE_URL`).
- `mocks/` · generated from the backend fixtures (single source).
- `components/<page>/` · one folder per page. `hooks/` · data hooks. `messages/` · `data` namespace, en + ar.
- `tests/` · Vitest.

Status Day 1: Data sources page (upload, validation, file cards, columns preview) in mock mode;
the other three pages are skeletons. Module README completed in WBS 5.3.3.
