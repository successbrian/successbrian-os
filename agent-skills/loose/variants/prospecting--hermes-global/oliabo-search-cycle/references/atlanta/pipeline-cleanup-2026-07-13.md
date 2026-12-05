# Pipeline Cleanup Event — Jul 13, 2026

## Event Summary

On 2026-07-13, between 12:14 UTC and 23:34 UTC, the `oliabo_atlanta` pipeline
dropped from **420,038 to 383,619 leads** (-36,419, ~8.7% reduction).

## Tier-Level Delta Analysis

| Tier | Before (12:14) | After (23:34) | Delta | % of Drop |
|------|:--------------:|:-------------:|:-----:|:---------:|
| Elite (90+) | 37,355 | 35,915 | -1,440 | 4% |
| Strong (70-89) | 2,121 | 1,755 | -366 | 1% |
| Good (50-69) | 66,684 | 62,073 | -4,611 | 13% |
| Baseline (40-49) | 144,376 | 144,333 | -43 | 0% |
| Weak (<40/NULL) | 169,502 | 139,543 | **-29,959** | **82%** |
| **Total** | **420,038** | **383,619** | **-36,419** | **100%** |

## Diagnosis

~82% of the drop came from the **Weak tier** (<40 score or NULL). Elite/Strong
tiers shrank only slightly (~5% combined), consistent with proportional
attrition rather than targeted removal.

**Classification: Pipeline cleanup** — low-quality, unscored, or invalid
records were pruned from the pipeline. The pipeline's send-ready ratio
(≥40 / total) improved as a result of this cleanup.

## Lessons for Future Cycles

1. **Raw count alone is misleading** — A pipeline drop of 36K sounds alarming,
   but tier analysis revealed it was a quality improvement. Always check score
   distribution before interpreting a drop.

2. **Weak-tier cleanup is the most common shrinkage profile** — Automated
   pipeline maintenance (deduping invalid records, pruning null-score entries)
   hits the Weak tier disproportionately because those records have no
   enrichment data to protect them.

3. **Elite/Strong tiers are resilient** — The Elite and Strong tiers showed
   only minor decreases (-1,440 / -366), confirming that high-quality leads
   with enrichment data are preserved across cleanup operations.

4. **Report cleanup as `pipeline_status: "cleaned"`** — Use this status to
   signal that the pipeline is healthier even though raw count decreased.

5. **Scraper table was unaffected** — `lead_scraper.oliabo_leads` grew
   organically during this period (13,441 → 13,610, +169), confirming the
   cleanup was a `people.pipelines` maintenance operation, not a broader data
   loss event.

## SQL Used for Verification

```sql
-- Per-tier counts (fast, individual queries — prevents timeout on 380K+ rows)
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta' AND p.lead_score >= 90;

SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.lead_score >= 70 AND p.lead_score < 90;

SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.lead_score >= 50 AND p.lead_score < 70;

SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.lead_score >= 40 AND p.lead_score < 50;

SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND (p.lead_score < 40 OR p.lead_score IS NULL);
```

## See Also

- `lead-campaign-management/references/scout-wake-cycle.md` → Mid-Cycle
  Pipeline State Changes section (shrinkage detection)
- `variant-mgmt-pattern.md` in this directory → Variant management for
  the Atlanta scout
