# Serendipity Pipeline Recovery Session - 2026-09-05

## Session Context
- Running as autonomous cron job (no user present)
- Invoked serendipity-mini-dig skill and ecosystem_integration.py process
- Discovered pipeline starvation and extractor degradation issues

## Key Findings

### 1. Pipeline Starvation Root Cause
- SearXNG query queue contained 0 pending queries (all status = 'done')
- Workers searxng-worker[1-2] were running but idle: "No pending queries. Sleeping 5 min and retrying..."
- Extractor processed 0 results each run: "[extractor] No unprocessed results"
- No new serendipity_captures being created (0 pending captures)
- Scheduler found no work to do

### 2. Extractor Degradation 
- Recent digs showed generic titles: "Potential mineral opportunity detected" (3/4 recent digs)
- Indicated fallback to keyword extraction instead of LLM (Ollama qwen2.5:7b)
- Despite Ollama being running and model available, extractor was failing to get valid JSON response
- Fallback produced low-value, non-actionable side-findings

### 3. Recovery Actions Taken
**Added extractor to crontab:**
```
15 */4 * * * /usr/bin/python3 /home/successbrian/scripts/serendipity_extractor.py 4 30 >> /home/successbrian/logs/serendipity_extractor.log 2>&1
```

**Verified SearXNG workers running:**
- searxng-worker.service: active (running) since Wed 2026-09-02 11:32:32 CDT
- searxng-worker2.service: active (running) since Wed 2026-09-02 11:32:32 CDT

**Confirmed knowledge_bridge deduplication working:**
- Integration script found 4 completed digs but skipped all as "already integrated"
- Prevented duplicate pipeline task creation

### 4. Verification Commands Used
```bash
# Check pipeline state
psql -U successbrian -d ecosystem_central -c "SELECT status, COUNT(*) FROM pipeline.searxng_query_queue GROUP BY status;"
psql -U successbrian -d ecosystem_central -c "SELECT COUNT(*) FROM altair.searxng_side_finding_tracking;"
psql -U successbrian -d ecosystem_central -c "SELECT status, COUNT(*) FROM altair.serendipity_captures GROUP BY status;"
psql -U successbrian -d ecosystem_central -c "SELECT status, COUNT(*) FROM altair.mini_deep_digs GROUP BY status;"

# Check extractor health
grep -l "LLM extraction failed" /home/successbrian/logs/serendipity_extractor.log* || echo "Extractor using LLM"
ls -lt /home/successbrian/logs/serendipity_extractor.log* | head -5

# Check scheduler health
ls -lt /home/successbrian/logs/serendipity_scheduler.log* | head -3

# Check integration health
ls -lt /home/successbrian/logs/serendipity_integration.log* | head -3
```

### 5. Lessons Learned
1. **Extractor cron is essential** - without regular execution, no new side-findings are captured from SearXNG results
2. **Query queue must be fed** - the extractor can only process what's in the pipeline.searxng_query_queue table
3. **LLM fallback detection** - monitor extractor logs for "LLM extraction failed" to catch degradation early
4. **Deduplication works** - integration script correctly prevents reprocessing already-handled digs
5. **End-to-end verification** - need to check all pipeline components: extractor → captures → scheduler → digs → integration

### 6. Immediate Next Steps (post-session)
1. Populate pipeline.searxng_query_queue with targeted research queries to restart flow
2. Monitor extractor logs for LLM usage vs keyword fallback
3. Verify scheduler begins launching new digs from new captures
4. Confirm integration creates pipeline tasks for Oliabo/DealsDesk/Deep Research
5. Check knowledge_bridge for new serendipity entries being created

## Recovery Verification
After adding queries to the queue and running extractor:
- Extractor should show: "[extractor] Done. Captured X side-findings from Y results."
- Scheduler should show: "[scheduler] Found Z captures to process"
- Integration should show new pipeline tasks created (not all skipped)
- knowledge_bridge should gain new serendipity entries
- public.tasks should gain new serendipity_intel tasks