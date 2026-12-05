# Alpha People Discovery Pipeline (June 2026)

The enrichment pipeline that Vera needs to study. This is a standalone system at `~/.openclaw/workspace/people-discovery/` — NOT managed by Hermes profiles. It runs as systemd services independent of Vera.

## Architecture

```
Source Records (oliabo_leads + people)
  │
  ▼
MSV Scraper (4x Playwright instances) — msv_scraper.py
  Claims 'new' → scrapes menstoppingviolence.org profiles
  Extracts phone/email/address/relatives from JSON-LD
  Emails → lead_scraper.emails table (normalized, FK'd to people)
  Status flow: new → enriched / msv_not_found
  │
  ▼
People Enricher (4x SearXNG instances) — people_enricher.py
  Claims 'msv_not_found' → SearXNG search for contact info
  Self-feeding: extracts relatives/associates, inserts as new records
  Status flow: msv_not_found → enriched / no_contact_found
  │
  ▼
Social Finder (1x holehe instance) — people_social_finder.py
  Claims enriched records with emails → runs holehe per email
  Deep dives found profiles → writes to oliabo_leads.social_data
  Status flow: enriched (with email) → social_status=done
  │
  ▼
Pipeline Healthcheck — pipeline_healthcheck.py
  Systemd timer every 15 min
  Checks each daemon for progress, restarts hung instances
```

## File Locations

All under `/home/successbrian/.openclaw/workspace/people-discovery/`:

| File | Purpose | Instances |
|------|---------|-----------|
| `msv_scraper.py` | Playwright-based MSV profile scraper | 4 (msv-scraper@1..4) |
| `people_enricher.py` | SearXNG fallback enrichment | 4 (people-enricher@1..4) |
| `people_social_finder.py` | holehe social account discovery | 1 (people-social-finder) |
| `pipeline_healthcheck.py` | Daemon health monitor | Timer-driven |
| `submit_people.py` | CLI batch submission tool | N/A |
| `submit_via_a2a.py` | A2A-based name submission | N/A |
| `run_benchmarks.py` | Throughput benchmark suite | N/A |

## Key Configuration (per-daemon)

**MSV Scraper** (`msv_scraper.py`):
- `BATCH_SIZE = 2` — claims 2 records per cycle
- `DELAY_MIN = 25, DELAY_MAX = 40` — 25-40s delay between records
- `SLEEP_AFTER_BLOCK = 90` — cooldown on Cloudflare block
- `SLEEP_IDLE = 30` — sleep when no work
- Playwright contexts rotated per request to avoid detection

**People Enricher** (`people_enricher.py`):
- `BATCH_SIZE = 10`
- `SLEEP_BETWEEN = 2` — 2s between records
- `IDLE_SLEEP = 30`
- 4 SearXNG queries per person, sequential within record
- Config via env vars: `PG_CONN`, `SEARXNG_URL`, `BATCH_SIZE`, `INSTANCE_ID`

**Social Finder** (`people_social_finder.py`):
- `BATCH_SIZE = 5`
- `SLEEP_BETWEEN = 5` — 5s holehe rate limit
- `IDLE_SLEEP = 30`
- Uses venv's holehe: `~/.openclaw/workspace/people-discovery/.venv/bin/holehe`

## Database Schema

**`oliabo_leads` table** (ecosystem_central.lead_scraper):
- `id` — serial PK
- `city` — campaign tag (e.g. 'sipology', 'edina')
- `full_name` — lead name
- `phone`, `whatsapp` — contact phones
- `location_city`, `location_state`
- `source` — origin (e.g. 'dead_mlm_sipology', 'self-feed:...')
- `source_url`, `profile_url`, `notes`
- `status` — 'new', 'enriched', 'no_contact_found'
- `discovered_at` — timestamp (NOT `created_at`)
- **NO `email` column** — emails live in `lead_scraper.emails`
- FK to `lead_scraper.people` via `person_uuid`

**`emails` table** (ecosystem_central.lead_scraper):
- `id` — PK
- `person_id` — FK to `lead_scraper.people.id`
- `email` — email address
- `email_type` — e.g. 'work', 'personal', 'unknown'

**`people` table** (ecosystem_central.lead_scraper):
- `id` — uuid PK
- `full_name`, `city`, `notes`, `status`, `source`
- `social_profiles` — jsonb
- `enricher_status` — 'pending', 'done', 'failed'

## How Vera Should Study This

1. **Read each script** — understand the claim-SELECT (SKIP LOCKED) pattern in `msv_scraper.py` (async Playwright), `people_enricher.py` (sync requests), and `people_social_finder.py` (subprocess holehe)
2. **Check current pipeline health** — `pipeline_healthcheck.py` output shows which daemons are active and making progress
3. **Monitor the bottleneck** — MSV scraper throughput (~270/hr across 4 instances) is limited by 25-40s delays and BATCH_SIZE=2
4. **Understand the self-feeding pattern** — `people_enricher.py` extracts relatives from fetched pages and inserts them as new pending records, creating a growth loop
5. **Vera's role is NOT to replace these scripts** — it's to study, improve, and build additional automation around them (bulk holehe batches, Instagram scrapers, etc.)

## Example: Check Pipeline Health

```python
import subprocess
from pathlib import Path

r = subprocess.run(
    [str(Path.home() / ".openclaw/workspace/people-discovery/.venv/bin/python3"),
     str(Path.home() / ".openclaw/workspace/people-discovery/pipeline_healthcheck.py")],
    capture_output=True, text=True, timeout=30
)
print(r.stdout[-2000:])
```

## Example: Query Emails for Sipology Leads

```python
import subprocess, os
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
     "-c", "SELECT COUNT(DISTINCT e.id) AS emails FROM lead_scraper.emails e JOIN lead_scraper.people p ON e.person_id = p.id JOIN lead_scraper.oliabo_leads l ON l.person_uuid = p.id WHERE l.city = 'sipology';"],
    capture_output=True, text=True,
    env={**os.environ, "PGPASSWORD": "Mem0ry_Wr1t3!2026"}
)
print(r.stdout)
```
