# PostgreSQL Connection and Output Parsing

## Connection: Username != Database (2026-10-30)

`psql -U successbrian` auto-resolves to database `successbrian` (matching the username).
The ecosystem DB is `altair`, so `-d altair` is REQUIRED whenever using `-U successbrian`:

```bash
# WRONG — defaults to database named after the user
psql -h /var/run/postgresql -U successbrian -c "SELECT 1"
# FATAL: database "successbrian" does not exist

# CORRECT — explicitly specify the altair database
psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT 1"
```

**Rule:** Always include `-d altair` when running psql as successbrian in cron/execute_code contexts. Never omit it.

## Output Parsing: Pipe Delimiter Pitfall (2026-10-27)

`public.second_brain` content column often contains `|` characters — summary text, log entries, audit reports all use pipe delimiters internally. When using psql with `-t -A` (pipe-delimited output) and splitting on `|` in Python, content fields break into extra columns:

```python
# WRONG — content with | chars breaks split
result = subprocess.run(['psql', '-t', '-A', '-c', sql], capture_output=True)
for line in result.stdout.split('\n'):
    parts = line.split('|')  # BREAKS if content has |
    print(parts[2])  # IndexError or wrong value
```

## The Fix — Tab Delimiter

Use `-F '\t'` (tab delimiter) instead of `-t -A`. psql tabs are extremely rare in content:

```python
# CORRECT
result = subprocess.run(['psql', '-t', '-F', '\t', '-c', sql], capture_output=True)
for line in result.stdout.split('\n'):
    parts = line.split('\t')  # Safe — content doesn't contain tabs
    print(parts[2])  # Correct column value
```

## When `-t -A` Is Safe

`-t -A` is safe for:
- Simple COUNT(*), SUM() queries (single value)
- Schema introspection (column names, types — no content)
- Queries that select ONLY id, topic, confidence columns (no content/text fields)

## When `-t -A` Is DANGEROUS

`-t -A` breaks when selecting:
- `content` column from `public.second_brain`
- Any TEXT field that could contain pipe chars
- Log entries, summaries, audit reports stored in DB
- Any column that was written with pipe-delimited formatting

## Verification Pattern

For post-write verification of content fields, use `RIGHT()` or `LIKE` containment instead of fetching the full column and splitting:

```sql
-- Verify content was inserted correctly without fetching full text
SELECT id FROM public.second_brain 
WHERE topic = 'reverification-2026-10-27-06'
  AND content LIKE '%2026-10-27 06:00 CDT%';
```

## Reference

- Skill: `knowledge-reverification-cadence` — Pitfalls section
- Cron mode always uses `-F '\t'` from execute_code
