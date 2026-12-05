# Deduplication Session Notes - 2026-09-05

## Context
- Table `people.people` at ~210M rows, ~141GB total size
- Enriched rows (with `msv_source`): ~42,500
- Duplicate enriched name groups: ~7,200 (e.g., "JENI-ANN KREN" had 88 rows)
- Goal: Collapse duplicates into single canonical rows per name, merging enrichment data

## Key Learnings

### 1. Upsert-by-Name Pattern
The enrichment helper `_update_people_enrichment()` must be changed from:
```sql
UPDATE people.people SET ... WHERE person_id = %s
```
to:
```sql
INSERT INTO people.people (first_name, last_name, extra_data, msv_result, msv_date, status)
VALUES (%s, %s, %s, 'found', NOW(), 'enriched')
ON CONFLICT (first_name, last_name) DO UPDATE SET
    extra_data = people.people.extra_data || EXCLUDED.extra_data,
    msv_result = 'found',
    msv_date = NOW(),
    status = 'enriched'
RETURNING id
```

### 2. Partial Unique Index
To prevent future duplicates ONLY for enriched rows:
```sql
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS idx_people_name_unique
ON people.people (first_name, last_name)
WHERE extra_data ? 'msv_source';
```

### 3. FK-Aware Deduplication is Complex
When deleting duplicate person rows, you MUST re-parent foreign key references first:
- Tables referencing `people.people.id`: `phones`, `emails`, `addresses`, `urls`, `scraped_profiles`, `social_profiles`, `social_connections`, `conversations`, `pending_evaluations`, `person_tags`, `tasks`, `pipelines`, `email_tracking`, `link_clicks`, `engagement_events`, `invitation_tracking`, `prospect_evaluations`, `prospect_scores`, `invite_queue`, `business_affiliations`, `mlm_affiliations`, `org_emails`, `org_tasks`, `personal_connections` (both `person_id` and `connected_person_id`)

### 4. Common Pitfalls in Deduplication Scripts
- **SQL quoting issues**: Names with spaces, apostrophes, or special characters break CTEs when concatenated
- **FK constraint violations**: When re-parenting child records (phones, emails), if the winner already has that same phone/email, you get a unique constraint violation
- **Transaction timeouts**: Large batches (>1000 rows) cause PgBouncer query_wait_timeout
- **CTE column references**: In window functions, all referenced columns must be in the SELECT clause

### 5. Successful Approach (2026-09-05)
The script `/tmp/dedupe_with_fk.py` successfully deleted 92,834 duplicate rows across 131 batches by:
1. Processing name groups in batches of 100
2. For each group:
   - Picking winner by enrichment score (phones+addresses+relatives+emails count), newest msv_date
   - Re-parenting ALL FK references from loser IDs to winner ID
   - Deleting loser rows from `people.people`
3. Handling FK constraint errors gracefully with per-group rollback and continue

### 6. Verification Queries
```sql
-- Check unique index exists
SELECT indexname FROM pg_indexes WHERE indexname = 'idx_people_name_unique';

-- Check upsert pattern in msv_scraper.py
grep "ON CONFLICT (first_name, last_name)" /home/people_enricher/scrapers/msv/msv_scraper.py

-- Count enriched rows and unique names
SELECT 
  COUNT(*) AS total_enriched,
  COUNT(DISTINCT first_name || ' ' || last_name) AS unique_names
FROM people.people
WHERE extra_data ? 'msv_source';

-- Remaining duplicate groups
SELECT COUNT(*) FROM (
  SELECT first_name, last_name
  FROM people.people
  WHERE extra_data ? 'msv_source'
  GROUP BY first_name, last_name
  HAVING COUNT(*) > 1
) AS sub;
```

## Files Created
- `/home/people_enricher/scrapers/msv/msv_scraper.py` - patched at line 522
- `/tmp/dedupe_people.sql` - initial attempt (failed with query_timeout)
- `/tmp/dedupe_people_batched.py` - batched attempt (killed during FK re-parenting)
- `/tmp/light_dedup.py` - lightweight approach (failed on FK)
- `/tmp/dedupe_with_fk.py` - FK re-parenting (deleted 92,834 rows)
- `/tmp/dedupe_with_fk_v2.py` - improved FK re-parenting
- `/tmp/dedupe_non_enriched.py` - removes non-enriched duplicates
- `/tmp/dedupe_winner.py` - winner selection approach
- `/tmp/dedupe_safe.py` - safe batched approach with JSONB merge
- `/tmp/dedupe_comprehensive.py` - comprehensive dedup script

## Commands Run
```bash
# Check MSV worker status
systemctl status msv-hardened@1 msv-hardened@2 msv-hardened@3 msv-hardened@4

# Verify NPI enrichment
psql -c "SELECT COUNT(*) FROM people.people WHERE extra_data ? 'msv_source' AND msv_date > NOW() - INTERVAL '1 hour';"

# Check task queue status
psql -c "SELECT task_type, status, COUNT(*) FROM people.tasks WHERE task_type LIKE '%msv%' GROUP BY 1,2;"
```