# Jul 20, 2026 Cross-Promo Verification

## Contamination Threshold Rule
Only cross-promo when competitor state has ≥10 wellness/MLM leads with ≥50% email coverage.

## Atlanta (Competitor) Assessment
| Metric | Value | Viable Threshold |
|--------|-------|------------------|
| GA wellness/MLM leads in Fresno pipeline | 0 | ≥10 ❌ |
| GA contamination total | 1 | N/A |
| Atlanta scout status | OFFLINE | Must be active ❌ |
| Competitor Aug 15 event | Women's Wellness & Wealth Expo & Retreat | ❌ |

### GA Contamination Detail
The single GA record in Fresno pipeline is a **Registered Nurse, Clovis, GA** - healthcare occupation, NOT wellness/MLM. Query used:
```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) IN ('GA')
```

## Nashville Assessment
| Metric | Value |
|--------|-------|
| Nashville scout status | OFFLINE |
| Aug 15 event exists | NO (last event: Oliabo Brentwood TN, Jun 26, 2026) |
| TN wellness/MLM leads | 0 |
| TN contamination total | 25 |

## Chicago Assessment
| Metric | Value |
|--------|-------|
| Chicago scout status | OFFLINE |
| Aug 15 event exists | NO (last event: Jun 24, 2026) |
| Cross-promo viable | NO |

## Decision Matrix
| City | Scout Active | ≥10 Wellness/MLM | Aug 15 Event | Cross-Promo |
|------|------------|------------------|--------------|-------------|
| Atlanta | NO | NO (0) | YES (competitor) | ❌ NOT VIABLE |
| Nashville | NO | NO (0) | NO | ❌ NOT VIABLE |
| Chicago | NO | NO | NO | ❌ NOT VIABLE |

## Action
All cross-promo opportunities **suspended**. Proceed with Fresno-only targeting using Joe Morton (COO) speaker advantage. Same-day competitor messaging:
```
Joe Morton (COO) confirmed speaker at Dream Big Fresno.
Atlanta Women's Wellness event has no listed speakers.
Same date. Same focus. Better access. Travel incentives available.
```