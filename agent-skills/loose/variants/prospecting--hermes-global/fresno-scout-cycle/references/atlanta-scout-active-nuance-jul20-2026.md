# Atlanta Scout Status Nuance — Jul 20, 2026 Update

## Key Finding: Active Scout ≠ Viable Cross-Promo

The `oliabo-atlanta` scout presents a **new category** for cross-promo evaluation:
- Scout status: **ACTIVE** on hub (shows in oliabo variants list)
- Pipeline: 100 leads total
- Pipeline state distribution: **100% CA-contaminated** (0 GA leads)

## Why This Matters

Previous cross-promo threshold checks classified Atlanta as OFFLINE. This was incorrect. The scout IS ACTIVE but has **no GA lead data** due to data routing issues.

### Updated Evaluation Framework

| Scout Status | Pipeline Status | Cross-Promo Verdict |
|--------------|-----------------|---------------------|
| offline | N/A | NOT VIABLE |
| active | 0 target-state leads | NOT VIABLE |
| active | CA-contaminated (0 GA) | NOT VIABLE - contamination |
| active | ≥10 GA wellness/MLM leads | POTENTIALLY VIABLE |

## Action Required

When evaluating cross-promo viability:
1. Check `agents/list` for scout status (ACTIVE vs OFFLINE)
2. Check pipeline actual state distribution (query GA/TN/IL leads)
3. Only score as viable if scout has target-state leads, not just registration

## Data Routing Issue Detection

```sql
-- Check Atlanta pipeline GA lead count
SELECT COUNT(*) FROM people.pipelines pl 
JOIN people.people p ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_atlanta' AND UPPER(p.state) = 'GA';
```

**Result (Jul 20, 2026)**: 0 GA leads. Atlanta scout registration is active but pipeline has no GA data.

## Strategic Implication

The distinction matters because:
- An offline scout could come online and receive GA leads
- An active scout with CA-contaminated data cannot serve GA prospects
- Cross-promo decisions must distinguish these states

---
*Updated Jul 20, 2026 to reflect active scout but CA-contaminated pipeline status*