# Fresno Scout Cycle Execution - July 19, 2026

## Execution Status
- **Cycle script**: `/tmp/oliabo-fresno-cycle-1752915600.py` (file-based cron bypass)
- **Delivery**: Both `altair` and `meghan-alpha` received `sent: true, delivery: queue`

## Verified Cross-City Decision Points

### GA Cross-Promo Threshold Check
| Metric | Result | Viable? |
|--------|--------|---------|
| GA records in Fresno pipeline | 1 (Kasey Swafford-Forrest, RN) | N/A |
| GA wellness/MLM leads | 0 | **NO** |
| Atlanta scout pipeline | 0 leads | Stale/offline |

**Decision**: Cross-promo NOT viable. Threshold requires ≥10 wellness/MLM leads in competitor state. The single GA record is healthcare-focused (Registered Nurse), not wellness/MLM.

### Out-of-State Contamination (Confirmed)
```
TX: 179 | NM: 167 | TN: 25 | FL: 15 | OH: 13
CO: 12 | IL: 7 | SD: 6 | PA: 3 | GA: 1
Total: 428
```

### Aug 15 Events (Confirmed)
| Event | City | State | Speaker Status |
|-------|------|-------|----------------|
| Women's Wellness & Wealth Expo & Retreat | Atlanta | GA | No speaker listed |
| Dream Big Fresno | Fresno | CA | Joe Morton (COO) confirmed |

## Strategic Messaging Applied
- Fresno advantage: COO speaker confirmed vs Atlanta's no speaker
- GA contamination has no wellness/MLM leads, so cross-promotion targeted as stale-scout opportunity rather than contamination routing

## Fleet Status (from rpc.discover)
- Total: 17 agents
- Active: 10 agents
- Oliabo variants visible: oliabo-drjerry-zoom, oliabo-duluth, oliabo-edina, oliabo-fresno, oliabo-mankato, oliabo-rochester-scout, oliabo-atlanta, oliabo-chicago, oliabo-nashville

## Query Patterns Used

### GA Wellness/MLM Check
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND p.state = 'GA'
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%mlm%');
```
Result: 0

### Contamination by State
```sql
SELECT p.state, COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state ORDER BY COUNT(*) DESC;
```