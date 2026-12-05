## Collaboration Monitor Bridge Integration

The `collaboration_monitor.py` script integrates with the bridge daemon that runs as a SCREEN session:

```bash
# Bridge daemon process
SCREEN -dmS bridge-daemon bash -c "cd /home/unified_people_pipeline/oliabo_edina/scripts && python3 results_bridge.py"
```

The bridge daemon writes to `/home/successbrian/searxng-pipeline/bridge_daemon.log` and connects `pipeline.searxng_query_queue` (new path) to `pipeline.searxng_results`.

### Current Architecture Gap (2026-06-27)

Two pipeline paths operate independently:

| Path | Status | Tables |
|------|--------|--------|
| Old | ⚠️ Stalled | `searxng_search_queue` → `searxng_raw` → processor |
| New | ✅ Active | `pipeline.searxng_query_queue` → `searxng_worker.py` → `pipeline.searxng_results` |

The monitor reports on the old path (searxng_raw/stats) but the new path (bridge) shows HTTP 403 errors in its log. Both need monitoring.