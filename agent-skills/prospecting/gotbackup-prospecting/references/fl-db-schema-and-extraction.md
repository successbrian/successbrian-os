# FL Real Estate DB Schema & Deployed-City Extraction

## DB Schema: `people_unified.public.lead`

```
   Column   |            Type             | Nullable |             Default
------------+-----------------------------+----------+----------------------------------
 full_name  | character varying           | not null |
 phone      | character varying           |          |
 email      | character varying           |          |
 city       | character varying           |          |
 state      | character varying           |          |
 pipeline   | character varying           | not null |
 source     | character varying           |          |
 source_url | character varying           |          |
 status     | character varying           | not null |
 score      | integer                     | not null |
 notes      | character varying           |          |
 id         | integer                     | not null | nextval('lead_id_seq'::regclass)
 created_at | timestamp without time zone | not null |
 updated_at | timestamp without time zone | not null |
```

**CRITICAL PITFALL:** There is **NO `county` column**. County must be inferred from city name or looked up externally. Queries like `WHERE county = 'Calhoun'` or `GROUP BY county` will fail with `column "county" does not exist`. This means county-level tracking is manual and the 5 remaining counties (Calhoun, DeSoto, Hamilton, Holmes, Lafayette) can only be verified as empty by querying known city names within those counties.

### Verified Queries That Work

**Get all distinct FL cities:**
```sql
SELECT DISTINCT city FROM lead WHERE pipeline='real_estate' AND state='FL' AND city IS NOT NULL AND city != '' ORDER BY city;
-- Returns 679 cities (as of Aug 2026)
```

**Get leads in specific cities:**
```sql
SELECT id, city, full_name, email, phone, source_url 
FROM lead WHERE pipeline='real_estate' AND state='FL' 
AND city IN ('Apopka', 'Crystal River', ...) ORDER BY city, id;
```

**Count distinct cities:** 679 (Aug 2026)

## Deployed-City Extraction from leads-found.md

### Reliable Pattern (302 cities extracted)
```bash
grep 'Real Estate Agent' /home/successbrian/gotbackup-agent-output/leads-found.md \
  | grep -oP '\|\s+([A-Z][a-zA-Z\s\.\-]+), FL\s+\|' \
  | sed 's/^| *//' | sed 's/, FL.*//' | sort -u
```
This extracts city names from table rows matching `| CityName, FL |` in Real Estate Agent entries.

### Pitfall: Cycle-header grep gives false positives
```bash
# WRONG — matches city names in cycle headers/descriptions, not just deployed leads
grep -c "| Apopka, FL | CYCLE" leads-found.md

# RIGHT — uses deployed city set for verification
```
The cycle deployment headers list city names in prose (e.g., "New Cities: Apopka, Crystal River...") which will match a naive grep even if the city was never deployed as a lead row.

### Cross-Reference Method (Python)
```python
# 1. Get all DB cities (679)
db_cities = set(query_db_for_all_fl_cities())

# 2. Get deployed cities from leads file (302)
deployed = set(extract_from_leads_file())

# 3. Fresh = DB - deployed
fresh = db_cities - deployed  # ~378 cities available
```

## 5 Unreachable Counties (Aug 2026)

These Florida counties have **zero real estate leads** in `people_unified.public.lead`:

| County | County Seat | Leads in DB |
|--------|------------|-------------|
| Calhoun | Blountstown | 0 |
| DeSoto | Arcadia | 1 (already deployed) |
| Hamilton | Jasper | 0 |
| Holmes | Bonifay | 0 |
| Lafayette | Mayo | 0 |

**Implication:** 62/67 counties (92.5%) is the maximum achievable with current data. These 5 counties require new data sources or alternative prospecting methods (browser scraping, direct search, purchased lists).
