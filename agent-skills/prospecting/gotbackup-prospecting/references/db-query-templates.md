# Got Backup DB Query Templates — Cycle #350 Proven

These queries use `subprocess.run` with `psql` in `execute_code` blocks. This avoids shell-escaping issues that occur with `terminal()` and f-string backslash problems.

## Python Helper

```python
import subprocess, os

def pg(query):
    """Run query via psql, return stdout."""
    env = os.environ.copy()
    cmd = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", 
           "-d", "people_unified", "-t", "-A", "-F", "|", "-c", query]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env)
    if r.returncode != 0:
        return f"ERROR: {r.stderr.strip()}"
    return r.stdout.strip()
```

## Vertical Queries

### Health Coaches (DEEPEST vertical — ~9 remaining)
```sql
SELECT first_name, last_name, occupation, primary_email, city, state, source
FROM people.people 
WHERE source IN ('six_state_hourly', 'daily_six_state', 'web_search_direct', 'rightfit_plus', 'prospect-research')
AND primary_email IS NOT NULL AND primary_email != ''
AND primary_email NOT LIKE '%npi%' AND primary_email NOT LIKE '%nashville%'
AND (occupation ILIKE '%health coach%' OR occupation ILIKE '%wellness coach%' 
     OR occupation ILIKE '%life coach%' OR occupation ILIKE '%holistic%')
ORDER BY id ASC LIMIT 30
```

### Dietitian/Nutrition (~4-5 remaining)
```sql
SELECT first_name, last_name, occupation, primary_email, city, state, source
FROM people.people 
WHERE source IN ('six_state_hourly', 'daily_six_state', 'web_search_direct', 'rightfit_plus', 'prospect-research')
AND primary_email IS NOT NULL AND primary_email != ''
AND primary_email NOT LIKE '%npi%' AND primary_email NOT LIKE '%nashville%'
AND (occupation ILIKE '%dietitian%' OR occupation ILIKE '%nutrition%' OR occupation ILIKE '%rd %')
AND occupation NOT ILIKE '%trainer%' AND occupation NOT ILIKE '%fitness%'
ORDER BY id ASC LIMIT 30
```

### Yoga/Wellness (~4-5 remaining)
```sql
SELECT first_name, last_name, occupation, primary_email, city, state, source
FROM people.people 
WHERE source IN ('six_state_hourly', 'daily_six_state', 'web_search_direct', 'rightfit_plus', 'prospect-research')
AND primary_email IS NOT NULL AND primary_email != ''
AND primary_email NOT LIKE '%npi%' AND primary_email NOT LIKE '%nashville%'
AND (occupation ILIKE '%yoga%' OR occupation ILIKE '%meditation%')
ORDER BY id ASC LIMIT 20
```

### Mental Health (~2-3 remaining)
```sql
SELECT first_name, last_name, occupation, primary_email, city, state, source
FROM people.people 
WHERE source IN ('six_state_hourly', 'daily_six_state', 'web_search_direct', 'rightfit_plus', 'prospect-research')
AND primary_email IS NOT NULL AND primary_email != ''
AND primary_email NOT LIKE '%npi%' AND primary_email NOT LIKE '%nashville%'
AND (occupation ILIKE '%counselor%' OR occupation ILIKE '%therapist%' 
     OR occupation ILIKE '%lmft%' OR occupation ILIKE '%lpc%' 
     OR occupation ILIKE '%lcsw%' OR occupation ILIKE '%mental health%' 
     OR occupation ILIKE '%psychotherap%')
ORDER BY id ASC LIMIT 20
```

## Duplicate Detection

Before deploying, grep the leads file for candidate names/emails:
```bash
grep -i "First Last\|email@domain.com" /home/successbrian/gotbackup-agent-output/leads-found.md
```

## File Append Pattern

The leads file is >1MB — `read_file` fails. Use Python `open('a')` for appends:
```python
with open('/home/successbrian/gotbackup-agent-output/leads-found.md', 'a') as f:
    f.write(entry_markdown)

# Then update header counts in-place
with open('/home/successbrian/gotbackup-agent-output/leads-found.md', 'r') as f:
    content = f.read()
content = content.replace(old_string, new_string, 1)
with open('/home/successbrian/gotbackup-agent-output/leads-found.md', 'w') as f:
    f.write(content)
```

## Pitfalls

1. **Never use `terminal()` with shell-quoted psql** — the `esc()` function doubles single quotes. Use `subprocess.run` in `execute_code` instead.
2. **Always filter by exact `source = '...'` (or `source IN(...)`)** — the `people.people` table has 205M rows. Unfiltered queries timeout. Prefer EXACT equality over `ILIKE`/`GROUP BY`: a discovery query like `WHERE source ILIKE '%...%' ... GROUP BY source` times out at 90s+, while exact `WHERE source = 'unified_agents|<track>'` counts (even `count(*)` with a `primary_email IS NOT NULL` filter) return in ~2s (verified #534).
3. **Filter out NPI/nashville emails** — these are phone numbers stored as emails, not real addresses.
4. **Mental health query catches massage therapists** — the `%therapist%` pattern matches "massage therapist". Filter in Python or check occupation carefully.
5. **`read_file` fails on leads-found.md >1MB** — use `terminal head/tail/grep` for reads.
