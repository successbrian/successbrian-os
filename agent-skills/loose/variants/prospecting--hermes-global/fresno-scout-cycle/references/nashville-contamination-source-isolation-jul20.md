# Nashville Contamination Source Isolation — Jul 20, 2026

## Key Finding: ALL Out-of-State Contamination Derives from Single Source

When running contamination queries for cross-city cross-promo decisions, isolate by `entry_method` to identify source-specific contamination patterns.

## Verified Query Pattern (Jul 20, 2026)

```sql
-- Contamination by source — reveals that ALL 428 out-of-state records
-- from fresno_auto_route source, NOT fresno_campaign_routing or null entries
SELECT pl.entry_method, p.state, COUNT(*)
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY pl.entry_method, p.state
ORDER BY pl.entry_method, COUNT(*) DESC;
```

## Source-Breakdown Results (Jul 20, 2026)

| entry_method | CA Count | Total | Notes |
|--------------|----------|-------|-------|
| fresno_auto_route | 67,502 | 67,913 | **Contains ALL 428 out-of-state contamination** |
| fresno_campaign_routing | 16,604 | 16,604 | Clean CA-only |
| fresno_npi_metro | 13,387 | 13,387 | Clean CA-only |
| (null/empty) | 52,937 | 52,937 | Clean CA-only |

## Nashville-Specific Contamination

- **TN count in Fresno pipeline: 25 records**
- **Source: ALL from fresno_auto_route**
- **Occupation: Non-wellness/non-MLM (mixed occupations)**
- **Wellness/MLM leads: 0**

## Cross-Promo Threshold Check

| City | Wellness/MLM Leads | Threshold | Scout Status | Verdict |
|------|-------------------|-----------|--------------|---------|
| GA | 0 | ≥10 | Offline | NOT VIABLE |
| TN | 0 | ≥10 | Offline | NOT VIABLE |
| IL | 0 | ≥10 | Offline | NOT VIABLE |

**Decision: NO CROSS-PROMO ACTION REQUIRED** — all contamination below threshold AND scouts offline.

## Nashville Event Verification (Jul 20, 2026)

Query: `SELECT event_name, event_date, city, state FROM people.events WHERE (state = 'TN' OR city ILIKE '%nashville%') AND is_active = true`

Result: `Oliabo Brentwood TN,2026-06-26,Brentwood,TN`

- **No August 15, 2026 event in Nashville/Brentwood/TN**
- **Last event**: Oliabo Brentwood TN on June 26, 2026 (completed)
- **Nashville scout**: OFFLINE with 0 leads in pipeline

## Action

1. Continue Fresno-only targeting for Dream Big Fresno (Aug 15)
2. Consider source cleanup for `fresno_auto_route` if contamination impacts lead quality
3. NO cross-promo messaging to Nashville (no event overlap, scout offline)