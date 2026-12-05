# Saturday Deep Dive Findings - September 5, 2026

## Key Discoveries from Sept 5, 2026 Deep Dive

### 1. GATEWAY HEALTH INSIGHTS
- **DealsDesk gateway failure**: Failed 11h prior with exit code 78, not auto-restarting despite Restart=always
- **Orphaned processes**: Multiple hermes-gateway-* processes with PPID=1 (orphaned from init/systemd)
- **User vs system services**: DealsDesk runs as user service, not system service
- **Detection**: 
  ```bash
  # Check orphaned gateway processes
  ps aux | grep -E 'hermes.*gateway' | grep -v grep | awk '{print $2}' | while read pid; do
    ppid=$(ps -o ppid= -p $pid 2>/dev/null | tr -d ' ')
    if [[ "$ppid" == "1" ]]; then
      echo "ORPHAN (PPID=1): PID $pid $(ps -o %cpu,%mem,etime,args -p $pid 2>/dev/null | head -1)"
    fi
  done
  ```

### 2. LYRA WATCHDOG COVERAGE
- **Script location**: lyra_pipeline_monitor.py at `/home/unified_people_pipeline/pipeline/lyra_pipeline_monitor.py`
- **Old script missing**: lyra_watchdog.py not found at expected location
- **Router script**: lyra_router.py contains current SERVICES list
- **Verification**:
  ```bash
  ls -la /home/unified_people_pipeline/pipeline/lyra_pipeline_monitor.py
  grep -A20 '"SERVICES"' /home/unified_people_pipeline/pipeline/lyra_router.py
  ```

### 3. OLIABO SCOUT PIPELINE HEALTH
- **Stale sources identified** (age as of Sept 5):
  - npi_fresno_metro: 40 days stale (last July 27)
  - npi_atlanta: 60 days stale (last July 7)
  - npi_chicago: 55 days stale (last July 12)
  - people_unified: 37 days stale (last July 30)
  - cslb_contractors: 57 days stale (last Aug 10)
- **Fresh sources**:
  - general-scout:licensing-board: updated today 05:15
  - npi_api: updated today 06:15
  - general-scout:podcast-rss: updated today 02:55
- **Check command**:
  ```bash
  PGPASSWORD=your-password-here psql -h 127.0.0.1 -U memory_writer -d leads_db -t -A -c "
  SELECT source, COUNT(*) as total, 
         MAX(created_at) as latest,
         EXTRACT(EPOCH FROM (NOW() - MAX(created_at)))/3600 as hours_ago
  FROM lead_scraper.oliabo_leads
  WHERE created_at > NOW() - INTERVAL '7 days'
  GROUP BY source
  HAVING COUNT(*) > 0
  ORDER BY hours_ago DESC
  LIMIT 15;
  ```

### 4. CRON SCHEDULER HEALTH
- **Stuck jobs**: scout-health-check cron (46c523cb427e) disabled since July 20 with next_run_at stuck at June 28
- **Driftfix backups**: Multiple *.driftfix* backup files in cron directory indicating past scheduler issues
- **Healthy jobs**: anythingllm-deep-dive, gotbackup-heartbeat, hermes-cron-ticker running normally
- **Check**:
  ```bash
  # Look for driftfix backups
  ls -la /home/successbrian/.hermes/profiles/altair/cron/ | grep driftfix
  
  # Check specific job
  cat /home/successbrian/.hermes/profiles/altair/cron/jobs.json | python3 -m json.tool | grep -A5 -B5 "46c523cb427e"
  ```

### 5. DATABASE PIPELINE FRESHNESS
- **SearXNG results**: 325,832 rows, latest scraped_at: Sept 5 01:06:43 CDT (~5.5h old)
- **Correct column names**: 
  - searxng_results: use `scraped_at` (not created_at)
  - searxng_query_queue: check table structure for correct column names
- **Check commands**:
  ```bash
  PGPASSWORD=your-password-here psql -h 127.0.0.1 -U memory_writer -d leads_db -t -A -c "
  SELECT COUNT(*) as total_rows, 
         MAX(scraped_at) as latest_scrape, 
         COUNT(*) FILTER (WHERE scraped_at > NOW() - INTERVAL '1 hour') as last_1h,
         COUNT(*) FILTER (WHERE scraped_at > NOW() - INTERVAL '4 hours') as last_4h
  FROM ecosystem_central.pipeline.searxng_results;
  "

  PGPASSWORD=your-password-here psql -h 127.0.0.1 -U memory_writer -d leads_db -t -A -c "
  SELECT COUNT(*) as total, 
         COUNT(*) FILTER (WHERE processed = false) as pending,
         MIN(created_at) as oldest_pending
  FROM ecosystem_central.pipeline.searxng_query_queue;
  "
  ```

