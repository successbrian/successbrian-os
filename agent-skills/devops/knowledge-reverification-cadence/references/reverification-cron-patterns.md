# Reverification Cron Patterns (Updated 2026-10-26)

## Confidence Column Non-Standard Values

`public.second_brain.confidence` may hold values like 'expired', '8', '95', '0.95', '100' instead of the documented enum (high/medium/low).

**Diagnostic query (run BEFORE any confidence filter):**
```sql
SELECT DISTINCT confidence FROM public.second_brain ORDER BY confidence;
```

**Safe filter pattern** (catches anything that's not 'high'):
```sql
WHERE confidence NOT IN ('high', 'confirmed', 'verified')
```

**Brian decision needed:** Normalize confidence to enum values or document acceptable values. Current values suggest mixed usage by different agents/scripts.

## Lyra-Issue Archive Schema

`altair.lyra_issue_archive` has these columns (as of 2026-10-26):
- `id` SERIAL PRIMARY KEY
- `topic` VARCHAR(255) NOT NULL UNIQUE
- `issue_description` TEXT
- `total_duplicates_archived` INTEGER
- `date_range_start` TIMESTAMP
- `date_range_end` TIMESTAMP
- `first_seen` TIMESTAMP
- `last_seen` TIMESTAMP
- `most_recent` BOOLEAN DEFAULT false
- `archived_at` TIMESTAMP DEFAULT NOW()

**INSERT pattern:**
```sql
INSERT INTO altair.lyra_issue_archive (topic, issue_description, total_duplicates_archived, date_range_start, date_range_end, first_seen, last_seen, most_recent, archived_at)
SELECT topic, topic || ' duplicate entries archived', COUNT(*), MIN(created_at), MAX(created_at), MIN(created_at), MAX(created_at), false, NOW()
FROM public.second_brain WHERE topic = '<topic>'
GROUP BY topic;
```

**NOTE:** Always `\d altair.lyra_issue_archive` before INSERT — schema may vary across sessions.

## psql Verification Pattern

psql table format truncates text at ~2000 chars. Use raw output for verification:

```bash
# Write with file + psql -f
cat > /tmp/insert.sql << 'SQLEOF'
INSERT INTO public.second_brain (topic, category, content, ...) VALUES (...);
SQLEOF
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair -f /tmp/insert.sql

# Verify with raw output (-t -A = tuples-only, unaligned)
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair -t -A -c \
  "SELECT LEFT(content, 80) FROM public.second_brain WHERE topic = 'reverification-2026-10-26-18';"
```

Single-quoted heredoc delimiter (`'SQLEOF'`) prevents shell variable expansion. Critical for cron context where `$` characters in SQL content would be interpreted.

### Python psql Output Parsing (Updated 2026-10-28)

`psql -A -F '\t' -t` output may have trailing whitespace and empty lines that cause `IndexError` when splitting. Always filter with `.strip()` before splitting:

```python
# WRONG — crashes on trailing whitespace/empty lines
parts = line.split('\t')

# CORRECT — filters empty lines, strips whitespace
lines = [l.strip() for l in r.stdout.strip().split('\n') if l.strip()]
parts = lines[0].split('\t')
```

Also guard against index errors on split:
```python
parts = line.split('\t')
if len(parts) >= 2:
    col0 = parts[0].strip()
    col1 = parts[1].strip()
```

This applies to all psql queries run from execute_code in cron context.

## Batch Expiry Rolling Window

Always use a rolling 7-day window for batch expiry — never expire all time-expired entries at once.

```sql
-- Rolling window: only expire entries that expired within the last 7 days
UPDATE public.second_brain SET expires_at = now()
WHERE expires_at <= now() AND expires_at > now() - interval '7 days';

-- Category-specific rolling expiry
UPDATE public.second_brain SET expires_at = now()
WHERE category = 'monitoring' AND expires_at <= now() AND expires_at > now() - interval '7 days';
```

Target: ~500-600 expired entries in the DB, not 1000+ in one shot.