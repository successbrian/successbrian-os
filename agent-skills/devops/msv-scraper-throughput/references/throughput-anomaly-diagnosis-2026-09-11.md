# MSV Throughput Anomaly Diagnosis — 2026-09-11

## Scenario
Brian asked why MSV scraping sped up at 08:00 CDT. Throughput went 453/hr
(06:00) → 753/hr (07:00) → 1,243/hr (08:00), then settled ~1,266/hr (at the
1,250/hr goal pace).

## Root cause
CPU oversubscription. k11-alpha: 16 cores (`nproc`), load 25-55 overnight, ~32
at check time. 36 MSV worker processes (20 msv_scraper_v3 + 8
msv_scraper_firefox + 8 verified_msv_scraper) plus many Hermes gateways and
other pipelines compete for 16 cores. When oversubscribed, every scraper is
CPU-starved and throughput collapses.

## Key events (journalctl + etimes + memory-watchdog.log)
- 06:13 CDT: msv-scraper@1-4 + msv-firefox@1-4 (8 workers) SIGKILL'd
  (status=9/KILL). Not OOM (swap 10%, avail ~59Gi), not memory-watchdog (only
  kills at swap>=95%), not TTL cleaner (kills browser binaries on
  :00/:15/:30/:45). → manual/agent kill -9. Freed CPU → survivors sped up
  453→753/hr.
- 07:52: verified-msv-scraper@2/@7 restarted fresh.
- 08:14: verified-msv-scraper@2/@7 crashed (exit 1), auto-restarted.
- 08:15:44-58: msv-scraper@1-4 + msv-firefox@1-4 restarted
  (ActiveEnterTimestamp) → 08:00 hour hit 1,243/hr.

## The tell (thrash relief)
Throughput went UP while worker count went DOWN (36→28). Fewer workers
producing more = CPU contention was the binding constraint, not worker count.

## Reusable diagnostic commands
1. Hourly metric buckets:
```
psql -d people_unified -tAc "SELECT to_char(msv_date AT TIME ZONE 'America/Chicago','HH24:00'), COUNT(*) FROM people.people WHERE msv_date >= date_trunc('day', NOW() AT TIME ZONE 'America/Chicago') AT TIME ZONE 'America/Chicago' GROUP BY 1 ORDER BY 1"
```
2. Worker start times (find batch restarts — cluster of near-identical etimes):
```
for pid in $(pgrep -f msv_scraper); do ps -o etimes=,args= -p $pid; done | sort -n
```
3. Service events:
```
journalctl --since <t> | grep -E 'Started|exited|KILL|FAILURE|Scheduled restart'
```
4. Memory/load history (UTC, every 5 min):
```
/var/log/memory-watchdog.log
```
5. Core count vs load:
```
nproc; uptime
```

## Live problems found (still open at session end)
- Dead watchdog loop: `systemctl restart msv-worker@4` every 60s since 00:00:30
  (552x/day), but msv-worker@4.service is MASKED → no-op burning sudo. Caller
  not found in cron/scripts/systemd timers — likely a stuck Hermes agent.
- fastpeoplesearch_scraper.py crash-loop: AttributeError 'str' object has no
  attribute 'get' at line 168 (`prompt.get("first_name","")`), Restart=always
  → restarts every ~60s, adds load. Separate pipeline from MSV.

## Metric discipline reminder
Writes arrive in ~100-record batches every 5 min (msv-task-queue-collector
flushes 100/5min). msv_date is set by the scraper writer, not the collector, so
hourly buckets reflect scraper throughput. The collector always shows
processed=100/failed=0 regardless of scraper health — do NOT read collector
logs as a throughput signal.
