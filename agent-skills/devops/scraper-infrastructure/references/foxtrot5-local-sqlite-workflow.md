# Foxtrot5 Local SQLite Workflow

For foxtrot5 (16GB DDR4) running offline scraping with occasional WiFi sync.

## Problem

Running scrapers directly against Alpha's PostgreSQL over WiFi causes:
- Constant network traffic during each request
- Latency from network round-trips  
- Inference performance interference from PostgreSQL background processes

## Solution

Local SQLite database for offline processing with hourly workload sync.

## The Special Queue Table: people.tasks

**Alpha uses `people.tasks` as the MSV work queue.** The `msv-feed-queue.py` pushes to this table, and Alpha scrapers claim records using `FOR UPDATE SKIP LOCKED` on `people.people`.

| Task Type | Status | Count |
|-----------|--------|-----|
| msv_enrich | pending | 86,591 |
| msv_enrich | completed | 28,504 |
| msv_enrich | failed | 150,246 |
| msv_enrich | in_progress | 5,708 |

**Key insight**: The `people.tasks` table is the authoritative MSV queue, not a separate `msv_queue` table. Each task contains `person_id` linking to `people.people`.

## Pull Query Pattern

```sql
-- PRIMARY (from tasks queue)
WITH phone_map AS (
  SELECT DISTINCT ON (person_id) person_id, phone 
  FROM people.phones WHERE phone IS NOT NULL AND phone != ''
)
SELECT t.id, t.person_id, p.first_name, p.last_name, pm.phone
FROM people.tasks t
JOIN people.people p ON p.id = t.person_id
LEFT JOIN phone_map pm ON pm.person_id = p.id
WHERE t.task_type = 'msv_enrich' AND t.status = 'pending'
  AND p.first_name ~ '^[A-Z][a-z]+$' AND p.last_name ~ '^[A-Z][a-z]+$'
ORDER BY t.id ASC LIMIT 100;

-- FALLBACK (if no pending tasks)
SELECT id, (first_name || ' ' || last_name) as full_name, phone, city, state
FROM people.people 
WHERE msv_date IS NULL AND primary_email IS NULL
  AND first_name ~ '^[A-Z][a-z]+$' AND last_name ~ '^[A-Z][a-z]+$'
ORDER BY id ASC LIMIT 100;
```

## Database Schema

`/opt/mantis/data/foxtrot5-local.db`

```sql
workload_msv:
- task_id → people.tasks.id (for task completion tracking)
- source_id → people.people.id (person to enrich)
- full_name, state, city, phone
- status: pending → processing → done → error
- synced: 0 until pushed to Alpha

workload_holehe:
- source_id → oliabo_leads.id
- email, result_json

workload_maigret:
- source_id → people.people.id OR oliabo_leads.id  
- username (handle OR email candidate), result_json

images_pending:
- For Gemma 4 E4B processing
- downloaded, processed flags
```

## Workflow Scripts

### pull-workload.py (hourly cron)
Pulls from Alpha to local SQLite. Uses tasks queue as primary source.

### sync-results.py (after scraping)
Pushes results back to Alpha and completes tasks.

## Network Requirements

**WiFi stays ON during scraping** - Playwright browsers require network access to connect to menstoppingviolence.org. The "offline" workflow saves:
- DB round-trip latency (uses local SQLite)
- Constant PostgreSQL connection overhead (only connects during sync)

WiFi is only toggled off for inference (Qwen/Gemma) to preserve performance, not during scraping.

## Parallel Processing

Foxtrot5 pulls WITHOUT locking (no `msv_date` set), allowing both systems to process same records. First-to-sync wins.

## Reference files on USB

- `/mnt/foxtrot5-persist/foxtrot5-setup/pull-workload.py`
- `/mnt/foxtrot5-persist/foxtrot5-setup/sync-results.py`
- `/mnt/foxtrot5-persist/foxtrot5-setup/msv_scraper_mantis.py`
- `/mnt/foxtrot5-persist/foxtrot5-setup/schema.sql`