## Ecosystem Central Fresno Metro Query Patterns (Jul 20, 2026)

**CRITICAL**: The ecosystem_central database uses `location_city` and `location_city` columns for geographic filtering, NOT `city` and `state`.

### Fresno Metro Leads Count
```sql
SELECT 
  COUNT(*) as total,
  COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
  COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD')
  AND UPPER(location_state) = 'CA';
```

### Python Connection Pattern
```python
# ecosystem_central for Fresno metro-specific queries (USE location_city/location_state)
cmd = ["psql", "-U", "successbrian", "-d", "ecosystem_central", "-t", "-A", "-F", ",", "-c", sql]
```

### Aug 2026 Verified Results
- Total Fresno metro leads: 392
- With email: 2
- With phone: 390
- Source: fresno_search (phone-only enrichment target)