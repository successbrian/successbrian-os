# Fresno Scout Cycle Results — July 26, 2026

## A2A Hub Status
- Fleet Known: 12 agents
- Fleet Active: 9 agents
- Hub Uptime: 103.3 hours
- Messages Found: 0 pending directives addressed to oliabo-fresno

## Pipeline Metrics Verified

| Metric | Count |
|--------|-------|
| Total Pipeline (oliabo_fresno) | 137,504 |
| CA-Only Pipeline | 137,043 |
| Out-of-State Contamination | 428 |
| Wellness Leads CA | 562 |
| Massage/Acupuncture Leads CA | 797 |
| Total Wellness CA | 1,359 |
| MLM Consultants CA | 8 |
| High-Score Prospects (≥50, CA) | 67,510 |
| Genuine Emails CA | 75,579 |

## Fresno Metro Lead Quality (ecosystem_central)

| Metric | Count | Notes |
|--------|-------|-------|
| Fresno Metro Leads | 392 | Fresno/Clovis/Madera/Visalia/Tulare/Hanford |
| Fresno Metro Genuine Emails | 2 | Extremely low email quality - mostly institutional contacts |

## Nashville Event Intelligence (Aug 15, 2026)

| Metric | Count | Query Pattern |
|--------|-------|---------------|
| TN Wellness/MLM Leads | 1,702 total / 391 with keywords | `UPPER(location_state) = 'TN'` + keywords in notes |
| TN Leads with Contact | 538 | Has email or phone in lead_scraper.oliabo_leads |
| GA Wellness/MLM Leads | 1,610 with keywords | Cross-promo target blocked by competitor |

### Cross-Promo Assessment
- **Status:** NOT VIABLE
- **Reason:** Women's Wellness & Wealth Expo & Retreat in Atlanta on Aug 15 (same-day competitor)
- **oliabo-nashville:** NOT REGISTERED on hub (offline)

## Key Discoveries

### Phone Field in people_unified
The `people.people` table contains a `phone` column (not separate phones table for this query).
Query pattern:
```sql
SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA'
AND (p.phone LIKE '559%' OR p.phone LIKE '209%');
```

### Email Quality in ecosystem_central
Most "emails" are:
- Institutional contacts (garnethealth.org, emdsdirect.com)
- DuckDuckGo error addresses (error-lite@duckduckgo.com)
- Image placeholders (img.*@2x.png)

Genuine email filter:
```sql
AND email ~ '@[a-zA-Z0-9]' 
AND email NOT LIKE '%duckduckgo%' 
AND email NOT LIKE '%@2x.png%' 
AND email NOT LIKE '%error%'
```

### Cross-City Check Pattern
Add to cycle for Nashville event verification:
```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_state) = 'TN' 
AND UPPER(location_city) IN ('NASHVILLE', 'FRANKLIN', 'MURFREESBORO', 'HENDERSONVILLE')
AND (notes ILIKE '%wellness%' OR notes ILIKE '%mlm%');
```

## Execution Notes
- Heartbeat: SUCCESS (clean response, status=active)
- A2A message/send: Working (sent=true to altair and meghan-alpha)
- All metrics verified via direct psql queries using successbrian role
- No pending directives addressed to oliabo-fresno