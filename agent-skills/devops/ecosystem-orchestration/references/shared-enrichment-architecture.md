# Shared Enrichment Architecture Pattern

Built Jul 26, 2026 from Oliabo Lead spec. A shared enrichment fabric serving multiple businesses (Oliabo, Got Backup, Neumi, future ventures) via systemd-managed workers with health monitoring and auto-recovery.

## Directory Structure

```
/home/people_enricher/
├── config/
│   ├── enrichment_targets.yaml    # Business→pipeline mapping
│   └── scraper_config.yaml        # Rate limits, retries, timeouts
├── scrapers/
│   ├── msv/                       # MSV scrapers (mass_msv_feed, msv_bridge, legacy)
│   ├── holehe/                    # Holehe social finder
│   ├── maigret/                   # Maigret social profiles
│   ├── vera/                      # Vera email enrichment
│   └── searxng/                   # SearXNG deep research
├── workers/
│   ├── base_worker.py             # Foundation: heartbeat, retry, logging, shutdown
│   ├── msv_worker.py              # MSV scraper worker (4 instances)
│   ├── enrichment_worker.py       # Holehe/maigret/vera orchestrator
│   └── scout_worker.py            # People discovery worker
├── services/
│   └── health_api.py              # FastAPI: /health, /metrics endpoints (port 8082)
├── monitoring/
│   └── watchdog.py                # Polls heartbeats, restarts dead workers, Telegram alerts
├── scripts/
│   ├── deploy.sh                  # Deploy all services
│   ├── status.sh                  # Show all worker statuses
│   └── migrate.sh                 # DB migrations
└── systemd/
    ├── msv-worker@.service        # Template: 4 instances (--id 1..4)
    ├── enrichment-worker.service
    ├── scout-worker.service
    ├── watchdog.service
    └── health-api.service
```

## Key Patterns

### Base Worker
All workers inherit from `BaseWorker` which provides:
- Heartbeat file writes (`/tmp/people_enricher_heartbeat_{name}_{id}`)
- Graceful shutdown via SIGINT/SIGTERM
- Retry/logging infrastructure
- `run()` override pattern

### Health API (FastAPI, port 8082)
- `GET /health` — overall status with all worker heartbeats
- `GET /health/msv` — MSV worker status + queue depth
- `GET /health/enrichment` — holehe/maigret/vera status
- `GET /metrics` — email stats, 24h enrichment rate, queue depth, last sync per source

### Watchdog
- Polls heartbeat files every 60s
- Restarts workers dead > 120s via `systemctl restart`
- Telegram alerts if enrichment stops > 4 hours
- Restart cooldown (1h) to prevent alert storms

### Systemd Services
- `Restart=always`, `RestartSec=10`
- One service per worker type
- MSV uses template (`msv-worker@.service`) for 4 instances
- All run as `successbrian` user

## Deployment

```bash
bash /home/people_enricher/scripts/deploy.sh
```

## Pitfall — Port Conflicts
Health API ports 8080 and 8081 are taken by existing services (Paperclip API, Docker proxy). Use 8082 or higher. Always check with `ss -tlnp | grep 808X` before hardcoding a port.

## Pitfall — Log Directory Permissions
`/var/log/people_enricher/` must be owned by the service user. The deploy script handles this, but if the watchdog crashes with PermissionError, check ownership: `sudo chown -R successbrian:successbrian /var/log/people_enricher/`.

## Acceptance Criteria
- Workers restart within 60s of crash
- Brian gets Telegram alert if enrichment stops > 4 hours
- Dashboard shows real-time status via health API
- Got Backup and Neumi can submit enrichment jobs via API (Phase 3)