# Cross-Promo Threshold Verification (Jul 19, 2026)

## Threshold Rule
Only initiate cross-promo when corrupted state has ≥10 wellness/fitness/MLM leads with ≥50% email coverage.

## GA Contamination Check — Fresno Dataset
The GA contamination in the Fresno pipeline was checked to determine if Atlanta cross-promo was viable.

**Query Pattern:**
```sql
SELECT COUNT(*), string_agg(DISTINCT p.occupation, '; ')
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) = 'GA'
  AND (p.occupation ILIKE '%wellness%'
       OR p.occupation ILIKE '%fitness%'
       OR p.occupation ILIKE '%mlm%'
       OR p.occupation ILIKE '%network marketing%');
```

**Result (Jul 19, 2026):** `0` GA wellness/fitness/MLM leads

**Decision:** Cross-promo NOT initiated. The threshold (≥10 leads) was not met. Previous observation of 1 GA record (Kasey Swafford-Forrest, RN) was healthcare-focused, not wellness/MLM.

## Cross-City Scout Status (Jul 19, 2026)
Verifies all sister scouts are offline or stale when checking for cross-promo opportunities.

| Scout | Status | Viable for Cross-Promo? |
|-------|--------|-------------------------|
| oliabo-atlanta | offline | ❌ No pipeline, no GA leads |
| oliabo-nashville | offline | ❌ No Aug 15 event |
| oliabo-chicago | offline | ❌ June event completed |

**Pattern:** Run `agents/list` to check both registration status AND host/role values. An offline scout with 0 pipeline leads cannot cross-promote.

## Usage in Scout Cycle Scripts
Add this check before any cross-promo messaging:

```python
# Contamination threshold check
contam_count = query_db("""
    SELECT COUNT(*) FROM people.people p
    JOIN people.pipelines pl ON p.id = pl.person_id
    WHERE pl.pipeline = '{your_pipeline}'
    AND UPPER(p.state) = '{contaminated_state}'
    AND (p.occupation ILIKE '%wellness%' OR ...)
""")

if int(contam_count) >= 10:
    # Cross-promo viable - proceed
else:
    # Log contamination count but skip action
    report["contamination_viable_for_cross_promo"] = bool(int(contam_count) >= 10)
```