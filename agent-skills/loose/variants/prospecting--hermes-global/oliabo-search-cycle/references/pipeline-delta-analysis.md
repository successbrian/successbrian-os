# Pipeline Delta Analysis — Cross-Cycle Change Detection

**Purpose:** Detect, quantify, and report significant changes in pipeline metrics between consecutive search cycles. Every city scout needs to spot growth, surges, and drift — not just snapshot the current state.

## Metrics to Track Per Cycle

| Metric | What to Compare | Signal | Action |
|--------|----------------|--------|--------|
| **Pipeline total** | COUNT(*) this cycle vs last | Growth >0 after 3+ flat cycles | **🚀 Flag** — upstream ingestion may have restarted |
| **Emails sent** | COUNT(event_type='sent') | Surge >1,000 in one cycle | **🚀 Flag** — active outreach campaign underway |
| **Email-verified** | COUNT(DISTINCT person_id) | Growth rate vs new pipeline entries | **📊 Note** — enrichment catching up to new entries |
| **Scraper count** | ecosystem_central table | Growth rate | **📊 Note** — secondary pipeline source activity |
| **Enrichment statuses** | status GROUP BY | n→m transitions (e.g., enriched→no_contact_found) | **⚠️ Investigate** — enrichment pipeline may be reclassifying |
| **Scoring avg** | Front vs deep sample | Both stable across cycles | **✓ OK** — scoring consistent; **⚠️ Flag** if drifting |
| **Geography coverage** | NULL city/state % | Growing or shrinking | **📊 Note** — indicates new vs old pipeline source mix |

## Anomaly Detection Rules

### 1. Pipeline Growth After Flat Periods

**Pattern observed at C108:** Pipeline flat for 7 consecutive cycles (C101→C107 at 416K), then jumped +5,365 to 421,491 at C108.

**Detection:**
```python
# In cycle script, compare current total to previous cycle's baseline
last_cycle_total = get_previous_cycle_total()  # from cycle log or DB
delta = current_total - last_cycle_total
flat_cycles = count_consecutive_flat_cycles()

if delta > 1000 and flat_cycles >= 3:
    flag = "GROWTH_AFTER_STALL"
    severity = "high"
elif delta > 0 and flat_cycles >= 3:
    flag = "MILD_GROWTH"
    severity = "medium"
```

**Interpretation:**
- **Growth after stall** (delta > 1,000 after 3+ flat cycles): Upstream pipeline ingestion may have restarted. Check `pipeline_source` and `CREATED_AT` distribution on new entries to identify the source.
- **Little to no growth with email surge** (delta < 100 but emails_sent delta > 1,000): Sending campaign is running against existing pool — no new leads coming in.

### 2. Email Send Rate Surges

**Pattern observed at C108:** Emails sent jumped +7,277 (from 19,036 to 26,313) — the largest single-cycle delta recorded.

**Detection:**
```python
email_delta = current_emails_sent - last_emails_sent
# Normalize by cycle duration if cycles are irregular
rate = email_delta / cycle_hours

if email_delta > 5000:
    flag = "EMAIL_SURGE_EXTREME"
    severity = "high"
elif email_delta > 1000:
    flag = "EMAIL_SURGE_MODERATE"
    severity = "medium"
```

**Interpretation:**
- **Extreme surge** (>5,000/cycle): Likely a bulk campaign or automated sequence firing. Check `email_tracking` timestamps and `person_source` to identify recipient segments.
- **Moderate surge** (1,000-5,000): Normal campaign ramp-up or batch send.
- **Sustained high rate** across 3+ cycles: Outreach is active but should be cross-checked against pool remaining.

### 3. Enrichment Status Drift

**Pattern observed at C108:** 178 records moved from `enriched` to `no_contact_found` (1,540→1,362 enriched; 1,370→1,548 no_contact_found).

**Detection:**
```python
# Compare status breakdown counts between cycles
shift = {}
for prev, curr in zip(prev_statuses, curr_statuses):
    if isinstance(prev, dict) and isinstance(curr, dict):
        diff = int(curr.get('count', 0)) - int(prev.get('count', 0))
        if abs(diff) > 50:  # significant drift threshold
            shift[curr.get('status')] = diff

if shift:
    flag = "ENRICHMENT_DRIFT"
    severity = "medium"
    details = shift
```

**Interpretation:**
- **enriched → no_contact_found shift:** Enrichment pipeline may have reprocessed and downgraded contacts. Often indicates `no_contact_found` now includes records previously marked `enriched` — investigate the enrichment query logic if this recurs.
- **sudden surge in NULL status:** New batch insertion without enrichment. Normal right after pipeline growth burst.
- **sudden drop in suspect:** Bulk enrichment processing completed between cycles.

### 4. Scoring Consistency

