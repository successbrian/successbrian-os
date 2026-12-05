# MSV Pipeline Injection — Feeding Leads to Gamma

## The Correct Injection Path

**The ONLY table that feeds the MSV pipeline is `lead_scraper.oliabo_leads`** in `ecosystem_central`. 

Do NOT inject into `lead_scraper.people_discovery` for bulk MSV — that table is consumed by specific scrapers (not the main feed queue) and records sit unprocessed.

## How to Inject

Requires two inserts into `ecosystem_central` with matching UUIDs:

```sql
-- 1. Insert into people table (generates UUID)
INSERT INTO lead_scraper.people (id, full_name, city, source, quality_score)
VALUES ('generate-uuid-here', 'First Last', 'City', 'your_source', 50);

-- 2. Insert into oliabo_leads with the same UUID
INSERT INTO lead_scraper.oliabo_leads 
    (city, full_name, phone, location_city, location_state, source, quality_score, status, notes, person_uuid)
VALUES ('queue_name', 'First Last', 'phone', 'City', 'State',
        'your_source', 50, 'new', 'notes', 'same-uuid-as-above');
```

The `person_uuid` has a foreign key constraint to `lead_scraper.people(id)` — both inserts are required.

## Why Not `people_discovery`?

The `msv_feed_queue.py` reads from `lead_scraper.oliabo_leads WHERE status = 'new'`. It does NOT read from `people_discovery`. The `people_discovery` table is a secondary input used by specific scraper components, not the main pipeline.

Injecting into `people_discovery` with `context_type='tracey_biller'` results in leads sitting at `status='pending'` forever because no component reads that context type.

## What Happens After Injection

1. `msv_feed_queue.py` (running on Alpha) polls `oliabo_leads` for `status='new'` records
2. Pushes to Redis queue `msv:pending` on Zero (port 6379)
3. MSV scrapers (4 local on Alpha, Gamma fleet when online) consume from Redis
4. Results written to `lead_scraper.lead_dossiers` and `lead_scraper.relationships`
5. `msv_redis_bridge.py` reads `msv:complete` and writes to `lead_scraper.emails` + `lead_scraper.people`
6. `msv_bridge.py` (PID 29491) syncs emails to `people_unified` by name matching every 120s

## Batch Injection via Python

For large batches (thousands), use Python to:
1. Query `people_unified` for leads to inject
2. Generate UUIDs in Python (`uuid.uuid4()`)
3. Bulk INSERT into `lead_scraper.people` (batches of 500)
4. Bulk INSERT into `lead_scraper.oliabo_leads` (batches of 500)

See the pipeline script at `scripts/pipeline.py` step `msv_inject` for a working implementation.
