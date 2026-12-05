# Instagram Bulk Follower Scraper Daemon

## Overview

The `instagram-scraper` profile runs a 24/7 daemon (`ig_daemon.py`) that uses `instagrapi` to scrape Instagram follower lists at scale. Its primary mission is the @sipology account (~18K followers) but it can be targeted at any Instagram account.

The profile lives at `~/.hermes/profiles/instagram-scraper/`.

## Architecture

```
ig_daemon.py  →  instagrapi (Python lib)  →  Instagram API
                        ↓
              writes to `public.ig_network` in `leads_db`
                        ↓
              Sipology distributors flagged and reported via A2A
```

The daemon:
- Logs in as `nodeameghan` (from `.env` credentials)
- Targets @sipology's 18K followers by default
- Scrapes follower profiles (short form first, then enriches promising ones)
- Stores all results in `ig_network` table
- Flags Sipology distributors based on bio keywords
- Reports progress to `meghan-alpha` and `altair` via A2A every 5 cycles
- Runs on 2-minute cycle with adaptive rate limiting

## Database: `ig_network` Table

Location: `leads_db.public.ig_network` (via gamma_fleet user at 100.118.53.47)

Key columns:
- `handle` — Instagram username (lowercase, unique)
- `display_name` — Full name from profile
- `bio` — Profile biography text
- `follower_count` — Number of followers
- `is_sipology_distributor` — Boolean, auto-detected from bio keywords
- `pipeline_flag` — One of `influencer`, `distributor`, `high_follower`, `scraped`, `queued`
- `discovered_from` — Source account (e.g. `sipology_followers`)
- `last_checked` — ISO timestamp

## Starting/Restarting

```bash
cd ~/.hermes/profiles/instagram-scraper

# Kill old instances first (zombies accumulate)
ps aux | grep ig_daemon
kill -9 <all-pids>

# Clear bytecode cache
find . -name __pycache__ -exec rm -rf {} +

# Start fresh (use -B to skip stale .pyc)
/usr/bin/python3 -B scripts/ig_daemon.py > logs/daemon.log 2>&1 &
```

## Credentials

Stored in `~/.hermes/profiles/instagram-scraper/.env`:
- `IG_USERNAME=nodeameghan`
- `IG_PASSWORD=***` (16 chars, Brian has it)
- `PG_PASSWORD=gamma_access_2026`

## Rate Limiting

Instagram rate-limits aggressively. Common responses:
- `429: too many requests` — back off for several minutes
- `403: forbidden` — session may be invalid, daemon auto-reinitializes
- `401: please wait a few minutes` — standard rate limit, will retry on next cycle

The daemon runs on 2-minute minimum cycles (increased from 30s after rate-limit issues). It uses `SCRAPE_INTERVAL=120` and adaptive sleep.

## Known Issues

- **Stale bytecode**: Editing `ig_daemon.py` while the daemon runs won't take effect until the old .pyc is cleared. Always use `-B` flag and delete `__pycache__/`.
- **Zombie processes**: Multiple daemon instances accumulate if kills fail silently. Always `ps aux | grep ig_daemon` before restarting.
- **Password via sed breaks**: The IG password contains special characters and cannot be updated with `sed`. Use `python3 -c` to write .env changes.
- **A2A registration**: The daemon's A2A registration must use `agentId` (not `agent_id`). Old versions used wrong param name and failed silently.
- **Cross-database reads**: `ig_network` is in `leads_db` under `gamma_fleet` user. The `row_to_json()` Python bridge is needed to move data to `ecosystem_central.lead_scraper.oliabo_leads`.
