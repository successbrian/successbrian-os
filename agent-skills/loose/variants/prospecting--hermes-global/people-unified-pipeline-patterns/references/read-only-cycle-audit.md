# Read-Only Cycle Audit Reference

## Purpose

Use this reference when a Fresno/Oliabo cycle must decide between **new web inserts** and **orphan reconciliation**. It captures the verified read-only workflow from the September 11, 2026 `people_unified` audit. It intentionally contains no database passwords.

## Fixed scope

- Geography: California cities `fresno`, `clovis`, `madera`, `visalia`, `tulare`, `hanford`.
- Target pipeline in the audited cycle: `oliabo_atlanta`.
- Source of interest: `atlanta_search`.
- Audit timestamp: `2026-09-11 08:15:55.382724-05`.
- Safety: use `SELECT` only, `ON_ERROR_STOP=1`, `SET statement_timeout`, and a bounded timeout.

## Reusable SQL

### A. Source coverage and recent activity

```sql
SELECT
    COUNT(*) AS source_total,
    COUNT(*) FILTER (WHERE lower(state) = 'ca') AS source_ca,
    COUNT(*) FILTER (
        WHERE lower(state) = 'ca'
          AND lower(city) IN (
              'fresno','clovis','madera','visalia','tulare','hanford'
          )
    ) AS source_target,
    COUNT(*) FILTER (
        WHERE lower(state) = 'ca'
          AND lower(city) IN (
              'fresno','clovis','madera','visalia','tulare','hanford'
          )
          AND created_date >= CURRENT_DATE - INTERVAL '7 days'
    ) AS source_target_last_7d,
    COUNT(*) FILTER (
        WHERE lower(state) = 'ca'
          AND lower(city) IN (
              'fresno','clovis','madera','visalia','tulare','hanford'
          )
          AND created_date >= CURRENT_DATE
    ) AS source_target_today
FROM people.people
WHERE source = 'atlanta_search';
```

### B. Source linkage by target city

```sql
SELECT
    lower(p.city) AS city,
    COUNT(*) AS source_rows,
    COUNT(*) FILTER (
        WHERE EXISTS (
            SELECT 1
            FROM people.pipelines pl
            WHERE pl.person_id = p.id
              AND pl.pipeline = 'oliabo_atlanta'
        )
    ) AS linked_rows,
    COUNT(*) FILTER (
        WHERE NOT EXISTS (
            SELECT 1
            FROM people.pipelines pl
            WHERE pl.person_id = p.id
              AND pl.pipeline = 'oliabo_atlanta'
        )
    ) AS orphan_rows
FROM people.people p
WHERE p.source = 'atlanta_search'
  AND lower(p.state) = 'ca'
  AND lower(p.city) IN (
      'fresno','clovis','madera','visalia','tulare','hanford'
  )
GROUP BY lower(p.city)
ORDER BY lower(p.city);
```

### C. Pipeline maturity and duplicate pressure

```sql
SELECT
    COUNT(*) AS pipeline_rows,
    COUNT(DISTINCT person_id) AS distinct_people,
    COUNT(*) FILTER (WHERE status = 'suspect') AS suspect_rows,
    COUNT(*) FILTER (WHERE status = 'dormant') AS dormant_rows,
    COUNT(*) FILTER (WHERE status = 'closed_lost') AS closed_lost_rows,
    MAX(created_at) AS latest_pipeline_created_at,
    MAX(date_entered) AS latest_date_entered
FROM people.pipelines
WHERE pipeline = 'oliabo_atlanta'
  AND lower(state) = 'ca'
  AND lower(city) IN (
      'fresno','clovis','madera','visalia','tulare','hanford'
  );
```

Duplicate/excess rows:

```sql
WITH x AS (
    SELECT
        COUNT(*) AS rows,
        COUNT(DISTINCT person_id) AS people
    FROM people.pipelines
    WHERE pipeline = 'oliabo_atlanta'
      AND lower(state) = 'ca'
      AND lower(city) IN (
          'fresno','clovis','madera','visalia','tulare','hanford'
      )
)
SELECT
    rows,
    people,
    rows - people AS excess_rows,
    ROUND(100.0 * (rows - people) / rows, 4) AS excess_pct
FROM x;
```

### D. All-source orphan rate

```sql
WITH counts AS (
    SELECT
        COUNT(*) AS all_target_people,
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1
                FROM people.pipelines pl
                WHERE pl.person_id = p.id
                  AND pl.pipeline = 'oliabo_atlanta'
            )
        ) AS linked,
        COUNT(*) FILTER (
            WHERE NOT EXISTS (
                SELECT 1
                FROM people.pipelines pl
                WHERE pl.person_id = p.id
                  AND pl.pipeline = 'oliabo_atlanta'
            )
        ) AS orphans
    FROM people.people p
    WHERE lower(p.state) = 'ca'
      AND lower(p.city) IN (
          'fresno','clovis','madera','visalia','tulare','hanford'
      )
)
SELECT
    *,
    ROUND(100.0 * linked / all_target_people, 4) AS linked_pct,
    ROUND(100.0 * orphans / all_target_people, 4) AS orphan_pct
FROM counts;
```

### E. Orphan source breakdown

```sql
SELECT
    p.source,
    COUNT(*) AS target_people,
    COUNT(*) FILTER (
        WHERE NOT EXISTS (
            SELECT 1
            FROM people.pipelines pl
            WHERE pl.person_id = p.id
              AND pl.pipeline = 'oliabo_atlanta'
        )
    ) AS orphan_vs_target_pipeline
FROM people.people p
WHERE lower(p.state) = 'ca'
  AND lower(p.city) IN (
      'fresno','clovis','madera','visalia','tulare','hanford'
  )
GROUP BY p.source
HAVING COUNT(*) FILTER (
    WHERE NOT EXISTS (
        SELECT 1
        FROM people.pipelines pl
        WHERE pl.person_id = p.id
          AND pl.pipeline = 'oliabo_atlanta'
    )
) > 0
ORDER BY orphan_vs_target_pipeline DESC, target_people DESC, p.source;
```

