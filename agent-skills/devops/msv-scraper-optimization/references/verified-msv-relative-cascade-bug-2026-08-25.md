# Verified MSV Scraper Relative Cascade Bug (Aug 25, 2026)

## Summary
Critical bug in `verified_msv_scraper.py` `_write_related_to()` function (lines 500-550) causing **5.2M `msv_verified` connections to have `connected_person_id = NULL`** (only 38.4% match rate vs 88.4% for `msv_scraper` source).

## Root Cause

**Missing try/except around INSERT into `people.people` for msv_pending relatives** (lines 528-532):

```python
# NEW: Create relative as separate lead if not exists
if not match:
    parts = name.split()
    first, last = parts[0], " ".join(parts[1:])
    cur.execute("""
        INSERT INTO people.people (first_name, last_name, status)
        VALUES (%s, %s, 'msv_pending')
        RETURNING id
    """, [first, last])
    new_person = cur.fetchone()
    if new_person:
        connected_pid = new_person[0]
        cur.execute("""
            INSERT INTO people.tasks (person_id, task_type, status, priority, source_group)
            VALUES (%s, 'verified_msv_enrich', 'pending', 50, 'msv_relative_seed')
        """, [connected_pid])
```

**If this INSERT fails** (duplicate key, DB hiccup, any exception), the exception bubbles up unhandled → **entire transaction rolls back** → `personal_connections` entry is NEVER written.

**Contrast with regular `msv_scraper.py` `_seed_relatives()` (lines 502-517)** which wraps the same INSERT in try/except:
```python
try:
    cur.execute("""
        INSERT INTO people.people (first_name, last_name, status)
        VALUES (%s, %s, 'msv_pending')
        RETURNING id
    """, [first, last])
    result = cur.fetchone()
    if result:
        connected_pid = result[0]
        cur.execute("""
            INSERT INTO people.tasks (person_id, task_type, status, priority, source_group)
            VALUES (%s, 'msv_lookup', 'pending', 50, 'msv_relative_seed')
        """, [connected_pid])
except Exception as ex:
    # Log but don't fail
    log.warning(f"Relative person create failed: {ex}")
# Connection insert continues below regardless
```

## Secondary Issue
Line 545: `ON CONFLICT DO NOTHING` with **no conflict target** — PostgreSQL no-op that doesn't prevent duplicates (1,800+ duplicates for "Young Kim", etc.)

## Fix Required

Wrap the INSERT in try/except (matching regular scraper pattern) AND add proper ON CONFLICT target.

```python
# NEW: Create relative as separate lead if not exists
if not match:
    parts = name.split()
    first, last = parts[0], " ".join(parts[1:])
    try:
        cur.execute("""
            INSERT INTO people.people (first_name, last_name, status)
            VALUES (%s, %s, 'msv_pending')
            RETURNING id
        """, [first, last])
        new_person = cur.fetchone()
        if new_person:
            connected_pid = new_person[0]
            cur.execute("""
                INSERT INTO people.tasks (person_id, task_type, status, priority, source_group)
                VALUES (%s, 'verified_msv_enrich', 'pending', 50, 'msv_relative_seed')
            """, [connected_pid])
    except Exception as ex:
        log.warning(f"Relative person create failed: {ex}")
        # Continue to write connection even if person creation fails

# Write connection (always executes)
cur.execute("""
    INSERT INTO people.personal_connections
        (person_id, connected_name, connected_person_id, source)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (person_id, connected_name, source) DO NOTHING
""", [person_id, name, connected_pid, source])
```

Note: Add unique constraint on `(person_id, connected_name, source)` for the ON CONFLICT to work, or use an existing unique index if one exists.

## Impact
- **5.2M connections** with NULL `connected_person_id` that should have been resolved
- **12,431 msv_pending people** currently in queue (created from successful inserts) but many more lost
- Relative cascade (creating tasks for relatives) is broken for verified scraper
- Regular `msv_scraper` works correctly (88.4% match rate) because it has the try/except

## Detection Query
```sql
SELECT source, COUNT(*) as total, 
       COUNT(connected_person_id) AS with_pid,
       ROUND(100.0 * COUNT(connected_person_id) / COUNT(*), 2) AS pct_matched
FROM people.personal_connections 
WHERE source IN ('msv_verified','msv_scraper') 
GROUP BY source;
```

## Related Files
- `/home/people_enricher/scrapers/msv/verified_msv_scraper.py` — lines 500-550 (`_write_related_to`)
- `/home/people_enricher/scrapers/msv/msv_scraper.py` — lines 471-531 (`_seed_relatives`) — correct pattern