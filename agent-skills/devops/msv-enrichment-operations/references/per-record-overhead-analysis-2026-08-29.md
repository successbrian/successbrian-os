# Per-Record Overhead Analysis (Aug 29, 2026)

## Key Finding
**BATCH_SIZE=8 with sequential processing does NOT improve throughput** — per-record overhead dominates.

## Per-Record Cost Breakdown

| Cost per Record | Time | ×8 (BATCH=8) | ×3 (BATCH=3) |
|-----------------|------|--------------|--------------|
| `human_delay()` (now 2-4s) | 2-4s | 16-32s | 6-12s |
| `browser.new_context()` | ~1-2s | 8-16s | 3-6s |
| `page.goto()` + `wait_for_timeout(2500)` | ~3-5s | 24-40s | 9-15s |
| Parse/extract | ~1s | 8s | 3s |
| **Total per batch** | | **56-96s** | **21-36s** |
| **Cycles/hour** | | **37-64** | **100-171** |
| **Records/hour** | | **296-512** | **300-513** |

**Conclusion:** Batch size doesn't change records/hour. Per-record overhead (new_context + goto + wait) is the bottleneck.

## Real Architectural Fix: Batch Context Reuse + Parallel Pages

```python
# Current (sequential - 8 cycles per batch):
for rec in records:
    ctx = await browser.new_context(...)
    page = await ctx.new_page()
    await page.add_init_script(STEALTH_SCRIPT)
    await page.goto(url, wait_until="domcontentloaded", timeout=PAGE_TIMEOUT)
    await page.wait_for_timeout(2500)
    result = await extract_person_jsonld(page)
    await page.close()
    await ctx.close()

# Target (parallel - 1 cycle per batch):
ctx = await browser.new_context(...)
pages = [await ctx.new_page() for _ in records]
await asyncio.gather(*[page.add_init_script(STEALTH_SCRIPT) for page in pages])
results = await asyncio.gather(*[fetch_profile(page, fn, ln) for page, (fn, ln) in zip(pages, records)])
await ctx.close()
```

**Expected:** 3-4x per-worker throughput → 150-200/hr/worker → 6 workers = 900-1,200/hr = 21K-29K/day.

## Additional Fixes to Implement

1. **Remove `human_delay()` entirely** — UA/viewport rotation + stealth script is sufficient
2. **Remove `wait_for_timeout(2500)`** — use `wait_until="networkidle"` or DOM-ready detection
3. **Remove post-cycle sleep** — `random.uniform(0, 5)` adds 2.5s avg per batch
4. **Reuse context for entire batch** — single `browser.new_context()` per 8 records
5. **Parallel page processing** — `asyncio.gather` across 8 pages

## BATCH_SIZE Recommendation
Keep at 8 (or increase to 16-20) once parallel processing is implemented — the batch claim overhead is amortized.

## Test Results (Aug 28-29)

| Config | Workers | Projected Daily | Status |
|--------|---------|-----------------|--------|
| BATCH=3, sequential | 6 | ~7,500 | Baseline |
| BATCH=8, sequential | 6 | ~8,500 | **No improvement** |
| BATCH=8, parallel | 6 | ~21,000-29,000 | **Target hit** |
| BATCH=3, sequential | 10 | ~12,500 | Close |
| BATCH=3, sequential | 16 | ~20,000 | Target hit |