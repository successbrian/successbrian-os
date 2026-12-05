# Read-only people duplicate forensic audit

Use this reference for live PostgreSQL audits of `people_unified.people` or similarly large person tables. It is evidence-oriented and intentionally performs no writes.

## Preflight

Verify the database, schema, table, columns, indexes, index validity, partial predicates, uniqueness, and constraints before trusting SQL:

```sql
SELECT current_database(), current_user, current_setting('TimeZone');

SELECT column_name, data_type, character_maximum_length, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'people' AND table_name = 'people'
ORDER BY ordinal_position;

SELECT indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'people' AND tablename = 'people'
ORDER BY indexname;

SELECT indexrelid::regclass AS index_name,
       indisvalid AS is_valid,
       indisunique AS is_unique,
       indisprimary AS is_primary,
       pg_get_indexdef(indexrelid) AS definition
FROM pg_index
WHERE indrelid = 'people.people'::regclass
ORDER BY index_name;

SELECT conname, contype, pg_get_constraintdef(oid) AS definition, convalidated
FROM pg_constraint
WHERE conrelid = 'people.people'::regclass
ORDER BY conname;
```

An invalid unique index is not an enforcement mechanism. A partial unique index protects only rows matching its predicate. A surrogate primary key on `id` does not prevent duplicate business identities.

## Identity-key definitions

Name-only key:

```sql
lower(trim(first_name)), lower(trim(last_name))
```

Name + location key:

```sql
lower(trim(first_name)),
lower(trim(last_name)),
lower(trim(city)),
lower(trim(state))
```

Exclude null and blank components from each key and report the excluded row count as an unusable cohort. Keep normalization identical in every CTE and attribution query.

## Duplicate-group metrics

Name-only:

```sql
WITH g AS (
  SELECT lower(trim(first_name)) AS fn,
         lower(trim(last_name)) AS ln,
         count(*) AS n
  FROM people.people
  WHERE first_name IS NOT NULL
    AND last_name IS NOT NULL
    AND trim(first_name) <> ''
    AND trim(last_name) <> ''
  GROUP BY 1, 2
  HAVING count(*) > 1
)
SELECT count(*) AS duplicate_groups,
       sum(n) AS rows_in_duplicate_groups,
       sum(n - 1) AS excess_rows,
       max(n) AS largest_group,
       min(n) AS smallest_group
FROM g;
```

Name + city + state:

```sql
WITH g AS (
  SELECT lower(trim(first_name)) AS fn,
         lower(trim(last_name)) AS ln,
         lower(trim(city)) AS city,
         lower(trim(state)) AS st,
         count(*) AS n
  FROM people.people
  WHERE first_name IS NOT NULL
    AND last_name IS NOT NULL
    AND trim(first_name) <> ''
    AND trim(last_name) <> ''
    AND city IS NOT NULL
    AND state IS NOT NULL
    AND trim(city) <> ''
    AND trim(state) <> ''
  GROUP BY 1, 2, 3, 4
  HAVING count(*) > 1
)
SELECT count(*) AS duplicate_groups,
       sum(n) AS rows_in_duplicate_groups,
       sum(n - 1) AS excess_rows,
       max(n) AS largest_group,
       min(n) AS smallest_group
FROM g;
```

Report `rows_in_duplicate_groups` and `excess_rows` separately. Do not label either as a count of unique people without stating the key and residual ambiguity.

## Source/process attribution

Collect source presence per duplicate group, then rank cohorts:

