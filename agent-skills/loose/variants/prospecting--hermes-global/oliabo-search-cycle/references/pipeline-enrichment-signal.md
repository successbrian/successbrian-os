# Pipeline Enrichment Signal — people.people.status

## Finding (Discovered Jul 11, 2026)

The `people.people.status` column reveals enrichment progress that is **invisible** from the pipeline table (`people.pipelines`) or lead scraper table (`lead_scraper.oliabo_leads`) alone. Bulk seeds into the pipeline often carry no `status` — but concurrent enrichment processes (Vera, MSV crawls, holehe) update `people.people.status` independently.

### Atlanta Example (Jul 12, 2026 — 04:31 UTC)

The full enrichment query returns up to **10 distinct status values**:

```sql
SELECT p.status, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta'
GROUP BY p.status
ORDER BY cnt DESC;
```

| status | count | % of pipeline | meaning |
|--------|-------|---------------|---------|
| (null) | 163,652 | 40.1% | Bulk-seeded, no enrichment yet |
| suspect | 145,056 | 35.5% | Pipeline suspect, awaiting qualification |
| **enriched** | **43,577** | **10.7%** | ✅ Enrichment completed — email/social found |
| **migrated_clean** | **34,862** | **8.5%** | ✅ Cleaned and migrated — ready for campaigns |
| discovered | 9,635 | 2.4% | Standard discovery pipeline |
| **verified_msv** | **5,037** | **1.2%** | ✅ MSV-verified phone contacts |
| no_contact_found | 3,800 | 0.9% | No contact info available |
| new | 2,642 | 0.6% | Recently added, pending enrichment |
| bad | 155 | <0.1% | Low-quality/unusable |
| hallucinated | 45 | <0.1% | AI-hallucinated record |

**Total with enrichment:** 43,577 + 34,862 + 5,037 = **83,476 (20.4%)** with enrichment progress, despite earlier reports claiming "100% suspect" based on the scraper table alone.

**These status values are not fixed — new ones may appear as enrichment tools evolve.** The `verified_msv` status appeared after MSV enrichment pipeline was added. Treat the query as a discovery mechanism, not a static schema.

## Why This Matters

A scout that only queries:
- `lead_scraper.oliabo_leads` — sees raw inventory (e.g., 11K)
- `people.pipelines` — sees total pipeline count (e.g., 407K)

...misses that enrichment is already active. This changes the pipeline narrative from "stagnant" to "healthily progressing in parallel."

## Recommended Cycle Query

Add this to every search cycle's pipeline check:

```sql
-- Enrichment progress within pipeline
SELECT p.status, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_<city>'
GROUP BY p.status
ORDER BY cnt DESC;
```

Track these signals cycle-over-cycle:

| Metric | Healthy Signal | Warning | 
|--------|---------------|---------|
| `enriched` count growing | → 5%+ per week | Flat for 2+ weeks |
| `migrated_clean` growing | → 3%+ per week | Flat for 2+ weeks |
| (null) shrinking | → pipeline attrition | Growing = raw seeds outpacing enrichment |
| `enriched + migrated_clean` / total | >15% = healthy pipeline | <5% = enrichment bottleneck |

## Distinction from Pipeline-Table Status

The `people.pipelines` table has its own `status` column (`suspect`, `qualified`, `contacted`, `engaged`, `converted`, `archived`). This tracks the **campaign lifecycle** of a lead (outreach stage). The `people.people.status` column tracks **data maturity** (how much is known about the person). They are orthogonal — a person can be "enriched" (data mature) while still "suspect" (not yet contacted).

## Enrichment Stall Detection

Track **`meaningful_pct`** (enriched + migrated_clean + verified_msv as % of total pipeline) cycle-over-cycle. A sustained drop signals the enrichment pipeline has stalled or bulk seeding has outpaced enrichment throughput.

### Chicago Example (Jul 12, 2026, C102)

Using the LIMIT sample query (100K sample from 360K pipeline):

| status | count | % of sample |
|--------|-------|-------------|
| suspect | 49,811 | 49.8% |
| (null) | 38,723 | 38.7% |
| enriched | 7,908 | 7.9% |
| new | 2,728 | 2.7% |
| no_contact_found | 769 | 0.8% |

**Meaningful enrichment:** enriched + new = 10,636 (10.6%) — down from ~37% in prior cycles. This drop indicates either:
- The enrichment pipeline (Vera/MSV) is not keeping pace with bulk seeding
- The new entries from the latest seed are "fresher" and haven't been queued for enrichment yet
- The enrichment process itself may have stalled

**Scout action when detecting a stall:** Flag the `meaningful_pct` trend in the cycle report. Do not assume enrichment is dead — correlate with the prior cycle's value (tracked in previous reports). A single-cycle dip may be a sampling artifact (if using LIMIT sample). A 2+ cycle sustained decline is a genuine alert signal.

### LIMIT Sample Query for Large Pipelines

On pipelines with 300K+ entries, the full JOIN enrichment query (`SELECT p.status, COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_<city>' GROUP BY p.status`) can time out at the default 30s timeout due to the hash join. Use the LIMIT subquery form:

```sql
SELECT p.status, COUNT(*) as cnt
FROM people.people p
WHERE p.id IN (
  SELECT person_id FROM people.pipelines
  WHERE pipeline = 'oliabo_<city>' LIMIT 100000
)
GROUP BY p.status ORDER BY cnt DESC;
```

- Sample should be at least 25% of pipeline total (100K for 360K pipeline)
- Extrapolate: `(count * total_pipeline / LIMIT)` for approximate full-pipeline totals
- Returns in ~2s on 300K+ pipelines (vs timeout on full JOIN)
- The row with NULL status is people records never touched by enrichment

### Cycle-Over-Ccycle Tracking

| Metric | Healthy Signal | Warning | Stall Signal |
|--------|---------------|---------|-------------|
| `meaningful_pct` | Stable or growing (≥15%) | Dropping for 1 cycle | Dropping for 2+ consecutive cycles |
| `enriched` count | Growing each cycle | Flat for 1 cycle | Flat for 2+ cycles |
| (null) count | Shrinking | Stable | Growing = raw seeds outpacing enrichment |

Include `meaningful_pct` in every cycle report's `enrichment_signal` field so the orchestrator can track the trend without scanning raw status counts.

## Connection to Enrichment Pipelines

- **Vera** (foxtrot4) runs MSV enrichment on phone-verified leads — sets `status = 'enriched'`
- **Holehe** runs email verification — may set `status = 'enriched'` on match
- **Maigret** cross-platform discovery — may set `status = 'migrated_clean'` on successful cross-reference
- **Manual curation** — church staff inserts may set `status = 'discovered'`

Not all enrichment paths update this status column. The absence of a status update does not mean enrichment isn't happening — but the **presence** of updated statuses is a reliable "enrichment is alive" signal.
