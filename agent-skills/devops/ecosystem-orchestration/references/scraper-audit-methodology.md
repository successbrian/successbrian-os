# Scraper Audit Methodology — Lyra's 5-Section Fleet Audit
# Pattern established Aug 8, 2026 — MSV scraper fleet (19→4 saved)

## When to Use
Any time a scraper fleet appears "broken" or "not producing." Before killing anything, run a full 5-section audit. Process health alone is misleading — the MSV fleet showed 17 of 19 processes as `active (running)` while only 4 produced results.

## The 5 Audit Sections

### 1. PROCESS INVENTORY
Count every process. Group by type. Measure: PID, uptime, RSS RAM, CPU%. Find the management source (systemd user, systemd system, screen, tmux, orphan PPID=1).

```bash
ps aux | grep <scraper_name> | grep -v grep
systemctl --user list-units --all | grep <scraper>
systemctl list-units --all | grep <scraper>  # system scope
screen -ls | grep <scraper>
```

### 2. CRON JOBS & SCREEN SESSIONS
Find what spawns them. Check: user crontab, root crontab, /etc/cron.*, systemd timers, screen/tmux sessions.

```bash
crontab -l | grep <scraper>
sudo crontab -l | grep <scraper>
systemctl list-timers --all | grep <scraper>
```

### 3. DATABASE TABLES
What do they write to? What data actually exists? Check both the task queue AND the write target — workers may bypass the queue.

```sql
-- Task queue
SELECT status, COUNT(*) FROM <task_table> WHERE task_type = '<type>' GROUP BY status;
-- Actual output
SELECT COUNT(*), MAX(write_date) FROM <output_table> WHERE <source_column> IS NOT NULL;
-- NULL-result pattern (records claimed but abandoned)
SELECT COUNT(*) FROM <output_table> WHERE <date_col> IS NOT NULL AND <result_col> IS NULL;
```

### 4. ROOT CAUSE — Why Undetected?
Layer-by-layer analysis:
- **Misreporting:** Throughput monitor measuring wrong table?
- **Silent failure:** Process alive but browser context dead?
- **Misconfiguration:** Worker labeled "scraper" but doing a different job?
- **No alerting:** NULL-result rate unchecked? No heartbeat table?
- **Orphan processes:** PPID=1, no restart policy?

### 5. MONITORING PLAN
Specific tables to create, specific queries, specific alert thresholds. NOT "watch processes." Watch OUTPUT.

## Pitfall: System vs User Scope
MSV scrapers ran as SYSTEM services (sudo systemctl), not user services (systemctl --user). Always check both scopes.

## Pitfall: Mask, Don't Just Disable
Workers respawned after being disabled. Use `systemctl mask` to symlink to /dev/null and prevent ALL restarts.

```bash
sudo systemctl mask <service>@{1..4}
```

## Pitfall: Throughput Monitor Table Mismatch
The MSV throughput check measured `people.tasks` but Chromium scrapers bypassed the queue entirely via `FOR UPDATE SKIP LOCKED` on `people.people`. Always verify the monitor reads from the SAME table the worker writes to.

## MSV Case Study (Aug 8, 2026)
- 19 processes → 4 kept (21%)
- Killed: 4 Firefox (misconfigured), 5 thatsthem (100% blocked), 4 verified (dead browsers 3 days), 4 workers (idle 4 days), 2 orphans
- Root cause: 4-layer monitoring failure — wrong table, single-scraper tracking, no NULL-result alerts, tables never created
- Result: Lyra owns MSV health 100%. Production-based monitoring every 15 min.
