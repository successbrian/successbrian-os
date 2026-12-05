# Lyra Debug Engine — Active Diagnostics (Jul 31, 2026)

Lyra can now actively debug troubled components rather than just reporting issues.

## Module: lyra_debug.py
Location: `/home/unified_people_pipeline/pipeline/lyra_debug.py`

## Capabilities

1. **Pattern-based diagnosis** — 10 diagnosis patterns: Cloudflare blocking, OOM, timeouts, permissions, disk full, connection limits, deadlocks, pipeline stalls, massive backlogs, segfaults

2. **Knowledge base** — `public.debug_knowledge_base` stores every diagnosis. KB-first lookup before pattern matching. Prior fixes reused without API calls.

3. **Deep diagnostics** (triggered on Level 4 recurring problems):
   - Captures journalctl logs from failing service
   - Captures process state (CPU, memory, uptime, PID)
   - Captures PostgreSQL stats (active queries, locks, long-running)
   - Captures network state (reachability of key services)
   - Produces diagnosis with recommended fix

4. **All output → SBOS** — `successbrian_os.logs`, never disk files
   - Uses `successbrian_os.write_log()` via `sbos_log()`

## Integration with Lyra Cycle

- KPI-critical issues → `quick_debug()` → diagnosis appended to routed alerts
- Level 4 recurring problems → `debug_component()` → full diagnostic capture
- New issue category: `[DEBUG]` prefix in routed alerts

## Diagnosis Patterns

| Pattern | Diagnosis | Fix |
|---------|-----------|-----|
| Cloudflare block | Anti-bot protection | Rotate IP, reduce rate, increase cooldown |
| Out of memory | Process OOM | Reduce batch size, add swap, restart |
| Timeout/refused | Network issue | Check service, increase timeout |
| Disk full | No space | Clean up, truncate logs, expand |
| Too many files | FD/connection limit | Increase ulimit, close stale |
| Deadlock | DB lock contention | Kill blocking query, add index |
| Zero throughput | Pipeline stall | Restart, check upstream, clear queue |
| Massive backlog | Task backlog building | Scale workers, check stuck tasks |
| Segfault | Memory crash | Update software, reduce pressure |

## Tables

- `public.debug_knowledge_base` — stores component, error_pattern, diagnosis, fix_suggestion, occurrence_count
- Populated automatically on first diagnosis, updated on recurrence
