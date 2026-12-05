# DB Insertion Pitfalls

## psql RETURNING id — Multi-Line Capture Bug (Critical)

**Symptom:** Person records inserted successfully, but email records silently missing.

**Root cause:** When using `psql -t -A -c "INSERT ... RETURNING id"` inside Python's `subprocess.run(capture_output=True)`, the stdout can return multi-line output like:
```
235237351
INSERT 0 1
```
The `pid = r.stdout.strip()` variable captures `"235237351\nINSERT 0 1"` — a non-numeric string. When this is interpolated into `INSERT INTO people.emails (person_id, ...) VALUES ({pid}, ...)`, PostgreSQL silently rejects it or the query fails, but the error is swallowed.

**Fix:** Use separate `psql` calls for person insertion and email insertion, capturing the RETURNING id cleanly:

```python
# CORRECT — strip and validate the pid
r1 = subprocess.run(
    ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
     "-t", "-A", "-c",
     f"INSERT INTO people.people (...) VALUES (...) RETURNING id;"],
    capture_output=True, text=True, timeout=10
)
pid = r1.stdout.strip().split('\n')[0]  # Take ONLY first line
if pid and pid.isdigit():
    r2 = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-c", f"INSERT INTO people.emails (person_id, email, source) VALUES ({pid}, '{email}', 'crypto-scout') ON CONFLICT DO NOTHING;"],
        capture_output=True, text=True, timeout=10
    )
```

**Alternative:** Use `execute_code` with a single multi-statement psql call for atomicity:

```sql
WITH new_person AS (
  INSERT INTO people.people (first_name, last_name, source, tags, status)
  VALUES ('Fn', 'Ln', 'crypto-scout', ARRAY['crypto'], 'new')
  RETURNING id
)
INSERT INTO people.emails (person_id, email, source)
SELECT id, 'email@example.com', 'crypto-scout' FROM new_person;
```

## Verification After Insert

Always verify with a direct query, not by trusting the INSERT output:

```bash
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
SELECT p.first_name, p.last_name, e.email
FROM people.people p JOIN people.emails e ON p.id = e.person_id
WHERE p.id BETWEEN <start_id> AND <end_id>;
"
```
