-- Batch deduplication script for people.people by (first_name, last_name)
-- Collapses duplicate names into a single row per name, merging enrichment data

-- Step 1: Create a temporary table with the "best" row for each name
DROP TABLE IF EXISTS people.temp_best_people;
CREATE TEMP TABLE people.temp_best_people AS
SELECT
    id AS best_id,
    first_name,
    last_name,
    -- Score: count of non-null enrichment arrays (phones, addresses, relatives, emails)
    (
        (CASE WHEN extra_data ? 'msv_phones'   AND jsonb_array_length(extra_data->'msv_phones')   > 0 THEN 1 ELSE 0 END) +
        (CASE WHEN extra_data ? 'msv_addresses' AND jsonb_array_length(extra_data->'msv_addresses') > 0 THEN 1 ELSE 0 END) +
        (CASE WHEN extra_data ? 'msv_relatives'  AND jsonb_array_length(extra_data->'msv_relatives')  > 0 THEN 1 ELSE 0 END) +
        (CASE WHEN extra_data ? 'msv_emails'     AND jsonb_array_length(extra_data->'msv_emails')     > 0 THEN 1 ELSE 0 END)
    ) AS enrichment_score,
    msv_date,
    ROW_NUMBER() OVER (
        PARTITION BY first_name, last_name
        ORDER BY
            (
                (CASE WHEN extra_data ? 'msv_phones'   AND jsonb_array_length(extra_data->'msv_phones')   > 0 THEN 1 ELSE 0 END) +
                (CASE WHEN extra_data ? 'msv_addresses' AND jsonb_array_length(extra_data->'msv_addresses') > 0 THEN 1 ELSE 0 END) +
                (CASE WHEN extra_data ? 'msv_relatives'  AND jsonb_array_length(extra_data->'msv_relatives')  > 0 THEN 1 ELSE 0 END) +
                (CASE WHEN extra_data ? 'msv_emails'     AND jsonb_array_length(extra_data->'msv_emails')     > 0 THEN 1 ELSE 0 END)
            ) DESC,
            msv_date DESC NULLS LAST,
            id
    ) AS rn
FROM people.people
WHERE extra_data ? 'msv_source'   -- Focus on enriched rows; adjust as needed
;

-- Step 2: Update the best rows with merged data from duplicates
DO $$
DECLARE
    rec RECORD;
BEGIN
    FOR rec IN
        SELECT
            w.best_id AS winner_id,
            l.id AS loser_id,
            w.first_name,
            w.last_name,
            -- Merge extra_data: winner || loser (JSONB concat, loser wins conflicts for simplicity)
            w.extra_data || l.extra_data AS merged_extra,
            -- Merge separate array columns if they exist
            COALESCE(w.phones, '{}'::text[]) || COALESCE(l.phones, '{}'::text[]) AS merged_phones,
            COALESCE(w.emails, '{}'::text[]) || COALESCE(l.emails, '{}'::text[]) AS merged_emails,
            COALESCE(w.addresses, '{}'::text[]) || COALESCE(l.addresses, '{}'::text[]) AS merged_addresses
        FROM people.temp_best_people w
        JOIN people.people l ON w.first_name = l.first_name AND w.last_name = l.last_name
        WHERE w.rn = 1 AND l.id != w.best_id
    LOOP
        UPDATE people.people
        SET
            extra_data = rec.merged_extra,
            phones     = rec.merged_phones,
            emails     = rec.merged_emails,
            addresses  = rec.merged_addresses,
            msv_result = 'found',
            status     = 'enriched',
            msv_date   = NOW()
        WHERE id = rec.winner_id;
    END LOOP;
END $$;

-- Step 3: Delete all loser rows (keep only winners where rn = 1)
DELETE FROM people.people p
USING people.temp_best_people t
WHERE p.id = t.id
  AND t.rn > 1;

-- Step 4: Clean up
DROP TABLE people.temp_best_people;

-- Step 5: Vacuum to update statistics
VACUUM ANALYZE people.people;

-- Verification: Check for remaining duplicates
SELECT first_name, last_name, COUNT(*) AS cnt
FROM people.people
GROUP BY first_name, last_name
HAVING COUNT(*) > 1
ORDER BY cnt DESC
LIMIT 10;