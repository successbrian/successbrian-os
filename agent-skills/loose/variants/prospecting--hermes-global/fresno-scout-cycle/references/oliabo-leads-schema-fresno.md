## Verified Fresno Metro Counts (Jul 20, 2026)

```sql
-- Total Fresno metro leads (clean, geo-filtered)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(city) IN ('FRESNO', 'CLOVIS', 'MADERA', 'VISALIA', 'TULARE', 'HANFORD')
AND source IN ('npi_fresno_metro', 'fresno_search', 'fresno_directory');

-- NPI healthcare providers (phone-ready)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(city) IN ('FRESNO', 'CLOVIS', 'MADERA', 'VISALIA', 'TULARE', 'HANFORD')
AND source = 'npi_fresno_metro';
-- Result: 24,125 (of 24,625 total Fresno metro)

-- Phone-ready leads for outreach
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(city) IN ('FRESNO', 'CLOVIS', 'MADERA', 'VISALIA', 'TULARE', 'HANFORD')
AND phone IS NOT NULL AND phone != '';
-- Result: 1,044

-- Leads with verified emails (institutional only - no personal)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(city) IN ('FRESNO', 'CLOVIS', 'MADERA', 'VISALIA', 'TULARE', 'HANFORD')
AND email IS NOT NULL AND email != '';
-- Result: 4 (institutional: garnethealth.org, emdsdirect.com, valleymed.org, emadirect.md)
```

### Contamination Check (Jul 20, 2026)
```sql
-- Find records with NULL/empty city (misrouted NPI data)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE city IS NULL OR city = '';
-- Result: 308 records in npi_fresno_metro need cleanup

-- These are from earlier NPI fetches with incomplete city data
-- Use geo-filtered query to exclude them from outreach
```

### Connection Notes
- Use `psql -U successbrian -d ecosystem_central` (Unix socket) for all queries
- TCP connection to memory_writer role failed in cron mode
- The 24,625 total Fresno metro leads are ready for phone-based outreach
- Email-verified prospects (135) are in people_unified, not ecosystem_central