**Detection:**
```python
front_avg_diff = abs(front_avg - prev_front_avg)
deep_avg_diff = abs(deep_avg - prev_deep_avg)

if front_avg_diff > 2.0 or deep_avg_diff > 2.0:
    flag = "SCORE_DRIFT"
    severity = "low"  # usually sampling variance
```

**Interpretation:**
- Front and deep averages rarely change significantly between cycles on a stable pipeline.
- Changes >2 points suggest either new data affecting the scoring or sampling hitting a different population (e.g., deep sample now landing on new entries).

## Report Template — Delta Section

Add this section to the cycle report after the pipeline snapshot:

```
### Pipeline Delta (vs Previous Cycle)

| Metric | Previous | Current | Delta | Flag |
|--------|:-------:|:-------:|:-----:|:----:|
| Pipeline total | 416,126 | 421,491 | **+5,365** | 🚀 GROWTH |
| Emails sent | 19,036 | 26,313 | **+7,277** | 🚀 SURGE |
| Email-verified | 83,433 | 83,439 | +6 | 📊 |
| Scraper | 4,142 | 4,148 | +6 | 📊 |
| Enriched status | 1,540 | 1,362 | **-178** | ⚠️ DRIFT |

**Key Findings:**
- Pipeline grew +5,365 after 7 flat cycles — first growth signal
- Emails surged +7,277 — highest delta recorded
- 178 records shifted from enriched→no_contact_found
```

### 5. Pipeline Shrinkage (Negative Delta)

**Pattern observed at C109 (Nashville):** Pipeline dropped -57,854 (421,491→363,637) in a single cycle while all enrichment statuses remained flat. Emails_sent also dropped -2,861 (26,313→23,452). This was the first major pipeline shrinkage recorded across 22+ cycles.

**Detection:**
```python
delta = current_total - last_cycle_total
if delta < 0:
    severity = "high" if abs(delta) > 10000 else "medium"
    flag = "PIPELINE_SHRINKAGE"
```

**Differential diagnosis table:**

| Symptom | Likely Cause | Action |
|---------|-------------|--------|
| Enrichment states **flat**, pipeline down | **Upstream dedup** — bulk-seeded (un-enriched) records were removed from a source table | Note as "pipeline reset" — expect re-growth on next NPI crawl if source re-inserts |
| Enrichment states **shift**, pipeline down | **Status reclassification** — enrichment pipeline changed query logic and excluded records | Investigate enrichment query changes; check `status` transitions |
| Emails_sent **also drops** in sync | **Stats refresh** — email_tracking was re-indexed or deduplicated. Or campaign genuinely paused | Cross-check against `email_tracking.sent_at` timestamps for gap |
| Emails_sent drops **but enrichment flat** | **Dedup cascade** — if dedup removed person_ids, any emails sent to those persons are still counted but the pipeline reference disappears | Expect emails_sent to drop in sync. Not a real loss. |
| Pipeline down **but geography NULL % stable** | Dedup removed proportionally across all segments — systematic, not GEO-targeted | Mild concern — bulk removal without pattern |
| Pipeline down **and geography NULL % changed** | Dedup targeted specific source(s) (e.g., removed all npi_nashville bulk imports) | High concern — investigate which source was affected via source_sample query |

**Narrative for reports (shrinkage):**
```
Pipeline dropped -X (was Y, now Z). Enrichment states flat, emails_sent also down.
Likely upstream dedup removed bulk-seeded un-enriched records — not a real loss.
↳ Expect re-growth on next ingest cycle if source tables are repopulated.
```

**Cross-check query — which sources were removed?**
```sql
-- Run this when pipeline shrinks to identify affected source(s)
SELECT source, COUNT(*) as count
FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_nashville'
  AND p.source IS NOT NULL
GROUP BY p.source
ORDER BY count DESC
LIMIT 10;
-- Compare against previous cycle's source_sample. The source(s) whose
-- count dropped are the ones affected by the dedup or table refresh.
```

**Key principle:** A pipeline drop with flat enrichment = bulk dedup, not a real lead loss. A pipeline drop with shifting enrichment = logic change, needs investigation. Never treat a negative delta as uniform "lost leads" — the enrichment signal tells you which case you're in.

## Implementation Notes

- **Store previous cycle's metrics** in a persistent file or DB table. Recommended: `people.cycle_metrics` table or a JSON file in the city's reference directory.
- **Cycle duration normalization:** When cycles run at irregular intervals (1h vs 6h vs 12h), normalize deltas by elapsed hours for fair comparison.
- **False positives:** A single-cycle delta >5K on pipeline total could be data catch-up from a restarted scraper. Confirm across 2+ cycles before raising alerts.
- **Email surge + pipeline growth together** is the strongest signal — it means both acquisition and outreach are active simultaneously.
