<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="apps/web/public/brand/horizontal-reversed.png">
    <img src="apps/web/public/brand/horizontal-colour.png" alt="Tabayyun تبيُّن" width="320">
  </picture>
</p>

<p align="center"><b>Verify before you build · تبيَّن قبل أن تبني</b></p>

Tabayyun does the first week of an AI project. It interviews the client to find the real problem, checks and
cleans their data, tests whether AI beats a simple rule, and writes a report with a clear answer: Go, No-Go or
Needs more data. It works in Arabic and English.

This is a bootcamp prototype, built in December 2026. The repository and some package names still use the old
project name, `talia`.

## What it does

**AI Project Discovery**

1. **Interview:** an agent asks questions and drafts the problem statement. A person approves it.
2. **Data:** upload CSV, Excel or PDF files and see a quality score with Saudi-specific problems, such as mixed
   Hijri and Gregorian dates, Arabic-Indic digits, region spellings and personal data.
3. **Cleaning and matching:** approve each change, download the script that makes it, and join files that name
   the same place differently.
4. **Feasibility:** models are tested against a simple baseline on later data they have not seen.
5. **Report:** written in both languages. It can't be approved if it has a number that isn't in the evidence.

**Watch Me Work**

Describe a routine task, or add screenshots or a screen recording. Tabayyun finds the steps, estimates the time
you could save, writes a script and tests it. A person approves the result.

There is no login, by design. Share a deployed address only with people who need it.

## Run it with Docker

You need Git and Docker Desktop. The first build can take 10 to 20 minutes.

```bash
git clone https://github.com/Skkinner/Tabayyun.git
cd talia
docker compose up --build
```

Open <http://localhost:3000>. No API key is needed: AI answers come from saved examples and are labelled
**Simulated**.

To stop it, press `Ctrl+C`. Your data is kept. `docker compose down -v` deletes it.

## Try the demos

| Demo | Where | Expected result |
|---|---|---|
| **A:** emergency visits during Hajj | New AI project → Demo A button | Go |
| **B:** copying invoices into Excel | Watch Me Work → Invoice data entry | A tested script to approve |
| **C:** building permit delays | New AI project → Demo C button | No-Go: a simple rule is enough |

## Use a live model

Create `apps/api/.env` with these lines. Never commit this file.

```text
LLM_MODE=live
LLM_PROVIDER=claude
LLM_MODEL=claude-opus-5-5
ANTHROPIC_API_KEY=your-key
```

Then run `docker compose up -d api`. Set a spending limit in the Anthropic Console first. The key stays on the
server and is never sent to the browser. The cost of each call is saved in the `llm_calls` table.

For data that can't leave your servers, the API can use a local Ollama model instead (`LLM_PROVIDER=ollama`).
All settings are in [.env.example](.env.example).

## Develop without Docker

You need Node 20 or newer, pnpm, Python 3.12 and [uv](https://docs.astral.sh/uv/).

**API** (SQLite database, simulated AI):

```bash
cp .env.example apps/api/.env   # skip this if you already have the file
cd apps/api
uv sync --extra modules
uv run uvicorn app.main:app --reload --port 8000
```

The first start can take a minute or two while the AI packages load. API docs: <http://localhost:8000/docs>.

**Website**, in a second terminal from the project folder. Create `apps/web/.env.local`:

```text
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_DATA_SOURCE=api
```

```bash
pnpm install
pnpm dev
```

Without that file, the website runs on sample data and doesn't need the API.

**Checks** (CI runs these on every push):

```bash
pnpm typecheck && pnpm lint && pnpm test && pnpm build
pnpm api:lint && pnpm api:test
```

**Script sandbox.** In Docker Compose, script tests are simulated because the API container has no access to
Docker. To run them for real, start the API as above and build the images first:

```bash
docker build -t talia-sandbox:dev sandbox
docker build -t talia-sandbox-web:dev -f sandbox/web/Dockerfile sandbox
```

## How it is built

```text
Browser → Next.js website → FastAPI → discovery · data · wmw modules
                                    → PostgreSQL, file storage, live events, approvals
                                    → LLM gateway → Claude, Ollama or saved examples
```

| Folder | Contents |
|---|---|
| `apps/web` | Website: Next.js 15, TypeScript, Tailwind |
| `apps/api/app/core` | Database, storage, events, approvals, LLM gateway |
| `apps/api/app/modules` | The three modules: `discovery`, `data`, `wmw` |
| `apps/api/bench` | Benchmarks |
| `sandbox` | Locked-down containers that run generated scripts: no internet, limited memory and time |
| `deploy`, `docker-compose.prod.yml` | Production setup with Caddy and HTTPS |
| `docs` | Guides and results |

Each module uses another module only through its `public.py`.

## Results so far

| Test | Result | Keep in mind |
|---|---|---|
| Go / No-Go decisions | 10 of 10 correct | Mock mode; most cases use generated data ([details](docs/eval-feasibility.md)) |
| Demo A forecast | Average error 91.9 visits, against 128.0 for the baseline | Synthetic data |
| Finding the real need, 5 role-play clients | 3.8 / 5 by a person, 4.43 / 5 by an AI judge | Live model ([details](docs/eval-discovery.md)) |
| Saudi data errors | 100% found and repaired on Demo A | The rules were written for this data ([details](docs/benchmark.md)) |
| Invoice script, 10 invoices | 9 of 10 rows, then 10 of 10 after one repair | One task, real sandbox ([details](docs/eval-wmw.md)) |
| Steps found in 20 public screen recordings | F1 0.48 | Real recordings are much harder than our own ([details](docs/gui-benchmarks.md)) |

**Known limits**

- Hijri dates written as `1445-12-09`, `09/12/1445هـ` or `9 ذو الحجة 1445` are not detected yet.
- Watch Me Work's step accuracy has not been measured with a live model.
- The quality score is a prototype, not NDMO certification.
- Demo data is synthetic. Don't upload real patient or employee data.

## Deploy

Follow the [runbook](docs/runbook.md). It covers the server, HTTPS, the API key, the smoke test, backups and
rollback.

## Team

| Member | Work | More |
|---|---|---|
| Fahad | Team lead: platform, core backend, deployment | [Runbook](docs/runbook.md) |
| Ruba | AI Project Discovery | [Module README](apps/api/app/modules/discovery/README.md) |
| Razan | Data Intelligence | [Module README](apps/api/app/modules/data/README.md) |
| Daniyah | Watch Me Work | [Module README](apps/api/app/modules/wmw/README.md) |
| Nouf | Interface design and visual identity | [Design docs](docs/ui-design/README.md) |

Work on a branch from `develop` and open a pull request. `main` holds releases. Several other files in `docs/`
are still planning notes from the first day.
