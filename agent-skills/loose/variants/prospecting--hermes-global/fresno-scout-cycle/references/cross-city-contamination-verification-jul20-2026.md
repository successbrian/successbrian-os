# Cross-City Contamination Verification (Jul 20, 2026)

## Summary
All cross-city scouts are OFFLINE and contain only CA-contaminated data. No viable cross-promo exists.

## Verified Pipeline Counts & State Breakdown

### oliabo_nashville (offline)
| State | Count |
|-------|-------|
| CA | 1,879 |
| TN | 0 |
| **Total** | **1,879** |

### oliabo_atlanta (offline)
| State | Count |
|-------|-------|
| CA | 100 |
| GA | 0 |
| **Total** | **100** |

### oliabo_chicago (offline)
| State | Count |
|-------|-------|
| CA | 2,294 |
| IL | 0 |
| **Total** | **2,294** |

## Contamination Sources (All OOS from fresno_auto_route)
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
| **Total** | **428** |

## Cross-Promo Verdict
- Atlanta: NOT VIABLE — Scout offline, GA leads = 0, competitor event Aug 15
- Nashville: NOT VIABLE — Scout offline, TN leads = 0, no Aug 15 event
- Chicago: NOT VIABLE — Scout offline, IL leads = 0, no Aug 15 event

## Verification SQL
```sql
-- Check specific scout pipeline state breakdown
SELECT p.state, COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_{city}'
GROUP BY p.state;

-- Check contamination source
SELECT entry_method, COUNT(*) FROM people.pipelines pl 
JOIN people.people p ON pl.person_id = p.id 
WHERE pl.pipeline = 'oliabo_fresno' AND p.state != 'CA' 
GROUP BY entry_method;
```