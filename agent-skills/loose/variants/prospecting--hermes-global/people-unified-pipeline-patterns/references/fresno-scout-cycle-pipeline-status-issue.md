# Fresno Scout Cycle — Pipeline Status Issue (Verified Sep 11, 2026)

> ⚠️ This skill is **user-owned** (`fresno-scout-cycle`). It uses `status='new'` in the pipeline linking SQL example.
>
> **Recommended action:** Contact the skill owner or run `hermes curator adopt fresno-scout-cycle` to make it curator-managed before patching.

## The Issue

The `fresno-scout-cycle` skill's "Working Cross-City Scout Pattern" example shows:

```sql
INSERT INTO people.pipelines (person_id, pipeline, status)
SELECT p.id, 'oliabo_chicago', 'new'  -- ❌ WRONG
FROM people.people p
WHERE p.state = 'CA' 
  AND LOWER(p.city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford');
```

## The Correct Pattern

The `people.pipelines` table has a CHECK constraint that rejects `'new'` as a status value. Valid values are:

```
'suspect', 'prospect', 'customer', 'downline', 'upline', 'crossline', 
'closed_won', 'closed_lost', 'dormant', 'never_approached'
```

**Correct SQL:**

```sql
INSERT INTO people.pipelines (person_id, pipeline, status)
SELECT p.id, 'oliabo_chicago', 'suspect'  -- ✅ CORRECT
FROM people.people p
WHERE p.state = 'CA' 
  AND LOWER(p.city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford');
```

## Why This Matters

Using `'new'` will cause the INSERT to fail with:
```
ERROR: new row for relation "pipelines" violates check constraint "pipelines_status_check"
```

In cron mode, this error may be swallowed silently, resulting in `INSERT 0 0` with no leads linked. Always use `'suspect'` for new discoveries.