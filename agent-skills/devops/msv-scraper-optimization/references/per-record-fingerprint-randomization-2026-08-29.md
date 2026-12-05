# Per-Record Fingerprint Randomization — Cloudflare Block Elimination (Aug 29, 2026)

## Problem
**Shared browser context** caused Cloudflare blocks during parallel processing:
- 4 concurrent pages using **identical UA, viewport, cookies, fingerprint**
- Cloudflare detected "4 identical requests in milliseconds" = bot
- Result: 19 Cloudflare blocks in 10 minutes with 6 workers

## Solution: Per-Record Context with Full Fingerprint Randomization

Each record now gets its own browser context with randomized fingerprint:

```python
# Per-record randomized fingerprint
ua = random.choice(USER_AGENTS)  # 5 Chrome UAs
vp = random.choice(VIEWPORTS)    # 4 viewport sizes
device_scale_factor = random.choice([1, 1.25, 1.5])
locale = random.choice(["en-US", "en-GB", "en-CA"])
timezone = random.choice(["America/New_York", "America/Chicago", "America/Denver", "America/Los_Angeles"])

ctx = await browser.new_context(
    user_agent=ua,
    viewport=vp,
    device_scale_factor=device_scale_factor,
    locale=locale,
    timezone_id=timezone,
)
await ctx.add_init_script(STEALTH_SCRIPT)
```

**Total combinations:** 5 × 4 × 3 × 3 × 4 = **720 unique fingerprints** per batch of 8

## Architecture: Parallel with Semaphore

```python
async def process_record(rec):
    # Create fresh context with randomized fingerprint
    # ... (as above)
    
    await asyncio.sleep(random.uniform(0.5, 1.5))  # Minimal polite delay
    result = await fetch_profile_parallel(ctx, first_name, last_name)
    await ctx.close()
    return result

# Process all records in parallel with semaphore to limit concurrency
semaphore = asyncio.Semaphore(4)  # Max 4 concurrent contexts

async def bounded_process(rec):
    async with semaphore:
        return await process_record(rec)

tasks = [bounded_process(rec) for rec in records]
results = await asyncio.gather(*tasks, return_exceptions=True)
```

## Results (Aug 29, 2026)

| Metric | Before (Shared Context) | After (Per-Record Fingerprint) |
|--------|------------------------|--------------------------------|
| **Cloudflare blocks** | 19/10 min | **0 in 30 min** ✅ |
| **Hourly rate** | 560 | **1,129** |
| **Projected daily** | 13,440 | **27,096** |
| **Peak/min** | 43 | 52 |
| **Per-worker avg** | 52/hr | **100-200/hr** |
| **Workers active** | 6 | 12 |

## Key Insights

1. **Shared context = Cloudflare magnet** — Multiple pages with identical fingerprint in rapid succession is the primary bot detection signal
2. **Per-record context cost is negligible** — Creating a new context adds ~1-2s, but eliminates 30-60s Cloudflare cooldowns
3. **Fingerprint entropy > request delay** — Randomization is more effective than human-like delays
4. **Semaphore(4) balances throughput vs resource pressure** — 4 concurrent contexts per worker

## Files Modified
- `/home/people_enricher/scrapers/msv/msv_scraper.py` — `run_cycle()` and `fetch_profile_parallel()`

## Verification
Check Cloudflare blocks in logs:
```bash
journalctl --since "30 minutes ago" | grep -i "cloudflare.*blocked" | wc -l
# Should return 0
```

Check throughput:
```sql
SELECT COUNT(*) FROM people.tasks 
WHERE task_type = 'msv_enrich' 
  AND status IN ('completed', 'done') 
  AND completed_at >= NOW() - INTERVAL '30 minutes';
```

## Pitfalls Avoided
- **Don't reuse context** across records — eliminates fingerprint diversity
- **Don't skip stealth script** per context — Cloudflare checks canvas/WebGL
- **Don't exceed semaphore limit** — too many concurrent contexts causes memory pressure
- **Don't use fixed delays** — randomization defeats pattern detection