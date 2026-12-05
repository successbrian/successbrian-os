# Scraper-to-Pipeline Linkage Gap

**Discovered:** Jul 13, 2026 — Atlanta scraper count grew +2,324 (11,140→13,464) between consecutive cycles, but pipeline total remained flat at 420,038.

## The Signal

When `lead_scraper.oliabo_leads` (raw scraper inventory, filtered by city) grows but `people.pipelines` (campaign-ready pipeline, filtered by pipeline name) stays flat, there is a **linkage gap** — discovered leads are accumulating in the scraper table but not being linked into the active pipeline.

## Why This Happens

Seeding pipelines requires a separate processing step:
1. **Scraper phase** — Tools (SearXNG, NPI crawl, AJC obituary import, LinkedIn scraper) discover people and write to `lead_scraper.oliabo_leads`.
2. **Linkage phase** — A separate process (cron job, Vera enricher, manual import) takes raw scraper rows and inserts them into `people.pipelines` with a pipeline name like `oliabo_atlanta`.
3. **Enrichment phase** — Vera/MSV/Holehe enriches the person record with emails, phones, social profiles.

If (1) runs but (2) has stopped or slowed, raw leads pile up in the scraper table but never reach the pipeline. The pipeline total goes stale.

## Detection

Add this check to `audit_pipeline()`:

```python
# Scraper-to-pipeline gap
r = pg_query("ecosystem_central",
    "SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE city='Atlanta';", timeout=15)
scraper_total = int(r["rows"][0][0]) if r.get("rows") and not r["error"] else None

# Pipeline total (already exists in audit)
pipeline_total = results.get("pipeline_total")

if scraper_total is not None and pipeline_total is not None:
    gap = scraper_total - pipeline_total  # Negative is normal (pipeline bigger due to bulk seeds)
    report["scraper_pipeline_gap"] = gap
```

The raw signal is the **delta over time**:
- If `scraper_total` grows but `pipeline_total` stays flat over 3+ cycles → linkage bottleneck
- If both grow in tandem → healthy pipeline
- If `scraper_total` flat but `pipeline_total` grows → enrichment from non-scraper sources

## Atlanta Example (Jul 13, 2026)

| Cycle | Scraper Total | Pipeline Total | Delta (s-p) | Status |
|-------|:------------:|:--------------:|:-----------:|--------|
| Jul 12 09:31 | 11,140 | 420,025 | -408,885 | Normal (pipeline >> scraper) |
| Jul 12 16:31 | 11,140 | 420,025 | -408,885 | Stable |
| Jul 13 14:08 | 11,140 | 420,038 | -408,898 | Stable (+13 pipeline) |
| Jul 13 17:05 | 13,464 | 420,038 | -406,574 | **Gap narrowed by +2,324 scraper** |

The gap narrowing (without pipeline growth) means 2,324 scraper entries were added but none linked to the pipeline. This is a ONE-CYCLE observation — not yet a trend — but warrants monitoring.

If the scraper count continues growing without pipeline growth for 3+ cycles, it confirms a linkage bottleneck.

## Source Breakdown in the Gap

The scraper sources that contribute to the gap, ranked by volume (Atlanta, Jul 13):

| Source | Count | % of Scraper | Ease of Linking |
|--------|:-----:|:------------:|:---------------:|
| `legacy_ajc_obituary` | 10,000 | 74% | Hard — obituary entries need dedup against pipeline |
| `people_unified:GA_atlanta` | 1,056 | 8% | Medium — already in people_unified, just needs pipeline insertion |
| `npi_atlanta` | 1,049 | 8% | Medium — NPI entries need address/name matching |
| `people_unified:tracey_biller:nutrition_networkers` | 432 | 3% | Medium — already in people_unified |
| `linkedin.com` | 296 | 2% | Easy — LinkedIn entries tend to be high quality |
| Other (10 source types) | ~631 | 5% | Variable |

## When to Escalate

Flag to orchestrator when:
1. **Scraper grows 3+ cycles without pipeline growth** — Confirms linkage process stalled
2. **Scraper-to-pipeline gap ratio changes by >10% in one cycle** — Could signal a scraper batch import completed without linking
3. **A specific single source dominates (>50% of scraper total)** — Like `legacy_ajc_obituary` at 74%, indicates the scraper is running but the linker may not handle that source type

## Related References

- `pipeline-enrichment-signal.md` — Tracks enrichment progress within already-linked pipeline entries
- `pipeline-source-diversity.md` — Source type classification for pipeline entries (not scraper entries)
- `pipeline-maturity-assessment.md` — When to stop bulk discovery and pivot to enrichment
