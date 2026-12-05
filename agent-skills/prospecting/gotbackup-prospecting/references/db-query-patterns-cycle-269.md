# DB Query Patterns — Cycle #269 Discoveries

## Lead Table Schema (people_unified.public.lead)

```sql
full_name        | character varying
phone            | character varying  
email            | character varying
city             | character varying
state            | character varying
pipeline         | character varying
source           | character varying
source_url       | character varying
status           | character varying
score            | integer
notes            | character varying
id               | integer
created_at       | timestamp without time zone
updated_at       | timestamp without time zone
```

**CRITICAL: No `company_name` column exists.** The company name is embedded in `full_name` as: `LastName (COMPANY NAME)`. Example: `Umscheid (PREMIER PROPERTIES OF SOUTHWEST FLORIDA, LLC)`.

**No `county` column exists.** County-level queries fail. County mapping must be done externally.

**No `profession` column** in `oliabo_edina_leads` — use `occupation` or `role` columns instead.

## Pipeline Distribution

```sql
SELECT pipeline, COUNT(*) FROM lead GROUP BY pipeline;
-- real_estate: 5,025
-- crypto_intelligence: 8
```

## Key Queries

### FL Cities (Distinct)
```sql
SELECT DISTINCT city FROM lead
WHERE pipeline='real_estate' AND state='FL'
AND city IS NOT NULL AND city != ''
ORDER BY city;
-- 679 distinct cities (includes some non-FL cities mislabeled)
```

### Single City Query (with full_name)
```sql
SELECT city, full_name, phone, email, id FROM lead
WHERE pipeline='real_estate' AND state='FL'
AND city = 'CityName'
LIMIT 5;
```

### Fresh City Detection Workflow
1. Query DB for all 679 distinct FL cities
2. grep leads-found.md for each city name
3. 0 mentions = fresh city candidate
4. Filter out non-FL cities (Alpharetta, Asheville, etc.)
5. Verify lead exists in DB for chosen city
6. Deploy

### All FL Cities with Lead Counts
```sql
SELECT city, COUNT(*) as cnt,
  COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
  COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
FROM lead
WHERE pipeline='real_estate' AND state='FL'
AND city IS NOT NULL AND city != ''
GROUP BY city ORDER BY city;
```

## Findings from Cycle #269

- **Zero emails across all 5,025 FL real estate leads.** Enrichment is the #1 blocker.
- **283 fresh cities remaining** (0 mentions in leads-found.md) out of 679 total
- **5 counties have zero DB leads:** Calhoun, DeSoto, Hamilton, Holmes, Lafayette
- **Company name extraction:** Parse `full_name` field — format is `LastName (COMPANY NAME)`
- **oliabo_edina_leads:** 79 total records, most without emails. Grade A/B wellness already harvested (Cycle #175). Remaining pool is low quality.
- **oliabo_leads table:** No `profession` column. Schema: id, full_name, email, phone, city, state, status, discovered_at, source, source_url, notes, last_processed_by
