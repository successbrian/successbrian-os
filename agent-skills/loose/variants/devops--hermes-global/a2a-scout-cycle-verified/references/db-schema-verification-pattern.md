# Database Schema Verification Pattern

## Purpose
City-scout skills may reference outdated database schemas, stale pipeline counts,
or incorrect connection patterns. This reference documents the verified live
schema and connection method as of Aug 7, 2026.

## Verified Connection Pattern

```python
import subprocess

def psql(query, db="ecosystem_central"):
    cmd = ['psql', '-U', 'successbrian', '-d', db, '-t', '-A', '-c', query]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        return f"ERROR: {result.stderr.strip()[:200]}"
    return result.stdout.strip()

def first_int(s):
    for line in s.split('\n'):
        line = line.strip()
        if line and line[0].isdigit():
            return int(line)
    return 0
```

**Do NOT use** `sudo -u postgres psql` — peer authentication fails for the
`successbrian` OS user. Direct `psql -U successbrian` works over local socket
with no `.pgpass`.

## Verified Schema Map (Aug 7, 2026)

| Data | Database | Schema | Table | Key Columns |
|------|----------|--------|-------|-------------|
| Pipeline counts | `people_unified` | `people` | `pipelines` | `pipeline`, `state`, `person_id` |
| Lead details | `people_unified` | `people` | `people` | `first_name`, `last_name`, `lead_score`, `primary_email`, `occupation`, `state`, `city` |
| Event registry | `people_unified` | `people` | `oliabo_events` | `name`, `event_date`, `metro`, `registrations`, `status` |
| Raw lead notes | `ecosystem_central` | `lead_scraper` | `oliabo_leads` | `full_name`, `location_city`, `location_state`, `notes`, `quality_score` |

## Common Pitfalls

- **`people.pipelines` does not exist in `ecosystem_central`** — the canonical
  pipeline table lives in `people_unified.people.pipelines`
- **`lead_scraper.oliabo_leads` has no `event_date` column** — events are
  tracked in `people_unified.people.oliabo_events`
- **Pipeline counts drift over time** — always query live rather than relying
  on skill documentation numbers

## When to Use This Reference
- A skill's database queries return "relation does not exist"
- Pipeline metrics in skill docs differ significantly from live counts
- Cross-checking schema before writing new cycle scripts
