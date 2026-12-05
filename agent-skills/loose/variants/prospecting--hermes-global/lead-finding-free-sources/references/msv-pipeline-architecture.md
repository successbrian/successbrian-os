# MSV Pipeline Architecture

## Overview
MSV (Multiple Source Verification) enriches name-only leads with emails, phones, addresses, and social profiles. It's a distributed system with components on Alpha (PG, feeder) and Gamma (scrapers, IP rotation).

## Components

### 1. msv_feed_queue.py (Alpha — PG side)
Reads from `lead_scraper.oliabo_leads` and pushes to Redis queue `msv:pending`.

**SQL criteria:**
```sql
WHERE status = 'new'
  AND full_name IS NOT NULL
  AND (msv_status IS NULL OR msv_status = 'pending')
  AND (msv_scanned_at IS NULL OR msv_scanned_at < NOW() - INTERVAL '24 hours')
```

**Prioritizes MN FIRST:**
```sql
ORDER BY
  CASE
    WHEN location_state = 'MN' THEN 0.9
    WHEN inferred_state = 'MN' THEN 1.2
    WHEN location_state = 'IL' THEN 2.0
    ELSE 3.0
  END
```

**Limits:** 2,500 per refill. Refills when queue drops below 500.

### 2. Redis Queues (node zero, port 6379)
| Queue | Purpose | Size |
|-------|---------|------|
| `msv:pending` | Main queue | ~580K |
| `msv:pending:priority` | Priority queue | 0-15K |
| `msv:complete` | Processed | 0 when Gamma offline |

### 3. msv_scraper.py (Alpha local fallback)
Reads `oliabo_leads` directly (bypasses Redis). Strict name filter:
- `^[A-Z][a-z]+ [A-Z][a-z]+$` — two-word names only
- Excludes keywords in full_name: fitness, yoga, wellness, health, **eden**, **prairie**, **louis**, etc.
- Rate-limited without Gamma's IPs: ~2 dossiers/hour

### 4. lead_dossiers (Output table, owned by gamma_fleet)
4,755 completed. Schema: full_name, emails (jsonb), phones, addresses, relatives, holehe/maigret profiles, score, enriched_at.

### 5. How to Inject MN Names
```sql
-- Method: INSERT INTO people_discovery (feeder picks these up)
INSERT INTO lead_scraper.people_discovery
    (full_name, first_name, last_name, context_type, source_url, city, state, enrichment_status, enrichment_attempts)
SELECT 
    l.full_name,
    SPLIT_PART(l.full_name, ' ', 1),
    SUBSTRING(l.full_name FROM POSITION(' ' IN l.full_name || ' ') + 1),
    'survivor',
    'oliabo_leads_id=' || l.id::text,
    COALESCE(l.location_city, ''),
    'MN', 'pending', 0
FROM lead_scraper.oliabo_leads l
WHERE [MN filter]
  AND NOT EXISTS (
    SELECT 1 FROM lead_scraper.people_discovery pd 
    WHERE pd.source_url = 'oliabo_leads_id=' || l.id::text
  )
LIMIT 5000;
```

### 6. Key Insight
MN IS ALREADY THE HIGHEST PRIORITY in the feeder's ORDER BY. The bottleneck is Gamma being offline — nobody consumes the Redis queue. Local scrapers on Alpha are too slow (rate-limited).
