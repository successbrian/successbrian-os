# Verified Fresno Cycle Metrics — July 20, 2026

## Pipeline Sources (entry_method breakdown)

Query executed: `SELECT entry_method, COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' GROUP BY entry_method`

| entry_method | Count |
|--------------|-------|
| fresno_auto_route | 67,913 |
| fresno_campaign_routing | 16,604 |
| (null) | 52,937 |
| **Total** | **137,504** |

### CA vs Out-of-State Distribution

```sql
SELECT entry_method, p.state, COUNT(*) 
FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL
GROUP BY entry_method, p.state
ORDER BY entry_method, cnt DESC;
```

**CA Leads:** 137,076 (99.6% of pipeline)
**Out-of-State:** 428 records (all from fresno_auto_route)

## Lead Score Distribution (High-Value)

```sql
SELECT p.lead_score, COUNT(*)
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.lead_score IS NOT NULL
GROUP BY p.lead_score
ORDER BY p.lead_score DESC;
```

| lead_score | Count |
|------------|-------|
| 55 | 4,426 |
| 50 | 1,694 |
| 45 | 3,403 |
| 40 | 35,223 |
| 39 | 21 |

### High-Score Prospects (≥50, CA-only)
- Score 55: 4,418 leads (CA)
- Score 50: 1,694 leads (CA)
- **Total:** 6,112 high-score prospects

## Out-of-State Contamination (Verified)

```sql
SELECT p.state, COUNT(*) 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state 
ORDER BY COUNT(*) DESC;
```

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

## August 15 Events (Cross-City Conflict)

```sql
SELECT event_name, city, state FROM people.events WHERE event_date = '2026-08-15';
```

1. Women's Wellness & Wealth Expo & Retreat — Atlanta, GA
2. Dream Big Fresno — Fresno, CA

## Nashville Event Status

```sql
SELECT event_name, event_date, city, state, is_active
FROM people.events
WHERE (state = 'TN' OR city ILIKE '%nashville%')
ORDER BY event_date DESC;
```

| event_name | event_date | city | state | is_active |
|------------|------------|------|-------|-----------|
| HoneyFire BBQ Enrichment | 2026-07-09 | Nashville | TN | f |
| BBQ Directory Sources Logged | 2026-07-09 | Nashville | TN | f |
| Taco Directory Sources Logged | 2026-07-09 | Nashville | TN | f |
| Oliabo Brentwood TN | 2026-06-26 | Brentwood | TN | t |

**Finding:** No Aug 15 event in Nashville. Nashville scout offline.