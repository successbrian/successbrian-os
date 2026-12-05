# Scraper Audit Methodology — Lyra's 5-Section Pattern
# Proven on MSV scraper fleet (Aug 8, 2026): 19 processes, only 4 working
# Reusable for auditing any scraper/enricher fleet in the ecosystem

## When to Use
Any time a scraper fleet is suspected of running-but-not-producing. This pattern finds exactly which processes are waste and which are working.

## The 5 Sections

### (1) PROCESS INVENTORY — Every Process, No Exceptions
Commands: `ps aux | grep -i <name>`, `systemctl list-units --all | grep <name>`, `pgrep -af <name>`
Group by type (systemd service, orphan, screen session). For each: PID, uptime, RSS, status, and a FINDING line explaining what it's ACTUALLY doing.

CRITICAL: Don't trust the service NAME. The msv-firefox@ services were named "MSV scrapers" but their logs showed they were doing SearXNG web enrichment, not MSV lookups. Always check logs against names.

### (2) CRON JOBS & SCREEN SESSIONS — How They Spawn
Check: user crontab, root crontab, /etc/cron.*, screen -ls, tmux ls, systemd timers, systemd services (enabled/disabled/running)
Find every spawning mechanism. Orphan processes (PPID=1) are a red flag — no restart policy, no monitoring.

### (3) DATABASE TABLES — What They Write and Whether It Has Data
Query target tables with COUNT. Check for NULL-result patterns (claimed but abandoned records). Compare the monitoring table against the actual write target — they may be different tables, making the monitor blind.

Key queries:
- `SELECT COUNT(*) FROM <target> WHERE <date_col> >= NOW() - INTERVAL '24 hours'` (recent throughput)
- `SELECT COUNT(*) FROM <target> WHERE <date_col> IS NOT NULL AND <result_col> IS NULL` (stuck/abandoned records)
- `SELECT <result_col>, COUNT(*) FROM <target> GROUP BY 1` (hit rate distribution)

### (4) ROOT CAUSE — Why Zero Output Ran Undetected
Trace backwards: what SHOULD have caught this? Usually a stack of failures:
- Monitor measuring wrong table (task queue vs actual write target)
- Monitor only checking 1 of N processes
- No NULL-result alerting
- Dead processes kept alive by systemd Restart=on-failure but internal state permanently broken
- Monitoring tables documented but never created

### (5) PROPOSED PERMANENT MONITORING
Two parts: immediate kill list + permanent architecture.
- Kill list: exact systemctl/pkill commands for processes to stop+disable
- Permanent: heartbeat table schema, NULL-result alert query (every 15 min, threshold >100), dead-browser detection (grep journal for error pattern), fix throughput monitor to measure from the RIGHT table, systemd drop-ins with RuntimeMaxSec and OnFailure alerts

## Red Flags That Mean "Audit Now"
- Throughput monitor reporting 0/h but `on_track=true`
- Processes running for days with zero DB activity (check pg_stat_activity)
- Entity IDs containing `TEST-`, `MOCK-`, `DEV-` patterns
- Service name doesn't match what journalctl logs show it doing
- Any process with PPID=1 not under systemd
