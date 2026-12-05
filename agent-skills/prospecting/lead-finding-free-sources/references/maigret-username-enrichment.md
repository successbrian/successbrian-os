# Maigret Username Cross-Referencing

## Overview
Maigret checks a username across 3,157+ sites (Instagram, Twitter, GitHub, YouTube, forums, etc.) to find which platforms a person uses.

## 24/7 Maigret Daemon
Script: `/home/successbrian/.hermes/profiles/altair/scripts/maigret_enricher.py`

The maigret enricher runs as a continuous daemon paired with the YouTube scraper:
- Consumes leads with `status='pending_maigret'` from `oliabo_leads`
- Processes through maigret (`--top-sites 40`, 20s timeout)
- Updates social_data JSONB with found profiles
- Sets status to `'enriched'` (profiles found) or `'no_contact_found'`
- Rate limited: 1.5 req/sec global throttle
- Batch size: 5 handles per cycle, 30s idle sleep when no work

Start: `terminal(background=true, workdir=scripts)`
Persistence: `@reboot` crontab entry or systemd

## Batched Usage
```bash
maigret --json simple --timeout 20 --top-sites 40 "username"
# Report saved to ~/reports/report_[username]_simple.json
```

### Parsing the Report
```python
import json
with open(f"~/reports/report_{username}_simple.json") as f:
    data = json.load(f)

for site, info in data.items():
    if not isinstance(info, dict): continue
    status = info.get("status", {})
    if isinstance(status, dict) and status.get("status") == "Claimed":
        url = status.get("url", "")
        extra = status.get("ids", {})
        print(f"  {site}: {url}")
        if extra.get("fullname"):
            print(f"    Name: {extra['fullname']}")
```

### Key Fields
- `status.status == "Claimed"` (capital C) — account exists
- `status.ids.fullname` — real name (Twitter, GitHub)
- `status.ids.follower_count` — Twitter follower count
- `status.url` — profile URL

## Yield Reality (from production, June 2026)
- **64 YouTube handles processed** through maigret (top 30-40 sites, 20s timeout)
- **62 (97%)** — no cross-platform matches found beyond YouTube
- **2 (3%)** — returned only "YouTube" and "YouTube User" (same channel, duplicate entry)
- **0** Instagram, Twitter, GitHub, or other platform matches
- **Instagram match rate on random YouTube handles:** <1%

Common/useful handles ("johnsmith") find 5-10 sites. Random YouTube commenter handles almost never match elsewhere.

## person_uuid FK Critical
When storing leads for maigret processing, person_uuid must be explicit NULL:
```python
batch.append(f"(..., NOW(), NULL)")  # NOT gen_random_uuid()
```

## Rate Limiting
Maigret makes parallel connections (default ~30 concurrent). Wrap in a rate limiter:
- 1-2 req/sec max for batch processing
- Use `-n 10` to reduce parallelism if getting blocked
