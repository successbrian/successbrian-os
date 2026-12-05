# Session 2026-08-29: Parallel Batch Processing + Cloudflare Elimination

## Context
- Target: 15K/day MSV enrichment
- Starting state: 6 workers, BATCH=8, sequential, human_delay=2-4s, ~560/hr
- Cloudflare blocks: 19/10min (workers 3,4,5 hit during high concurrency)

## Key Changes Made

### 1. Per-Record Fingerprint Randomization (Cloudflare Fix)
**File:** `/home/people_enricher/scrapers/msv/msv_scraper.py` (run_cycle function)

```python
# Per-record randomized fingerprint
ua = random.choice(USER_AGENTS)
vp = random.choice(VIEWPORTS)
locale = random.choice(["en-US", "en-GB", "en-CA"])
timezone = random.choice(["America/New_York", "America/Chicago", "America/Denver", "America/Los_Angeles"])

ctx = await browser.new_context(
    user_agent=ua,
    viewport=vp,
    device_scale_factor=random.choice([1, 1.25, 1.5]),
    locale=locale,
    timezone_id=timezone,
)
await ctx.add_init_script(STEALTH_SCRIPT)
```

**Result:** Zero Cloudflare blocks in 60 min (vs 19/10min before).

### 2. Parallel Batch Processing (Architecture Fix)
```python
semaphore = asyncio.Semaphore(4)
async def bounded_process(rec):
    async with semaphore:
        return await process_record(rec)
tasks = [bounded_process(rec) for rec in records]
results = await asyncio.gather(*tasks, return_exceptions=True)
```

**Result:** 1,333/hr with 12 workers = 31,992/day (213% of 15K target).

### 3. Worker Process Deduplication
Worker 4 had 3 processes (2 chromium + 1 firefox). All workers cleaned to exactly 1 chromium process.

## Performance Progression

| Phase | Workers | Config | Hourly Rate | Daily Projection |
|-------|---------|--------|-------------|------------------|
| Start | 6 | Sequential BATCH=3 | 312 | 7,488 |
| BATCH=8 | 6 | Sequential BATCH=8 | 312 | 7,488 |
| Parallel | 6 | Parallel BATCH=8 | 560 | 13,440 |
| + Workers 7-10 | 10 | Parallel BATCH=8 | 1,176 | 28,224 |
| + Workers 11-12 | 12 | Parallel BATCH=8 | 1,129 | 27,096 |
| **Deduped** | **12** | **Parallel BATCH=8** | **1,333** | **31,992** |

## Database Bottleneck (Identified, Not Fixed)
- Long transaction (PID 55425, 3+ hr) holding AccessShareLock on `idx_people_msv_date_notnull`
- DB bloat: 210M live, 4.9M dead tuples
- Write throughput ~20/min vs 1,333 task completions/hr
- Fix: `SELECT pg_terminate_backend(55425)` + `VACUUM ANALYZE people.people` + batch UPDATEs

## Commands for Recovery
```bash
# Kill all scrapers
pkill -9 -f "msv_scraper"
pkill -9 -f "msv_scraper_firefox"
pkill -9 -f "playwright/driver"

# Restart 12 workers
for i in {1..12}; do
    cd /home/people_enricher/scrapers/msv
    python3 msv_scraper.py --id=$i &
done

# Verify
ps aux | grep "msv_scraper.py --id=" | grep -v grep | wc -l  # Should be 12
```