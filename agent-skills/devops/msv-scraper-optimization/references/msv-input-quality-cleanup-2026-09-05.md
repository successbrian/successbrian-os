# MSV Input Quality Cleanup – 2026-09-05

## Summary
On 2026-09-05, a cleanup operation was performed to remove junk input that was degrading MSV scraper performance. The cleanup targeted two locations:

1. **Pending MSV lookup tasks** (`people.tasks` where `task_type ILIKE '%msv_lookup%' AND status = 'pending'`) that had missing, blank, too‑short, numeric, or non‑alphabetic first/last names, or contained known junk placeholders (test, null, unknown, n/a, test, sample, placeholder). These tasks were marked `failed` (or `cancelled`) so they would not be retried.

2. **Invalid person records** (`people.people`) where `first_name` or `last_name` was NULL, empty, a single character, contained digits, or consisted only of the junk placeholders listed above. These rows were deleted in batches to avoid long table locks.

## Impact
- **Tasks cleaned:** 13,913 pending MSV tasks marked as failed/cancelled.
- **Person records removed:** ≈ 342,000 invalid name rows deleted from `people.people`.
- **Result:** The MSV scraper now receives only well‑formed name prompts, reducing wasted HTTP requests, Cloudflare challenges, and “not found” outcomes. Subsequent enrichment runs show a higher proportion of successful (`found`) outcomes.

## Verification
After running the cleanup, the proportion of pending tasks with valid names rose from ~60‑70 % to > 90 %. Enrichment rates increased in the following hour.

## Re‑usable Cleanup SQL
The cleanup can be repeated periodically (e.g., every 4–6 hours) with the following SQL:

```sql
-- Clean pending MSV tasks with junk input
UPDATE people.tasks
SET    status = 'failed',
       completed_at = now(),
       result_data = jsonb_build_object(
                         'reason','junk_input',
                         'details',jsonb_build_object(
                           'first_name', prompt_data->>'first_name',
                           'last_name',  prompt_data->>'last_name'
                         )
                       )
WHERE  task_type ILIKE '%msv_lookup%'
  AND  status = 'pending'
  AND (
        prompt_data->>'first_name' IS NULL
        OR trim(prompt_data->>'first_name') = ''
        OR prompt_data->>'last_name'  IS NULL
        OR trim(prompt_data->>'last_name')  = ''
        OR length(trim(prompt_data->>'first_name')) < 2
        OR length(trim(prompt_data->>'last_name')) < 2
        OR trim(prompt_data->>'first_name') ~ '\d'
        OR trim(prompt_data->>'last_name')  ~ '\d'
        OR trim(prompt_data->>'first_name') !~ '^[A-Za-z'\''\-\s]+$'
        OR trim(prompt_data->>'last_name')  !~ '^[A-Za-z'\''\-\s]+$'
        OR lower(trim(prompt_data->>'first_name')) IN ('unknown','null','n/a','none','test','sample','placeholder')
        OR lower(trim(prompt_data->>'last_name')) IN ('unknown','null','n/a','none','test','sample','placeholder')
      );
COMMIT;

-- Delete invalid person records (run in batches to avoid long locks)
DO $$
DECLARE
    v_count INTEGER;
BEGIN
    LOOP
        WITH del AS (
            SELECT id FROM people.people
            WHERE (first_name IS NULL
                   OR trim(first_name) = ''
                   OR last_name IS NULL
                   OR trim(last_name) = ''
                   OR length(trim(first_name)) < 2
                   OR length(trim(last_name)) < 2
                   OR trim(first_name) ~ '\d'
                   OR trim(last_name) ~ '\d'
                   OR trim(first_name) !~ '^[A-Za-z ]+$'
                   OR trim(last_name) !~ '^[A-Za-z ]+$'
                   OR lower(trim(first_name)) IN ('unknown','null','n/a','none','test','sample','placeholder')
                   OR lower(trim(last_name)) IN ('unknown','null','n/a','none','test','sample','placeholder'))
            LIMIT 10000
            FOR UPDATE SKIP LOCKED
        )
        DELETE FROM people.people
        WHERE id IN (SELECT id FROM del)
        RETURNING 1 INTO v_count;
        EXIT WHEN v_count IS NULL;
    END LOOP;
END $$;
```

Add this to a systemd‑timer or cron job to keep the input queue clean on an ongoing basis.

## References
- Conversation log: 2026-09-05 (Altair session) – user request to “get rid of those names out of the database”.
- Skill: msv-scraper-optimization (devops/msv-scraper-optimization)