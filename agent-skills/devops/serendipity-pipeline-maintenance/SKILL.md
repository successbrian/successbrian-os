---
name: serendipity-pipeline-maintenance
description: Maintain serendipity mini-dig pipeline health and data flow
category: devops
tags: [serendipity, pipeline, maintenance, extractor, scheduler, cron]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Serendipity Pipeline Maintenance

## Trigger
Use when:
- Serendipity extractor is not capturing new side-findings
- SearXNG query queue is empty or stalled
- Mini dig scheduler is not launching new digs
- Integration script is not processing completed digs
- Extractor is producing false positives from dictionary/definitional content (model-quality failure)
- Extractor is falling back to keyword extraction instead of using LLM
- Need to verify pipeline end-to-end health

## Core Components

1. **Serendipity Extractor** (`serendipity_extractor.py`) 
   - Scans SearXNG results for side-findings using LLM (Ollama qwen2.5:7b)
   - Falls back to keyword extraction if LLM fails
   - Should run every 4 hours via cron

2. **Serendipity Scheduler** (`serendipity_scheduler.py`)
   - Runs hourly via cron
   - Deep digs (priority >= 6, limit 3) every 4 hours at :00
   - Shallow digs (priority >= 4, limit 2) every hour at :00

3. **Ecosystem Integration** (`ecosystem_integration.py process`)
   - Runs every 30 minutes via cron
   - Processes completed digs and creates pipeline tasks
   - Deduplicates via knowledge_bridge checks

4. **Mini Deep-Dig Runner** (`mini_deep_dig_runner.py`)
   - Executed by scheduler for each dig round
   - Uses multi_source_intel for live data gathering
   - Finalizes digs with verdicts and actionable insights

## Health Check Workflow

### 1. Verify Extractor Health
```bash
# Check if extractor is using LLM or keyword fallback
grep -l "LLM extraction failed" /home/successbrian/logs/serendipity_extractor.log* || echo "Extractor using LLM"

# Check recent extractor runs
ls -lt /home/successbrian/logs/serendipity_extractor.log* | head -5

# Verify extractor can access Ollama
curl -s http://localhost:11434/api/tags | grep qwen2.5:7b || echo "Ollama not available"
```

### 2. Check SearXNG Pipeline Flow
```bash
# Check for pending queries (should be > 0 for active pipeline)
psql -U successbrian -d ecosystem_central -t -A -c "
  SELECT status, COUNT(*) 
  FROM pipeline.searxng_query_queue 
  GROUP BY status;
"

# Check tracking table growth
psql -U successbrian -d ecosystem_central -t -A -c "
  SELECT COUNT(*) 
  FROM altair.searxng_side_finding_tracking;
"

# Check for unprocessed results (should be 0 after extractor runs)
psql -U successbrian -d ecosystem_central -t -A -c "
  SELECT COUNT(*) 
  FROM pipeline.searxng_results r
  JOIN pipeline.searxng_query_queue q ON r.query_id = q.id
  LEFT JOIN altair.searxng_side_finding_tracking t ON r.id = t.searxng_result_id
  WHERE r.scraped_at > NOW() - INTERVAL '4 hours'
    AND t.searxng_result_id IS NULL
"
```

### 3. Verify Scheduler Operation
```bash
# Check scheduler log for recent activity
ls -lt /home/successbrian/logs/serendipity_scheduler.log* | head -3

# Verify captures are being processed
psql -U successbrian -d ecosystem_central -t -A -c "
  SELECT status, COUNT(*) 
  FROM altair.serendipity_captures 
  GROUP BY status;
"

# Check for pending captures ready for digging
psql -U successbrian -d ecosystem_central -t -A -c "
  SELECT COUNT(*) 
  FROM altair.serendipity_captures 
  WHERE status = 'captured' AND priority >= 6;
"
```

### 4. Validate Integration Processing
```bash
# Check integration log
ls -lt /home/successbrian/logs/serendipity_integration.log* | head -3

# Verify completed digs are being processed
psql -U successbrian -d ecosystem_central -t -A -c "
  SELECT COUNT(*) 
  FROM altair.mini_deep_digs 
  WHERE status = 'completed' 
    AND completed_at > NOW() - INTERVAL '24 hours';
"

# Check knowledge_bridge for recent serendipity entries
psql -U successbrian -d ecosystem_central -t -A -c "
  SELECT COUNT(*) 
  FROM altair.knowledge_bridge 
  WHERE subject LIKE 'Serendipity Dig Completed%'
    AND created_at > NOW() - INTERVAL '24 hours';
"
```

