# Sep 1 2026 — 20:00 CT Production Tracker Run Findings

## Run Summary

`production_tracker.py` executed successfully and wrote **60 metrics across 6 pipelines** into the `20:00` hour bucket. A pre-run at 20:05 reported only **30 metrics across 5 pipelines**, skipping `email_engagement` entirely. Manual run at 20:14 corrected stale `oliabo_leads` values (281 leads/hr, 263 with email) that the pre-run had reported as 0.0.

## Verified Critical Alerts (Genuinely Unresolved)

| Pipeline | Metric | Current | Target | Status |
|---|---|---|---|---|
| `oliabo_signups` | `personal_signups_hourly` | 0.0 | 0.0417 (1/day) | CRITICAL |
| `msv_pipeline` | `msv_lookup_throughput` | 500 | 2,708 | CRITICAL |
| `revenue` | `revenue_hour` | $0.0 | $6.85 | CRITICAL |
| `vera_enricher` | `vera_throughput` | 0.0 | 100 tasks/hr | CRITICAL |
| `email_engagement` | `emails_sent_hour` | 11.0 | 100 | CRITICAL |
| `email_engagement` | `email_engagement_hour` | 0.0 | 5 | CRITICAL |

## Bug Discovered: `collect_msv_people()` Results Discarded

**File**: `production_tracker.py`
**Function**: `collect_all_metrics()` (line ~594)

**Problem**: The return value from `collect_msv_people(conn_people)` is stored in `results`, but `results` is overwritten by `collect_revenue(conn_eco)` before the people metrics are appended to `all_metrics`. Only email-related metrics are extracted beforehand via list comprehension.

```python
results, note = collect_msv_people(conn_people)
notes["people_enriched"] = note

# Email metrics extracted here, but people metrics are NOT saved
email_metrics = [(r[0], r[1], r[2], r[3]) for r in results if r[0] in (...)]

results, note = collect_revenue(conn_eco)  # <-- overwrites results!
all_metrics.extend([("revenue",) + r for r in results])
# collect_msv_people() metrics are now lost
```

**Impact**: `people_enriched_hour` (target 2,300/hr), `people_enriched_day`, `people_total`, and `people_with_email` are never written to `production_hourly`. The `people_unified` DB is actively written to by workers (maigret, holehe, thatsthem), but the production tracker cannot see this data.

**Fix**:
```python
# In collect_all_metrics(), after collect_msv_people():
results, note = collect_msv_people(conn_people)
all_metrics.extend([("people_enriched",) + r for r in results])  # Save before overwrite
notes["people_enriched"] = note
```

## Stale Alert Issue

The `oliabo_leads` alerts (#1006, #1007) from the 20:05 pre-run reported `0.0` values. The manual run at 20:14 overwrote the 20:00 bucket with corrected values (281 leads/hr, 263 with email), but `production_alerts` does NOT auto-resolve. The stale alerts remain `acknowledged=false, resolved=false` and should be manually closed.

## Verified Live State

| Component | State | Evidence |
|---|---|---|
| Oliabo leads | 281/hr, 263 with email | `lead_scraper.oliabo_leads` last-hour count |
| MSV scrapers | alive but throttled | 500 lookups/hr vs 2,708 target |
| MSV lookup backlog | 470,840 | Growing ~6K/day |
| searxng_worker | 0 throughput | Component stalled |
| Vera worker | idle | Throughput 0, backlog 0 |
| Revenue pipeline | idle | $0/hr, $14,067 all-time |
| Email sending | dark | 11 sent/hr vs 100 target |
| Email harvesting | active | 1,923 emails added/hr |
| Oliabo signups | 0 this month | 10 total, all-time; 0 in September |

## Root Cause Clusters

1. **Email pipeline stall** → cascades to zero `emails_sent_hour`, zero `email_engagement_hour`, zero oliabo_signups, zero revenue
2. **MSV lookup backlog growing** → throughput 500/hr vs 2,708 target; searxng_worker stalled
3. **Vera idle** → no enrichment work queued or worker not processing
4. **Oliabo lead volume healthy** → 1M+ total, 281/hr, but conversion pipeline is the bottleneck
5. **production_tracker.py bug** → `people_enriched_hour` metric never written due to discarded return value
