# Cross-Database Lead Migration

When leads need to be moved from `gamma_data` schema (in `leads_db`, owned by `gamma_fleet`) to the unified table `lead_scraper.oliabo_leads` (in `ecosystem_central`, writable by `memory_writer`):

## The Problem

PostgreSQL does not support cross-database INSERT-SELECT. Direct `INSERT INTO ecosystem_central...SELECT FROM gamma_data...` fails with:
```
ERROR: cross-database references are not implemented
```

## The Fix: Python JSON Bridge

### Step 1: Fetch from source as JSON

```python
import subprocess, os, json

gamma_env = {"PGPASSWORD": "gamma_access_2026"}

cmd = subprocess.run(
    ["psql", "-h", "100.118.53.47", "-p", "5432", "-U", "gamma_fleet", "-d", "leads_db",
     "-t", "-A", "-c", "SELECT row_to_json(t) FROM (SELECT * FROM gamma_data.sipology_leads) t;"],
    capture_output=True, text=True, timeout=30, env={**os.environ, **gamma_env}
)

leads = [json.loads(l) for l in cmd.stdout.strip().split("\n") if l]
```

Notes:
- Use `100.118.53.47` (external IP) for gamma_fleet, NOT `127.0.0.1`
- gamma_fleet password is `gamma_access_2026`
- gamma_fleet has no localhost access (pg_hba.conf restriction) but works via external IP

### Step 2: Insert into target via row_to_json

```python
mw_env = {"PGPASSWORD": "Mem0ry_Wr1t3!2026"}

for lead in leads:
    fn = (lead.get("full_name") or "").replace("'", "''")
    em = (lead.get("email") or "").replace("'", "''")
    # ... more field mapping ...
    
    sql = f"""
    INSERT INTO lead_scraper.oliabo_leads 
    (city, full_name, email, ...)
    SELECT 'sipology', '{fn}', '{em}', ...
    WHERE NOT EXISTS (
        SELECT 1 FROM lead_scraper.oliabo_leads t 
        WHERE t.city='sipology' AND t.full_name = '{fn}'
    );
    """
    r = subprocess.run(
        ["psql", "-h", "127.0.0.1", "-p", "5432", "-U", "memory_writer", "-d", "ecosystem_central", "-c", sql],
        capture_output=True, text=True, timeout=10, env={**os.environ, **mw_env}
    )
```

## Dedup Strategy

The dedup key MUST be based on a truly unique field per lead, NOT the source_url (which is often the same for an entire batch from the same page).

| Approach | Works for | Fails when |
|----------|-----------|------------|
| `source_url` alone | Unique URLs per lead | SignalHire page listing 67 people — same URL for all |
| `full_name` | Unique names | Duplicate names possible |
| `full_name + email` | Best | Emails often empty in early-stage leads |
| `source_url + full_name` | Good combo | Empty source_url breaks the AND |

Best practice for Sipology leads: dedup on `full_name` within `city='sipology'` since names are unique in the dataset and source URLs are shared.

## Special Characters in Data

When building SQL strings manually in Python, watch for:
- **Apostrophes in names/locations**: `"Portugal Cove-Saint Philip's"` — use `.replace("'", "''")` on ALL string fields
- **Use dollar quoting in raw SQL**: PostgreSQL `$$text with 'quotes'$$` avoids escaping issues
- **Better: use parameterized queries** via psycopg2 if available, but for shell-based pipelines, dollar quoting is the simplest escape hatch