```sql
WITH g AS (
  SELECT lower(trim(first_name)) AS fn,
         lower(trim(last_name)) AS ln,
         lower(trim(city)) AS city,
         lower(trim(state)) AS st,
         count(*) AS n,
         array_agg(DISTINCT source)
           FILTER (WHERE source IS NOT NULL AND trim(source) <> '') AS sources,
         array_agg(DISTINCT campaign_tag)
           FILTER (WHERE campaign_tag IS NOT NULL AND trim(campaign_tag) <> '') AS campaign_tags
  FROM people.people
  WHERE first_name IS NOT NULL
    AND last_name IS NOT NULL
    AND trim(first_name) <> ''
    AND trim(last_name) <> ''
    AND city IS NOT NULL
    AND state IS NOT NULL
    AND trim(city) <> ''
    AND trim(state) <> ''
  GROUP BY 1, 2, 3, 4
  HAVING count(*) > 1
),
source_presence AS (
  SELECT unnest(sources) AS source, n
  FROM g
)
SELECT source,
       count(*) AS duplicate_groups,
       sum(n) AS rows_in_duplicate_groups,
       sum(n - 1) AS excess_rows
FROM source_presence
GROUP BY source
ORDER BY rows_in_duplicate_groups DESC, duplicate_groups DESC;
```

Also inspect `sources[]`, `tags[]`, `msv_source`, `created_date`, `last_processed_by`, and `extra_data` markers. Source labels may describe migration/backfill paths rather than original acquisition. A source present in a group is evidence of participation, not proof of sole causation.

## Child-table evidence

The child tables commonly have uniqueness scoped to `(person_id, value)`, so the same value can occur under multiple person IDs.

Emails across person IDs:

```sql
WITH g AS (
  SELECT lower(trim(email)) AS email_key,
         count(*) AS email_rows,
         count(DISTINCT person_id) AS person_ids
  FROM people.emails
  WHERE email IS NOT NULL AND trim(email) <> ''
  GROUP BY 1
  HAVING count(DISTINCT person_id) > 1
)
SELECT count(*) AS duplicate_email_groups,
       sum(email_rows) AS email_rows_in_groups,
       sum(email_rows - person_ids) AS excess_email_rows,
       max(person_ids) AS largest_person_id_spread
FROM g;
```

Phones across person IDs:

```sql
WITH g AS (
  SELECT trim(phone) AS phone_key,
         count(*) AS phone_rows,
         count(DISTINCT person_id) AS person_ids
  FROM people.phones
  WHERE phone IS NOT NULL AND trim(phone) <> ''
  GROUP BY 1
  HAVING count(DISTINCT person_id) > 1
)
SELECT count(*) AS duplicate_phone_groups,
       sum(phone_rows) AS phone_rows_in_groups,
       sum(phone_rows - person_ids) AS excess_phone_rows,
       max(person_ids) AS largest_person_id_spread
FROM g;
```

Addresses across person IDs:

```sql
WITH g AS (
  SELECT lower(trim(street)) AS street_key,
         lower(trim(city)) AS city_key,
         lower(trim(state)) AS state_key,
         lower(trim(zip)) AS zip_key,
         count(*) AS address_rows,
         count(DISTINCT person_id) AS person_ids
  FROM people.addresses
  WHERE street IS NOT NULL AND trim(street) <> ''
    AND city IS NOT NULL AND trim(city) <> ''
    AND state IS NOT NULL AND trim(state) <> ''
  GROUP BY 1, 2, 3, 4
  HAVING count(DISTINCT person_id) > 1
)
SELECT count(*) AS duplicate_address_groups,
       sum(address_rows) AS address_rows_in_groups,
       sum(address_rows - person_ids) AS excess_address_rows,
       max(person_ids) AS largest_person_id_spread
FROM g;
```

## Large-table operating rules

- Run one heavy aggregate at a time on 200M+ row tables.
- Use background read-only psql with a long timeout for long scans.
- Before starting another scan, inspect `pg_stat_activity` for `BufferMapping`, `DataFileRead`, lock waits, and other long-running audits.
- Existing expression indexes help only when the query expression and predicate match.
- `pg_stat_user_tables.n_live_tup` is an estimate, not an exact count.
- Historical/reference counts are not live evidence. If a query does not finish, report the completed scope and mark the unfinished metric unavailable.

## Caveats

- Name-only matches can represent distinct people.
- Name + city + state can still merge same-name people in the same city; zip, DOB, employer, occupation, and other deep evidence may be needed.
- Null/blank location values must be excluded or reported separately.
- Source tags can be migration labels, campaign labels, or enrichment labels and may not identify the original creator.
- Child-table matches are corroborating evidence, not automatic proof of identity.
