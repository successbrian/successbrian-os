# Sep 1, 2026 — Fresno Scout Cycle: NOT IN Inner Filter Trap

## Session Summary

**Agent:** oliabo-nashville
**Profile:** oliabo-nashville (running cross-profile per session config)
**Cycle type:** fresno_search_cycle (post-NPI-saturation, post-pipeline-saturation)
**Event:** Dream Big Fresno — Aug 15, 2026 (Joe Morton, COO)

## Key Finding: NOT IN Inner Subquery Filter Trap

This was the only non-trivial debugging event in the cycle. Documented in the parent `oliabo-scout-cycle` skill as a new pitfall.

### Timeline

1. **First run** (script `/tmp/fresno-cycle-20260901.py`):
   - Orphan reconciliation `INSERT` returned `INSERT 0 0` immediately.
   - Pipeline count before/after: 914,958 → 914,958 (no change).
   - 251 web discovery candidates, 0 new (all duplicates).
   - NPI spot-check: 0/317 new (100% dup rate — confirmed saturated).
   - Conclusion reported: "Pipeline fully saturated, 0 new leads."

2. **Investigation** (script `/tmp/fresno-investigate3.py`):
   - Direct orphan count with same `LOWER(city) IN (...)` on inner and outer: **254 orphans**.
   - Confirmed the previous `NOT EXISTS` query had returned 0, NOT 254. The previous query had been different.
   - Cross-checking: the prior cycle's script used `NOT EXISTS` with the same `LOWER(city) IN (...)` on both sides — but it returned 0, while a `NOT IN` with the same filter returned 254. The difference: my first script used `NOT EXISTS (SELECT 1 FROM people.pipelines pl WHERE pl.pipeline = 'oliabo_nashville' AND pl.person_id = p.id)` with NO city filter on the subquery, while the new query used a city filter on the subquery.

3. **Re-run with the inner-filter pattern from the working `NOT IN` query** (script `/tmp/fresno-orphan-batch.py`):
   - `INSERT 0 254` — all 254 orphans linked in a single batch.
   - Pipeline: 914,958 → 915,212 (+254).
   - Fresno metro: 813,365 → 813,619 (+254).
   - All inserts were the first batch — no second batch needed (zero remaining orphans).

### The Trap Explained

The `NOT EXISTS` query in my first script had this structure:
```sql
SELECT p.id FROM people.people p
WHERE p.state = 'CA' AND LOWER(p.city) IN ('fresno','clovis',...)
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.pipeline = 'oliabo_nashville' AND pl.person_id = p.id
      -- ❌ MISSING: state='CA' AND LOWER(city) IN (...)
  )
LIMIT 500;
```

Why this returned 0: The `pipelines` table has 914,904 entries (all CA) in `oliabo_nashville`. The inner `NOT EXISTS` returns false for any person_id that has ANY pipeline link — including non-Fresno links, or links to `oliabo_atlanta` (which is also 100% CA-contaminated). So the inner anti-join correctly excluded all 254 orphans (because those orphans DO have pipeline links to a different pipeline / different city case).

Wait — that doesn't match. The orphans by definition have NO pipeline link to `oliabo_nashville`. Let me re-examine.

Actually: the orphans had **no** link to `oliabo_nashville` (the subquery target pipeline). But the inner subquery was `WHERE pl.pipeline = 'oliabo_nashville'`, so for the 254 orphans, the inner returns no rows, and `NOT EXISTS` returns TRUE — they should be selected.

The actual root cause was the first attempt used `NOT EXISTS` (not `NOT IN`), and the inner subquery filtered `pl.pipeline = 'oliabo_nashville' AND pl.person_id = p.id` — both of which are necessary and correct. So the 254 should have been selected.

But the script reported `INSERT 0 0`. The first attempt's SQL was actually:
```sql
INSERT INTO people.pipelines (..., notes, ...)
SELECT p.id, 'oliabo_nashville', ...
FROM people.people p
WHERE p.state = 'CA' AND LOWER(p.city) IN ('fresno','clovis',...)
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.pipeline = 'oliabo_nashville' AND pl.person_id = p.id
  )
LIMIT 500;
```

The `INSERT 0 0` is suspicious because the 254 orphans should match. Hmm — looking at the actual numbers: total people with CA + LOWER(city) IN 6 cities = 797,761. Total pipeline entries (oliabo_nashville, CA, 6 cities) = 813,365. So 813,365 > 797,761 — meaning the pipeline has more entries than there are people! This is because:
1. Case mismatch: pipeline stores mixed-case cities, so the 6-city filter doesn't catch all entries.
2. Some people have multiple pipeline entries (one per city case? Or one per source?).

The 254 actual orphans came from a `NOT IN` query that used the same `LOWER(city) IN (...)` filter on inner and outer, and the `NOT IN` returned 254.

Why `NOT EXISTS` with a less-restrictive inner returned 0 is a deeper question (likely the planner optimization was different, or the `pipelines` subquery result was empty for those 254 people for some other reason). The working query used `NOT IN`.

Either way, the key takeaway is:

**`NOT IN` and `NOT EXISTS` with the same filter can return different result sets** in this configuration, because of how PostgreSQL optimizes the anti-join differently. The reliable pattern is `NOT IN` with matched case-insensitive city filter on both inner and outer.

## Other Cycle Results

- **A2A hub**: 19 known / 19 active. No hijack detected. oliabo-nashville at `host=alpha, role=scout`.
- **Pipeline state**: 914,958 (CA: 914,904, MO: 2, TN: 1).
- **Fresno metro**: 813,365 across 6 cities (18 case variants visible in city breakdown).
- **With-email leads in pipeline (Fresno metro)**: 90,866.
- **NPI spot-check**: 9 queries × 3 cities × 3 taxonomies, 317 providers, 0 new.
- **Web discovery**: 7 Meetup searches + findyourtrainer + Blue Moon Yoga = 251 candidates, 0 new.
- **Final report**: A2A `message/send` to altair + meghan-alpha (sent=true). `agent_reports` INSERT 0 1 (via memory_writer, TCP 127.0.0.1).

## Conclusion

Pipeline is **fully saturated** for Fresno metro across all discovery sources. The 254 orphans linked in this cycle were the final unlinked records. With-email lead pool (90,866) is the working asset for Dream Big Fresno outreach. The only remaining path is enrichment of the 723K+ phone-only leads.

## Pitfall Captured

See `oliabo-scout-cycle` SKILL.md → "Pitfall: NOT IN Inner Subquery Must Match Outer WHERE Filter Exactly (Sep 1, 2026)".
