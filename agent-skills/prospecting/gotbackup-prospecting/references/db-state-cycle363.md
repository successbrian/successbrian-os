# Cycle #363 DB State (2026-08-12 ~7:15am)

## Pool: lead_scraper.public.oliabo_leads

```sql
SELECT 
    COUNT(*) as total_pool,
    COUNT(*) FILTER (WHERE first_name IS NOT NULL AND first_name != '') as named,
    COUNT(*) FILTER (WHERE first_name IS NULL OR first_name = '') as unnamed,
    COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email
FROM public.oliabo_leads
WHERE status IS NULL OR status NOT IN ('deployed', 'dead');
```

| Metric | Count |
|--------|-------|
| Total pool | 4,911 |
| Named (with first_name) | 545 |
| Unnamed | 4,366 |
| With email | 3,377 |

## Cumulative Deployment

- **Total leads:** 1,812 (#1804 → #3439)
- **Seven straight full-capacity cycles:** #357→#358→#359→#360→#361→#362→#363
- **Remaining:** ~535 named + ~4,366 unnamed (~53 cycles at 10/cycle)

## Schema (confirmed)

```sql
-- Correct column names
id, npi_number, first_name, last_name, full_name,
address_line1, address_city, address_state, address_zip,
phone, email, taxonomy_description, taxonomy_code,
city, source, created_at, location_city, location_state,
source_url, notes, status, quality_score, metadata
```

**Key gotchas:**
- `status` column (NOT `campaign_status`)
- Location: use `COALESCE(location_city, address_city, city, '')`
- State: use `COALESCE(location_state, address_state, '')`
- Default status: 'new'

## Deployed Email Extraction

```bash
# Extract all deployed emails from leads file
grep -oP 'Email:\s*\K[\w.+-]+@[\w.-]+\.\w+' leads-found.md | sort -u
```

652 unique deployed emails extracted as of Cycle #363.

## VACUUM ANALYZE Status

- people_unified: kicked off as background process (Cycle #363, PID 59037)
- Cron sessions can't receive notify_on_complete — check manually next cycle
- Command: `psql -h /var/run/postgresql -U successbrian -d people_unified -c "VACUUM (ANALYZE, VERBOSE) people.people;"`
