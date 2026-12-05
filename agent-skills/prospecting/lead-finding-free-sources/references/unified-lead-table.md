# Unified Lead Table Reference

## Target Table for All Oliabo Scouts

All Oliabo lead scouts write to a single shared table.

| Property | Value |
|----------|-------|
| Database | `ecosystem_central` |
| Host | `127.0.0.1:5432` |
| User | `memory_writer` |
| Schema | `lead_scraper` |
| Table | `oliabo_leads` |
| Partitioning | `city` column (e.g., `city='edina'`, `city='sipology'`) |

## Table Schema

```
id              | integer (PK, auto-increment)
city            | varchar(50) NOT NULL (tags which scout found this lead)
full_name       | varchar(255)
phone           | varchar(50)
whatsapp        | varchar(50)
location_city   | varchar(100)
location_state  | varchar(50)
source          | varchar(255) (e.g., 'dead_mlm_sipology_linkedin')
source_url      | text (where the lead was found)
profile_url     | text (social profile URL)
notes           | text (enrichment methodology, original company context)
search_keywords | text (the query that found them)
quality_score   | integer (0-100, default 0)
status          | varchar(50) ('raw', 'enriched', 'vetting', etc.)
discovered_at   | timestamp
enriched_at     | timestamp
contacted_at    | timestamp
enriched_by     | varchar(100)
metadata        | jsonb (enrichment details, campaign_id, platform flags)
---
NOTE: This table has NO email column. Emails are stored in lead_scraper.emails,
FK'd through lead_scraper.people (via person_uuid FK on oliabo_leads).
The MSV pipeline handles email discovery as a separate step.
Phone counts alone are NOT a quality signal — check emails through the FK join.
```

## City Tags in Use

| City | Scout | Type |
|------|-------|------|
| edina | oliabo-edina | Primary metro |
| chicago | oliabo-chicago | Priority metro |
| nashville | oliabo-nashville | Priority metro |
| atlanta | oliabo-atlanta | Priority metro |
| duluth | oliabo-duluth | Regional scout |
| mankato | oliabo-mankato | Regional scout |
| rochester | oliabo-rochester | Regional scout |
| worthington | oliabo-worthington | Regional scout |
| sipology | dead-mlm | Dead MLM / Sipology leads |
| gundry | gundry-followers | Gundry follower outreach |

## The 25K Rule

Brian's threshold: **If a region can't produce 25,000 contactable leads, don't bother running a scout there.** The funnel is too narrow to generate meaningful attendance.

When evaluating a new city:
1. Estimate reachable population within the prospecting radius
2. Assess lead density (wellness centers, MLM presence, business density)
3. If the math doesn't support 25K, either skip it or tag as exploratory-only

Exploratory scouts (like Worthington, population ~13K) are fine if explicitly requested, but monitor them — if they stagnate under 25K, flag for possible merger into a broader regional scout.

## Query: Lead Inventory Check

```sql
SELECT 
  COALESCE(l.city, 'unknown') AS city,
  COUNT(*) AS total,
  COUNT(DISTINCT e.id) AS emails_found,
  COUNT(*) FILTER (WHERE l.phone != '' AND l.phone IS NOT NULL) AS with_phone,
  MAX(l.discovered_at::date) AS latest_lead
FROM lead_scraper.oliabo_leads l
LEFT JOIN lead_scraper.people p ON l.person_uuid = p.id
LEFT JOIN lead_scraper.emails e ON e.person_id = p.id
WHERE l.city IN ('edina','chicago','nashville','atlanta','duluth','mankato','rochester','worthington','sipology','gundry')
   OR l.city IS NULL OR l.city = ''
GROUP BY l.city
ORDER BY total DESC;
```

## Migration Path (from old tables)

When migrating leads from an old table (e.g., `gamma_data.sipology_leads`) to the unified table, use a Python JSON bridge because PostgreSQL doesn't support cross-database INSERT:

1. SELECT from source as JSON: `SELECT row_to_json(t) FROM (SELECT *) t`
2. Parse JSON in Python
3. INSERT into unified table with proper city tag
4. Dedup by `full_name` (since source_url may be shared, e.g., a SignalHire listing page)

See `agent-provisioning` skill's reference `cross-database-migration.md` for the full pattern.
