# Runbook

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.5.1 | Skeleton documentation — implementation not started |

> Skeleton — M1 completes this with real hostnames and commands during 5.5.1.

| Situation | Action |
|---|---|
| Start / stop | `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d` / `down` |
| View logs | `docker compose logs -f api` (web, worker, caddy likewise) |
| API key leaked | Rotate in the Anthropic Console immediately; update server `.env`; restart api (R05) |
| Cost spike | Check `llm_calls` table; switch `LLM_MODE=mock` or recorded responses (R04) |
| LLM provider down | Switch to mock / recorded responses; or `LLM_PROVIDER=ollama` if configured |
| Sandbox failing | Check sandbox image exists on host; disable script runs and show script only (R07) |
| Database backup | Dump the PostgreSQL volume before each deploy (procedure to be written; see open question on "SQLite volume backup") |
| Deployment failure | Demo from a local machine with the tagged build (R13) |
| Rollback | Redeploy previous tag |

