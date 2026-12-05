# MSV Worker Liveness Diagnostic — Aug 31, 2026

Run this script when the production reaction engine fires `msv_pipeline.msv_lookup_throughput` (or any MSV alert). The reaction engine's default response ("restart msv_lookup") is wrong because:

1. The `msv_lookup` binary does not exist (it's `msv_scraper.py` / `verified_msv_scraper.py` / `msv_scraper_firefox.py`)
2. The workers are likely IDLE because the queue is empty, not because they're stalled
3. Restarting idle workers does nothing — they need work

## Quick triage (1 minute)

```bash
# 1. Count workers by status
echo "=== MSV workers by CPU bucket ==="
ps -eo pid,pcpu,etime,args --sort=-pcpu | grep -E 'msv_scraper|verified_msv_scraper' | \
  awk '{ if ($2 < 1) idle++; else if ($2 < 50) low++; else hot++ } END { print "idle(<1%):", idle+0, " low(1-50%):", low+0, " hot(>50%):", hot+0 }'

# 2. Queue state
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d people_unified -t -c "
  SELECT 'pending: ' || COUNT(*) FILTER (WHERE status='pending') ||
         ', completed: ' || COUNT(*) FILTER (WHERE status='completed') ||
         ', last_added: ' || COALESCE(MAX(created_at)::text, 'never')
  FROM public.msv_queue"

# 3. Feeder health (people.people → msv_queue)
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d people_unified -t -c "
  SELECT 'people_24h: ' || (SELECT COUNT(*) FROM people.people WHERE created_date > NOW() - INTERVAL '24 hours') ||
         ', new_queue_24h: ' || (SELECT COUNT(*) FROM public.msv_queue WHERE created_at > NOW() - INTERVAL '24 hours')
  FROM (SELECT 1) x"
```

## Interpretation table

| Workers | Queue | Feeder (people→queue) | Diagnosis | Fix |
|---------|-------|----------------------|-----------|-----|
| All idle (<1%) | Empty | Working (queue fed within 24h) | Workers caught up — NORMAL | None |
| All idle (<1%) | Full | Working | Workers crashed silently | Restart workers |
| All idle (<1%) | Empty | **BROKEN** (people added but not enqueued) | **FEEDER MISSING** | Restore feeder, not workers |
| Some hot (>50%) | Full | Working | Workers fine, queue catching up | Wait |
| No workers | n/a | n/a | Service stopped | Restart service |
| All idle (<1%) | Full, last claimed > 1h ago | Working | DB lock / worker stuck | Check `pg_stat_activity` |

## The August 31, 2026 finding

At the 05:13 Aug 31 run, **all 41 workers idle, 41,666 pending in queue, but `MAX(created_at) = 2026-06-22 01:43:12`** — a 70-day-old "frozen" batch. `people.people` was adding 87,140 people/day but `msv_queue` was getting zero new rows.

**Root cause: the feeder script that inserts new people into `msv_queue` is broken or missing.** Restarting workers does nothing — they need a non-empty queue to do useful work.

## Restart-doesn't-fix checklist

Before running `pkill -f msv_scraper`, verify ALL of these are true:

- [ ] `MAX(claimed_at) FROM public.msv_queue` is within the last 30 minutes (workers ARE claiming work)
- [ ] `ps -eo pcpu,args | grep -E 'msv_scraper'` shows at least some workers > 1% CPU (workers ARE processing)
- [ ] No DB lock: `SELECT count(*) FROM pg_stat_activity WHERE state='active' AND query LIKE '%msv%' AND state_change < NOW() - INTERVAL '10 minutes'` returns 0

If any of these fails, restarting workers won't help. Investigate the upstream cause (feeder, DB lock, queue staleness) instead.

## Restarter script (only when authorized)

```bash
#!/bin/bash
# /home/successbrian/scripts/msv_worker_restart.sh — USE ONLY AFTER TRIAGE
# Run only when workers are crashed/stuck, NOT when queue is empty.

pkill -9 -f "msv_scraper.py"
pkill -9 -f "msv_scraper_firefox.py"
pkill -9 -f "verified_msv_scraper.py"
sleep 5

cd /home/people_enricher/scrapers/msv
# Restart 4 chromium workers (was the steady-state count per spotcheck)
for i in 1 2 3 4; do
  nohup python3 msv_scraper.py --id=$i > /tmp/msv_scraper_$i.log 2>&1 &
done
# Restart 4 firefox workers
for i in 1 2 3 4; do
  nohup python3 msv_scraper_firefox.py --id=$i > /tmp/msv_firefox_$i.log 2>&1 &
done

echo "Restarted 8 workers. Check /tmp/msv_*.log and ps aux for status."
```

See also: `references/production-reactions-ground-truth-aug31.md` (ecosystem-orchestration) for the broader context.