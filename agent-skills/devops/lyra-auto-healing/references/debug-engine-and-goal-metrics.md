# Lyra Debug Engine — Active Diagnostics
## Added Jul 31, 2026

When Lyra detects issues, she actively debugs them — not just reports.

## Modules

- `/home/unified_people_pipeline/pipeline/lyra_debug.py` — Pattern matching, journal capture, process state, DB stats, network checks
- `/home/unified_people_pipeline/pipeline/goal_metrics.py` — KPI-based output measurement for every deployed component
- `/home/unified_people_pipeline/pipeline/lyra_router.py` — Issue classification into 19 categories, routes to specific agents
- `/home/unified_people_pipeline/pipeline/lyra_sbos.py` — SBOS-native logging (successbrian_os.logs), agent registry, outbox, heartbeat

## Debug Knowledge Base

Table: `public.debug_knowledge_base` in `ecosystem_central`
Stores: component, error_pattern, diagnosis, fix_suggestion, occurrence_count

10 diagnosis patterns:
- Cloudflare blocking → rotate IP, reduce rate
- Out of memory → reduce batch size, add swap
- Timeout/connection refused → check service, increase timeout
- Permission denied → check credentials
- Disk full → clean up, expand volume
- Too many open files → increase ulimit
- Deadlock/lock wait → kill blocking query
- Pipeline stalled (zero throughput) → restart, check upstream
- Backlog massive → scale workers, prioritize fresh tasks
- Segfault → update software, reduce memory pressure

## Integration

Lyra runs `quick_debug()` on KPI-critical issues each cycle. Level 4 recurring problems trigger `debug_component()` which captures journalctl, process state, DB stats, and network state. All output goes to `successbrian_os.logs` — never disk files.
