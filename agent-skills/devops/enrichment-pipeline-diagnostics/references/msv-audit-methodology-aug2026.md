# MSV Scraper Audit Methodology — Aug 8, 2026

## The 4-Layer Monitoring Failure Pattern

When a pipeline produces zero output for days without detection, the failure is always multi-layered. The Aug 8 MSV audit found ALL FOUR failures simultaneously:

### Layer 1: Dead Processes Producing Zero
4 verified-msv-scraper instances had dead Playwright browsers. Every log entry: `Browser.new_context: Target page, context or browser has been closed`. Systemd kept the Python process alive but the browser context was permanently dead. **0 results from 4 processes for 3 days.**

Detection query:
```sql
-- Find scrapers with completions in the DB
SELECT worker_id, COUNT(*) as completions
FROM people.tasks
WHERE task_type = 'verified_msv_enrich'
  AND completed_at > NOW() - INTERVAL '24 hours'
GROUP BY worker_id;
-- Any scraper NOT in this list = zero production
```

### Layer 2: Throughput Monitor Measuring Wrong Table
`check_msv_throughput.py` read `people.tasks` for pending/in_progress counts. The Chromium scrapers bypassed the task queue entirely — they claimed via `FOR UPDATE SKIP LOCKED` directly on `people.people`. The monitor always reported 0/h but marked `on_track=true`.

Fix: Measure from the actual write target:
```sql
SELECT COUNT(*) as hourly_throughput
FROM people.people
WHERE msv_date >= NOW() - INTERVAL '1 hour'
  AND msv_result IS NOT NULL;
```

### Layer 3: Partial Monitoring (1 of 17 Processes)
`enrich_tracker.py` only monitored `msv-scraper@1` via journalctl. It ignored @2-4, all 4 Firefox scrapers, all 4 verified scrapers, all 4 workers, and all 3 thatsthem scrapers. **15 of 17 processes unmonitored.**

### Layer 4: No NULL-Result Alerting
425,257 records had `msv_date` set but `msv_result IS NULL` — claimed then abandoned. No query, timer, or alert checked for this pattern. This is the single most damning metric: 30.7% of claimed records stuck in limbo.

Detection query:
```sql
SELECT COUNT(*) as stuck_count
FROM people.people
WHERE msv_date >= NOW() - INTERVAL '1 hour'
  AND msv_result IS NULL;
-- If stuck_count > 100: ALERT
```

## Full Audit Procedure

### Step 1: Process Inventory
```bash
# Find ALL processes by name pattern
ps aux | grep -E 'msv|thatsthem' | grep -v grep
# Check systemd scope (user AND system)
systemctl --user list-units --all | grep -i msv
systemctl list-units --all | grep -i msv
# Check for orphans (PPID=1, not under systemd)
ps -eo pid,ppid,cmd | grep -E 'msv|thatsthem' | awk '$2==1'
# Check screen/tmux
screen -ls; tmux ls
# Check crontab
crontab -l | grep -i msv
```

### Step 2: Resource Audit
```bash
# Per-process RSS and uptime
ps -o pid,rss,etime,cmd -p $(pgrep -f 'msv|thatsthem')
```

### Step 3: Database Cross-Reference
```sql
-- What tables do these processes write to?
SELECT schemaname, tablename FROM pg_tables 
WHERE tablename LIKE '%msv%' OR tablename LIKE '%thatsthem%';

-- Are those tables getting fresh data?
SELECT MAX(msv_date) FROM people.people WHERE msv_result IS NOT NULL;

-- What's the task queue status?
SELECT status, COUNT(*) FROM people.tasks 
WHERE task_type LIKE '%msv%' GROUP BY status;

-- NULL-result rate (claimed but abandoned)
SELECT 
  COUNT(*) FILTER (WHERE msv_date IS NOT NULL) as total_claimed,
  COUNT(*) FILTER (WHERE msv_date IS NOT NULL AND msv_result IS NULL) as null_results,
  ROUND(100.0 * COUNT(*) FILTER (WHERE msv_date IS NOT NULL AND msv_result IS NULL) / 
    NULLIF(COUNT(*) FILTER (WHERE msv_date IS NOT NULL), 0), 1) as null_pct
FROM people.people;
```

### Step 4: Log Analysis
```bash
# Dead browser detection
journalctl -u verified-msv-scraper@1 --since "1 hour ago" | grep -c "Target page, context or browser has been closed"
# Cloudflare block rate
journalctl -u msv-scraper@1 --since "1 hour ago" | grep -c "Cloudflare"
```

## Permanent Monitoring Architecture

### Heartbeat Table
```sql
CREATE TABLE public.scraper_heartbeats (
    scraper_id TEXT NOT NULL,
    scraper_type TEXT NOT NULL,
    status TEXT NOT NULL,  -- 'healthy', 'blocked', 'error', 'idle'
    tasks_completed INT DEFAULT 0,
    errors_hit INT DEFAULT 0,
    blocks_hit INT DEFAULT 0,
    reported_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX ON public.scraper_heartbeats (scraper_id, reported_at DESC);
```

### Production-Based Alert Queries (Every 15 Min)
1. **NULL-result rate**: >10% in last hour = WARNING
2. **Dead browser**: >20 "Target page" errors in 5 min per scraper = RESTART
3. **Hit rate**: <2% found/total in last hour = WARNING
4. **Zombie**: No DB activity from scraper in 10 min = CRITICAL
5. **Cloudflare**: >60% block rate across all scrapers = WARNING

### Systemd Resilience
```
[Service]
RuntimeMaxSec=21600  # Force restart every 6h to prevent stale browsers
OnFailure=msv-scraper-alert@%i.service
```

## Key Insight

**"Is the process running?" is the wrong question.** The right question is "What did this process produce in the last hour?" Process count, RSS, and uptime are useful for root-cause analysis AFTER a production-based alert fires. They answer "why did output stop?" not "should I alert?"
