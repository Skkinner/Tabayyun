# Deployment

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.5.1 | Skeleton documentation — implementation not started |

## Target

One small Linux VM (2 vCPU, 4–8 GB RAM) with Docker Compose (web, api, db, worker, sandbox image) behind Caddy (HTTPS). Secrets in the server `.env`. Tag `v1.0.0`.

## Timeline

- Sat 5 Dec 18:00 — staging dry-run: compose on the VM with develop + current branches; sandbox image builds on the VM.
- Sun 6 Dec 20:00 — staging deploy of develop; Demos A–C on staging.
- Mon 7 Dec 14:00 — develop → main, tag v1.0.0, production deploy; production smoke of Demos A–C by 16:00; submit before 18:00.

## Steps (planned)

1. Provision VM, install Docker, open 80/443.
2. Copy `apps/api/.env` (from `.env.example`) with real values; permissions 600.
3. `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build`.
4. Verify `/health`, SSE through Caddy, upload limits (200 MB video), sandbox run.
5. Confirm the API key is absent from the client bundle.
6. Run the production smoke checklist (Demos A, B, C in EN and AR).

## Production smoke checklist

- [ ] All P0 tasks marked done in this document
- [ ] develop merged into main; tag v1.0.0 pushed
- [ ] Production URL (HTTPS) loads; no console errors
- [ ] API key only on the server; secret scan clean
- [ ] Demo A completes in EN and AR on live services
- [ ] Demo B completes for C1–C7 with a real sandbox run
- [ ] Demo C shows No-Go and Needs more data
- [ ] Benchmark results in docs/benchmark.md (with baselines)
- [ ] Discovery, feasibility, time-saved and Watch Me Work eval results in docs/
- [ ] Every row of the idea-coverage table (section 02) is done or marked P1/P2 with a reason
- [ ] Every AI output shows the AI-generated badge (or Simulated in mock mode)
- [ ] No login, registration or auth route exists
- [ ] tsc, lint, ruff, pytest, builds green on main
- [ ] README, runbook and 4 module READMEs complete
- [ ] Spending limit set and cost log checked
- [ ] Submitted before Monday 7 Dec, 18:00

