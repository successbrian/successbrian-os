# SBOS Librarian Evening Sweep — 2026-09-04

## Evening Sweep Results (18:30 CT / 23:30 UTC)

- **Outbox processed:** 537 unprocessed at read time, 539 marked delivered (2 new arrivals during sweep window)
- **Agent dreams (24h):** 2 (altair training — velocity cron success; dealsdesk grading — 3am STEAL listing shift)
- **Log events (24h):** 1,532 — ALL from lyra (1,442 info/lyra_watchdog, 59 info/lyra_debug, 46 warn/lyra_cycle)
- **Errors:** 0 | **Critical:** 0 | **Warnings:** 0 (at log_level ERROR/CRITICAL)

### Outbox Composition

| Source | Message Type | Count | Priority Breakdown |
|--------|-------------|-------|-------------------|
| sbos-watcher | broadcast | 411 | 411 normal |
| lyra | lyra_finding | 116 | 64 critical, 52 normal |
| create_tasks | task_creation_report | 9 | 9 normal |
| dealsdesk | broadcast | 1 | 1 normal |
| Total | | 537* | 64 critical, 16 high, 457 normal |

*539 after 2 mid-sweep arrivals were also processed.

### Anomalies

1. **Lyra critical escalation (Sep 4):** 64 critical outbox messages, all with 0 fixes. Cycles 139–157 escalated from 8→16 issues. Categories: service_down (2x), backlog_warning, hit_rate_low, kpi_critical, pipeline_zero_output, pipeline_stall. Auto-healing loop has stopped resolving issues since Sep 4 08:18.
2. **4 STUCK agents:** meghan-fixer-1 (1,654 pending/0 in-progress), oliabo-lead (1,091/0), lyra (115/0), altair (53/0). sbos-watcher suggests assigning 1-2 top-priority tasks per agent.
3. **3 SILENT agents:** dealsdesk-agent, dealsdesk, create_tasks — no outbox activity in 6+ hours.
4. **3 communication gaps:** dealsdesk↔oliabo-lead (24h), librarian↔logbeagle (24h), meghan-alpha↔dealsdesk (24h).
5. **Morning sweep stub anomaly:** `2026-09-04-ecosystem-knowledge-sync.md` in hotdir was only 193 bytes — morning 6:20am sweep created empty template without populating data. Evening sweep wrote complete content as `2026-09-04-evening-ecosystem-knowledge-sync.md`.

### Log Activity Shift

Contrast to Sep 1 evening sweep (1,671 logs: dealsdesk 58 entries, lyra 1,611, task-dispatcher 2): Sep 4 shows ALL 1,532 logs come from lyra only. dealsdesk and task-dispatcher produced zero log entries. This indicates either (a) those agents are SILENT/suppressed, or (b) centralized logging has shifted entirely to lyra.

### Knowledge File

- Written: `2026-09-04-evening-ecosystem-knowledge-sync.md` (7,860 bytes, 123 lines)
- Location: `/home/successbrian/anything-llm/collector/hotdir/workspace-files/`
- Delivered: 539 outbox messages marked `delivered_at = NOW()`
- Post-sweep re-check: 0 unprocessed messages remaining

## Key Learnings for Future Sweeps

- Use `sudo -u postgres psql -d altair` and `sudo -u postgres psql -d ecosystem_central` as separate connections (not dblink)
- `successbrian_os.outbox` has proper `delivered_at` column — use `WHERE delivered_at IS NULL` + `UPDATE ... SET delivered_at = NOW()`
- `successbrian_os.logs` is the primary log table (NOT `public.agent_messages`)
- Re-check outbox count after bulk UPDATE to catch mid-sweep arrivals
