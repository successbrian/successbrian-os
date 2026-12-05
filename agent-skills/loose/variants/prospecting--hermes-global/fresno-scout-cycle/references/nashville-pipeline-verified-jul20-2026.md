# Nashville Pipeline Verification (Jul 20, 2026 Session)

## Key Finding: oliabo_nashville Contains Fresno Metro Data

The `oliabo_nashville` pipeline in people_unified was named for Nashville but contains California leads:

```sql
-- Verify actual location of oliabo_nashville pipeline leads
SELECT p.city, UPPER(p.state), COUNT(*)
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville'
GROUP BY p.city, p.state
ORDER BY COUNT(*) DESC;
```

**Result:**
| City | State | Count |
|------|-------|-------|
| Fresno | CA | 765 |
| Visalia | CA | 381 |
| Clovis | CA | 309 |
| Madera | CA | 178 |
| Hanford | CA | 143 |
| Tulare | CA | 103 |
| **Total** | | **1,879** |

## Critical Discovery: No Personal Email Addresses

Despite 24,864 Fresno metro leads in ecosystem_central, **zero have personal email addresses**:

```sql
-- Check email quality in Fresno metro
SELECT full_name, email, notes FROM lead_scraper.oliabo_leads 
WHERE UPPER(city) IN ('FRESNO', 'CLOVIS', 'MADERA', 'VISALIA', 'TULARE', 'HANFORD')
AND email ~ '@' 
LIMIT 5;
```

**Email Addresses Found Are Institutional:**
- `pbafuma53366@direct.garnethealth.org`
- `tahir-yaqub@atwatermedical.e-mdsdirect.com`
- `abacon56098@direct.valleymed.org`
- `vyt@boswell.emadirect.md`

These are NPI system emails, **NOT personal contact emails**. Do not use `email ~ '@'` alone to identify outreach-ready leads.

## Actionable Segments

| Target | Count | Email | Phone | Priority |
|--------|-------|-------|-------|----------|
| Chiropractors | 2,085 | 0 | 504 | HIGH - MLM crossover |
| Nutritionists/Dietitians | 2,445 | 0 | varies | HIGH - wellness focus |
| Physicians | 4,129 | 0 | varies | MEDIUM - health interest |

## Recovery Path

1. Phone-outreach to 501 leads with phone numbers
2. Enrichment via Meghan's people-scout pipeline (convert phones → emails)
3. Target score=40 leads for score boosting (all oliabo_nashville pipeline)