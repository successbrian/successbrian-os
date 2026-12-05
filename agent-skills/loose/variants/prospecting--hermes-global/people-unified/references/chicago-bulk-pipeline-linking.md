# Bulk Pipeline Linking — NPI Providers to City Pipeline

## Pattern: `INSERT ... SELECT ... LIMIT` in a Loop

When you have 23,000+ providers in `people.people` with a known source (e.g. `source = 'npi_chicago'`) who are NOT yet in the city pipeline (`oliabo_chicago`), individual inserts are too slow. Use chunked batch linking:

```python
import subprocess

def link_pipeline(source, pipeline, chunk_size=10000):
    """Link all people with a given source to a pipeline in chunks."""
    total = int(subprocess.run(
        ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
         '-d', 'people_unified', '-tA', '-c',
         f"SELECT COUNT(*) FROM people.people p WHERE p.source = '{source}' "
         f"AND NOT EXISTS (SELECT 1 FROM people.pipelines pl "
         f"WHERE pl.person_id = p.id AND pl.pipeline = '{pipeline}');"],
        capture_output=True, text=True, timeout=15
    ).stdout.strip())
    
    linked = 0
    while linked < total:
        limit = min(chunk_size, total - linked)
        r = subprocess.run(['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
            '-d', 'people_unified', '-c',
            f"INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score) "
            f"SELECT p.id, '{pipeline}', 'suspect', COALESCE(NULLIF(p.city, ''), 'Chicago'), 'IL', "
            f"COALESCE(p.lead_score, 55) FROM people.people p "
            f"WHERE p.source = '{source}' AND NOT EXISTS ("
            f"SELECT 1 FROM people.pipelines pl WHERE pl.person_id = p.id AND pl.pipeline = '{pipeline}'"
            f") LIMIT {limit} ON CONFLICT DO NOTHING;"],
            capture_output=True, text=True, timeout=30)
        linked += limit
        if r.returncode != 0:
            print(f"  Error: {r.stderr}")
            break
    return linked
```

## Requirements

1. **`people.people.source` must be indexed** — use exact match (`source = 'npi_chicago'`), not LIKE patterns. This query must return instantly for the loop to be fast.
2. **`people.pipelines` has no unique constraint** — `ON CONFLICT DO NOTHING` does NOT deduplicate naturally. The `NOT EXISTS` subquery handles dedup.
3. **Pipeline status must be valid** — only `suspect`, `prospect`, `customer`, `downline`, `upline`, `crossline`, `closed_won`, `closed_lost`, `dormant`, `never_approached`. Do NOT use `'new'`, `'pending'`, `'confirmed'`, or any other value.
4. **Chunk size**: 10,000 works reliably. 20,000 may cause timeouts on the subprocess.
5. **Geo-tag separately** — Pipeline linking adds the person to the pipeline but does NOT add geo tags. Run a separate UPDATE for tags:
   ```sql
   UPDATE people.people SET tags = array_append(tags, 'geo:chicago_25mi')
   WHERE source = 'npi_chicago' AND NOT ('geo:chicago_25mi' = ANY(tags));
   ```

## Proven

- Jul 13, 2026: 23,545 NPI Chicago providers linked to `oliabo_chicago` pipeline in 3 batches of ~10K. Went from 363,442 → 386,997.
- Each batch: ~3-5 seconds. Total wall time: ~15 seconds.
