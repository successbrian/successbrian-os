# Hybrid Database Query Pattern — Jul 20, 2026

## Dual Database Strategy

The Fresno scout uses two databases for complete prospect coverage:

| Database | Table | Focus | Connection |
|----------|-------|-------|------------|
| `people_unified` | `people.people` + `people.pipelines` | Scored pipeline leads with enrichment | `psql -U successbrian -d people_unified` (Unix socket) |
| `ecosystem_central` | `lead_scraper.oliabo_leads` | Raw leads from search sources | `psql -U successbrian -d ecosystem_central` |

## people_unified Schema (Preferred for scored leads)

```sql
-- Columns available: first_name, last_name, city, state, primary_email, occupation, source, lead_score
SELECT p.first_name, p.last_name, p.city, p.primary_email, pl.lead_score
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) = 'CA'
  AND pl.lead_score >= 70;
```

## ecosystem_central Schema (For raw search leads)

```sql
-- Columns available: id, city, full_name, email, phone, location_city, location_state, source, quality_score
-- NOTE: No first_name/last_name split - use full_name column
SELECT full_name, city, location_state, email, quality_score, source
FROM lead_scraper.oliabo_leads
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
  AND email IS NOT NULL AND email != ''
ORDER BY quality_score DESC NULLS LAST;
```

## Key Findings (Jul 20, 2026)

1. **Email coverage gap:** `people_unified` has 76,933 email-verified CA leads; `ecosystem_central` has only 4 verified emails for Fresno metro

2. **Score mapping:** `lead_score` (people_unified) vs `quality_score` (ecosystem_central) - both indicate prospect quality

3. **Cross-contamination detection:** Check `nashville_search` source in ecosystem_central for leads outside Fresno metro territory (248 leads in TN cities)

4. **Query union pattern for complete picture:**
```sql
-- Get ecosystem_central records with verified emails
SELECT full_name AS name, city, location_state AS state, email AS contact, quality_score, source, 'ecosystem' AS db
FROM lead_scraper.oliabo_leads
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
  AND email IS NOT NULL AND email != '';

-- Union with people_unified scored prospects  
SELECT p.first_name || ' ' || p.last_name AS name, p.city, p.state, p.primary_email AS contact, pl.lead_score AS score, p.source, 'people_unified' AS db
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) = 'CA'
  AND p.primary_email IS NOT NULL;
```