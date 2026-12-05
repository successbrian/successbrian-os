# MSV Pipeline Rewrite — ecosystem_central → people_unified (June 13, 2026)

## Why

Brian's directive: "we should ONLY be using the new unified database." All enrichment data now lives in `people_unified`. The old `ecosystem_central` database had three critical tables for the MSV scraper pipeline that needed rewiring.

## Components Rewired

### 1. msv_feed_queue.py (Feed Queue)

**Before:** Read from `ecosystem_central.lead_scraper.oliabo_leads` WHERE `status = 'new'` AND `msv_status IS NULL OR 'pending'`  
**After:** Reads from `people_unified.people` WHERE `msv_date IS NULL` AND `primary_email IS NULL` AND has name + phone

Key changes:
- Connection: `psycopg2.connect(host=/var/run/postgresql, dbname=people_unified, user=successbrian)` — Unix socket, no password
- Query: Selects `id, first_name, last_name, city, state, (phone subquery)` — constructs `full_name` from first+last
- Update: Sets `msv_date = NOW()` and tags `extra_data` with `{"msv_queued": true}`
- Push: Passes `id` as both `record_id` and `person_uuid` (stringified integer) — scrapers use `person_uuid` as opaque identifier
- Name filter: `first_name ~ '^[A-Z][a-z]+$' AND last_name ~ '^[A-Z][a-z]+$'` — two-word capitalized names only
- Priority: MN (0.9) → IL (2.0) → rest (3.0)

### 2. msv_redis_bridge.py (Result Writer)

**Before:** Wrote to `oliabo_leads` (status, msv_status, msv_data), `lead_scraper.emails`, `lead_scraper.relationships`, `lead_scraper.people`  
**After:** Writes to `people.people` (msv_date, msv_result, extra_data), `people.emails`, `people.phones`, `people.personal_connections`

Key changes:
- Removed `_seed_relatives()` creating new `oliabo_leads` + `people` + `relationships` records
- Replaced with inline `_seed_relatives()` that creates `personal_connections` entries
- Handles both integer `record_id` (new pipeline) and any old-style UUIDs still in the Redis queue
- Error handling: writes `msv_result = 'error'` with error text in `extra_data.msv_error`

### 3. msv_scraper.py (x4 instances)

**Not changed.** These processes consume Redis queue `msv:pending`, scrape people-search sites, and POST results back to Redis `mavity:queue:incoming`. They never touch PostgreSQL directly. The scraper format is:

```python
item = {
    "record_id": record_id,      # opaque — passed through from feed queue
    "person_uuid": person_uuid,  # opaque — passed through from feed queue
    "status": "done"|"blocked"|"error",
    "emails": [...],
    "phones": [...],
    "addresses": [...],
    "relatives": [...],
    "raw_json": {...}
}
```

## Still Running on ecosystem_central

- **msv_bridge.py** (PID 29491, sync bridge) — clears backlog of emails from `lead_scraper.emails` to `people_unified`. Runs every 120s. Will be retired when backlog is empty.
- **oliabo_leads table** — 8,137 tracey_biller leads already injected will drain through the old pipeline. New leads flow through `people_unified` path.

## Redis Queue State

- `msv:pending` — ~2,494 items as of June 13, 14:00. Mix of old (UUID-based) and new (integer-based) records.
- `mavity:queue:incoming` — MSV result queue. Bridge polls every 5s, processes up to 20 per batch.

## Rollback

To revert to old pipeline:
1. Kill new feed queue + bridge PIDs (stored in `/tmp/msv_feed_queue.pid`, `/tmp/msv_redis_bridge.pid`)
2. Restart original scripts from git/backup
3. Re-enable old `msv_bridge.py` if disabled
