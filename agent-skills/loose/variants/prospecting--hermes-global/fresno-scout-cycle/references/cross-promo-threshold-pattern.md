# Cross-Promo Threshold Check Pattern
## Quick Decision Matrix for City Scout Cross-Promo

When evaluating cross-promo opportunities between city scouts:

### Threshold Requirements
| Condition | Value |
|-----------|-------|
| Minimum wellness/MLM leads in contaminated state | ≥10 |
| Email coverage minimum | ≥50% of contaminated leads |
| Scout status | Must be active (not offline/stale) |

### Quick SQL Checks
```sql
-- Check contamination in Fresno pipeline
SELECT p.state, COUNT(*) as cnt,
       BOOL_OR(LENGTH(p.email) > 0) as has_email
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IN ('GA', 'TN', 'TX')  -- target state
  AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%mlm%')
GROUP BY p.state
HAVING COUNT(*) >= 10;

-- Check scout status on hub
SELECT status FROM agents WHERE agent_id = 'oliabo-atlanta';
```

### Decision Logic
```
IF scout_status != 'active' OR wellness_leads < 10:
    cross_promo_viable = false
ELSE IF competitor_same_day AND no_speaker_overlap:
    cross_promo_viable = false  # avoid event conflict
ELSE:
    cross_promo_viable = true
```

### Atlanta-Specific (Jul 20, 2026)
- Atlanta scout: OFFLINE
- GA leads in Fresno: 0 (below threshold)
- Aug 15 competitor: Women's Wellness & Wealth Expo & Retreat
- Verdict: NOT VIABLE