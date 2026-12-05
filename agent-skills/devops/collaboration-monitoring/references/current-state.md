## collaboration_monitor.py Implementation Notes

**Script:** `/home/successbrian/searxng-pipeline/collaboration_monitor.py`

### Current Pipeline State (2026-06-27 15:24 UTC)

| Metric | Value |
|--------|-------|
| raw_pending | 20,919 |
| raw_routed_36 | 262 |
| raw_done | 5,403 |
| queue_pending | 0 |
| Training step | 435/709 (61.4%) |
| Training epoch | 0.614 |
| Training loss | 0.645 (converging) |

### Diagnostic Commands

Run these to verify pipeline health between monitor cycles:

```bash
# Check processor status
ps -p 57943 -o pid,etime,cmd --no-headers

# Check bridge daemon
pgrep -af 'results_bridge' | head -3

# Quick DB stats
psql -U successbrian -d people_unified -t -A -c "SELECT status, COUNT(*) FROM searxng_raw GROUP BY status ORDER BY count DESC"
```

### Process Verification Checklist

| Process | PID | Check Command |
|---------|-----|---------------|
| searxng_processor_daemon.py | 57943 | ps -p 57943 -o pid,etime,cmd |
| results_bridge.py | 59465 | pgrep -af results_bridge |

### Persistent Bottlenecks

All three bottlenecks remain stable:
1. **QUEUE_EMPTY_WHILE_RAW_BACKLOG** - searxng_search_queue empty but searxng_raw has 20k+ pending
2. **EXTRACTION_BACKLOG_HIGH** - 261 items waiting for Qwen 3.6 extraction
3. **RAW_PENDING_CRITICAL** - 20k+ raw entries pending triage

### Execution Verification (2026-06-27 15:18)

- Cron: `*/2 * * * *` schedule verified and active
- Script executed successfully via `python3 collaboration_monitor.py`
- A2A delivery: Both agents received messages in 'queue' mode (pushed: False)
- Status file: `collab_status.json` written with current metrics

### Architecture Gap

Two disconnected pipeline paths exist:
- **Old Path:** searxng_search_queue → searxng_raw → searxng_processor_daemon.py (stalled, queue empty)
- **New Path:** pipeline.searxng_query_queue → searxng_worker.py → pipeline.searxng_results (active but HTTP 403 errors from bridge)

### Daemon Stats Snapshot

```json
{
  "started_at": "2026-06-23T16:24:15",
  "cycles": 7590,
  "queries_processed": 47,
  "results_stored": 761,
  "errors": 39,
  "queue_stats": {
    "pending": 0,
    "done": 153,
    "failed": 37,
    "total_results": 2930
  },
  "last_heartbeat": "2026-06-27T15:16:09"
}
```

### Message Delivery Status

`{'sent': True, 'pushed': False, 'delivery': 'queue'}`
- Messages to oliabo-edina: queued (agent active, delivery happens on poll)
- Messages to meghan-alpha: queued (agent offline, waits for connection)

### Growth Rate (June 27)

Raw backlog increases ~10-20 entries per 2-minute cycle. Processing rate is insufficient to keep up with intake.