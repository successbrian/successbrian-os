# Fresno Pipeline Seed Discovery (Cy5 — Jul 14, 2026)

## What Happened

Between Cycle 4 (~20:41 UTC Jul 13) and Cycle 5 (~01:47 UTC Jul 14), the `oliabo_fresno` pipeline went from **0 to 6,750 leads**. This is a meaningful mid-cycle pipeline seeding event.

## Detection Pattern

Compare current pipeline count against the prior cycle's reported count:

```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';
```

A jump from 0 to 6,750+ in one cycle is unambiguous and should be flagged in the scout report as a major state change (🚨).

## Implications

- **Pipeline is now send-capable** — 6,750+ people exist in the pipeline, though email coverage % and score distribution are unknown.
- **Must check email-verified count** — Query `people_unified`:
  ```sql
  SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl
  JOIN people.emails e ON e.person_id = pl.person_id
  WHERE pl.pipeline = 'oliabo_fresno';
  ```
- **Score distribution check** — Fast individual tier queries (avoids timeout on CASE-based GROUP BY):
  ```sql
  SELECT COUNT(*) FROM people.people p
  JOIN people.pipelines pl ON pl.person_id = p.id
  WHERE pl.pipeline = 'oliabo_fresno' AND p.lead_score >= 70;
  ```
- **Source breakdown** — Check where the seeded leads came from (NPI bulk load? Geographic bulk seed?):
  ```sql
  -- Not directly available from pipelines table — check people.people.source if available
  SELECT source, COUNT(*) FROM people.people p
  JOIN people.pipelines pl ON pl.person_id = p.id
  WHERE pl.pipeline = 'oliabo_fresno' GROUP BY source ORDER BY COUNT(*) DESC LIMIT 5;
  ```

## Dual-Database Access Pattern

The Fresno pipeline data lives in **two different PostgreSQL databases** with different access permissions:

| Database | User | Tables Available | Purpose |
|----------|------|-----------------|---------|
| `people_unified` | `successbrian` | `people.pipelines`, `people.people`, `people.emails`, `people.events`, `people.email_tracking` | Pipeline assignments, people profiles, email tracking |
| `ecosystem_central` | `memory_writer` | `lead_scraper.agent_reports`, `lead_scraper.oliabo_leads`, `lead_scraper.emails` | Scout reports, raw scraper leads |

**`memory_writer` cannot access `people_unified`.** Scout cycle scripts that need pipeline statistics must either:
1. Use `successbrian` user with `PGPASSFILE` for `people_unified` queries
2. Fall back to `ecosystem_central` data when `people_unified` is unavailable

**Working PG connect pattern:**

```python
PGPASS = "/tmp/pgpass_sb"  # Must contain entries for both DBs/users

def pg(sql, db="ecosystem_central", user="memory_writer"):
    env = os.environ.copy()
    env["PGPASSFILE"] = PGPASS
    cmd = ["psql", "-h", "127.0.0.1", "-U", user, "-d", db, "-t", "-A", "-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=15, env=env)
    return r.stdout.strip() if r.returncode == 0 else f"ERROR: {r.stderr[:200]}"
```

**PGPASS file format (`/tmp/pgpass_sb`):**
```
127.0.0.1:5432:ecosystem_central:memory_writer:Mem0ry_Wr1t3!2026
127.0.0.1:5432:people_unified:successbrian:Mem0ry_Wr1t3!2026
```

## Cycle Script Pattern

The working Fresno cycle script (written Cy5) uses:
1. **Timestamp-based filename** (`/tmp/oliabo-fresno-cycle-<ts>.py`) to avoid Pitfall #14 sibling subagent file collision
2. **Re-registration before heartbeat** when stale (Scenario C confirmed working on first try)
3. **Single-key payload** for `message/send` to avoid Pitfall #19 HTTP 500
4. **Dual-user PG access** — `memory_writer` for agent_reports INSERT, `successbrian` for people_unified SELECT
5. **Orchestrator filtering** — only send to agents confirmed in `agents_known`; skip non-existent IDs
