# Dual-Database PG Access for Scout Cycle Scripts

## The Problem

Scout cycle scripts need data from **two different PostgreSQL databases**. The `successbrian` user can SELECT from both databases, simplifying read queries. Only INSERT into `lead_scraper.agent_reports` requires `memory_writer`.

| Database | Accessible By | Critical Tables |
|----------|---------------|-----------------|
| `people_unified` | `successbrian` | `people.pipelines`, `people.people`, `people.emails`, `people.events`, `people.email_tracking` |
| `ecosystem_central` | `successbrian` (SELECT) / `memory_writer` (INSERT) | `lead_scraper.agent_reports`, `lead_scraper.oliabo_leads`, `lead_scraper.emails` |

`memory_writer` cannot SELECT from `people_unified.*`. `successbrian` cannot INSERT into `lead_scraper.agent_reports`.

## Solution: Dual-User PG Connect Function

Each self-contained cycle script should define a `pg()` function that accepts a `user` parameter:

```python
def pg(sql, db="ecosystem_central", user="memory_writer"):
    """Execute SQL — use memory_writer for lead_scraper, successbrian for people_unified."""
    env = os.environ.copy()
    env["PGPASSFILE"] = PGPASS
    cmd = ["psql", "-h", "127.0.0.1", "-U", user, "-d", db, "-t", "-A", "-c", sql]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=15, env=env)
        if r.returncode != 0:
            return f"ERROR: {r.stderr.strip()[:200]}"
        return r.stdout.strip()
    except Exception as e:
        return f"EXCEPTION: {str(e)}"
```

Then use it for each purpose:

```python
# Pipeline stats - needs successbrian on people_unified
count = pg("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';",
           db="people_unified", user="successbrian")

# Agent reports - needs memory_writer on ecosystem_central
pg(f"INSERT INTO lead_scraper.agent_reports (...) VALUES (...);")
```

## PGPASS File

The pgpass file must contain entries for **both** user/db combinations:

```
# /tmp/pgpass_sb (chmod 600)
127.0.0.1:5432:ecosystem_central:memory_writer:Mem0ry_Wr1t3!2026
127.0.0.1:5432:people_unified:successbrian:Mem0ry_Wr1t3!2026
127.0.0.1:5432:leads_db:successbrian:Mem0ry_Wr1t3!2026
```

**Do NOT use `os.environ["PGPASSWORD"]` in bash** — the `!` in the password triggers history expansion. Always use `PGPASSFILE` environment variable or a file-based approach.

## Query Performance Considerations

- `COUNT(DISTINCT e.person_id)` on large pipelines (400K+) times out at 15s — use individual COUNT queries
- `people.email_tracking` JOIN queries also slow on large pipelines
- Prefer simple `SELECT COUNT(*)` without JOINs for pipeline health checks

## What Each DB Can Tell You

| Question | DB | User | SQL Pattern |
|----------|----|------|-------------|
| Total pipeline leads | `people_unified` | `successbrian` | `SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '...';` |
| Email-verified people | `people_unified` | `successbrian` | `SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.primary_email IS NOT NULL AND p.primary_email != '';` <br> *Jul 19 fix: JOIN with emails times out on large pipelines; use primary_email filter instead.* |
| Emails sent | `people_unified` | `successbrian` | `SELECT COUNT(*) FROM people.email_tracking et JOIN people.pipelines pl ON pl.person_id = et.person_id WHERE pl.pipeline = '...' AND et.event_type = 'sent';` |
| Events in DB | `people_unified` | `successbrian` | `SELECT event_name, event_date, venue FROM people.events WHERE pipeline = '...' ORDER BY event_date;` |
| Scraper leads | `ecosystem_central` | `successbrian` | `SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE LOWER(city) LIKE '%city%';` |
| Source diversity | `ecosystem_central` | `successbrian` | `SELECT COUNT(DISTINCT source) FROM lead_scraper.oliabo_leads WHERE LOWER(city) LIKE '%city%';` |
| Insert agent report | `ecosystem_central` | `memory_writer` | `INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details, created_at) VALUES ('agent', 'type', 'text summary', '{"json": "data"}', NOW());` |
| Score distribution | `people_unified` | `successbrian` | Individual COUNT queries per tier (avoids CASE timeout) |

**Pitfall Avoidance Note (Jul 19, 2026):** The `successbrian` user can SELECT from BOTH `people_unified` AND `ecosystem_central`. Use it for all READ operations. Only `memory_writer` is needed for INSERT into `lead_scraper.agent_reports`. This simplifies cycle scripts — use single-user read pattern with `successbrian` for all SELECT queries.

## `lead_scraper.agent_reports` Schema

Discovered via `\d lead_scraper.agent_reports` (Jul 13, 2026):

| Column | Type | Constraints |
|--------|------|-------------|
| `id` | `integer` | `NOT NULL`, serial (auto-increment) |
| `agent_name` | `text` | `NOT NULL` |
| `report_type` | `text` | `NOT NULL` |
| `summary` | `text` | -- free-text summary |
| `details` | `jsonb` | -- structured data (optional) |
| `created_at` | `timestamptz` | default `now()` |

There is **no** `report_data` column. Use `summary` for text and `details` (jsonb) for structured/JSON data.

### Enrichment Status Query (optional)
```sql
SELECT p.status, COUNT(*) as cnt FROM people.people p
WHERE p.id IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_fresno' LIMIT 200000)
GROUP BY p.status ORDER BY cnt DESC;
```

### NULL Score Consistency Check
If null scores exceed 1% of total pipeline, flag in report:
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score IS NULL;
```

---

## Cross-City Event Conflict Check

When prospecting for an event, competitors on the same date affect strategy:

```sql
SELECT event_name, city, state FROM people.events WHERE event_date = '2026-08-15';
```

Report should include: `aug15_events` list with competitor cities noted.
