# Session 2026-09-16: Serendipity Pipeline Diagnostics

## Context
`ecosystem_integration.py process` returned 0 completed digs. Investigation revealed pipeline dormant since Sep 10 (6 days).

## Root Cause Chain
1. SearXNG scraping stored 326,157 results (newest Sep 10 08:55) — scraping stalled
2. **326,051 results unprocessed** (only 106 tracked from Sep 5 batch)
3. Extractor reported "No unprocessed results" every 4 hours — silent failure
4. LLM extraction path crashed with `cannot access local variable 'response'`
5. DB connection also failed (socket on port 6432 vs 5432) before switching to explicit TCP
6. No new captures created → scheduler had nothing to process → integration had no completed digs in 24h window
7. All 40 captures/38 digs were already integrated during Sep 6-10 cron runs (dedup worked correctly at the time)

## Key Findings
- **Silent extractor failure** is the #1 pipeline blocker — looks healthy, produces nothing
- **24h integration window** means digs completed >24h ago are skipped (worked OK historically since cron ran within 24h, but risky for any gap)
- **Knowledge_bridge LIKE dedup** (`body::text LIKE '"dig_id": %'`) is fragile; should use `last_integrated_at` column instead
- **PGPORT=6432** in systemd service env causes silent psql failures for scripts that don't hardcode `-h 127.0.0.1 -p 5432`

## Verification Commands Used
```bash
# Unprocessed count
psql -h 127.0.0.1 -p 5432 -d ecosystem_central -c "SELECT COUNT(*) FROM pipeline.searxng_results r LEFT JOIN altair.searxng_side_finding_tracking t ON r.id = t.searxng_result_id WHERE t.searxng_result_id IS NULL;"

# Capture/dig status
psql -h 127.0.0.1 -p 5432 -d ecosystem_central -c "SELECT status, COUNT(*) FROM altair.serendipity_captures GROUP BY status; SELECT status, COUNT(*) FROM altair.mini_deep_digs GROUP BY status;"

# Extractor log analysis
grep -c "No unprocessed results" /home/successbrian/logs/serendipity_extractor.log
grep -c "LLM extraction" /home/successbrian/logs/serendipity_extractor.log
```

## Status
Pipeline dormant. 40 captures all completed/integrated. 326K results waiting for extractor fix.
