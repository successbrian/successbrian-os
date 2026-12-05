# Cron Monitoring Landscape — Aug 31, 2026

## Current State

Two cron execution layers coexist:

### Layer 1: System Cron (/etc/cron.d/)
Production scripts with no LLM dependency. Fully migrated off Hermes.

| File | Jobs | Notes |
|------|------|-------|
| `sbos-script-runners` | 15 jobs | Migrated from Hermes (scout-health, knowledge-sync, lyra-watchdog, etc.) |
| `dealsdesk-price-sync` | 1 job | Price history every 6h |
| `dealsdesk-pricing` | 1 job | Weekly pipeline Sundays 3pm |
| `sbos-outreach-campaigns` | 6 jobs | Outreach sender (trafficstreemz, drjerryzoom, oliabo-edina) |
| `fresno-heartbeat` | 1 job | |
| `dealsdesk-sleep` | 1 job | |
| `android-scraper` | 1 job | |
| `trafficstreemz-heartbeat` | 1 job | |
| `node-health` | 1 job | |
| `paperclip` | 1 job | |
| `sbos-backup` | 1 job | |

**Total: ~30 jobs in system cron**

### Layer 2: Hermes Profile Cron (altair profile)
LLM-driven agent tasks. Stored in `~/.hermes/profiles/altair/cron/jobs.json`.

- 252 total jobs
- 228 active (enabled, not paused)
- 24 paused (13 migrated to system cron, ~11 archived/outgrown)
- **29 erroring** (enabled but last run failed)

**29 Erroring Hermes Jobs (active but failing):**
```
altair-dev-1pm              | 1pm weekdays
seo-shift-3am              | 3:05am weekdays
dead-mlm-dream-8am          | 7:50am
dealsdesk-flip-engine       | 6am+6pm
coin-promoter-scout         | 6am
telemetry-daily-summary     | daily
altair-deep-research-daily  | 6am
altair-fleet-research-hook  | 5m
altair-research-broadcaster | 15m
altair-question-loop         | 15m
altair-cross-system-broadcaster | 5m
skill-discovery-daily       | 5am
search-quality-aggregator   | 2am
search-quality-report       | 8am
serendipity-ecosystem-integration | 2h
librarian                   | 2h
+ ~13 more
```

## Open Source Options for SBOS Cron Management

### Monitoring-Only (keep cron, add visibility)

**Healthchecks.io** (github.com/healthchecks/healthchecks)
- Django app, clean web UI, ping-based monitoring
- Jobs curl a ping URL on start/success/fail
- Tracks latency, failure streaks, alerting
- Self-hosted (Docker single container)
- **Best fit**: Brian keeps existing cron, adds hc ping to wrappers
- **Pro**: No execution change, just add `curl -m 5 https://hc.example.com/ping/UUID` to wrappers
- **Con**: Adds another web service; ping-based not exec-based

**Cronitor / Cronhub / Dead Man's Snitch**
- Hosted SaaS only, not self-hosted
- Out for Brian's privacy requirements

### Execution + Scheduling (replace cron)

**Rundeck** (java-based)
- Full job scheduler, web UI, ACLs, audit log, multi-server
- Heavy weight (~500MB JVM)

**Foreman** (Ruby)
- Full infrastructure management
- Very heavy, overengineered for this use case

**Systemd Timers**
- Convert cron entries to systemd .timer + .service units
- All output → journald automatically
- `systemctl list-timers` gives real-time status
- Can layer a thin web reader on top
- **Pro**: no new software, native Linux
- **Con**: requires converting all existing entries

## Recommendation

**Phase 1 — Visibility**: Deploy Healthchecks.io (Docker one-liner). Add ping calls to existing cron wrapper scripts. Get a dashboard in 30 minutes with zero changes to job execution logic.

**Phase 2 — Execution** (if needed): Migrate Hermes LLM-driven cron to Healthchecks.io exec mode or systemd timers. This is a larger project — only do if Phase 1 proves insufficient.

**SBOS doesn't need to own execution** — it needs to own **oversight**. Healthchecks.io gives that without replacing cron.

## Quick Healthchecks.io Deploy

```bash
# Docker Compose (single file)
cat > /home/successbrian/docker-compose.healthchecks.yml << 'EOF'
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: healthchecks
      POSTGRES_USER: hc
      POSTGRES_PASSWORD: hc_password
    volumes:
      - hc_db:/var/lib/postgresql/data
    restart: unless-stopped

  web:
    image: healthchecks/healthchecks:latest
    environment:
      DB_HOST: db
      DB_NAME: healthchecks
      DB_USER: hc
      DB_PASSWORD: hc_password
      SECRET_KEY: <generate-with-openssl-rand-base64-32>
      ALLOWED_HOSTS: hc.example.com
      DEFAULT_FROM_EMAIL: hc@example.com
      EMAIL_HOST: smtp.example.com
      EMAIL_HOST_USER: user
      EMAIL_HOST_PASSWORD: password
    ports:
      - "8092:8000"
    depends_on:
      - db
    restart: unless-stopped

volumes:
  hc_db:
EOF

docker compose -f /home/successbrian/docker-compose.healthchecks.yml up -d
```

Then add to each cron wrapper:
```bash
# Start ping
curl -m 5 "https://hc.example.com/ping/YOUR-CHECK-UUID/start/"

# Your job
python3 /path/to/job.py

# End ping (success)
curl -m 5 "https://hc.example.com/ping/YOUR-CHECK-UUID/"

# On error (capture exit code)
curl -m 5 -X POST "https://hc.example.com/ping/YOUR-CHECK-UUID/fail/" \
  -d "$(date): job failed with exit $?"
```