### 6. ENRICHMENT PIPELINE
- **Table verification**: enrichment_queue table may not exist at expected location
- **People table**: located in `people.people` schema (not `people.people_pool`)
- **Check**:
  ```bash
  PGPASSWORD=your-password-here psql -h 127.0.0.1 -U memory_writer -d leads_db -t -A -c "\dt people.*"
  PGPASSWORD=your-password-here psql -h 127.0.0.1 -U memory_writer -d leads_db -t -A -c "\dt enrichment_queue"
  ```

### 7. REDIS/A2A MESSAGING
- **Redis**: Requires authentication (NOAUTH errors without credentials)
- **A2A Hub**: 
  - Endpoint responsive: `curl -s -m 5 http://127.0.0.1:18087/health`
  - Agent list check: `curl -s -X POST http://127.0.0.1:18087/ -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'`
  - Empty agent list observed indicating potential connectivity issues
- **Check**:
  ```bash
  redis-cli ping
  redis-cli llen "successbrian:outbox"
  redis-cli llen "successbrian:inbox:dealsdesk"
  curl -s -m 5 http://127.0.0.1:18087/health
  curl -s -X POST http://127.0.0.1:18087/ -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'
  ```

### 8. RESOURCE HEALTH
- **Disk**: 61% used (healthy)
- **RAM**: 54.0GiB available of 90.0GiB (40% used, healthy)
- **CPU Load**: Critical at 45.9 (15m average)
- **Top consumers**:
  1. postgres (successbrian people_unified SELECT): 162% CPU
  2. ollama (llama-server): 95.0% CPU
  3. holehe (python3): 87.0% CPU
  4. postgres (successbrian people_unified SELECT): 74.1% CPU
  5. postgres (successbrian people_unified SELECT): 73.7% CPU
- **Check commands**:
  ```bash
  df -h / | tail -1
  free -h | grep Mem
  uptime
  ps aux --sort=-%cpu | head -6
  ```

### 9. EXTERNAL DEPENDENCIES
- **Kilo Gateway**: Indirect health via Ollama (running at 95% CPU suggests local inference working)
- **DeepSeek API**: Not directly tested (used by Lyra watchdog)
- **SearXNG**: Functional (continuous scraping observed)
- **Telegram**: Not directly tested
- **Check**:
  ```bash
  ps aux | grep ollama
  curl -s -m 5 http://127.0.0.1:11434/api/tags 2>/dev/null || echo "Ollama not responding"
  ```

### 10. FRAGILITY SCORING APPLIED
- **DealsDesk gateway failure**: Score 5
  - Single point of failure (no deal sourcing/alerts)
  - No effective auto-recovery (Restart=always not working for exit code 78)
  - No monitoring catching the failure promptly
- **Oliabo stale sources**: Score 4
  - Monitored (we could detect staleness)
  - No auto-recovery for specific stale sources
  - Gaps in coverage for npi_* and people_unified sources
- **Critical CPU load**: Score 3
  - Auto-recovery possible (processes can be killed)
  - Gaps in coverage (no automated kill of runaway queries)
  - Monitoring shows the issue but doesn't prevent recurrence
- **A2A hub agent list empty**: Score 4
  - Monitored (endpoint responsive)
  - No auto-recovery observed
  - Unclear if monitoring catches this specific issue

### 11. ACTION ITEMS IDENTIFIED
**Immediate (within 24h):**
1. Restart DealsDesk gateway service and investigate exit code 78
2. Kill top CPU-consuming postgres queries if unnecessary
3. Verify A2A hub connectivity and agent registration
4. Check Redis authentication configuration

**Short-term (within 72h):**
1. Investigate and fix Oliabo stale sources (npi_fresno_metro, npi_atlanta, npi_chicago)
2. Set up automated alert for gateway failures with specific exit codes
3. Implement CPU load threshold monitoring with automatic investigation
4. Clean up cron driftfix backups and verify migrated jobs

**Preventative (ongoing):**
1. Add orphaned process detection to gateway monitoring
2. Enhance Lyra watchdog to check for correct script locations
3. Add specific staleness thresholds for critical Oliabo sources
4. Add resource health checks to regular orchestration cycles