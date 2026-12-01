# discovery mock fixtures (frontend)

Copies of `apps/api/app/modules/discovery/fixtures/*.json` (the single source). Do not edit them here. Change the backend file, then run:

```
cd apps/api && uv run python -m app.modules.discovery.sync_fixtures --copy-only
```

`index.ts` imports each file with its contract type. `tests/fixtures.test.ts` checks the shapes, and `tests/scripted-interviewer.test.ts` checks that the browser mock engine reproduces the recorded transcripts exactly.
