# Critical Insert Pitfalls — Aug 24, 2026 Session

## 1. Pipeline Column Name: `pipeline` NOT `pipeline_name`

The `people.pipelines` table column is `pipeline` (text), NOT `pipeline_name`.
Using the wrong column name causes a silent INSERT failure:

```
ERROR:  column "pipeline_name" does not exist
```

Fix: Use `pipeline` in all INSERT INTO people.pipelines statements.

## 2. CSV Array Format for PostgreSQL COPY

When loading a CSV into a table with `text[]` columns via \copy, use `{}`
for empty arrays — NOT `[]`:

```
ERROR:  malformed array literal: "[]"
```

Fix: Write `{}` in the CSV for empty text[] fields.

## 3. memory_writer Role Has TCP Access to people_unified

Verified Aug 24, 2026: `memory_writer` role with `PGPASSWORD='Mem0ry_Wr1t3!2026'`
and `psql -h 127.0.0.1` works for people_unified database (not just ecosystem_central).

## 4. NOT EXISTS Against Full people.people Causes Timeout

NOT EXISTS(subquery against people.people with 830K+ rows) causes 120s+ timeout.
Fix: Two-phase dedup — stage leads in temp table, run a single VALUES JOIN to
find existing matches, filter in Python, then INSERT without NOT EXISTS.