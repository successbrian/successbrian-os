-- MSV Garbage Names Cleanup SQL
-- Run every 4-6 hours via systemd timer or cron
-- Removes junk from msv_lookup task queue and people.people table

-- 1. Mark bad pending msv_lookup tasks as failed (so they won't be retried)
UPDATE people.tasks
SET status = 'failed',
    completed_at = now(),
    result_data = jsonb_build_object(
        'reason','junk_input',
        'details',jsonb_build_object(
            'first_name', prompt_data->>'first_name',
            'last_name', prompt_data->>'last_name'
        )
    )
WHERE task_type ILIKE '%msv_lookup%'
  AND status = 'pending'
  AND (
        prompt_data->>'first_name' IS NULL
        OR trim(prompt_data->>'first_name') = ''
        OR prompt_data->>'last_name' IS NULL
        OR trim(prompt_data->>'last_name') = ''
        OR length(trim(prompt_data->>'first_name')) < 2
        OR length(trim(prompt_data->>'last_name')) < 2
        OR trim(prompt_data->>'first_name') ~ '\d'
        OR trim(prompt_data->>'last_name') ~ '\d'
        OR trim(prompt_data->>'first_name') !~ '^[A-Za-z ]+$'
        OR trim(prompt_data->>'last_name') !~ '^[A-Za-z ]+$'
        OR lower(trim(prompt_data->>'first_name')) IN ('unknown','null','n/a','none','test','sample','placeholder')
        OR lower(trim(prompt_data->>'last_name')) IN ('unknown','null','n/a','none','test','sample','placeholder')
      );

-- 2. Delete bad person records in batches (to avoid long locks)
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
    RAISE NOTICE 'Finished cleaning bad names';
END $$;

-- 3. Verification: check remaining pending tasks validity
SELECT
  count(*)                                   AS pending_total,
  sum(CASE WHEN
          prompt_data->>'first_name' IS NOT NULL
          AND trim(prompt_data->>'first_name') <> ''
          AND prompt_data->>'last_name'  IS NOT NULL
          AND trim(prompt_data->>'last_name')  <> ''
          AND trim(prompt_data->>'first_name') !~ '\d'
          AND trim(prompt_data->>'last_name')  !~ '\d'
          AND trim(prompt_data->>'first_name') ~ '^[A-Za-z ]+$'
          AND trim(prompt_data->>'last_name')  ~ '^[A-Za-z ]+$'
          THEN 1 ELSE 0 END)                AS valid_pending,
  round(100.0 * sum(CASE WHEN
          prompt_data->>'first_name' IS NOT NULL
          AND trim(prompt_data->>'first_name') <> ''
          AND prompt_data->>'last_name'  IS NOT NULL
          AND trim(prompt_data->>'last_name')  <> ''
          AND trim(prompt_data->>'first_name') !~ '\d'
          AND trim(prompt_data->>'last_name')  !~ '\d'
          AND trim(prompt_data->>'first_name') ~ '^[A-Za-z ]+$'
          AND trim(prompt_data->>'last_name')  ~ '^[A-Za-z ]+$'
          THEN 1 ELSE 0 END) / count(*),2) AS pct_valid
FROM   people.tasks
WHERE  task_type ILIKE '%msv_lookup%'
  AND  status = 'pending';