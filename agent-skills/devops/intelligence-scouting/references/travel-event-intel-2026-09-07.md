# Travel/Event Intel Setup — Sep 7, 2026

## Context
User requested intel monitoring for 2027 CES/travel events with specific constraints:
- **NOT** multiple times/day for actual event checking
- **A few times/week** is fine for event intel
- **Frequent** check for new intel/discoveries people talk about
- Wants: hotel stay quality, travel tips, best vendors, flights, car rentals, things learned

## Configuration

### Intel Sources Added to `public.intel_sources`

| Source | URL | Keywords | Fetch Interval |
|--------|-----|----------|----------------|
| `travel_intel` | timeanddate.com 2027 calendar RSS | conference, event, CES, tech, travel, hotel | 24h |
| `travel_tips` | Strategic Travel Agent podcast RSS | travel tips, hotel deals, flight deals, car rental, travel advice | weekly |
| `travel_venues` | Skift feed | travel, hotel, airline, vendor, conference, venue | 12h |
| `event_intel_2027` | CES.tech feed | 2027, CES, tech, innovation | weekly |

All inserted via `sudo -u postgres psql` with array tags `{"travel,intel"}`, `{"travel,tips"}`, `{"travel,vendors"}`, `{"event,intel,2027"}`.

### Monitor Script
`/home/successbrian/scripts/travel_intel_monitor.py`
- Fetches all 4 sources via feedparser
- Filters entries by keyword match in title/summary
- Deduplicates via URL hash (MD5) against `intel_items.url_hash`
- Inserts new findings into:
  - `intel_items` (title, content, source_url, url_hash, relevance_score=50, status='new')
  - `intel_log` (source_url, project_name=title, intel_type='travel_intel', summary, raw_text=JSON metadata)
- Pushes CRITICAL findings to knowledge bridge via `meghan_intel_bridge.py`

### Cron Schedule — **Optimized via Schedule Audit**

**Initial attempt**: Tue/Thu 08:00 → **REJECTED** (major jam: 47 jobs, 18 heavy)

**Final schedule**: Mon/Fri 19:00
```cron
0 19 * * 1,5 /usr/bin/python3 /home/successbrian/scripts/travel_intel_monitor.py >> /home/successbrian/logs/travel_intel_monitor.log 2>&1
```

**Load audit basis** (from `schedule_orchestrator.py audit`):
| Slot | Total Jobs | Heavy Jobs |
|------|------------|------------|
| Mon 19:00 | 20 | 4 |
| Fri 19:00 | 20 | 4 |

Avoided chronic jam hours: 00:00 (48-50), 04:00 (47-93), 06:00 (44-45), 08:00 (46-48), 12:00 (44)

### Dependencies
- `feedparser` installed via `pip install --break-system-packages feedparser`
- Uses `lib.db_connect` from `/home/dealsdesk/scripts` (env: DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD)

### DB Tables Used
- `public.intel_sources` — source registry
- `public.intel_items` — captured intel items
- `public.intel_log` — raw intel log entries
- `public.knowledge_bridge` — alert delivery

### Verification
Run `bash /tmp/hermes-verify/check-travel-intel.sh` (ad-hoc) to confirm:
- All 4 sources registered in DB
- Cron file exists at `/etc/cron.d/travel_intel_monitor`
- Monitor script exists and executable
- All intel_* tables present

## Key Learnings

1. **Always audit load before scheduling** — use `schedule_orchestrator.py audit` to find low-load slots
2. **User preference for sparse event checking, dense intel monitoring** — separate concerns: event calendar (few times/week) vs. intel discovery (frequent)
3. **Public intel tables** used for cross-domain intel (not altair schema) — fits the intel-discovery-pipeline pattern
3. **Knowledge bridge push** only on CRITICAL findings (total_new > 0) to avoid noise