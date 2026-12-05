# Pipeline Score Query Pitfall — CASE GROUP BY Timeout on 400K+

**Discovered:** Jul 12, 2026 — The `oliabo-atlanta-cycle.py` script silently
dropped score distribution data because its CASE-based GROUP BY query timed out.

## The Problem

On pipelines exceeding ~400K entries (Atlanta: 420K+, Nashville: 415K+,
Chicago: 360K+), this query causes a full sequential scan and times out:

```sql
-- ⚠️ TIMEOUT at 15-30s on 400K+ pipelines
SELECT CASE
  WHEN p.lead_score >= 90 THEN 'Elite'
  WHEN p.lead_score >= 70 THEN 'Strong'
  WHEN p.lead_score >= 50 THEN 'Good'
  WHEN p.lead_score >= 40 THEN 'Baseline'
  ELSE 'Weak'
END as tier, COUNT(*)
FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_<city>'
GROUP BY 1
ORDER BY 1;
```

## Symptom

The scout cycle output prints "Pipeline: 420,026 leads" but there is NO
"Scores: Elite=..." line following it. The `score_dist` dict is `{}`.

## Root Cause

The CASE expression forces PostgreSQL to evaluate the condition for every row
before it can GROUP BY the result. On a 420K-row pipeline joined with the
`people.people` table (millions of rows), this is a sequential scan that
exceeds the script's default 15-second timeout.

## Fix: Individual Queries Per Tier

Replace the single CASE query with five individual single-condition COUNT queries.
Each query uses a simple WHERE clause that can leverage the existing btree index
on `p.lead_score`:

```python
_tier_sql = {
    "Elite":   "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_<city>' AND p.lead_score >= 90",
    "Strong":  "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_<city>' AND p.lead_score >= 70 AND p.lead_score < 90",
    "Good":    "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_<city>' AND p.lead_score >= 50 AND p.lead_score < 70",
    "Baseline":"SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_<city>' AND p.lead_score >= 40 AND p.lead_score < 50",
    "Weak":    "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_<city>' AND (p.lead_score < 40 OR p.lead_score IS NULL)",
}
sc = {}
for tier, sql in _tier_sql.items():
    r = pg_query("people_unified", sql, timeout=60)
    if r.get("rows") and not r["error"]:
        try: sc[tier] = int(r["rows"][0][0])
        except: pass
```

Each query uses `timeout=60` (the Weak/null query is the slowest at ~60s).

## Sanity Check

After fetching all five counts, sum them and compare against the pipeline total:

```python
total = sum(sc.values())
pt = results.get("pipeline_total", 0)
if total < pt:
    shortfall = pt - total
    print(f"  ⚠️ Score sum ({total:,}) < pipeline total ({pt:,}) — {shortfall:,} people have NULL lead_score")
```

A shortfall means some people in the pipeline have `lead_score IS NULL` (not yet
scored). They fall through all tier conditions.

### Jul 13 (post-restart, fleet re-stabilizing)

| Tier | Count | vs Jul 12 | Delta |
|------|-------|-----------|-------|
| Elite (90+) | 37,355 | 37,355 | 0 |
| Strong (70-89) | 2,121 | 2,119 | +2 |
| Good (50-69) | 66,680 | 66,673 | +7 |
| Baseline (40-49) | 144,376 | 144,376 | 0 |
| Weak (<40 or null) | 169,502 | 169,502 | 0 |
| **Sum** | **420,034** | **420,025** | **+9** |

Note: Pipeline total grew +8 → +9 across ~4h. Good tier had a gradual +7
increase (not a bulk reclassification — likely organic from Vera enrichment).
Scraper raw grew +1,564 (11,740→13,304) decoupled from pipeline — see
`references/atlanta/fleet-health-states.md` for analysis.

## Reference Pipeline: Atlanta, Jul 12, 2026

| Tier | Count | Query Time |
|------|-------|-----------|
| Elite (90+) | 37,355 | ~25s |
| Strong (70-89) | 2,119 | ~20s |
| Good (50-69) | 66,673 | ~30s |
| Baseline (40-49) | 144,376 | ~40s |
| Weak (<40 or null) | 169,502 | ~60s |
| **Sum** | **420,025** | |

## Verification

The patched Atlanta cycle script at `scripts/atlanta/oliabo-atlanta-cycle.py`
now uses this pattern. Confirm by running and checking for a "Scores: Elite=..."
line in the output.
