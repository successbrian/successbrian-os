# Asymmetric Pipeline Shrinkage — Targeted Dedup by Score Tier

**Purpose:** Detect and diagnose pipeline drops where shrinkage is concentrated in specific score tiers rather than evenly distributed. This indicates a *targeted* removal (e.g., pruning low-quality records) rather than a bulk source table refresh.

## The Pattern

| Metric | Pre-drop | Post-drop | Delta | % Change |
|--------|:--------:|:---------:|:-----:|:--------:|
| Pipeline total | 420,057 | 383,619 | **-36,438** | -8.7% |
| Elite (90+) | 37,355 | 35,915 | **-1,440** | -3.9% |
| Strong (70-89) | 2,121 | 1,755 | **-366** | -17.3% |
| Good (50-69) | 66,702 | 62,073 | **-4,629** | -6.9% |
| Baseline (40-49) | 144,377 | 144,333 | **-44** | -0.03% |
| Weak (<40) | 169,502 | 139,543 | **-29,959** | **-17.7%** |
| With email | 41,271 | 41,271 | **0** | 0% |
| Emails sent | 163,700 | 159,496 | **-4,204** | -2.6% |

**Observed in:** Atlanta Cycle 122 (2026-07-13 22:33 UTC), vs Cycle 121.

## What Makes This Different from Bulk Dedup

The existing `pipeline-delta-analysis.md` covers **bulk dedup** (source-table refresh — removes evenly across all tiers). This pattern is **targeted dedup** — disproportionately removing low-scoring records.

| Signal | Bulk Dedup (existing) | Asymmetric Shrinkage (this doc) |
|--------|----------------------|--------------------------------|
| Tier impact | Even across all tiers | **Concentrated in Weak tier** |
| Email count | Drops proportionally | **Stays flat** (removed records had no emails) |
| Emails sent | May drop slightly (orphan cascade) | **Drops mildly** (removed records had unsent or failed) |
| Enrichment states | Flat across all statuses | **Weak tier removed, other tiers unchanged** |
| Geography NULL % | Stable | Stable (pruning was score-based, not GEO-based) |

## Differential Diagnosis Table

| Symptom Set | Interpretation | Action |
|-------------|---------------|--------|
| Weak tier drops >> others, email count flat | Score-based retention pruning — removing unscoreable/low-quality records that had no contact info | **Low concern** — quality improvement |
| Weak + Baseline both drop, emails flat | Score-threshold cleanup — all records below some score threshold were removed | **Medium concern** — threshold may be too aggressive if it removes salvageable leads |
| All tiers drop proportionally, emails drop proportionally | Table refresh or bulk-reimport — upstream source was rebuilt | **Low concern** — expect re-growth if data feed continues |
| Elite or Strong drops more than others | **Anomaly** — scoring re-evaluation or enrichment pipeline logic changed | **High concern** — investigate scoring formula changes |
| Emails sent drops more than pipeline total | Campaign paused or email_tracking table pruned independently | **Medium concern** — check campaign status separately |

## How to Detect in the Cycle Script

```python
# After getting score_dist from the pipeline audit:
delta_by_tier = {}
for tier in ["Elite", "Strong", "Good", "Baseline", "Weak"]:
    if tier in prev_scores and tier in curr_scores:
        d = curr_scores[tier] - prev_scores[tier]
        delta_by_tier[tier] = d

# Asymmetric = one tier drops >5x the next-closest tier
if delta_by_tier:
    deltas_abs = sorted(abs(v) for v in delta_by_tier.values() if v < 0)
    if len(deltas_abs) >= 2 and deltas_abs[-1] > 5 * deltas_abs[-2]:
        flag = "ASYMMETRIC_SHRINKAGE"
        severity = "medium"
```

## Email Coverage Artifact

When pipeline total drops but absolute email count stays flat, **email coverage % increases as a statistical artifact**, not because new emails were added:

```
Pre-drop:  41,271 / 420,057 = 9.8%
Post-drop: 41,271 / 383,619 = 10.8%  (+1pp, but NO new emails)
```

**Do not report this as enrichment progress.** The delta is purely denominator-driven. Flag it explicitly:
```
Email coverage increased to X% — artifact of pipeline shrinkage, not new email acquisition.
```

## Cycle Timeout Tuning for Large Pipelines

**Problem:** The pipeline audit queries (especially the Weak tier query with full-table ORDER BY on lead_score) can time out at the default 120s terminal timeout on pipelines >350K leads.

**Observed:** Atlanta C122 — first run at 120s timed out, second at 300s succeeded. The bottleneck is the Weak tier query which scans the full people table joined to pipelines:

```sql
-- This is the slowest query — scans people + pipelines for lead_score < 40 or NULL
SELECT COUNT(*)
FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND (p.lead_score < 40 OR p.lead_score IS NULL);
```

**Timeouts are environment-dependent** — they vary with:
- Pipeline size (50K vs 400K vs 1M records)
- PostgreSQL shared_buffers / work_mem config
- Concurrent query load
- Whether pg_stat_user_tables has up-to-date ANALYZE

**Tuning guidelines:**

| Pipeline Size | Terminal Timeout | Individual Query Timeout | Notes |
|---------------|:----------------:|:------------------------:|-------|
| < 100K | 120s | 30s | Default; safe |
| 100K–300K | 180s | 45s | Increase as needed |
| 300K–500K | **300s** | **60s** | Atlanta C122: 300s was sufficient |
| 500K+ | 300s+ | 60s+ | May need per-query timeout tuning |

**The cycle script already uses 60s for the Weak tier query** — that's not the bottleneck. The bottleneck is the **terminal timeout** (`terminal(command, timeout=120)`) which fires before all 6 queries can complete sequentially (each up to 60s, 6×60s = 360s theoretical max).

**Fix:** Always set terminal timeout ≥300s when running the cycle script against pipelines >300K leads.

## Report Narrative Template

```markdown
### Pipeline Shrinkage Signal

Pipeline dropped -X (was Y, now Z). Drop concentrated in Weak tier (-W, -P%)
with email count flat — score-based retention pruning, not data loss.

| Tier | Pre-drop | Post-drop | Delta | Interpretation |
|------|:--------:|:---------:|:-----:|----------------|
| Elite | E | E' | ΔE | Stable — scoring retained |
| Weak | W | W' | **-W** | **Targeted removal** |
| Email | M | M | **0** | Removed records had no emails |

Email coverage increased to Z% — artifact of denominator shrinking, not enrichment gain.

**Cycle timeout note:** Pipeline >300K — set terminal timeout to 300s+ for reliable completion.
```
