# Autonomous Cycle Execution - July 25, 2026

## Cycle Results (Verified via psql + A2A hub)

```
Heartbeat status: active
Fleet: 12 known, 10 active
Oliabo variants active: oliabo-drjerry-zoom, oliabo-edina, oliabo-fresno, oliabo-lead, oliabo-duluth, oliabo-mankato
Messages found: 0
```

## Pipeline Metrics (psql verified)

| Metric | Count |
|--------|-------|
| Total Pipeline | 137,504 |
| CA-Only Pipeline | 137,043 |
| Out-of-State Contamination | 428 |
| GA Contamination | 1 (Kasey Swafford-Forrest, Registered Nurse - healthcare) |
| Wellness Leads (CA) | 562 |
| MLM Consultants (CA) | 8 |
| High-Score Prospects (≥50) | 67,654 |
| Email Coverage (CA) | 77,065 |

## Out-of-State Contamination Breakdown

| State | Count |
|-------|-------|
| TX | 179 |
| NM | 167 |
| TN | 25 |
| FL | 15 |
| OH | 13 |
| CO | 12 |
| IL | 7 |
| SD | 6 |
| PA | 3 |
| GA | 1 |

## Atlanta Scout Status (Corrected)

- `oliabo-atlanta` is **REGISTERED** on A2A hub but **OFFLINE** (not returning GA leads)
- Pipeline: 100 leads, all CA-contaminated
- GA leads in Atlanta pipeline: 0
- **NOT VIABLE** for cross-promo due to same-day competitor + no GA leads

## ecosystem_central GA Schema Verification
```sql
-- Columns in lead_scraper.oliabo_leads:
id, city, full_name, email, phone, location_city, location_state, source, 
source_url, notes, search_keywords, status, quality_score, metadata, 
created_at, last_processed_by

-- NO occupation column exists
```

## GA Lead Counts (Verified)
- Total GA leads: 2,695
- GA leads with email: 1,499 (55%)

## Key Finding
ecosystem_central GA leads lack occupation data, making them unsuitable for wellness/MLM targeting. The 1,734 figure in older references was based on occupation filtering which is impossible on this schema.