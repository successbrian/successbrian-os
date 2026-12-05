# Vera Scrapers — Rewired to people_unified (Jun 13 2026)

Three Vera-era enrichment scrapers were rewired from `ecosystem_central` to `people_unified`:

## spokeo_scraper.py
- Reads `people.people` WHERE `msv_date IS NULL AND primary_email IS NULL`
- Searches Spokeo via curl (no Playwright needed)
- Extracts addresses (`homeLocation`) and relatives (`relatedTo`) from JSON-LD
- Stores: addresses in `extra_data.spokeo_data.addresses`, relatives in `people.personal_connections` (source='spokeo')
- PID: 10442 (as of session end)
- Previously wrote to `lead_scraper.oliabo_leads.msv_addresses` and `msv_relatives`

## npi_scraper.py
- Reads `people.people` WHERE `msv_date IS NULL AND primary_email IS NULL`
- Queries CMS NPI Registry API (https://npiregistry.cms.hhs.gov/api/) — free gov API, no auth
- Finds healthcare providers by name — returns NPI number, addresses, phones, taxonomy
- Stores: phones in `people.phones` (source='npi'), profile data in `extra_data.npi_data`
- PID: 10443 (as of session end)

## pt_scraper.py (Psychology Today)
- Reads `people.people` WHERE `msv_date IS NULL AND primary_email IS NULL`
- Searches Psychology Today by city for therapist listings
- Matches names against claimed leads
- Stores: phones in `people.phones` (source='psych_today'), profile data in `extra_data.pt_profile`
- PID: 26006 (as of session end)

## Rewiring Pattern (for future scrapers)

1. Change `psql()` helper to use Unix socket at `/var/run/postgresql` as user `successbrian`
2. Change claim query from `oliabo_leads WHERE status='new'` to `people.people WHERE msv_date IS NULL AND primary_email IS NULL AND first_name IS NOT NULL AND last_name IS NOT NULL`
3. Add `first_name ~ '^[A-Z][a-z]+$'` AND `last_name ~ '^[A-Z][a-z]+$'` name regex filter
4. Replace UPDATE+RETURNING with CTE pattern: `WITH claimed AS (...) UPDATE people.people p SET msv_date=NOW(), extra_data=COALESCE(extra_data,'{}'::jsonb)||$enrichment FROM claimed c WHERE p.id=c.id RETURNING p.id, ...`
5. Change write queries from `UPDATE oliabo_leads SET ...` to `UPDATE people.people SET msv_result=..., extra_data=...`
6. For found data, insert into `people.emails`, `people.phones`, `people.personal_connections`
7. Use `json.dumps()` for enrichment data → `extra_data` JSONB column