## Common Issues & Fixes

### ⚠️ MODEL-QUALITY FALSE POSITIVES (Confirmed Sep 6 + Sep 17 2026)

**Critical distinction from keyword fallback**: The extractor is NOT falling back to keyword extraction — Ollama is running, qwen2.5:7b is loaded, the LLM IS being called. But the LLM classifies dictionary/definitional Wikipedia content as "Potential mineral opportunity detected." This is a model-QUALITY failure, not a fallback failure. The extractor's own diagnosis (Capture #40) was ALSO false-positified when dug — proving the problem is at the extraction model level, not regex patterns.

**Symptoms**:
- Side-finding titles are generic like "Potential mineral opportunity detected" (priority 8-9)
- Dig round findings contain definitional text: "Gold is a chemical element; its symbol is Au", "A GPU is a specialized electronic circuit", "Biomineralization is the process by which living organisms produce minerals"
- All high-priority captures (priority ≥8) have revenue_potential='none' after dig
- Sep 17 2026 burst: 8/8 captures with identical title, all archived without digs
- 22 dig rounds across pipeline contain "Gold is a chemical element" as key findings
- Extractor meta-diagnosis (Capture #40) also returned garbage when dug — recursive failure

**Root Cause**: qwen2.5:7b via Ollama (127.0.0.1:11434) treats any text mentioning minerals/patents/technology as a "side finding" regardless of whether the source text contains actionable intelligence. Keyword patterns in Capture #40's reference: `r'BLM.*claim'` matches "BLM" appearing in dictionary entries, not actual claim data.

**Detection (run this BEFORE integrating any dig)**:
```sql
SELECT id, dig_topic, revenue_potential
FROM altair.mini_deep_digs
WHERE findings_summary ILIKE '%is a chemical element%'
   OR findings_summary ILIKE '%is a specialized electronic circuit%'
   OR findings_summary ILIKE '%is the process by which living organisms%'
   OR revenue_potential = 'none';
-- 22 rows returned Sep 19 2026
```

**Fixes**:
1. **Immediate**: Add content-quality gate in mini_deep_dig_runner before finalizing — if all key_findings are definitional (no proper nouns, dates, dollar amounts), mark as 'low' revenue_potential and flag for review
2. **Model-level**: Replace qwen2.5:7b extraction model with one that can distinguish actionable intel from encyclopedia content, OR add a post-extraction validation round using a different model (Gemini/Grok) before capture is committed
3. **Regex**: Fix extractor patterns to exclude dictionary/definitional text patterns (e.g., "X is a chemical element", "X is a specialized circuit", "X is the process by which")
4. **Pipeline**: In `ecosystem_integration.py`, ensure `revenue_potential='none'` digs are NOT skipped by dedup (they need reprocessing with better model, not archival)
5. **Monitor**: Add false-positive rate metric to daily comparison — count digs with keyword/definitional findings vs substantive findings

### Extractor Falling Back to Keyword Extraction (Legacy — Distinct Issue)
**Symptoms**: 
- Extractor logs show "LLM extraction failed or returned invalid data, using keyword fallback"
- Different from model-quality false positives above — this is a crash/timeout fallback

**Fixes**:
1. Verify Ollama is running: `curl -s http://localhost:11434/api/tags`
2. Check Ollama model availability: ensure `qwen2.5:7b` is pulled
3. Increase timeout in extractor if needed (currently 20s)
4. Verify prompt construction in `build_extraction_prompt()` is correct
5. As last resort, manually test with a known-good query

### Pipeline Starvation (No New Results)
**Symptoms**:
- SearXNG query queue shows all status = 'done' (no pending)
- Extractor processes 0 results each run
- No new captures being created
- Scheduler finds no pending captures

**Fixes**:
1. Add pending research queries to `pipeline.searxng_query_queue`:
   ```sql
   INSERT INTO pipeline.searxng_query_queue (query, priority, status, agent_id, campaign_id)
   VALUES 
     ('"gold mining claim" "Arizona" BLM', 8, 'pending', 'serendipity_extractor', 'serendipity'),
     ('"AI startup" "Series A" funding', 7, 'pending', 'serendipity_extractor', 'serendipity'),
     ('"patent" "lipid nanoparticle" "mRNA"', 7, 'pending', 'serendipity_extractor', 'serendipity'),
     ('"mineral rights" "For Sale" "Nevada"', 8, 'pending', 'serendipity_extractor', 'serendipity')
   ON CONFLICT DO NOTHING;
   ```
2. Verify searxng workers are running: `systemctl status searxng-worker searxng-worker2`
3. Check if workers have work to do (they may be idle waiting for queries)

### Long-Running Scraper Starvation (Tracey Biller, That's Them, etc.)
**Symptoms**:
- Long-running scraper process (e.g., `thatsthem_slow_scraper.py`) shows healthy PID but is stuck in idle loop
- Log shows repetitive pattern: "No pending leads found. Sleeping 60s..." for hours/days
- Process has been running continuously but processing 0 items
- Source-specific queues/tables are empty despite scraper being active
- Common for enrichment scrapers that poll external sources for new data

**Root Cause**:
Scraper is waiting for new data to appear in its source queue, but the upstream data pipeline that populates those sources is stalled, blocked, or not producing new items. The scraper itself is healthy but starved.

**Detection & Fixes**:
1. **Verify scraper health**:
   ```bash
   pgrep -f thatsthem_slow_scraper  # Should return PID
   ps -p <PID> -o pid,etime,cmd     # Check uptime
   tail -n 20 /home/successbrian/thatsthem_alpha.log  # Look for sleep pattern
   ```
2. **Check source population**:
   ```bash
   # Check if Tracey Biller sources have pending items
   psql -U successbrian -d people_unified -c "
     SELECT source, COUNT(*) as cnt 
     FROM lead_scraper.oliabo_leads 
     WHERE source LIKE '%tracey%' OR source LIKE '%thatsthem%' 
     GROUP BY source;
   "
   ```
3. **Verify upstream pipelines**:
   - Check if `oliabo_daily_scheduler.py` or similar feed pipelines are running
   - Verify SearXNG/DDG harvest pipelines are active
   - Check for permission issues (e.g., msv_queue access denied)
4. **Recovery options**:
   - Restart scraper to reset state (often clears transient issues):
     ```bash
     pkill -f thatsthem_slow_scraper
     nohup python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py --immediate > /home/successbrian/thatsthem_alpha.log 2>&1 &
     ```
   - Fix upstream data pipeline (primary fix)
   - Temporarily increase scraper frequency if sources are slow but not empty

### ⚠️ DB ROUTING — ecosystem_central IS the Production DB (CRITICAL)

**All serendipity pipeline tables live in `ecosystem_central`, NOT in the `altair` schema.** Discovered Sep 19 2026 when captures inserted into `altair.serendipity_captures` were invisible to scheduler and integration scripts — both query `ecosystem_central`.

**Always connect to `ecosystem_central` for any serendipity work:**
```bash
# CORRECT — production pipeline DB
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT ... FROM altair.serendipity_captures;"

# WRONG — altair schema has NO serendipity data (returns 0 or stale rows)
psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT ... FROM altair.serendipity_captures;"
```

**How to verify you're in the right DB:**
```bash
# Should return 40+ rows in production (Sep 19 2026)
psql -d ecosystem_central -c "SELECT COUNT(*) FROM altair.serendipity_captures;"
# Should return 0 — altair is NOT the production DB for this pipeline
psql -d altair -c "SELECT COUNT(*) FROM altair.serendipity_captures;"
```

**All scripts use `DB = "ecosystem_central"` internally. When writing raw SQL, always check your connection target — this is the #1 cause of "pipeline is empty" false alarms.**

### Manual Seeding When Extractor Produces Nothing

**When the pipeline shows 0 captures, 0 digs, and integration returns 0 — but active research has real findings** (content_ideas, prospecting results, etc.), bypass the extractor and seed captures directly. This is the primary recovery path when SearXNG is stalled or all social prospecting channels are blocked.

**Seed from any active research source:**
```sql
INSERT INTO altair.serendipity_captures (
    source_research_id, source_entity_type, source_entity_id,
    side_finding_title, side_finding_summary, source_url, source_snippet,
    capture_context, priority, status
) VALUES (
    'content_idea:47', 'research', 'content_ideas.id:47',
    'Descriptive title of the finding',
    '1-2 sentence description of what was found and why it matters',
    'https://...', 'Key snippet from research',
    '{"original_query": "...", "agent": "...", "revenue_potential": "high"}'::jsonb,
    8, 'captured'
);
```

**Priority guide for seeding:**
- 9-10: Urgent — triggers DEEP dig immediately (4 rounds)
- 7-8: High — triggers SHALLOW dig within 1 hour (2 rounds)
- 5-6: Medium — waits for next SHALLOW cycle
- 1-4: Low — informational only

**After seeding, manually trigger the pipeline:**
```bash
cd /home/successbrian && python3 scripts/serendipity_scheduler.py
cd /home/successbrian && python3 scripts/ecosystem_integration.py process 48 10
```

**Validated Sep 19 2026**: 2 captures seeded from HN+GitHub research (priorities 8) → 2 mini-digs (#55, #56 completed) → integration produced 7 pipeline tasks (1 Oliabo, 2 DealsDesk, 1 deep_research, 2 KB broadcasts, 1 A2A). Full chain verified end-to-end.

### Extractor Not Running (Cron Issues)
**Symptoms**:
- No recent logs in `/home/successbrian/logs/serendipity_extractor.log*`
- Extractor not in crontab
- Manual runs fail with import or path errors

**Fixes**:
1. Verify extractor is in crontab: `crontab -l | grep serendipity_extractor`
2. Add if missing: `15 */4 * * * /usr/bin/python3 /home/successbrian/scripts/serendipity_extractor.py 4 30 >> /home/successbrian/logs/serendipity_extractor.log 2>&1`
3. Check script permissions: `ls -la /home/successbrian/scripts/serendipity_extractor.py`
4. Test manual run: `cd /home/successbrian && python3 scripts/serendipity_extractor.py 4 30`

### Scheduler Crashing Due to JSON Pipe Characters in Capture Context
**Symptoms**:
- Serendipity scheduler crashes hourly with `ValueError: invalid literal for int() with base 10` in `get_pending_captures()`
- Extractor logs show successful captures being created
- Scheduler logs show "Found X captures to process" then immediate crash
- No new digs being launched despite pending captures existing
- Error occurs when `capture_context` JSONB contains pipe (`|`) characters

**Root Cause**:
Pipe-splitting parsing in `serendipity_capture.py:get_pending_captures()` failed when JSONB fields contained pipes:
- SQL query used plain column selection with `|` delimiter in psql output
- Python code split lines by `|` expecting exactly 11 fields
- When `capture_context` contained pipes (e.g., `"location": "Yuma County|AZ"`), splitting produced >11 parts
- This caused `parts[9]` to contain JSON fragments instead of the priority integer
- `int(parts[9])` failed with ValueError

**Fix Applied (Sep 6 2026)**:
Modified `/home/successbrian/scripts/serendipity_capture.py`:
1. Changed SQL from pipe-splitting to `json_build_object` for safe JSON serialization
2. Changed Python parsing from pipe-splitting to proper JSON deserialization using `json.loads()`

**Verification After Fix**:
- Scheduler runs successfully and processes captures
- Integration script processes completed digs and creates pipeline tasks
- Verification confirms JSON with pipes is handled correctly

**Fix Verification Command**:
```bash
cd /home/successbrian && python3 -c "
import sys
sys.path.insert(0, 'scripts')
from serendipity_capture import get_pending_captures, capture_side_finding
import json

# Create test capture with pipes in JSON
cid = capture_side_finding(
    source_research_id='test:pipe-fix',
    source_entity_type='test',
    source_entity_id='test:123',
    side_finding_title='Test: JSON with pipes',
    side_finding_summary='Testing pipe fix',
    capture_context={'location': 'Yuma County|AZ', 'minerals': 'gold|silver', 'notes': 'has|pipes'},
    priority=8
)
print(f'Created capture #{cid}')

# Verify get_pending_captures works
captures = get_pending_captures(min_priority=8, limit=5)
print(f'Found {len(captures)} pending captures')
if captures:
    cap = captures[0]
    print(f'  Capture #{cap[\"id\"]}: priority={cap[\"priority\"]}')
    print(f'  Context: {json.dumps(cap[\"capture_context\"], indent=2)}')

# Cleanup
import subprocess
subprocess.run(['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-c', f\"DELETE FROM altair.serendipity_captures WHERE id={cid};\"])
```

### Integration Script Deduplication Working Too Well
**Symptoms**:
- Integration script finds completed digs but skips all as "already integrated"
- No new pipeline tasks being created despite new digs completing
- knowledge_bridge shows recent entries but integration doesn't process them

**Fixes**:
1. This is often correct behavior - deduplication prevents duplicate work
2. Verify by checking if the digs are truly new:
   ```sql
   -- Check if these digs were completed after the last integration run
   SELECT mdd.id, mdd.dig_topic, mdd.completed_at
   FROM altair.mini_deep_digs mdd
   WHERE mdd.status = 'completed'
     AND mdd.completed_at > NOW() - INTERVAL '2 hours'
     AND mdd.id NOT IN (
       SELECT (regexp_match(kb.body::text, '"dig_id\": (\d+)'))[1]::int
       FROM altair.knowledge_bridge kb
       WHERE kb.subject LIKE 'Serendipity Dig Completed%'
         AND kb.created_at > NOW() - INTERVAL '2 hours'
     );
   ```
3. If digs are truly new but being skipped, check the `is_dig_already_integrated()` function in ecosystem_integration.py

## Verification Checklist

- [ ] Extractor cron job present (`15 */4 * * *`)
- [ ] Scheduler cron job present (`0 * * * *`)
- [ ] Integration cron job present (`0 */2 * * *`)
- [ ] **If captures table is empty despite active research**: check `ecosystem_central` (NOT altair); seed manually from research results — see "Manual Seeding" in Common Issues
- [ ] Extractor using LLM (not keyword fallback) in recent runs
- [ ] Extractor NOT producing definitional/keyword-style findings (check for "is a chemical element", "is a specialized circuit" patterns — run detection query before integrating any dig)
- [ ] All priority ≥8 captures have revenue_potential != 'none' (if all are 'none', extractor model quality has degraded)
- [ ] SearXNG query queue has pending items (status = 'pending')
- [ ] Selections from pipeline.searxng_results show recent unprocessed work
- [ ] Scheduler logs show captures being processed and digs launched
- [ ] Integration logs show completed digs being processed (not all skipped)
- [ ] knowledge_bridge shows serendipity entries being created
- [ ] public.tasks shows serendipity_intel tasks being created
- [ ] Extractor logs show successful captures (not "No unprocessed results")
- [ ] Ollama service running with qwen2.5:7b model available

## Recovery Procedures

### Full Pipeline Restart
1. **Add seed queries** to restart SearXNG flow:
   ```bash
   psql -U successbrian -d ecosystem_central -c "
     INSERT INTO pipeline.searxng_query_queue (query, priority, status, agent_id, campaign_id)
     VALUES 
       ('"active BLM gold claim" Arizona", 9, 'pending', 'serendipity_extractor', 'serendipity'),
       ('"AI agent startup" funding", 8, 'pending', 'serendipity_extractor', 'serendipity'),
       ('"lithium mining claim" Nevada", 9, 'pending', 'serendipity_extractor', 'serendipity')
     ON CONFLICT DO NOTHING;
   "
   ```
2. **Force extractor run** to process new queue:
   ```bash
   cd /home/successbrian && python3 scripts/serendipity_extractor.py 4 30
   ```
3. **Trigger scheduler** to process new captures:
   ```bash
   cd /home/successbrian && python3 scripts/serendipity_scheduler.py
   ```
4. **Run integration** to process any completed digs:
   ```bash
   cd /home/successbrian && python3 scripts/ecosystem_integration.py process
   ```

### Extractor LLM Recovery
If extractor consistently falls back to keyword:
1. Verify Ollama: `curl -s http://localhost:11434/api/tags | grep qwen2.5:7b`
2. Test extraction prompt manually:
   ```bash
   cd /home/successbrian && python3 -c "
   from serendipity_extractor import build_extraction_prompt
   test_results = [{'id': 1, 'query': 'test', 'url': 'http://example.com', 'title': 'Test Claim', 'snippet': 'BLM mining claim AZ-2024-045671 active'}]
   print(build_extraction_prompt(test_results, 'test query')[:500])
   "
   ```
3. Check extractor logs for specific LLM errors
4. Consider increasing LLM timeout in extractor if model is slow

## Success Metrics

- Extractor captures 1-5 new side-findings per run (when queue has pending queries)
- Scheduler launches 2-4 new digs per hour (mix of deep/shallow)
- Integration creates 0-2 new pipeline tasks per run (after deduplication)
- knowledge_bridge shows steady stream of serendipity entries
- Extractor logs show LLM usage, not keyword fallback
- SearXNG workers show active processing (not perpetual "No pending queries")

## Session Records

- `references/session-2026-09-05-serendipity-pipeline-recovery.md` — Sep 5 pipeline starvation recovery
- `references/session-2026-09-19-serendipity-status.md` — Sep 19 false-positive confirmation evidence
- `references/session-2026-09-20-thatsthem-slow-scraper-stall.md` — Sep 20 scraper stall investigation (this session)
- `references/false-positive-detection.md` — Sep 20: Detection protocol for false-positive findings stored as research intel, including content-quality gate recommendations for mini_deep_dig_runner.py