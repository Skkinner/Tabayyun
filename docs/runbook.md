# Runbook

| Owner | WBS | Files |
|---|---|---|
| Member 1 — Fahad | 5.5.1 | `docker-compose.prod.yml`, `deploy/Caddyfile` |

One Linux server runs everything with Docker Compose: Caddy (HTTPS) → web and API → PostgreSQL. Only
ports 80 and 443 are public. Watch Me Work's script tests are simulated here, because the API container has
no access to Docker.

## 1. Server

- Ubuntu 24.04, 64-bit x86, at least 8 GB of memory and 40 GB of disk.
- Firewall: allow TCP 22, 80 and 443.
- A domain (or subdomain) with an A record to the server's IP. No domain? Use the IP with dashes and
  `.sslip.io`: for `203.0.113.5` the domain is `203-0-113-5.sslip.io`.

## 2. First deploy (run on the server)

Install Docker:

```bash
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER
```

Log out and in again, then check that `docker compose version` says 2.24 or newer.

Give the server read-only access to the private repository:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -N ""
cat ~/.ssh/id_ed25519.pub
```

Add the printed line on GitHub: repository → Settings → Deploy keys → Add deploy key (leave "Allow write
access" off). Then:

```bash
git clone -b main git@github.com:Skkinner/talia.git
cd talia
```

Create the settings file. Change the domain in the first line:

```bash
DOMAIN=talia.example.com
umask 077
printf 'COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml\nDOMAIN=%s\nPOSTGRES_PASSWORD=%s\n' "$DOMAIN" "$(openssl rand -hex 24)" > .env
touch apps/api/.env
umask 022
```

Open `apps/api/.env` with `nano apps/api/.env`, and paste the API key there yourself:

```text
LLM_MODE=live
LLM_PROVIDER=claude
LLM_MODEL=claude-opus-5-5
ANTHROPIC_API_KEY=
```

Set a spending limit in the Anthropic Console first: the site has no login, so anyone with the address can
use the key's budget. `LLM_MODE=mock` runs the site without the key.

Build and start (the first build can take 10 to 20 minutes):

```bash
docker compose up -d --build
docker compose ps
```

Download the language model and build the document index, so the first report is not slow:

```bash
docker compose exec api python -c "from app.modules.discovery.rag.retrieve import retrieve; print(len(retrieve('data quality')), 'results')"
```

## 3. Smoke test

- [ ] `https://DOMAIN/health` answers, and the site opens without a certificate warning.
- [ ] The dashboard loads; the browser console has no errors.
- [ ] Demo A from interview to report, in English and Arabic: Go.
- [ ] Demo B (the built-in workflow): analysis, script, test (labelled simulated) and approval.
- [ ] Demo C: No-Go.
- [ ] The agent activity drawer updates while an agent works.
- [ ] `docker compose restart api`, then Demo A's report still shows its cleaning results.
- [ ] No API key in the website's files. This must print `0`:

```bash
docker compose exec web sh -c "grep -rl 'sk-ant-' apps/web/.next | wc -l"
```

## 4. Daily operations

| Situation | Action (in the `talia` folder) |
|---|---|
| Deploy a new version | Back up, then `git pull && docker compose up -d --build` |
| Logs | `docker compose logs -f api` (or `web`, `caddy`, `db`) |
| Stop | `docker compose down`. **Never add `-v`: it deletes all data.** |
| Changed `apps/api/.env` | `docker compose up -d api` |
| Cost spike or Claude is down | Set `LLM_MODE=mock` in `apps/api/.env`, then `docker compose up -d api` |
| API key leaked | Make a new key in the Anthropic Console, delete the old one, update `apps/api/.env`, then `docker compose up -d api` |
| No HTTPS certificate | Check the A record and that ports 80 and 443 are open, then `docker compose restart caddy` |
| Disk full | `docker system prune -f` (keeps the data volumes) |
| Server does not work in time | Demo from a laptop: `docker compose up --build`, then `http://localhost:3000` |

### Backup

```bash
mkdir -p ~/backups
docker compose exec -T db pg_dump -U talia -Fc talia > ~/backups/talia-$(date +%F-%H%M).dump
docker compose exec -T api tar cz -C /data/storage --exclude=./huggingface . > ~/backups/storage-$(date +%F-%H%M).tgz
```

### Restore

```bash
docker compose stop api
docker compose exec -T db pg_restore -U talia -d talia --clean --if-exists < ~/backups/FILE.dump
docker compose start api
docker compose exec -T api tar xz -C /data/storage < ~/backups/FILE.tgz
docker compose restart api
```

### Roll back

```bash
git switch --detach <last good commit or tag>
docker compose up -d --build
```

Return to the newest version with `git switch main`.
