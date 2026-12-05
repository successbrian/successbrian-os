# MSV Target Clarification

## Current Canonical Target (Brian-locked 2026-09-09)
- **30,000 person writes/day** (verified via `people.people.msv_date`)
- **Hourly pace required:** 1,250/hr sustained
- Source: `msv-enrichment-operations` skill + canonical spec `/home/agents/workspace/specs/msv-30k-metric-spec.md`

## Historical Targets (Retired)
| Target | Era | Notes |
|--------|-----|-------|
| **6,000/day** | Early/mid 2026 | Original diagnostic skill target |
| **10,000/day** | Mid 2026 | Appears in old monitoring logs |
| **15,000/day** | Referenced in skill | Mentioned as target in Playwright crash analysis |

## Why the Confusion Exists
1. **Legacy tooling:** The `msv-diagnostic` skill was created when the target was 6,000/day and hasn't been updated
2. **Multiple metric systems existed:**
   - Inflated counters: `people.tasks` status flips (showed 89K-144K/day, NOT real writes)
   - Ground truth: `people.people.msv_date` writes (actual enriched profiles)
3. **Different schemas:** 
   - Spotcheck logs used different targets in different periods
   - SBOS goals track MSV via the metric overhaul, not a simple daily_goals entry

## How to Use This Skill Today
When running `$msv-diagnostic`, remember:
- The skill's internal "6,000 goal" reference is outdated
- Mentally scale its calculations: if it says you need 250/hr to hit 6K/day, you actually need 1,250/hr to hit 30K/day
- The diagnostic functions (Cloudflare detection, infrastructure checks) remain valid
- Only the forecasting target constant needs mental adjustment

## Verification
Check current throughput with:
```sql
SELECT COUNT(*) FROM people.people WHERE msv_date >= NOW() - INTERVAL '1 hour';
```
Compare against 1,250/hr (not 250/hr) to assess if you're on track for 30K/day.