### F. Actionable orphan filter

This is a **review candidate** query, not an automatic write query. It excludes the low-evidence `address_reclaim` source and requires a usable name and score.

```sql
SELECT
    p.source,
    COUNT(*) AS actionable_orphans,
    COUNT(*) FILTER (WHERE p.lead_score >= 50) AS score_ge_50,
    COUNT(*) FILTER (WHERE p.lead_score >= 40) AS score_ge_40,
    COUNT(*) FILTER (
        WHERE p.primary_email IS NOT NULL
          AND btrim(p.primary_email) <> ''
    ) AS with_email,
    COUNT(*) FILTER (
        WHERE p.whatsapp IS NOT NULL
          AND btrim(p.whatsapp) <> ''
    ) AS with_whatsapp,
    COUNT(*) FILTER (WHERE p.extra_data ? 'npi') AS with_npi,
    COUNT(*) FILTER (WHERE p.extra_data ? 'source_url') AS with_source_url
FROM people.people p
WHERE lower(p.state) = 'ca'
  AND lower(p.city) IN (
      'fresno','clovis','madera','visalia','tulare','hanford'
  )
  AND NOT EXISTS (
      SELECT 1
      FROM people.pipelines pl
      WHERE pl.person_id = p.id
        AND pl.pipeline = 'oliabo_atlanta'
  )
  AND p.source <> 'address_reclaim'
  AND p.lead_score >= 40
  AND p.first_name IS NOT NULL
  AND btrim(p.first_name) <> ''
  AND p.last_name IS NOT NULL
  AND btrim(p.last_name) <> ''
  AND length(btrim(p.first_name)) >= 2
  AND length(btrim(p.last_name)) >= 2
GROUP BY p.source
ORDER BY actionable_orphans DESC, p.source;
```

## Verified September 11, 2026 snapshot

### `atlanta_search`

- Total rows: **40,452**
- CA rows: **40,395**
- Target-geography rows: **36,968**
- Target rows created in the prior 7 days: **326**
- Target rows created today: **1**
- Target rows linked to `oliabo_atlanta`: **36,968 / 36,968 (100%)**
- Target orphans: **0**

City linkage was complete in every target city:

| City | Rows | Linked | Orphans |
|---|---:|---:|---:|
| clovis | 4,354 | 4,354 | 0 |
| fresno | 18,730 | 18,730 | 0 |
| hanford | 2,661 | 2,661 | 0 |
| madera | 3,154 | 3,154 | 0 |
| tulare | 1,898 | 1,898 | 0 |
| visalia | 6,171 | 6,171 | 0 |

### Pipeline state

- `oliabo_atlanta` target rows: **821,471**
- Distinct target people: **809,274**
- Suspect rows: **821,371**
- Dormant rows: **100**
- Closed-lost rows: **0**
- Excess duplicate rows: **12,197 (1.4848%)**
- People with duplicate pipeline rows: **8,397**
- Maximum rows for one person: **102**

### All-source orphan pool

- Target-geography people: **810,761**
- Linked to `oliabo_atlanta`: **808,909**
- Orphans: **1,852**
- Linked percentage: **99.7716%**
- Orphan percentage: **0.2284%**

Orphan source breakdown:

| Source | Target people | Orphans |
|---|---:|---:|
| address_reclaim | 1,737 | 1,737 |
| nashville_search | 123,893 | 99 |
| chicago_search | 18,535 | 11 |
| rula_directory | 3 | 3 |
| wellness_com | 38 | 1 |
| yc_founder | 1 | 1 |

### Actionable versus quarantine

The quality-filtered orphan set was **112** records:

- `nashville_search`: **97**
- `chicago_search`: **11**
- `rula_directory`: **3**
- `wellness_com`: **1**
- Score >= 50: **97**
- With NPI: **11**
- With source URL: **98**
- All 112 were already linked to another pipeline.

The largest raw orphan source, `address_reclaim`, was **not** actionable without manual validation:

- Rows: **1,737**
- All had null lead scores
- All lacked email and WhatsApp
- All lacked NPI and source URL
- All contained only `addr_relink_key` in `extra_data`
- All were unlinked to `oliabo_atlanta`

## Decision rule learned

For this snapshot, the safe recommendation was:

1. **Do not prioritize new web inserts.** `atlanta_search` target coverage was already 100% linked, including 326 recent records with zero orphans.
2. **Prioritize a scoped orphan review.** Start with the 112 quality-filtered candidates, verify identity/deduplication and existing cross-pipeline links, then reconcile only validated records.
3. **Quarantine `address_reclaim`.** Its 1,737 records dominate the raw orphan count but have no score, contact, NPI, or source URL evidence; bulk-linking them would create noise.
4. **Use bounded writes later.** If a write cycle is authorized, capture before/after counts, use `status = 'suspect'`, and process in bounded batches.

## Performance and reporting lessons

- Exact `source = 'atlanta_search'` and indexed pipeline filters are much safer than broad `LIKE` scans on the large people table.
- A direct join/count over the full target geography can take tens of seconds; set a statement timeout and run long read-only audits in the background when needed.
- A background terminal job may exit successfully while the tool transcript retains only a one-line summary; use `process(action='log')` or `process(action='wait')` to recover the actual output before reporting metrics.
- Do not report estimates or infer missing output. If a query result is truncated or unavailable, rerun a smaller indexed query or state that the metric was not verified.
- Keep credentials out of SQL, command history, reports, and skill references.
