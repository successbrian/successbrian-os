# Aug 28 2026 Learnings - General Scout Lead Generation

## Key Discoveries Today

### 1. Podcast RSS Method Saturation Confirmed
- Fresh-niche rotation test with 15 unused terms (beekeeping, homesteading, etc.) yielded:
  - 103 unique feeds discovered
  - 80 leads with real email extracted
  - 0 net-new inserts after dedup (all were already in database)
- **Conclusion:** Personal-domain filter (gmail, yahoo, outlook, etc.) is saturated for podcast RSS
- **Recommendation:** Either widen to .org/.custom business domains or accept podcast-rss is currently low-yield

### 2. Podcast Script Timeout Issue
- Running full term set (56 niches) in general_scout_podcast_scrape_0827.py caused cron timeout
- **Root cause:** iTunes search + RSS feed fetching for 56 niches exceeds typical cron window
- **Solution:** 
  - Use smaller TERMS subsets (10-15 niches) for reliable completion
  - 5 terms with RESULT_LIMIT=5 completes in ~10 seconds
  - 10-15 terms with RESULT_LIMIT=10 completes in 2-3 minutes
- **Always test** with limited terms first when modifying podcast scripts

### 3. Licensing Board Batch Status (Aug 28 Evening)
- **batch9_0828** (TX CACFP Centers/Day Care Homes, PA Childcare, Montgomery childcare):
  - Showed 0 inserts when run at 16:48 despite reporting "found 7,766 leads"
  - Reason: All leads were already inserted earlier today at ~03:10
  - **Lesson:** Always check gs_licensing_checkpoint.json status or assume recent batches may already be run
  
- **Productive batches today:**
  - 0826 base (TX Notary focus): +21,805 new leads
  - batch5_0827 (CT Contractors focus): +5,426 new leads  
  - batch4_0827 (Montgomery County/NJ/NY/Austin): +40 new leads
  - vendor_0827: +59 new leads
  - de_il_0827: +53 new leads
  - batch7_0827 (TX HHSC Daycare/VT Childcare/TX PUCT): +5 new leads

### 4. Texas Notary Dataset Resilience
- Despite HTTP 500 error at offset 176,000 (out of ~571K), still productive
- Contributed majority of today's 21,805 leads from 0826 base
- **Recommendation:** Don't abandon datasets due to intermittent HTTP errors - scripts resume from checkpoint

## Actionable Takeawets
1. For podcast RSS: Test with 5-10 fresh TERMS first; if 0 inserts, consider method saturated
2. For licensing boards: Always check which specific batches/datasets are still productive
3. For script reliability: Use smaller term sets and verify exact field names before large runs
4. For checkpoint management: Delete gs_licensing_checkpoint.json before new batch runs to avoid skipping