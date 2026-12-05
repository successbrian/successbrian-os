# people_unified Connection Pitfalls

## TCP timeout on large queries

Connecting to `people_unified` via TCP (`-h 127.0.0.1`) **times out on COUNT(*) and large queries**:

```bash
# TIMES OUT (60s+):
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U memory_writer -d people_unified \
  -c "SELECT COUNT(*) FROM people.people;"
```

The `people.people` table is very large. COUNT(*) via TCP triggers a full sequential scan that exceeds reasonable timeouts.

## Workaround: Unix socket

Use Unix socket authentication as `successbrian`:

```bash
# WORKS (no password needed):
psql -h /var/run/postgresql -U successbrian -d people_unified \
  -c "SELECT id, first_name, last_name, primary_email, city, state, occupation FROM people.people WHERE state ILIKE 'MN' LIMIT 15;"
```

Unix socket bypasses TCP overhead and uses local trust authentication — no PGPASSWORD needed.

## Schema Notes

The `people.people` table in `people_unified` has:
- `primary_email` (not `email`) — direct column, no join needed
- `occupation` (not `profession`) — free-text field, often NULL for MN leads
- `tags` — ARRAY column, can contain profession tags ('nurse', 'teacher', etc.)
- `state` — 2-char code ('MN', 'IL', etc.)
- `city` — free-text, may be 'mn_statewide' for bulk imports
- `status` — 'new', 'raw', 'processed', etc.

Most MN leads have NULL `occupation` — profession data is sparse. Tags array and `source` column are more reliable for filtering.

## ecosystem_central lead_scraper Schema

The `lead_scraper.oliabo_leads` table has:
- `full_name` (not first_name/last_name)
- `search_keywords` — free-text field, most reliable for profession filtering
- `notes` — free-text, can contain role/context
- `source` — tracks which scraper produced the lead
- `city` — free-text ('edina', 'minneapolis', 'chicago', etc.)
- `status` — 'new', 'raw', 'processed'
- NO profession/occupation column — filter by `search_keywords` or `notes` instead

Example profession-filtered query:
```sql
SELECT id, full_name, email, city, source, notes
FROM lead_scraper.oliabo_leads
WHERE email IS NOT NULL AND email != ''
  AND status IN ('new','raw')
  AND (search_keywords ILIKE '%pastor%' OR notes ILIKE '%pastor%')
ORDER BY id DESC LIMIT 20;
```
