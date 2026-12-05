# MSV Cloudflare Death Loop — Diagnosis & Fix

## Symptoms
- MSV throughput drops from 500+/hr to 18/hr
- All 4 Firefox scrapers stuck retrying the same task
- Journal shows: `Cloudflare blocked — resets task to pending` → `Cooling down NNs` → repeat
- `people.tasks` shows 1.6M cancelled (88%), 78K pending, only 528 completed

## Quick Diagnosis
```bash
# Check if scrapers are in death loop
for i in 1 2 3 4; do
  sudo journalctl -u msv-firefox@$i --since "10 min ago" --no-pager | grep -c "Cloudflare blocked"
done

# Check actual throughput (NOT people.tasks — use people.people!)
psql -U successbrian -d people_unified -c \
  "SELECT count(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '1 hour';"
```

## Root Cause
1. Firefox scrapers hit Cloudflare anti-bot at menstoppingviolence.org
2. Task is reset to `pending` with `worker_id=NULL`
3. Same scraper immediately picks it up again
4. `consecutive_blocks` counter grows unbounded → cooldowns escalate linearly
5. All 4 scrapers synchronize on the same stuck task

## Fix Applied (Jul 31, 2026)
1. **Random jitter:** `cooldown = SLEEP_AFTER_BLOCK * consecutive_blocks * random(0.5, 1.5)`
2. **Task skip:** After 3 consecutive blocks, skip the stuck task (leave pending, move on)
3. **Adaptive multiplier:** Router sets Chromium 0.8x (faster), Firefox 2.0x (slower)
4. **Block rate tracking:** `public.scraper_routing` updated in real-time

## Files Modified
- `/home/unified_people_pipeline/scripts/msv_tt/msv_scraper_firefox.py` — jitter, task skip, adaptive cooldown, status reporting
- `/home/unified_people_pipeline/scripts/msv_tt/msv_scraper.py` — same changes for Chromium
- `/home/unified_people_pipeline/pipeline/scraper_router.py` — adaptive router
- `/home/unified_people_pipeline/pipeline/proxy_router.py` — multi-IP proxy assignments

## ⚠️ Measurement Pitfall
The Chromium scraper writes directly to `people.people` with `msv_result='thatsthem_found'`, NOT to `people.tasks`. The Firefox scraper uses `msv_result='found'`. Always query `people.people.msv_date` for actual throughput, NOT `people.tasks`.

## Current Throughput (Jul 31, 2026)
- 600-738 people/hr (measured from people.people)
- 10 Chromium scrapers + 2 Firefox scrapers
- KPI threshold: 500/hr (exceeded)
